class TrafficLane:
    """
    Represents a single traffic lane at an intersection.
    Tracks the current state of the lane to determine its traffic priority.
    """
    def __init__(self, lane_name: str, cars_in_queue: int, wait_time: float, is_emergency: bool = False, incoming_flow_rate: float = 0.0, current_density: float = 0.0):
        """
        Initializes a TrafficLane instance.

        :param lane_name: Identifier for the lane (e.g., 'Northbound')
        :param cars_in_queue: Number of cars currently waiting in the lane
        :param wait_time: Average or total wait time for the cars in this lane (in seconds/minutes depending on scale)
        :param is_emergency: Boolean indicating if there is an emergency vehicle in the lane
        :param incoming_flow_rate: Average cars arriving per second
        :param current_density: Percentage of road capacity filled (0-100)
        """
        self.lane_name = lane_name
        self.cars_in_queue = cars_in_queue
        self.wait_time = wait_time
        self.is_emergency = is_emergency
        self.incoming_flow_rate = incoming_flow_rate
        self.current_density = current_density

    def detect_shockwave(self) -> bool:
        """
        Returns True if the current density exceeds 80%, indicating a potential gridlock.
        """
        return self.current_density > 80.0

    def calculate_priority(self) -> float:
        """
        Calculates and returns the priority score for the lane based on traffic congestion,
        incoming flow, and wait times using a Look-ahead formula.
        
        Formula: (CurrentQueue * 1.2) + (IncomingFlow * 15) + (WaitTime * 0.5)
        Shockwave: Score doubles if current_density > 80%.
        Emergency override: Returns 9999 if an emergency vehicle is present.

        :return: Priority score as a float
        """
        if self.is_emergency:
            return 9999.0
        
        priority_score = (self.cars_in_queue * 1.2) + (self.incoming_flow_rate * 15.0) + (self.wait_time * 0.5)
        
        if self.detect_shockwave():
            priority_score *= 2.0
            
        return float(priority_score)
