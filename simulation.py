import random
from typing import List
from agent import TrafficLane

class TrafficSimulation:
    """
    Simulates a 4-way traffic intersection environment. 
    It maintains the state of each lane and handles stochastic processes 
    like car arrivals, cars passing on green lights, and emergency vehicles.
    """
    
    def __init__(self):
        """
        Initializes the traffic simulation with 4 starting lanes: 'North', 'South', 'East', 'West'.
        All lanes start completely empty with zero wait times.
        """
        self.total_throughput = 0  # Tracks total cars successfully passed
        self.lanes_map = {
            'North': TrafficLane('North', cars_in_queue=0, wait_time=0.0),
            'South': TrafficLane('South', cars_in_queue=0, wait_time=0.0),
            'East': TrafficLane('East', cars_in_queue=0, wait_time=0.0),
            'West': TrafficLane('West', cars_in_queue=0, wait_time=0.0)
        }
        self.weather = 'Clear'
        self.pedestrian_timer = 0
        self.locked_lane = None

    def tick(self, active_lane_name: str):
        """
        Advances the simulation by one discrete time unit (tick).
        
        :param active_lane_name: The name of the lane that currently has the green light.
        """
        # Randomly toggle weather
        if random.random() < 0.05:
            self.weather = 'Rain' if self.weather == 'Clear' else 'Clear'

        weather_factor = 1.0 if self.weather == 'Clear' else 0.7

        # Pedestrian Crossing Event - The 5-second 'Safety Lock'
        if self.pedestrian_timer > 0:
            active_lane_name = self.locked_lane
            self.pedestrian_timer -= 1
        else:
            self.locked_lane = active_lane_name
            # 5% chance a pedestrian starts crossing
            if random.random() < 0.05:
                self.pedestrian_timer = 5

        for name, lane in self.lanes_map.items():
            if name == active_lane_name:
                # Active lane: Cars flow out gradually.
                # Base discharge speed
                base_passed = random.randint(2, 4)
                
                # Apply weather factor to discharge speed
                cars_passed = int(base_passed * weather_factor)
                
                actual_passed = min(cars_passed, lane.cars_in_queue)
                lane.cars_in_queue = lane.cars_in_queue - actual_passed
                self.total_throughput += actual_passed
                
                # Assume any emergency vehicles safely pass through on green.
                lane.is_emergency = False
                
                # If the queue empties completely, reset the wait time.
                if lane.cars_in_queue == 0:
                    lane.wait_time = 0.0
            else:
                # Inactive lanes: Dynamic Arrival system (Platoons)
                # Instead of 1 car per tick, cars arrive in platoons (5-12)
                if random.random() < 0.2:  # 20% chance of platoon arrival
                    new_cars = random.randint(5, 12)
                else:
                    new_cars = 0
                    
                lane.cars_in_queue += new_cars
                
                if lane.cars_in_queue > 0:
                    lane.wait_time += 1.0  # Increases wait time continuously per tick
                    
            # Maintain the variables introduced in agent.py
            lane.incoming_flow_rate = random.uniform(0.5, 2.5) if name != active_lane_name else 0.0
            # Assume road capacity is 50 cars before reaching 100% density
            lane.current_density = min(100.0, (lane.cars_in_queue / 50.0) * 100.0)

        # 5% probability that an emergency vehicle arrives at any given tick.
        if random.random() < 0.05:
            random_lane_name = random.choice(list(self.lanes_map.keys()))
            self.lanes_map[random_lane_name].is_emergency = True

    def get_system_state(self) -> List[TrafficLane]:
        """
        Returns the current state of all traffic lanes for the controller to analyze.
        
        :return: A list containing the 4 active TrafficLane objects.
        """
        return list(self.lanes_map.values())
        
    def get_average_wait_time(self) -> float:
        """
        Calculates the average wait time across all lanes.
        """
        total_wait = sum(lane.wait_time for lane in self.lanes_map.values())
        return float(total_wait / len(self.lanes_map))
