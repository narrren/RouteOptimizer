# RouteOptimizer 🚛

**Intercity Warehouse Delivery Route Planner**

A sophisticated web application that uses graph-based algorithms (Dijkstra's algorithm) combined with Google Maps data to optimize intercity warehouse delivery routes. Designed specifically for Indian truck logistics with fuel cost analysis, real-time traffic data, and intelligent departure time recommendations.

[![Python](https://img.shields.io/badge/Python-3.7+-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-2.0+-green.svg)](https://flask.palletsprojects.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 🎯 Key Features

### 🧮 Graph-Based Route Optimization
- **Dijkstra's Algorithm**: Implements Dijkstra's shortest path algorithm for optimal route finding
- **Graph Construction**: Builds graph from real Google Maps road network data
- **Multiple Optimization Criteria**:
  - ⚡ Fastest route (minimize duration)
  - 📏 Shortest route (minimize distance)
  - ⛽ Fuel-efficient route
  - 🚫 Toll-free route
  - 🔄 Compare all available routes

### 🗺️ Google Maps Integration
- **Real-time Traffic Data**: Uses Google Maps real-time and historical traffic data
- **Multiple Route Alternatives**: Fetches all available route options from Google Maps API
- **Traffic-Aware Routing**: Considers current traffic conditions for accurate duration estimates
- **Obstacle Detection**: Identifies accidents, construction, and road closures
- **Interactive Map Visualization**: Displays routes on embedded Google Maps with traffic layer

### 🇮🇳 Indian Truck Logistics
- **Fuel Economy**: Uses average Indian truck fuel efficiency (3.5 km/L)
- **Real-time Diesel Prices**: Shows current diesel prices (₹90/liter average)
- **Fuel Cost Calculation**: Calculates total fuel cost for each route in Indian Rupees
- **Traffic Impact on Fuel**: Adjusts fuel consumption based on traffic conditions

### ⏰ Best Departure Time Analysis
- **Traffic Pattern Analysis**: Tests multiple departure times over 24 hours
- **Optimal Time Recommendation**: Finds the best time to leave for shortest duration
- **Historical Data**: Uses Google Maps historical traffic patterns
- **Alternative Times**: Shows other good departure time options

### 🎯 Priority-Based Routing
- **City Priority System**: High, Medium, Low priority levels
- **Priority-Aware Optimization**: High priority cities are visited first
- **City Sequencing**: Drag-and-drop interface to reorder cities
- **Custom Priority Assignment**: Set priority for each delivery city

### 🎨 Modern UI/UX
- **Dark/Light Mode**: Toggle between themes with persistent preference
- **Clean Design**: Modern, minimalist interface
- **Responsive Layout**: Sidebar configuration + main content area
- **Interactive Map**: Real-time route visualization
- **Route Cards**: Detailed route information with fuel analysis
- **One-Click Navigation**: Show routes on embedded map

---

## 🚀 Quick Start

### Prerequisites
- Python 3.7 or higher
- Google Maps API Key (see setup below)
- pip (Python package manager)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/narrren/RouteOptimizer.git
   cd RouteOptimizer
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Get Google Maps API Key**
   - Go to [Google Cloud Console](https://console.cloud.google.com/)
   - Create a new project or select an existing one
   - Enable the following APIs:
     - Maps JavaScript API
     - Geocoding API
     - Directions API
     - Distance Matrix API (optional, for advanced features)
   - Create credentials (API Key)
   - Copy your API key

4. **Configure API Key**
   
   Create a `.env` file in the project root:
   ```env
   GOOGLE_MAPS_API_KEY=your_api_key_here
   ```
   
   Or set it as an environment variable:
   
   **Windows (PowerShell):**
   ```powershell
   $env:GOOGLE_MAPS_API_KEY="your_api_key_here"
   ```
   
   **Linux/Mac:**
   ```bash
   export GOOGLE_MAPS_API_KEY="your_api_key_here"
   ```

5. **Run the application**
   ```bash
   python app.py
   ```

6. **Open in browser**
   ```
   http://localhost:5001
   ```

---

## 📖 Usage Guide

### Basic Workflow

1. **Enter Warehouse Location**
   - Type the city/address of your warehouse in the "Warehouse Location" field

2. **Add Delivery Cities**
   - Enter city names in the "Delivery Cities" section
   - Click "Add" to add each city
   - Set priority (High/Medium/Low) for each city
   - Reorder cities using up/down arrows

3. **Select Route Preference**
   - **Fastest Route**: Optimize for minimum travel time
   - **Shortest Route**: Optimize for minimum distance
   - **Fuel-efficient**: Optimize for fuel consumption
   - **Avoid Tolls**: Show only toll-free routes
   - **Compare All**: Show all available route options

4. **Optimize Routes**
   - Click "Optimize Routes" button
   - View route comparison cards with detailed information
   - Click "Show Route on Map" to visualize on interactive map

### Route Information Displayed

Each route card shows:
- 📍 **Distance**: Total distance in kilometers
- ⏱️ **Duration**: Travel time (with and without traffic)
- 🚦 **Traffic Status**: Current traffic conditions
- ⛽ **Fuel Analysis**: Fuel required and cost in ₹
- 🚧 **Obstacles**: Accidents, construction, closures
- ⏰ **Best Departure Time**: Recommended time to leave
- 🏷️ **Badges**: Fastest, Shortest, Toll-free, Fuel-efficient
- 🔧 **Algorithm**: Dijkstra or Google Maps

---

## 🧮 Algorithms Used

### 1. Dijkstra's Algorithm
- **Purpose**: Find optimal path between locations
- **Complexity**: O(V log V + E) where V = vertices, E = edges
- **Weight Types**: Distance or Duration
- **Implementation**: Uses priority queue (heap) for efficiency

### 2. Graph Data Structure
- **Nodes**: Delivery locations (warehouse + cities)
- **Edges**: Road segments with distance, duration, and polyline data
- **Data Source**: Extracted from Google Maps Directions API

### 3. Best Departure Time Algorithm
- Tests 13 different departure times (every 2 hours for 24 hours)
- Compares traffic-aware durations
- Selects time with minimum duration
- Returns top 5 best departure times

### 4. Priority-Based Route Ordering
- Sorts cities by priority (High → Medium → Low)
- Uses Dijkstra's algorithm between consecutive priority-ordered locations
- Combines paths to create complete route

For detailed algorithm documentation, see [ALGORITHMS_USED.md](ALGORITHMS_USED.md)

---

## 🛠️ Technologies & APIs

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

## 📁 Project Structure

```
RouteOptimizer/
├── app.py                      # Main Flask application
├── main.py                     # Original route optimization script
├── requirements.txt            # Python dependencies
├── .env                        # Environment variables (API key) - NOT in repo
├── .gitignore                  # Git ignore rules
├── README.md                   # This file
├── PROJECT_DIGEST.md           # Comprehensive project documentation
├── ALGORITHMS_USED.md          # Algorithm documentation
├── DIJKSTRA_IMPLEMENTATION.md  # Dijkstra algorithm details
├── SETUP_API_KEY.md           # API key setup guide
├── templates/
│   └── index.html             # Frontend UI
└── static/
    ├── styles.css             # CSS styles
    └── app-ui.js              # UI helper functions
```

---

## 🔧 Configuration

### Environment Variables
- `GOOGLE_MAPS_API_KEY`: Your Google Maps API key (required)

### Required Google Maps APIs
1. Maps JavaScript API
2. Geocoding API
3. Directions API

### Python Dependencies
See `requirements.txt` for complete list:
- Flask
- requests
- python-dotenv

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

## 🎯 Use Cases

1. **Warehouse Delivery Planning**: Optimize routes for multiple delivery cities
2. **Fleet Management**: Plan routes for truck fleets
3. **Cost Optimization**: Minimize fuel costs and travel time
4. **Priority Deliveries**: Handle high-priority deliveries first
5. **Traffic Avoidance**: Find best departure times to avoid traffic

---

## 🔮 Future Enhancements

- [ ] Real-time Diesel Price API integration
- [ ] Multiple Vehicle Types support
- [ ] Route History and comparison
- [ ] Export Routes to PDF/CSV
- [ ] Mobile App
- [ ] Driver App with real-time navigation
- [ ] Analytics Dashboard
- [ ] Weather Integration
- [ ] Enhanced Multi-stop Optimization
- [ ] Route Sharing with team members

---

## 📝 Notes

- **Algorithm Choice**: Dijkstra's algorithm is optimal for single-source shortest path problems
- **Google Maps Dependency**: Requires active internet connection and valid API key
- **API Costs**: Google Maps API usage may incur costs (check [pricing](https://developers.google.com/maps/billing))
- **Indian Market**: Optimized for Indian logistics (fuel prices, truck specs)
- **Real-time Data**: Traffic and fuel prices are updated regularly

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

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
1. Check [SETUP_API_KEY.md](SETUP_API_KEY.md) for API key setup
2. Check [ALGORITHMS_USED.md](ALGORITHMS_USED.md) for algorithm details
3. Review server logs for error messages
4. Ensure all required Google Maps APIs are enabled

---

## 🔗 Links

- **Repository**: [https://github.com/narrren/RouteOptimizer.git](https://github.com/narrren/RouteOptimizer.git)
- **Google Maps API**: [https://developers.google.com/maps](https://developers.google.com/maps)
- **Google Cloud Console**: [https://console.cloud.google.com/](https://console.cloud.google.com/)

---

**Last Updated**: 2024  
**Version**: 1.0  
**Status**: Production Ready

---

Made with ❤️ for efficient logistics and route optimization
