from typing import List

class IntersectionController:
    """
    Orchestrates traffic flow across an intersection. Cooperative Intersection Manager.
    """
    def __init__(self, sim):
        """
        Initializes the IntersectionController.

        :param sim: The TrafficSimulation instance.
        """
        self.sim = sim
        self.lanes = []
        
        self.system_mode = 'AI'  # Defaults to AI priority algorithms
        self.standard_current_index = 0
        self.standard_tick_counter = 0
        
        # AI Mode state for Smoothing Logic & Adaptive Yellow
        self.ai_current_green_lane = None
        self.ai_green_ticks = 0
        self.yellow_timer = 0
        self.target_lane_after_yellow = None

    def get_best_lane(self) -> str:
        """
        Evaluates the priority of all managed lanes and returns the name of the lane 
        that should be granted the green light.
        """
        self.lanes = self.sim.get_system_state()
        if not self.lanes:
            return ""
            
        # Hard override for emergencies regardless of mode (Bypasses smoothing & lock)
        for lane in self.lanes:
            if lane.is_emergency:
                self.ai_current_green_lane = lane.lane_name
                self.ai_green_ticks = 0
                self.yellow_timer = 0
                return lane.lane_name

        # --- Constraint-Based Selection: Safety Check ---
        if getattr(self.sim, 'pedestrian_timer', 0) > 0:
            # pedestrian_lock is active: force current state to stay
            if self.ai_current_green_lane:
                return self.ai_current_green_lane

        # Standard Mode Logic: Fixed 10-second rotation loop
        if self.system_mode == 'Standard':
            self.standard_tick_counter += 1
            if self.standard_tick_counter >= 10:  # 10 ticks per light
                self.standard_tick_counter = 0
                self.standard_current_index = (self.standard_current_index + 1) % len(self.lanes)
            return self.lanes[self.standard_current_index].lane_name

        # --- Adaptive Yellow Phase Evaluation ---
        if self.yellow_timer > 0:
            self.yellow_timer -= 1
            if self.yellow_timer > 0:
                # Still in clearance interval, force the current lane
                return self.ai_current_green_lane
            else:
                # Yellow phase over, officially switch lights
                self.ai_current_green_lane = self.target_lane_after_yellow
                self.ai_green_ticks = 1
                self.target_lane_after_yellow = None
                return self.ai_current_green_lane

        # --- AI Mode Logic: Cooperative Intersection Manager ---
        candidate_lane = None
        
        # 1. Starvation Prevention: Check if any lane has been Red for > 120s
        starved_lanes = [l for l in self.lanes if l.wait_time > 120.0 and l.lane_name != self.ai_current_green_lane]
        
        if starved_lanes:
            # Grant 'Urgent Priority' to the most starved lane
            candidate_lane = max(starved_lanes, key=lambda x: x.wait_time)
        else:
            # 2. Global Cost Function
            # Calculate 'Total Intersection Cost' = sum of all waiting times and densities across all 4 agents
            # Since giving a candidate Green reduces its own wait/cost efficiently, 
            # we choose the candidate that leaves the minimum *remaining* cost on the other lanes.
            min_cost = float('inf')
            
            for candidate in self.lanes:
                # Calculate cost of state where candidate is chosen (cost of the other 3 lanes)
                # Sum of waiting times and densities
                cost = sum((l.wait_time + getattr(l, 'current_density', 0.0)) for l in self.lanes if l != candidate)
                if cost < min_cost:
                    min_cost = cost
                    candidate_lane = candidate
            
            if candidate_lane is None:
                candidate_lane = self.lanes[0]

        # 3. Smoothing Logic (Hysteresis): Prevent 'Flickering' (Minimum Green time of 10 seconds/ticks)
        if self.ai_current_green_lane is None:
            self.ai_current_green_lane = candidate_lane.lane_name
            self.ai_green_ticks = 1
        elif self.ai_current_green_lane == candidate_lane.lane_name:
            self.ai_green_ticks += 1
        else:
            # Intent is to switch, check if we've met the 10-second minimum
            if self.ai_green_ticks < 10:
                # Force the light to hold on current green (prevent flickering)
                self.ai_green_ticks += 1
            else:
                # --- Initiate Adaptive Yellow Phase ---
                # Check weather to determine Clearance Interval duration
                weather_status = getattr(self.sim, 'weather', 'Clear')
                weather_factor = 0.7 if weather_status == 'Rain' else 1.0
                
                # If rain, longer yellow light (e.g. 5 ticks), else standard (e.g. 3 ticks)
                clearance_interval = 5 if weather_factor < 1.0 else 3
                self.yellow_timer = clearance_interval
                self.target_lane_after_yellow = candidate_lane.lane_name
                
                # Do not immediately switch, hold current green during this clearance phase
                
        return self.ai_current_green_lane
