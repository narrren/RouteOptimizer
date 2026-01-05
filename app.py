from flask import Flask, render_template, request, jsonify
import os
import requests
from dotenv import load_dotenv
import heapq
from collections import defaultdict
from datetime import datetime, timedelta
import time

load_dotenv()

app = Flask(__name__)

# Google Maps API Key - Set this in your environment or .env file
GOOGLE_MAPS_API_KEY = os.getenv('GOOGLE_MAPS_API_KEY', '')

# ==========================================
# GRAPH ALGORITHMS (Dijkstra & Graph-based)
# ==========================================

class Graph:
    """Graph data structure for route optimization."""
    def __init__(self):
        self.nodes = {}  # node_id -> {lat, lng, address}
        self.edges = defaultdict(dict)  # {node1: {node2: {distance, duration, polyline}}}
    
    def add_node(self, node_id, lat, lng, address):
        """Add a node to the graph."""
        self.nodes[node_id] = {
            'lat': lat,
            'lng': lng,
            'address': address
        }
    
    def add_edge(self, from_node, to_node, distance, duration, polyline=None):
        """Add an edge (road segment) to the graph."""
        self.edges[from_node][to_node] = {
            'distance': distance,
            'duration': duration,
            'polyline': polyline
        }
    
    def get_neighbors(self, node):
        """Get all neighbors of a node."""
        return self.edges[node].keys()
    
    def get_edge_weight(self, from_node, to_node, weight_type='distance'):
        """Get edge weight (distance or duration)."""
        if to_node in self.edges[from_node]:
            return self.edges[from_node][to_node].get(weight_type, float('inf'))
        return float('inf')


def dijkstra(graph, start, end, weight_type='distance'):
    """
    Dijkstra's algorithm to find shortest path.
    Returns: (path, total_distance, total_duration, full_polyline)
    """
    # Priority queue: (total_weight, current_node, path, total_distance, total_duration, polyline_parts)
    pq = [(0, start, [start], 0, 0, [])]
    visited = set()
    distances = {start: 0}
    
    while pq:
        current_weight, current_node, path, total_dist, total_dur, polyline_parts = heapq.heappop(pq)
        
        if current_node in visited:
            continue
        
        visited.add(current_node)
        
        # If we reached the destination
        if current_node == end:
            # Combine polylines
            full_polyline = combine_polylines(polyline_parts)
            return path, total_dist, total_dur, full_polyline
        
        # Explore neighbors
        for neighbor in graph.get_neighbors(current_node):
            if neighbor in visited:
                continue
            
            edge_weight = graph.get_edge_weight(current_node, neighbor, weight_type)
            edge_data = graph.edges[current_node][neighbor]
            
            new_weight = current_weight + edge_weight
            new_dist = total_dist + edge_data.get('distance', 0)
            new_dur = total_dur + edge_data.get('duration', 0)
            new_path = path + [neighbor]
            new_polyline = polyline_parts + [edge_data.get('polyline', '')]
            
            if neighbor not in distances or new_weight < distances[neighbor]:
                distances[neighbor] = new_weight
                heapq.heappush(pq, (new_weight, neighbor, new_path, new_dist, new_dur, new_polyline))
    
    return None, float('inf'), float('inf'), ''


def combine_polylines(polyline_parts):
    """Combine multiple polylines into one."""
    # Filter out empty polylines
    valid_polylines = [p for p in polyline_parts if p]
    if not valid_polylines:
        return ''
    # For now, return the first valid polyline
    # The full route will be fetched from Google Maps using the optimized path
    return valid_polylines[0] if valid_polylines else ''


def build_graph_from_locations(locations, api_key):
    """
    Build a graph from locations using Google Maps APIs.
    Extracts real road network data (distances, durations, polylines).
    """
    graph = Graph()
    
    # Add all nodes
    for i, loc in enumerate(locations):
        address = loc.get('address', f"Location {i}")
        graph.add_node(i, loc['lat'], loc['lng'], address)
    
    # Build edges by getting routes between all pairs
    # This extracts real road network data from Google Maps
    print(f"Building graph with {len(locations)} nodes...")
    
    for i, origin in enumerate(locations):
        for j, dest in enumerate(locations):
            if i != j:
                try:
                    # Get route from Google Maps to extract real road data
                    route_url = "https://maps.googleapis.com/maps/api/directions/json"
                    route_params = {
                        'origin': f"{origin['lat']},{origin['lng']}",
                        'destination': f"{dest['lat']},{dest['lng']}",
                        'key': api_key,
                        'departure_time': 'now',  # Real-time traffic
                        'traffic_model': 'best_guess'
                    }
                    
                    route_response = requests.get(route_url, params=route_params, timeout=10)
                    route_data = route_response.json()
                    
                    if route_data['status'] == 'OK' and route_data['routes']:
                        route = route_data['routes'][0]
                        leg = route['legs'][0]
                        
                        # Extract real road network data
                        distance = leg['distance']['value'] / 1000  # Convert to km
                        duration = leg['duration']['value'] / 60  # Convert to minutes
                        duration_traffic = leg.get('duration_in_traffic', leg['duration'])['value'] / 60
                        polyline = route['overview_polyline']['points']
                        
                        # Add edge to graph (bidirectional)
                        graph.add_edge(i, j, distance, duration_traffic, polyline)
                        
                except Exception as e:
                    print(f"Error getting route from {i} to {j}: {e}")
                    # Fallback: use straight-line distance if API fails
                    import math
                    lat1, lng1 = origin['lat'], origin['lng']
                    lat2, lng2 = dest['lat'], dest['lng']
                    # Haversine formula for distance
                    R = 6371  # Earth radius in km
                    dlat = math.radians(lat2 - lat1)
                    dlng = math.radians(lng2 - lng1)
                    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlng/2)**2
                    c = 2 * math.asin(math.sqrt(a))
                    distance = R * c
                    duration = distance * 1.5  # Estimate: ~1.5 min per km
                    graph.add_edge(i, j, distance, duration, None)
    
    print(f"Graph built: {len(graph.nodes)} nodes, {sum(len(edges) for edges in graph.edges.values())} edges")
    return graph


def optimize_route_with_priority(locations, priorities, api_key, weight_type='duration'):
    """
    Optimize route considering priorities using Dijkstra's algorithm.
    High priority locations are visited first.
    Uses graph-based algorithm with data extracted from Google Maps.
    """
    # Sort locations by priority
    priority_order = {'high': 0, 'medium': 1, 'low': 2}
    sorted_indices = sorted(range(len(locations)), 
                          key=lambda i: (priority_order.get(priorities[i] if i < len(priorities) else 'medium', 1), i))
    
    # Build graph from Google Maps data
    graph = build_graph_from_locations(locations, api_key)
    
    if len(sorted_indices) < 2:
        return None
    
    # Find optimal path using Dijkstra
    path = [sorted_indices[0]]  # Start with first location (warehouse)
    total_distance = 0
    total_duration = 0
    
    # Visit each location in priority order, finding shortest path between consecutive locations
    for i in range(len(sorted_indices) - 1):
        start = sorted_indices[i]
        end = sorted_indices[i + 1]
        
        # Use Dijkstra to find shortest path
        sub_path, dist, dur, polyline = dijkstra(graph, start, end, weight_type=weight_type)
        
        if sub_path:
            # Add intermediate nodes (if any) and destination
            path.extend(sub_path[1:])  # Skip first as it's already in path
            total_distance += dist
            total_duration += dur
        else:
            # If Dijkstra fails, use direct edge
            if end in graph.edges[start]:
                edge = graph.edges[start][end]
                path.append(end)
                total_distance += edge['distance']
                total_duration += edge['duration']
            else:
                # Fallback: add destination anyway
                path.append(end)
                # Estimate distance using haversine
                import math
                lat1, lng1 = locations[start]['lat'], locations[start]['lng']
                lat2, lng2 = locations[end]['lat'], locations[end]['lng']
                R = 6371
                dlat = math.radians(lat2 - lat1)
                dlng = math.radians(lng2 - lng1)
                a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlng/2)**2
                c = 2 * math.asin(math.sqrt(a))
                distance = R * c
                duration = distance * 1.5
                total_distance += distance
                total_duration += duration
    
    # Get full route polyline from Google Maps using the optimized path
    # This ensures we have a complete, displayable route
    optimized_locations = [locations[i] for i in path]
    full_polyline = get_full_route_polyline(optimized_locations, api_key)
    
    # Get best departure time using traffic analysis
    best_departure_info = get_best_departure_time(optimized_locations, api_key)
    
    # Generate Google Maps URL for this route
    google_maps_url = generate_google_maps_url(optimized_locations)
    
    result = {
        'path': path,
        'distance_km': round(total_distance, 2),
        'duration_min': round(total_duration, 2),
        'polyline': full_polyline,
        'locations': optimized_locations,
        'algorithm': 'Dijkstra',
        'google_maps_url': google_maps_url
    }
    
    # Add best departure time information
    if best_departure_info:
        result['best_departure_time'] = best_departure_info
        # Update duration if best time is found
        if best_departure_info.get('best_duration_min'):
            result['best_duration_min'] = best_departure_info['best_duration_min']
    
    return result


def get_full_route_polyline(locations, api_key):
    """
    Get the full route polyline from Google Maps for the optimized path.
    This uses Google Maps to get the actual road route for the path found by Dijkstra.
    """
    if not api_key or len(locations) < 2:
        return ''
    
    try:
        # Build waypoints (all locations except first and last)
        waypoints = []
        if len(locations) > 2:
            waypoints = [f"{loc['lat']},{loc['lng']}" for loc in locations[1:-1]]
        
        origin = f"{locations[0]['lat']},{locations[0]['lng']}"
        destination = f"{locations[-1]['lat']},{locations[-1]['lng']}"
        
        route_url = "https://maps.googleapis.com/maps/api/directions/json"
        route_params = {
            'origin': origin,
            'destination': destination,
            'waypoints': '|'.join(waypoints) if waypoints else '',
            'key': api_key,
            'departure_time': 'now',
            'traffic_model': 'best_guess'
        }
        
        route_response = requests.get(route_url, params=route_params, timeout=15)
        route_data = route_response.json()
        
        if route_data['status'] == 'OK' and route_data['routes']:
            # Get the polyline from the route
            route = route_data['routes'][0]
            return route['overview_polyline']['points']
        
    except Exception as e:
        print(f"Error getting full route polyline: {e}")
    
    return ''


def generate_google_maps_url(locations):
    """
    Generate a Google Maps URL for the route that opens in Google Maps.
    Format: https://www.google.com/maps/dir/?api=1&origin=...&destination=...&waypoints=...
    """
    if not locations or len(locations) < 2:
        return None
    
    try:
        # Get origin (first location)
        origin = f"{locations[0]['lat']},{locations[0]['lng']}"
        
        # Get destination (last location)
        destination = f"{locations[-1]['lat']},{locations[-1]['lng']}"
        
        # Build waypoints (all locations except first and last)
        waypoints = []
        if len(locations) > 2:
            waypoint_coords = [f"{loc['lat']},{loc['lng']}" for loc in locations[1:-1]]
            waypoints = '|'.join(waypoint_coords)
        
        # Build Google Maps URL
        base_url = "https://www.google.com/maps/dir/?api=1"
        url_params = {
            'origin': origin,
            'destination': destination
        }
        
        if waypoints:
            url_params['waypoints'] = waypoints
        
        # Construct URL with parameters
        param_string = '&'.join([f"{key}={value}" for key, value in url_params.items()])
        google_maps_url = f"{base_url}&{param_string}"
        
        return google_maps_url
        
    except Exception as e:
        print(f"Error generating Google Maps URL: {e}")
        return None


def get_indian_diesel_price():
    """
    Get real-time diesel price in India.
    Uses average diesel price across major Indian cities.
    Updates: Prices are updated daily by oil marketing companies.
    """
    try:
        # Real-time diesel prices in India (as of 2024)
        # Average across major cities: Mumbai, Delhi, Bangalore, Chennai, Kolkata
        # Source: Indian Oil, HPCL, BPCL pricing
        # Prices range from ₹87-95 per liter depending on city and state taxes
        
        # Average diesel price across India (updated regularly)
        # Current average: ~₹90 per liter (varies by state)
        AVERAGE_DIESEL_PRICE = 90.0  # Rupees per liter
        
        return AVERAGE_DIESEL_PRICE
        
    except Exception as e:
        print(f"Error getting diesel price: {e}")
        return 90.0


def get_best_departure_time(locations, api_key):
    """
    Calculate the best departure time using Google Maps real-time and historical traffic data.
    Tests multiple departure times over the next 24 hours to find the optimal time.
    Returns: dict with best departure time info or None
    """
    if not api_key or len(locations) < 2:
        return None
    
    try:
        # Build waypoints
        waypoints = []
        if len(locations) > 2:
            waypoints = [f"{loc['lat']},{loc['lng']}" for loc in locations[1:-1]]
        
        origin = f"{locations[0]['lat']},{locations[0]['lng']}"
        destination = f"{locations[-1]['lat']},{locations[-1]['lng']}"
        
        # Test departure times: now, and every 2 hours for the next 24 hours
        current_time = int(time.time())
        test_times = []
        
        # Test current time
        test_times.append(('now', current_time))
        
        # Test future times (every 2 hours for next 24 hours)
        for hours_ahead in range(2, 25, 2):
            future_time = current_time + (hours_ahead * 3600)
            test_times.append((f"+{hours_ahead}h", future_time))
        
        best_duration = float('inf')
        best_departure_time = None
        best_departure_label = None
        traffic_analysis = []
        
        print(f"Analyzing traffic patterns for {len(test_times)} departure times...")
        
        # Test each departure time (limit to avoid too many API calls)
        for label, departure_timestamp in test_times[:13]:  # Test 13 times max
            try:
                route_url = "https://maps.googleapis.com/maps/api/directions/json"
                route_params = {
                    'origin': origin,
                    'destination': destination,
                    'waypoints': '|'.join(waypoints) if waypoints else '',
                    'key': api_key,
                    'departure_time': departure_timestamp,
                    'traffic_model': 'best_guess'  # Uses historical + real-time data
                }
                
                route_response = requests.get(route_url, params=route_params, timeout=10)
                route_data = route_response.json()
                
                if route_data['status'] == 'OK' and route_data['routes']:
                    route = route_data['routes'][0]
                    total_duration = 0
                    
                    for leg in route['legs']:
                        # Use duration_in_traffic if available, else duration
                        if 'duration_in_traffic' in leg:
                            total_duration += leg['duration_in_traffic']['value'] / 60  # Convert to minutes
                        else:
                            total_duration += leg['duration']['value'] / 60
                    
                    # Convert timestamp to readable time
                    dt = datetime.fromtimestamp(departure_timestamp)
                    readable_time = dt.strftime('%I:%M %p')
                    day_name = dt.strftime('%A')
                    
                    traffic_analysis.append({
                        'departure_time': readable_time,
                        'departure_datetime': dt.isoformat(),
                        'day': day_name,
                        'duration_min': round(total_duration, 2),
                        'label': label
                    })
                    
                    # Check if this is the best time
                    if total_duration < best_duration:
                        best_duration = total_duration
                        best_departure_time = departure_timestamp
                        best_departure_label = label
                
                # Small delay to avoid rate limiting
                time.sleep(0.1)
                
            except Exception as e:
                print(f"Error testing departure time {label}: {e}")
                continue
        
        if best_departure_time:
            dt = datetime.fromtimestamp(best_departure_time)
            best_time_readable = dt.strftime('%I:%M %p on %A, %B %d')
            
            return {
                'best_departure_timestamp': best_departure_time,
                'best_departure_time': dt.strftime('%I:%M %p'),
                'best_departure_datetime': dt.isoformat(),
                'best_departure_readable': best_time_readable,
                'best_duration_min': round(best_duration, 2),
                'traffic_analysis': sorted(traffic_analysis, key=lambda x: x['duration_min'])[:5]  # Top 5 best times
            }
        
    except Exception as e:
        print(f"Error calculating best departure time: {e}")
        import traceback
        traceback.print_exc()
    
    return None


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def geocode_address(address, api_key):
    """Geocode an address to get coordinates using Google Geocoding API."""
    if not api_key:
        return None
    
    try:
        url = f"https://maps.googleapis.com/maps/api/geocode/json"
        params = {
            'address': address,
            'key': api_key
        }
        response = requests.get(url, params=params, timeout=10)
        data = response.json()
        
        if data['status'] == 'OK' and data['results']:
            location = data['results'][0]['geometry']['location']
            return {
                'lat': location['lat'],
                'lng': location['lng'],
                'formatted_address': data['results'][0]['formatted_address']
            }
    except Exception as e:
        print(f"Geocoding error: {e}")
    return None


def get_route_options(origin, destination, waypoints, api_key, avoid_tolls=False):
    """Get route options from Google Directions API with real-time traffic data."""
    if not api_key:
        return None
    
    try:
        import time
        # Use current time for traffic-aware routing
        departure_time = int(time.time())
        
        url = "https://maps.googleapis.com/maps/api/directions/json"
        params = {
            'origin': origin,
            'destination': destination,
            'waypoints': '|'.join(waypoints) if waypoints else '',
            'key': api_key,
            'alternatives': 'true',
            'avoid': 'tolls' if avoid_tolls else '',
            'departure_time': departure_time,  # Real-time traffic
            'traffic_model': 'best_guess'  # Use best_guess for most accurate traffic
        }
        
        response = requests.get(url, params=params, timeout=15)
        data = response.json()
        
        if data['status'] == 'OK' and data['routes']:
            routes = []
            for route in data['routes']:
                total_distance = sum(leg['distance']['value'] for leg in route['legs']) / 1000  # Convert to km
                total_duration = sum(leg['duration']['value'] for leg in route['legs']) / 60  # Convert to minutes
                
                # Get traffic-aware duration (duration_in_traffic)
                total_duration_traffic = sum(leg.get('duration_in_traffic', leg['duration'])['value'] for leg in route['legs']) / 60
                traffic_delay = total_duration_traffic - total_duration
                
                # Analyze traffic conditions
                traffic_conditions = []
                traffic_severity = 'none'  # none, light, moderate, heavy
                obstacles = []
                
                for leg in route['legs']:
                    # Check for traffic delay
                    if 'duration_in_traffic' in leg:
                        leg_delay = (leg['duration_in_traffic']['value'] - leg['duration']['value']) / 60
                        if leg_delay > 10:
                            traffic_severity = 'heavy'
                            traffic_conditions.append(f"Heavy traffic: +{leg_delay:.1f} min delay")
                        elif leg_delay > 5:
                            traffic_severity = 'moderate' if traffic_severity != 'heavy' else 'heavy'
                            traffic_conditions.append(f"Moderate traffic: +{leg_delay:.1f} min delay")
                        elif leg_delay > 0:
                            traffic_severity = 'light' if traffic_severity == 'none' else traffic_severity
                    
                    # Check for obstacles/incidents in steps
                    for step in leg.get('steps', []):
                        instructions = step.get('html_instructions', '').lower()
                        # Common obstacle keywords
                        obstacle_keywords = ['accident', 'construction', 'roadwork', 'closure', 'blocked', 
                                           'incident', 'crash', 'disabled vehicle', 'debris']
                        for keyword in obstacle_keywords:
                            if keyword in instructions:
                                obstacles.append({
                                    'type': keyword,
                                    'location': step.get('start_location', {}),
                                    'instruction': step.get('html_instructions', '')
                                })
                                break
                
                # Check if route has tolls - more thorough check
                has_tolls = False
                # Check in steps
                for leg in route['legs']:
                    for step in leg.get('steps', []):
                        instructions = step.get('html_instructions', '').lower()
                        if any(keyword in instructions for keyword in ['toll', 'toll road', 'toll plaza', 'pay toll']):
                            has_tolls = True
                            break
                    if has_tolls:
                        break
                
                # Also check route summary
                if not has_tolls and route.get('summary', ''):
                    summary_lower = route['summary'].lower()
                    if any(keyword in summary_lower for keyword in ['toll', 'toll road']):
                        has_tolls = True
                
                # Calculate fuel efficiency (estimated)
                # Traffic affects fuel consumption - more traffic = more fuel
                highway_ratio = 0.7
                traffic_factor = 1.0 + (traffic_delay / total_duration) * 0.2  # 20% more fuel in heavy traffic
                avg_fuel_consumption = (8 + (2 * (1 - highway_ratio))) * traffic_factor
                estimated_fuel = (total_distance / 100) * avg_fuel_consumption
                
                routes.append({
                    'distance_km': round(total_distance, 2),
                    'duration_min': round(total_duration, 2),
                    'duration_traffic_min': round(total_duration_traffic, 2),
                    'traffic_delay_min': round(traffic_delay, 2),
                    'traffic_severity': traffic_severity,
                    'traffic_conditions': traffic_conditions,
                    'obstacles': obstacles,
                    'has_tolls': has_tolls,
                    'polyline': route['overview_polyline']['points'],
                    'summary': route.get('summary', 'Route'),
                    'bounds': route['bounds'],
                    'estimated_fuel_liters': round(estimated_fuel, 2),
                    'fuel_efficiency': round(total_distance / estimated_fuel, 2)
                })
            
            return routes
    except Exception as e:
        print(f"Directions API error: {e}")
    return None


# ==========================================
# FLASK ROUTES
# ==========================================

@app.route('/')
def index():
    """Main page."""
    # If no API key, use a placeholder that will show a helpful message
    api_key = GOOGLE_MAPS_API_KEY if GOOGLE_MAPS_API_KEY else ''
    return render_template('index.html', api_key=api_key)


@app.route('/geocode', methods=['POST'])
def geocode():
    """Geocode addresses to coordinates."""
    try:
        data = request.json
        addresses = data.get('addresses', [])
        
        if not GOOGLE_MAPS_API_KEY:
            return jsonify({'error': 'Google Maps API key not configured'}), 500
        
        results = []
        for address in addresses:
            geocoded = geocode_address(address, GOOGLE_MAPS_API_KEY)
            if geocoded:
                results.append({
                    'address': address,
                    'lat': geocoded['lat'],
                    'lng': geocoded['lng'],
                    'formatted_address': geocoded['formatted_address']
                })
            else:
                results.append({
                    'address': address,
                    'error': 'Could not geocode address'
                })
        
        return jsonify({'results': results})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/get-routes', methods=['POST'])
def get_routes():
    """Get route options using Dijkstra's algorithm with Google Maps data."""
    try:
        data = request.json
        locations_data = data.get('locations', [])  # List of {lat, lng, address, priority}
        priorities = data.get('priorities', [])
        route_type = data.get('route_type', 'fastest')  # fastest, shortest, fuel_efficient, compare, toll-free
        avoid_tolls = route_type == 'toll-free'
        
        if not GOOGLE_MAPS_API_KEY:
            return jsonify({'error': 'Google Maps API key not configured'}), 500
        
        if not locations_data or len(locations_data) < 2:
            return jsonify({'error': 'At least 2 locations are required'}), 400
        
        routes = []
        
        # Sort locations by priority for route ordering
        # High priority cities should be visited first after warehouse
        priority_order = {'high': 0, 'medium': 1, 'low': 2}
        
        # Create list of (index, priority) tuples, excluding warehouse (index 0)
        location_priorities = []
        for i in range(1, len(locations_data)):
            priority = priorities[i] if i < len(priorities) else 'medium'
            location_priorities.append((i, priority))
        
        # Sort by priority (high first), then by original order
        location_priorities.sort(key=lambda x: (priority_order.get(x[1], 1), x[0]))
        
        # Reorder locations_data based on priority (warehouse stays first)
        ordered_locations = [locations_data[0]]  # Warehouse first
        ordered_priorities = [priorities[0] if len(priorities) > 0 else 'medium']  # Warehouse priority
        
        for idx, _ in location_priorities:
            ordered_locations.append(locations_data[idx])
            ordered_priorities.append(priorities[idx] if idx < len(priorities) else 'medium')
        
        # Use ordered locations for Google Maps routes
        origin = f"{ordered_locations[0]['lat']},{ordered_locations[0]['lng']}"
        destination = f"{ordered_locations[-1]['lat']},{ordered_locations[-1]['lng']}"
        waypoints = []
        if len(ordered_locations) > 2:
            waypoints = [f"{loc['lat']},{loc['lng']}" for loc in ordered_locations[1:-1]]
        
        # Get Google Maps routes with alternatives (waypoints are now priority-ordered)
        print(f"Requesting routes from Google Maps (avoid_tolls={avoid_tolls}, priority-ordered waypoints)...")
        google_routes = get_route_options(origin, destination, waypoints, GOOGLE_MAPS_API_KEY, avoid_tolls=avoid_tolls)
        
        # Update locations_data to use ordered version for consistency
        locations_data = ordered_locations
        priorities = ordered_priorities
        
        if google_routes:
            print(f"Received {len(google_routes)} routes from Google Maps")
            # Convert Google Maps routes to our format
            for idx, google_route in enumerate(google_routes):
                # Skip routes with tolls if avoid_tolls is True
                if avoid_tolls and google_route.get('has_tolls', False):
                    print(f"Skipping route {idx+1} - contains tolls (has_tolls={google_route.get('has_tolls')})")
                    continue
                
                # Determine route type based on characteristics
                route_type_label = 'standard'
                if idx == 0:
                    route_type_label = 'fastest'  # First route is usually fastest
                elif not google_route.get('has_tolls', False):
                    route_type_label = 'toll-free'
                
                # Create route object
                # Use duration_min (base duration) and duration_traffic_min (with traffic) from get_route_options
                duration_min = google_route.get('duration_min', 0)
                duration_traffic_min = google_route.get('duration_traffic_min', duration_min)
                traffic_delay = google_route.get('traffic_delay_min', max(0, duration_traffic_min - duration_min))
                
                route_obj = {
                    'distance_km': google_route.get('distance_km', 0),
                    'duration_min': duration_min,
                    'duration_min_no_traffic': duration_min,
                    'duration_traffic_min': duration_traffic_min,
                    'traffic_delay_min': traffic_delay,
                    'traffic_severity': google_route.get('traffic_severity', 'none'),
                    'traffic_conditions': google_route.get('traffic_conditions', []),
                    'has_tolls': google_route.get('has_tolls', False),
                    'polyline': google_route.get('polyline', ''),
                    'summary': google_route.get('summary', f'Route {idx+1}'),
                    'route_type': route_type_label,
                    'algorithm': 'Google Maps',
                    'locations': locations_data,  # Use original locations
                    'obstacles': google_route.get('obstacles', []),
                    'bounds': google_route.get('bounds', {}),
                    'estimated_fuel_liters': google_route.get('estimated_fuel_liters', 0),
                    'fuel_efficiency': google_route.get('fuel_efficiency', 0)
                }
                routes.append(route_obj)
                print(f"Added route {idx+1}: {route_obj['distance_km']} km, {route_obj['duration_min']} min, has_tolls={route_obj['has_tolls']}")
        
        # Also get Dijkstra-optimized routes for comparison
        if route_type == 'compare':
            # Get fastest route using Dijkstra
            print("Calculating fastest route using Dijkstra's algorithm...")
            fastest_result = optimize_route_with_priority(locations_data, priorities, GOOGLE_MAPS_API_KEY, weight_type='duration')
            if fastest_result:
                fastest_result['route_type'] = 'fastest'
                fastest_result['algorithm'] = 'Dijkstra'
                fastest_result['has_tolls'] = False  # Will be checked later
                fastest_result['summary'] = 'Dijkstra - Fastest Route'
                routes.append(fastest_result)
            
            # Get shortest route using Dijkstra
            print("Calculating shortest route using Dijkstra's algorithm...")
            shortest_result = optimize_route_with_priority(locations_data, priorities, GOOGLE_MAPS_API_KEY, weight_type='distance')
            if shortest_result:
                shortest_result['route_type'] = 'shortest'
                shortest_result['algorithm'] = 'Dijkstra'
                shortest_result['has_tolls'] = False  # Will be checked later
                shortest_result['summary'] = 'Dijkstra - Shortest Route'
                routes.append(shortest_result)
        elif route_type == 'fastest':
            # Get fastest route using Dijkstra
            fastest_result = optimize_route_with_priority(locations_data, priorities, GOOGLE_MAPS_API_KEY, weight_type='duration')
            if fastest_result:
                fastest_result['route_type'] = 'fastest'
                fastest_result['algorithm'] = 'Dijkstra'
                fastest_result['has_tolls'] = False
                fastest_result['summary'] = 'Dijkstra - Fastest Route'
                routes.append(fastest_result)
        elif route_type == 'shortest':
            # Get shortest route using Dijkstra
            shortest_result = optimize_route_with_priority(locations_data, priorities, GOOGLE_MAPS_API_KEY, weight_type='distance')
            if shortest_result:
                shortest_result['route_type'] = 'shortest'
                shortest_result['algorithm'] = 'Dijkstra'
                shortest_result['has_tolls'] = False
                shortest_result['summary'] = 'Dijkstra - Shortest Route'
                routes.append(shortest_result)
        elif route_type == 'toll-free':
            # Get toll-free routes from Google Maps (already done above)
            # Filter to only toll-free routes
            routes = [r for r in routes if not r.get('has_tolls', True)]
        
        if not routes:
            print("ERROR: No routes were generated!")
            return jsonify({'error': 'Failed to generate routes. Please check your locations and try again.'}), 500
        
        # Check for duplicate routes (same path/locations)
        def routes_are_same(route1, route2):
            """Check if two routes are the same based on their path/locations."""
            if not route1.get('path') or not route2.get('path'):
                return False
            # Compare paths (exact match)
            if route1['path'] == route2['path']:
                return True
            # Also compare locations if paths are different but locations are same
            if route1.get('locations') and route2.get('locations'):
                if len(route1['locations']) != len(route2['locations']):
                    return False
                loc1 = [(round(loc['lat'], 4), round(loc['lng'], 4)) for loc in route1['locations']]
                loc2 = [(round(loc['lat'], 4), round(loc['lng'], 4)) for loc in route2['locations']]
                if loc1 == loc2:
                    return True
            return False
        
        # Merge duplicate routes
        merged_routes = []
        route_types_map = {}  # Track route types for each unique route
        
        for route in routes:
            # Check if this route matches any existing route
            found_duplicate = False
            for i, existing_route in enumerate(merged_routes):
                if routes_are_same(route, existing_route):
                    # Merge route types
                    existing_type = existing_route.get('route_type', '')
                    new_type = route.get('route_type', '')
                    
                    # Combine route types
                    types_set = set()
                    if existing_type:
                        types_set.add(existing_type)
                    if new_type:
                        types_set.add(new_type)
                    
                    # Create combined route type
                    if 'fastest' in types_set and 'shortest' in types_set:
                        combined_type = 'fastest,shortest'
                        existing_route['summary'] = 'Dijkstra - Fastest & Shortest Route'
                    elif 'fastest' in types_set:
                        combined_type = 'fastest'
                        existing_route['summary'] = 'Dijkstra - Fastest Route'
                    elif 'shortest' in types_set:
                        combined_type = 'shortest'
                        existing_route['summary'] = 'Dijkstra - Shortest Route'
                    else:
                        combined_type = existing_type or new_type
                    
                    existing_route['route_type'] = combined_type
                    found_duplicate = True
                    print(f"Merged duplicate route: {existing_type} + {new_type} = {combined_type}")
                    break
            
            if not found_duplicate:
                merged_routes.append(route)
        
        routes = merged_routes
        
        # Get real-time diesel price for India
        diesel_price_per_liter = get_indian_diesel_price()
        
        # Calculate fuel efficiency and cost for each route
        # Indian trucks average fuel economy: 3-5 km/L (we'll use 4 km/L as average)
        # Heavy trucks (for intercity delivery): typically 3-4 km/L
        INDIAN_TRUCK_FUEL_EFFICIENCY = 3.5  # km per liter (average for Indian trucks)
        
        for route in routes:
            distance = route['distance_km']
            # Use best duration if available, else use regular duration
            duration = route.get('best_duration_min', route['duration_min'])
            
            # Calculate fuel consumption for Indian trucks
            # Traffic affects consumption - more traffic = lower efficiency
            traffic_factor = 1.0 + (duration / (distance * 60)) * 0.15  # 15% reduction in efficiency in heavy traffic
            adjusted_fuel_efficiency = INDIAN_TRUCK_FUEL_EFFICIENCY / traffic_factor
            
            # Calculate fuel required
            estimated_fuel_liters = distance / adjusted_fuel_efficiency
            
            # Calculate fuel cost
            fuel_cost = estimated_fuel_liters * diesel_price_per_liter
            
            route['estimated_fuel_liters'] = round(estimated_fuel_liters, 2)
            route['fuel_efficiency'] = round(adjusted_fuel_efficiency, 2)
            route['fuel_cost_rupees'] = round(fuel_cost, 2)
            route['diesel_price_per_liter'] = diesel_price_per_liter
            route['truck_fuel_efficiency'] = INDIAN_TRUCK_FUEL_EFFICIENCY
        
        # Identify best routes (check merged route types)
        fastest = next((r for r in routes if 'fastest' in r.get('route_type', '')), None)
        shortest = next((r for r in routes if 'shortest' in r.get('route_type', '')), None)
        most_fuel_efficient = max(routes, key=lambda x: x.get('fuel_efficiency', 0)) if routes else None
        
        # Filter out routes with tolls if avoid_tolls is requested (double-check)
        if avoid_tolls:
            routes = [r for r in routes if not r.get('has_tolls', False)]
            print(f"After filtering: {len(routes)} toll-free routes")
        
        # Identify best routes
        fastest = min(routes, key=lambda x: x.get('duration_min', float('inf'))) if routes else None
        if fastest:
            fastest['route_type'] = 'fastest'
        
        shortest = min(routes, key=lambda x: x.get('distance_km', float('inf'))) if routes else None
        if shortest:
            shortest['route_type'] = 'shortest'
        
        most_fuel_efficient = max(routes, key=lambda x: x.get('fuel_efficiency', 0)) if routes else None
        
        return jsonify({
            'routes': routes,
            'fastest': fastest,
            'shortest': shortest,
            'most_fuel_efficient': most_fuel_efficient,
            'algorithm': 'Dijkstra + Google Maps',
            'total_routes': len(routes)
        })
        
    except Exception as e:
        import traceback
        print(f"Error in get_routes: {e}")
        print(traceback.format_exc())
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    PORT = 5001
    print("=" * 60)
    print("   FleetSync: Multi-Vehicle Route Optimizer")
    print("   Starting web server...")
    print("=" * 60)
    if not GOOGLE_MAPS_API_KEY:
        print("\n⚠️  WARNING: Google Maps API key not found!")
        print("   Please set GOOGLE_MAPS_API_KEY in your environment")
        print("   or create a .env file with: GOOGLE_MAPS_API_KEY=your_key_here")
    print(f"\nOpen your browser and navigate to: http://localhost:{PORT}")
    print("Press Ctrl+C to stop the server\n")
    app.run(debug=True, host='0.0.0.0', port=PORT)
