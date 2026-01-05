import numpy as np
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans
import math
import random


# ==========================================
# 1. CONFIGURATION SETTINGS
# ==========================================
# You can change these numbers to test different scenarios
NUM_STOPS = 50           # Total number of delivery locations
NUM_TRUCKS = 4           # Number of available vehicles
DEPOT_COORDS = [50, 50]  # Coordinates of the Warehouse (Center of map)
MAP_SIZE = 100           # The map will be 100x100 units


# ==========================================
# 2. HELPER FUNCTIONS
# ==========================================

def get_total_distance(route, locations):
    """
    Calculates the total distance of a route:
    Depot -> Stop 1 -> Stop 2 ... -> Stop N -> Depot
    """
    total_dist = 0
    
    # Distance from Depot to the first stop
    first_stop_loc = locations[route[0]]
    total_dist += np.linalg.norm(first_stop_loc - np.array(DEPOT_COORDS))
    
    # Distance between consecutive stops
    for i in range(len(route) - 1):
        current_stop = locations[route[i]]
        next_stop = locations[route[i+1]]
        # Euclidean distance formula (Pythagoras theorem)
        dist = np.linalg.norm(current_stop - next_stop)
        total_dist += dist
        
    # Distance from last stop back to Depot
    last_stop_loc = locations[route[-1]]
    total_dist += np.linalg.norm(last_stop_loc - np.array(DEPOT_COORDS))
    
    return total_dist


# ==========================================
# 3. ALGORITHM: SIMULATED ANNEALING
# Solves the Traveling Salesperson Problem (TSP)
# ==========================================
def run_simulated_annealing(stops_indices, all_locations):
    """
    Finds the optimized order of stops using physics-based probability.
    """
    # If there are 0 or 1 stops, no optimization is needed
    if len(stops_indices) <= 1:
        return stops_indices

    # Start with a random route
    current_route = stops_indices.copy()
    random.shuffle(current_route)
    
    # Calculate initial distance
    current_dist = get_total_distance(current_route, all_locations)
    
    # Keep track of the best solution found so far
    best_route = list(current_route)
    best_dist = current_dist
    
    # Simulated Annealing Parameters
    temperature = 10000.0   # Start hot (high randomness)
    cooling_rate = 0.995    # Cool down slowly
    min_temperature = 0.001 # Stop when cold
    
    while temperature > min_temperature:
        # Create a "Neighbor" solution by swapping two random stops
        new_route = list(current_route)
        idx1 = random.randint(0, len(new_route) - 1)
        idx2 = random.randint(0, len(new_route) - 1)
        new_route[idx1], new_route[idx2] = new_route[idx2], new_route[idx1]
        
        # Calculate new distance
        new_dist = get_total_distance(new_route, all_locations)
        
        # DECISION: Should we accept this new route?
        # 1. If it's shorter, YES.
        # 2. If it's longer, maybe YES (depending on temperature). 
        #    This prevents getting stuck in local loops.
        
        if new_dist < current_dist:
            accept = True
        else:
            # Probability formula based on Boltzmann distribution
            probability = math.exp((current_dist - new_dist) / temperature)
            accept = random.random() < probability
            
        if accept:
            current_route = new_route
            current_dist = new_dist
            
            # Update the record-breaking best route
            if current_dist < best_dist:
                best_route = list(current_route)
                best_dist = current_dist
        
        # Cool down the system
        temperature *= cooling_rate
        
    return best_route


# ==========================================
# 4. MAIN EXECUTION FLOW
# ==========================================
def main():
    print("------------------------------------------------")
    print("   FleetSync: Local Route Optimizer Starting    ")
    print("------------------------------------------------")

    # STEP A: Generate Random Data
    # Creates 50 random (x, y) coordinates between 0 and 100
    np.random.seed(42) # Fixed seed so results are reproducible
    locations = np.random.rand(NUM_STOPS, 2) * MAP_SIZE
    print(f"[*] Generated {NUM_STOPS} delivery locations.")

    # STEP B: Clustering (K-Means Algorithm)
    # This divides the map into zones for the trucks
    print(f"[*] Grouping locations for {NUM_TRUCKS} trucks using K-Means...")
    kmeans = KMeans(n_clusters=NUM_TRUCKS, n_init=10, random_state=42)
    kmeans.fit(locations)
    
    # 'labels' tells us which truck (0, 1, 2, or 3) handles which stop
    stop_assignments = kmeans.labels_
    
    # STEP C: Route Optimization (Simulated Annealing)
    # Optimize the path for each truck individually
    final_routes = []
    
    for truck_id in range(NUM_TRUCKS):
        # Find all stops belonging to this truck
        truck_stops_indices = np.where(stop_assignments == truck_id)[0]
        
        print(f"    - Optimizing Truck #{truck_id + 1} (Stops: {len(truck_stops_indices)})...")
        
        # Run the optimization algorithm
        optimized_route = run_simulated_annealing(truck_stops_indices.tolist(), locations)
        final_routes.append(optimized_route)

    print("[*] Optimization Complete! Generating Map...")

    # STEP D: Visualization (Matplotlib)
    plt.figure(figsize=(10, 8))
    
    # Define colors for different trucks
    colors = ['#e6194b', '#3cb44b', '#ffe119', '#4363d8', '#f58231', '#911eb4']
    
    # Plot the Warehouse (Depot)
    plt.scatter(DEPOT_COORDS[0], DEPOT_COORDS[1], c='black', marker='*', s=300, zorder=10, label='Warehouse')
    
    # Plot routes for each truck
    for i, route in enumerate(final_routes):
        if len(route) == 0: continue
        
        # Get the coordinates for the stops in the optimized order
        route_coords = locations[route]
        
        # Add Depot to the start and end of the coordinates list to draw the full loop
        # Format: Depot -> Stop A -> Stop B -> Depot
        plot_coords = np.vstack([DEPOT_COORDS, route_coords, DEPOT_COORDS])
        
        color = colors[i % len(colors)]
        
        # Draw the line (Path)
        plt.plot(plot_coords[:,0], plot_coords[:,1], c=color, linestyle='-', linewidth=2, alpha=0.6)
        
        # Draw the dots (Stops)
        plt.scatter(route_coords[:,0], route_coords[:,1], c=color, s=70, edgecolor='black', label=f'Truck {i+1}')
        
        # Number the stops to show the order
        for order_idx, location_idx in enumerate(route):
            # Offset the text slightly so it doesn't cover the dot
            plt.text(locations[location_idx][0]+1, locations[location_idx][1]+1, str(order_idx+1), fontsize=9, fontweight='bold')

    plt.title(f"FleetSync Optimization Results\n{NUM_STOPS} Deliveries | {NUM_TRUCKS} Trucks")
    plt.xlabel("East-West Distance (km)")
    plt.ylabel("North-South Distance (km)")
    plt.legend()
    plt.grid(True, linestyle='--', alpha=0.5)
    
    # Show the popup window
    plt.show()


if __name__ == "__main__":
    main()

