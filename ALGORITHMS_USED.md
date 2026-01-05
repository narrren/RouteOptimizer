# Algorithms Used in RouteOptimizer

## 🧮 Active Algorithms (Currently Used)

### 1. **Dijkstra's Algorithm** ⭐ Primary Algorithm
**Location**: `app.py` (lines 54-96)

**Purpose**: Find the shortest/fastest path between locations in a weighted graph.

**How it works**:
- Uses a priority queue (min-heap) to always explore the closest unvisited node first
- Maintains distances from start node to all other nodes
- Guarantees finding the optimal path (shortest distance or minimum duration)

**Time Complexity**: O(V log V + E) where:
- V = number of vertices (locations)
- E = number of edges (road segments)

**Use Case**: 
- Finding fastest route (minimize duration)
- Finding shortest route (minimize distance)
- Works with real Google Maps road network data

**Key Features**:
- Supports different weight types (distance vs duration)
- Returns complete path with polylines for map visualization
- Handles priority-based routing

---

### 2. **Graph Data Structure**
**Location**: `app.py` (lines 21-51)

**Purpose**: Represent the road network as a graph for algorithmic processing.

**Structure**:
- **Nodes**: Delivery locations (warehouse + cities) with coordinates
- **Edges**: Road segments between locations with:
  - Distance (km)
  - Duration (minutes, with traffic)
  - Polyline (encoded path for map display)

**Operations**:
- Add nodes (locations)
- Add edges (road segments)
- Get neighbors of a node
- Get edge weights (distance/duration)

**Data Source**: Extracted from Google Maps Directions API

---

### 3. **Priority Queue (Heap)**
**Location**: `app.py` (uses Python's `heapq` module)

**Purpose**: Efficiently manage nodes to explore in Dijkstra's algorithm.

**How it works**:
- Always returns the node with minimum weight (distance/duration)
- Maintains nodes in sorted order automatically
- Enables O(log n) insertion and O(log n) extraction

**Use Case**: Core data structure for Dijkstra's algorithm implementation

---

### 4. **Best Departure Time Algorithm**
**Location**: `app.py` (lines 372-480)

**Purpose**: Find the optimal time to leave by analyzing traffic patterns.

**How it works**:
- Tests 13 different departure times (now + every 2 hours for 24 hours)
- For each time, queries Google Maps with `traffic_model='best_guess'`
- Compares traffic-aware durations
- Selects the departure time with minimum duration
- Returns top 5 best departure times

**Time Complexity**: O(13 × API call time) - tests 13 times

**Use Case**: 
- Recommends best time to leave warehouse
- Considers historical + real-time traffic data
- Provides alternative good departure times

---

### 5. **Priority-Based Route Ordering**
**Location**: `app.py` (lines 176-263, 690-724)

**Purpose**: Visit high-priority cities first while optimizing the route.

**How it works**:
- Sorts cities by priority: High → Medium → Low
- Uses Dijkstra's algorithm between consecutive priority-ordered locations
- Combines individual paths into complete route
- Maintains priority order while minimizing total distance/duration

**Use Case**: 
- Ensures urgent deliveries are handled first
- Still optimizes route efficiency within priority constraints

---

## 📚 Legacy Algorithms (Not Currently Used)

### 6. **K-Means Clustering**
**Location**: `main.py` (imported but not used in current app)

**Purpose**: Group delivery locations into clusters for multi-vehicle routing.

**Status**: Legacy code - was used in initial prototype but replaced by city-based input

---

### 7. **Simulated Annealing**
**Location**: `main.py` (lines 52-110)

**Purpose**: Solve Traveling Salesperson Problem (TSP) for route optimization.

**How it works**:
- Starts with a random route
- Iteratively swaps route segments
- Accepts worse solutions with decreasing probability (simulates "cooling")
- Converges to near-optimal solution

**Status**: Legacy code - replaced by Dijkstra's algorithm which provides optimal solutions

---

## 🔄 Algorithm Flow

```
1. User Input (Cities + Priorities)
   ↓
2. Geocoding (Address → Coordinates)
   ↓
3. Graph Construction
   - Extract road network from Google Maps
   - Build graph with nodes (locations) and edges (road segments)
   ↓
4. Priority-Based Sorting
   - Sort cities: High → Medium → Low priority
   ↓
5. Dijkstra's Algorithm
   - Find optimal path between consecutive locations
   - Minimize distance (shortest) or duration (fastest)
   ↓
6. Best Departure Time Analysis
   - Test multiple departure times
   - Find time with minimum traffic duration
   ↓
7. Route Combination
   - Combine individual paths into complete route
   - Generate full polyline for map visualization
```

---

## 📊 Algorithm Comparison

| Algorithm | Purpose | Complexity | Status |
|-----------|---------|------------|--------|
| **Dijkstra's** | Shortest path finding | O(V log V + E) | ✅ Active |
| **Graph Structure** | Road network representation | O(1) operations | ✅ Active |
| **Priority Queue** | Efficient node selection | O(log n) | ✅ Active |
| **Best Departure Time** | Traffic pattern analysis | O(13 × API) | ✅ Active |
| **Priority Ordering** | Priority-based routing | O(n log n) | ✅ Active |
| **K-Means** | Location clustering | O(n²) | ❌ Legacy |
| **Simulated Annealing** | TSP solving | O(n² × iterations) | ❌ Legacy |

---

## 🎯 Key Algorithmic Features

1. **Optimal Solutions**: Dijkstra's algorithm guarantees optimal paths (not approximations)
2. **Real-World Data**: Uses actual Google Maps road network data, not theoretical distances
3. **Traffic-Aware**: Considers real-time and historical traffic in calculations
4. **Priority Support**: Handles delivery priorities while maintaining route efficiency
5. **Multiple Criteria**: Optimizes for both distance and duration separately

---

## 💡 Why These Algorithms?

- **Dijkstra's Algorithm**: Industry standard for shortest path problems, guarantees optimal solutions
- **Graph Structure**: Natural representation of road networks (locations = nodes, roads = edges)
- **Priority Queue**: Essential for efficient Dijkstra implementation
- **Best Departure Time**: Custom algorithm leveraging Google Maps traffic data for practical recommendations

---

**Last Updated**: 2024  
**Active Algorithms**: 5  
**Legacy Algorithms**: 2

