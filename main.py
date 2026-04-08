import time
import os
from simulation import TrafficSimulation
from controller import IntersectionController

def clear_screen():
    """Clears the console for a clean dashboard update."""
    os.system('cls' if os.name == 'nt' else 'clear')

def main():
    # 1. Initialize the simulation and the controller
    sim = TrafficSimulation()
    
    # We initialize the controller with the lanes from the simulation.
    # The controller holds the references to these objects, allowing it 
    # to evaluate their dynamic state changes continuously.
    lanes = sim.get_system_state()
    controller = IntersectionController(sim)

    # Variables to track state
    previous_green_lane = None

    while True:
        # 2. Get the current state of all lanes
        current_lanes = sim.get_system_state()
        
        # 3. Pass lanes to controller to decide which lane gets GREEN
        # "Reset Logic": Because we ask the controller to calculate the best lane
        # on *every* tick, if a lane was Green and its car count hits 0 during the 
        # previous tick, its priority immediately dives to 0. Thus, the controller 
        # automatically and immediately re-evaluates and switches the green light.
        best_lane_name = controller.get_best_lane()

        # 4. Print a clean, professional ASCII Dashboard in the console
        clear_screen()
        print("=" * 70)
        print(" 🚦 MULTI-AGENT TRAFFIC SYSTEM DASHBOARD 🚦".center(70))
        print("=" * 70)
        
        total_cars = 0
        for lane in current_lanes:
            total_cars += lane.cars_in_queue
            
            # Formatting values for clean alignment
            cars_str = f"Cars: {lane.cars_in_queue:02d}"
            wait_str = f"Wait time: {lane.wait_time:04.1f}s"
            
            # Base Lane Info
            status_parts = [f"[{lane.lane_name:^5}]", cars_str, wait_str]
            
            # Green/Red light indicator
            if lane.lane_name == best_lane_name:
                status_parts.append("🟢 GREEN Light")
            else:
                status_parts.append("🔴 RED Light  ")
                
            # Emergency Alert indicator
            if lane.is_emergency:
                status_parts.append("🚨 EMERGENCY 🚨")
            else:
                status_parts.append("               ") # Padding for alignment
            
            print(" | ".join(status_parts))
            
        print("-" * 70)
        print(f" System Status: Active | Total Cars Waiting: {total_cars:02d}")
        if previous_green_lane and previous_green_lane != best_lane_name:
            print(f" ⚠️ Light Switched: {previous_green_lane} -> {best_lane_name}")
        else:
            print(" ⚠️ Light Holds")
        print(" Press Ctrl+C to terminate.")
        print("=" * 70)
        
        previous_green_lane = best_lane_name
        
        # 5. Send that decision back to the simulation to 'process' the traffic for this tick
        sim.tick(best_lane_name)
        
        # Optional Reset Logic Enhancement: If the green lane just hit 0 cars,
        # we can force the priority update so the next calculation immediately skips it.
        # Handled intrinsically by the wait_time & car reduction inside the `tick` logic.

        # Pause to make the simulation readable every second
        time.sleep(1)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        clear_screen()
        print("\n" + "=" * 50)
        print("🚦 Simulation Stopped Successfully. 🚦".center(50))
        print("=" * 50 + "\n")
