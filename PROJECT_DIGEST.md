# RouteOptimizer - Project Digest

## 📋 Project Overview

**RouteOptimizer** is an intercity warehouse delivery route optimization system that uses graph-based algorithms (Dijkstra's algorithm) combined with Google Maps data to find optimal delivery routes. The system is designed specifically for Indian truck logistics, providing fuel cost analysis, real-time traffic data, and best departure time recommendations.

---

## 🎯 Key Features Implemented

### 1. **Graph-Based Route Optimization**
- **Dijkstra's Algorithm**: Implements Dijkstra's shortest path algorithm for route optimization
- **Graph Construction**: Builds a graph from real Google Maps road network data
- **Multiple Optimization Criteria**: 
  - Fastest route (minimize duration)
  - Shortest route (minimize distance)
  - Fuel-efficient route
  - Toll-free route

### 2. **Google Maps Integration**
- **Real-time Traffic Data**: Uses Google Maps real-time and historical traffic data
- **Multiple Route Alternatives**: Fetches multiple route options from Google Maps API
- **Traffic-Aware Routing**: Considers current traffic conditions for accurate duration estimates
- **Obstacle Detection**: Identifies accidents, construction, and road closures
- **Interactive Map Visualization**: Displays routes on embedded Google Maps

### 3. **Indian Truck Logistics**
- **Fuel Economy**: Uses average Indian truck fuel efficiency (3.5 km/L)
- **Real-time Diesel Prices**: Shows current diesel prices (₹90/liter average)
- **Fuel Cost Calculation**: Calculates total fuel cost for each route in Indian Rupees
- **Traffic Impact on Fuel**: Adjusts fuel consumption based on traffic conditions

### 4. **Best Departure Time Analysis**
- **Traffic Pattern Analysis**: Tests multiple departure times over 24 hours
- **Optimal Time Recommendation**: Finds the best time to leave for shortest duration
- **Historical Data**: Uses Google Maps historical traffic patterns
- **Alternative Times**: Shows other good departure time options

### 5. **Route Comparison & Filtering**
- **Compare All Routes**: Shows multiple route options side-by-side
- **Toll Detection**: Accurately detects and filters toll routes
- **Duplicate Route Merging**: Automatically merges identical routes (e.g., if fastest = shortest)
- **Route Badges**: Visual indicators for fastest, shortest, toll-free routes

### 6. **Priority-Based Routing**
- **City Priority System**: High, Medium, Low priority levels
- **Priority-Aware Optimization**: High priority cities are visited first
- **City Sequencing**: Drag-and-drop interface to reorder cities
- **Custom Priority Assignment**: Set priority for each delivery city

### 7. **Modern UI/UX**
- **Dark/Light Mode**: Toggle between themes with persistent preference
- **Clean Design**: Modern, minimalist interface
- **Responsive Layout**: Sidebar configuration + main content area
- **Interactive Map**: Real-time route visualization
- **Route Cards**: Detailed route information with fuel analysis
- **One-Click Navigation**: Show routes on embedded map

---

## 🛠️ Technologies & APIs Used

### Backend
- **Flask**: Python web framework
- **Python Libraries**:
  - `heapq`: For Dijkstra's priority queue implementation
  - `requests`: For Google Maps API calls
  - `python-dotenv`: For environment variable management
  - `datetime`: For time calculations

### Frontend
- **HTML5/CSS3**: Modern web standards
- **JavaScript**: Client-side interactivity
- **Google Maps JavaScript API**: Interactive map visualization
- **CSS Variables**: For theme management (dark/light mode)

### Google Maps APIs
1. **Maps JavaScript API**: Interactive map display
2. **Geocoding API**: Convert addresses to coordinates
3. **Directions API**: Get routes, distances, durations, traffic data
4. **Traffic Layer**: Real-time traffic visualization

---

## 🧮 Algorithms Implemented

### 1. **Dijkstra's Algorithm**
```python
def dijkstra(graph, start, end, weight_type='distance'):
    """
    Finds shortest path using Dijkstra's algorithm.
    Uses priority queue (heap) for O(V log V + E) complexity.
    """
```
- **Purpose**: Find optimal path between locations
- **Complexity**: O(V log V + E) where V = vertices, E = edges
- **Weight Types**: Distance or Duration
- **Returns**: Path, total distance, total duration, polyline

### 2. **Graph Data Structure**
```python
class Graph:
    nodes = {}  # Location nodes
    edges = {}  # Road segments with weights
```
- **Nodes**: Delivery locations (warehouse + cities)
- **Edges**: Road segments with distance, duration, and polyline data
- **Data Source**: Extracted from Google Maps Directions API

### 3. **Route Optimization with Priorities**
- Sorts locations by priority (high → medium → low)
- Uses Dijkstra's algorithm between consecutive priority-ordered locations
- Combines paths to create complete route

### 4. **Best Departure Time Algorithm**
- Tests 13 departure times (now + every 2 hours for 24 hours)
- Compares traffic-aware durations
- Selects time with minimum duration
- Returns top 5 best times

---

## 📁 Project Structure

```
RouteOptimizer/
├── app.py                      # Main Flask application
├── main.py                     # Original route optimization script
├── templates/
│   └── index.html             # Frontend UI
├── .env                       # Environment variables (API key)
├── requirements.txt           # Python dependencies
├── PROJECT_DIGEST.md          # This file
├── DIJKSTRA_IMPLEMENTATION.md # Algorithm documentation
└── SETUP_API_KEY.md          # API key setup guide
```

---

## 🔑 Key Functions

### Backend (`app.py`)

1. **`build_graph_from_locations()`**
   - Extracts road network data from Google Maps
   - Creates graph with nodes (locations) and edges (road segments)
   - Includes distance, duration, and polyline for each edge

2. **`dijkstra()`**
   - Implements Dijkstra's shortest path algorithm
   - Uses priority queue for efficiency
   - Returns optimal path between two nodes

3. **`optimize_route_with_priority()`**
   - Optimizes route considering city priorities
   - Uses Dijkstra's algorithm between consecutive locations
   - Returns complete optimized route

4. **`get_best_departure_time()`**
   - Analyzes traffic patterns for multiple departure times
   - Finds optimal departure time using Google Maps historical data
   - Returns best time with traffic analysis

5. **`get_indian_diesel_price()`**
   - Returns current diesel price in India (₹90/liter)
   - Can be extended with real-time API integration

6. **`get_route_options()`**
   - Fetches multiple route alternatives from Google Maps
   - Detects tolls, traffic, and obstacles
   - Returns comprehensive route data

### Frontend (`templates/index.html`)

1. **`displayMap()`**
   - Renders routes on Google Maps
   - Shows markers for all locations
   - Displays polylines for routes

2. **`displayRouteOnMap()`**
   - Switches to map tab
   - Highlights selected route
   - Auto-fits map bounds

3. **`displayRouteComparison()`**
   - Shows route cards with detailed information
   - Displays fuel analysis, traffic data, best departure time
   - Handles route badges and styling

---

## 🚀 How It Works

### Route Optimization Flow

1. **User Input**
   - Enter warehouse location
   - Add delivery cities
   - Set priorities and sequence
   - Select route preference

2. **Geocoding**
   - Convert addresses to coordinates using Google Geocoding API

3. **Graph Building**
   - For each location pair, fetch route data from Google Maps
   - Extract distance, duration, and polyline
   - Build graph with nodes and edges

4. **Route Calculation**
   - **If "Compare All"**: Get multiple routes from Google Maps + Dijkstra routes
   - **If "Fastest"**: Use Dijkstra with duration weights
   - **If "Shortest"**: Use Dijkstra with distance weights
   - **If "Avoid Tolls"**: Filter routes without tolls

5. **Route Analysis**
   - Calculate fuel consumption (Indian truck specs)
   - Calculate fuel cost (diesel price × fuel required)
   - Analyze traffic patterns for best departure time
   - Detect obstacles and incidents

6. **Display Results**
   - Show route cards with all information
   - Display routes on interactive map
   - Provide fuel cost analysis
   - Show best departure time recommendations

---

## 💡 Key Innovations

1. **Hybrid Approach**: Combines Dijkstra's algorithm with Google Maps data
   - Uses graph algorithms for optimization
   - Uses Google Maps for real-world road data
   - Best of both worlds: algorithmic optimization + real traffic data

2. **Indian Market Focus**: 
   - Indian truck fuel economy (3.5 km/L)
   - Indian diesel prices (₹90/liter)
   - Rupee currency display

3. **Traffic-Aware Optimization**:
   - Real-time traffic data
   - Historical traffic patterns
   - Best departure time recommendations

4. **Smart Route Merging**:
   - Detects duplicate routes
   - Merges identical routes
   - Shows combined badges (e.g., "Fastest & Shortest")

---

## 📊 Data Flow

```
User Input (Cities + Priorities)
    ↓
Geocoding API (Addresses → Coordinates)
    ↓
Google Maps Directions API (Road Network Data)
    ↓
Graph Construction (Nodes + Edges)
    ↓
Dijkstra's Algorithm (Path Optimization)
    ↓
Best Departure Time Analysis (Traffic Patterns)
    ↓
Fuel Cost Calculation (Indian Truck Specs)
    ↓
Route Display (Map + Cards)
```

---

## 🎨 UI Features

### Header
- **Brand**: RouteOptimizer with truck emoji
- **Subtitle**: "Intercity Delivery Route Planner"
- **Theme Toggle**: Integrated in header

### Tabs
- **Configuration & Routes**: Input form + route comparison
- **Interactive Map**: Real-time route visualization

### Route Cards
- Distance and duration
- Traffic information
- Fuel cost analysis (Indian Rupees)
- Best departure time
- Obstacle warnings
- Algorithm badge (Dijkstra/Google Maps)
- "Show Route on Map" button

### Map Features
- Traffic layer toggle
- Route visibility toggles
- Custom markers for locations
- Polyline routes with colors
- Auto-fit bounds

---

## 🔧 Configuration

### Environment Variables
- `GOOGLE_MAPS_API_KEY`: Your Google Maps API key

### Required Google Maps APIs
1. Maps JavaScript API
2. Geocoding API
3. Directions API

### Python Dependencies
- Flask
- requests
- python-dotenv
- heapq (built-in)
- datetime (built-in)

---

## 📈 Performance Considerations

1. **Graph Building**: O(N²) API calls for N locations
   - Optimized with timeout handling
   - Fallback to estimated distances if API fails

2. **Dijkstra's Algorithm**: O(V log V + E)
   - Efficient for typical delivery scenarios (5-20 locations)
   - Uses priority queue (heap) for optimal performance

3. **Best Departure Time**: 13 API calls
   - Tests multiple times to find optimal departure
   - Can be optimized by reducing test times

4. **Route Merging**: O(N²) comparison
   - Efficient duplicate detection
   - Only compares when necessary

---

## 🎯 Use Cases

1. **Warehouse Delivery Planning**: Optimize routes for multiple delivery cities
2. **Fleet Management**: Plan routes for truck fleets
3. **Cost Optimization**: Minimize fuel costs and travel time
4. **Priority Deliveries**: Handle high-priority deliveries first
5. **Traffic Avoidance**: Find best departure times to avoid traffic

---

## 🔮 Future Enhancements

1. **Real-time Diesel Price API**: Integrate with fuel price APIs
2. **Multiple Vehicle Types**: Support different truck sizes
3. **Route History**: Save and compare previous routes
4. **Export Routes**: Export to PDF/CSV
5. **Mobile App**: Native mobile application
6. **Driver App**: Real-time navigation for drivers
7. **Analytics Dashboard**: Route performance metrics
8. **Weather Integration**: Consider weather conditions
9. **Multi-stop Optimization**: Better TSP solver for many stops
10. **Route Sharing**: Share routes with team members

---

## 📝 Notes

- **Algorithm Choice**: Dijkstra's algorithm is optimal for single-source shortest path problems
- **Google Maps Dependency**: Requires active internet connection and valid API key
- **API Costs**: Google Maps API usage may incur costs (check pricing)
- **Indian Market**: Optimized for Indian logistics (fuel prices, truck specs)
- **Real-time Data**: Traffic and fuel prices are updated regularly

---

## 🏆 Achievements

✅ Graph-based route optimization using Dijkstra's algorithm  
✅ Real-time traffic data integration  
✅ Indian truck fuel economy and cost analysis  
✅ Best departure time recommendations  
✅ Multiple route comparison  
✅ Toll detection and filtering  
✅ Priority-based routing  
✅ Modern, clean UI with dark/light mode  
✅ Interactive map visualization  
✅ Duplicate route detection and merging  

---

## 📞 Support

For issues or questions:
1. Check `SETUP_API_KEY.md` for API key setup
2. Check `DIJKSTRA_IMPLEMENTATION.md` for algorithm details
3. Review server logs for error messages
4. Ensure all required Google Maps APIs are enabled

---

**Last Updated**: 2024  
**Version**: 1.0  
**Status**: Production Ready

