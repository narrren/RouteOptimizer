# Dijkstra Algorithm Implementation

## Overview
The route optimizer now uses **Dijkstra's algorithm** and **graph-based algorithms** instead of Google Maps route optimization. The system extracts real road network data from Google Maps and builds a graph, then uses Dijkstra's algorithm to find optimal routes.

## How It Works

### 1. **Graph Construction**
- Extracts real road network data from Google Maps using the Directions API
- Builds a graph where:
  - **Nodes** = Delivery locations (warehouse + cities)
  - **Edges** = Road segments between locations with:
    - Distance (km)
    - Duration (minutes, with real-time traffic)
    - Polyline (for map visualization)

### 2. **Dijkstra's Algorithm**
- Implements Dijkstra's shortest path algorithm
- Finds optimal routes by minimizing:
  - **Duration** (for fastest route)
  - **Distance** (for shortest route)
- Respects priority ordering (high priority cities visited first)

### 3. **Route Optimization**
- Uses graph-based pathfinding instead of Google Maps optimization
- Routes are calculated using DSA algorithms
- Results are displayed on Google Maps for visualization

## Key Features

✅ **Graph-based routing** - Uses Dijkstra's algorithm for pathfinding  
✅ **Real Google Maps data** - Extracts actual road network data  
✅ **Priority-aware** - High priority cities are visited first  
✅ **Multiple optimization criteria** - Fastest, shortest, fuel-efficient  
✅ **Visualization** - Routes displayed on Google Maps  

## Algorithm Details

### Graph Structure
```python
class Graph:
    nodes = {}  # node_id -> {lat, lng, address}
    edges = {}  # {node1: {node2: {distance, duration, polyline}}}
```

### Dijkstra Implementation
- Uses priority queue (heap) for efficient pathfinding
- Finds shortest path between consecutive locations
- Combines polylines for full route visualization

## API Endpoints

### `/get-routes` (POST)
**Request:**
```json
{
  "locations": [
    {"lat": 40.7128, "lng": -74.0060, "address": "New York, NY"},
    {"lat": 42.3601, "lng": -71.0589, "address": "Boston, MA"}
  ],
  "priorities": ["medium", "high"],
  "route_type": "compare"
}
```

**Response:**
```json
{
  "routes": [...],
  "fastest": {...},
  "shortest": {...},
  "algorithm": "Dijkstra",
  "graph_nodes": 5,
  "graph_edges": 20
}
```

## Usage

1. Enter warehouse location
2. Add delivery cities
3. Set priorities (high/medium/low)
4. Select route type (fastest/shortest/compare)
5. Click "Optimize Routes"
6. View routes calculated by Dijkstra's algorithm on Google Maps

## Technical Notes

- Graph is built dynamically from Google Maps data
- Each location pair requires an API call to get road data
- Dijkstra's algorithm runs in O(V log V + E) time complexity
- Polylines are combined to show complete routes on map

