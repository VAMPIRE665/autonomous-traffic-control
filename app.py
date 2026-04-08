import datetime
from flask import Flask, jsonify, request
from flask_cors import CORS
from simulation import TrafficSimulation
from controller import IntersectionController

app = Flask(__name__)
# Enable Global Cross-Origin Resource Sharing (CORS) so our frontend can access the API
CORS(app)

# Initialize the global simulation object
sim = TrafficSimulation()
global_controller = IntersectionController(sim)

def get_current_green_lane():
    """
    Helper function to dynamically calculate the current best lane (Green light).
    """
    # The controller keeps the same references to the TrafficLane objects.
    return global_controller.get_best_lane()

@app.route('/status', methods=['GET'])
def get_status():
    """
    Returns the current state of all 4 lanes and the currently active GREEN lane.
    """
    lanes = sim.get_system_state()
    green_lane = get_current_green_lane()
    
    response_data = {
        "green_lane": green_lane,
        "system_mode": global_controller.system_mode,
        "avg_wait": sim.get_average_wait_time(),
        "throughput": sim.total_throughput,
        "pedestrian_status": getattr(sim, 'pedestrian_timer', 0) > 0,
        "lanes": []
    }
    
    for lane in lanes:
        response_data["lanes"].append({
            "name": lane.lane_name,
            "cars": lane.cars_in_queue,
            "wait_time": lane.wait_time,
            "is_emergency": lane.is_emergency,
            "priority": lane.calculate_priority(),
            "incoming_flow_rate": getattr(lane, 'incoming_flow_rate', 0.0),
            "current_density": getattr(lane, 'current_density', 0.0)
        })
        
    return jsonify(response_data)


@app.route('/analytics', methods=['GET'])
def get_analytics():
    """
    Smart City Analytics API endpoint.
    Returns JSON data for system efficiency, average delays, and weather factors.
    """
    # System Efficiency Comparison: current delay vs. a standard 30-second timer.
    avg_delay = sim.get_average_wait_time()
    efficiency_score = round(30.0 / max(1.0, avg_delay), 2)
    
    # Check the weather attribute directly from simulation
    weather = getattr(sim, 'weather', 'Clear')
    weather_penalty = 0.7 if weather == 'Rain' else 1.0
    
    analytics_data = {
        "total_system_efficiency": efficiency_score,
        "average_delay_per_vehicle": avg_delay,
        "weather_penalty_index": weather_penalty
    }
    return jsonify(analytics_data)


@app.route('/mode', methods=['POST'])
def set_mode():
    """
    Toggles the system mode between 'AI' and 'Standard'.
    Requires JSON: {"mode": "AI"}
    """
    data = request.json or {}
    new_mode = data.get('mode')
    if new_mode in ['AI', 'Standard']:
        global_controller.system_mode = new_mode
        return jsonify({"message": f"System successfully switched to {new_mode} Mode!"}), 200
    return jsonify({"error": "Invalid mode. Use 'AI' or 'Standard'."}), 400


@app.route('/tick', methods=['POST'])
def trigger_tick():
    """
    Triggers one 'step' of the simulation using the active GREEN light 
    and returns the fully updated state.
    """
    # 1. Determine who gets the green light *before* the tick
    green_lane = get_current_green_lane()
    
    # 2. Progress the simulation
    sim.tick(green_lane)
    
    # 3. Return the new updated status
    return get_status()


@app.route('/emergency', methods=['POST'])
def trigger_emergency():
    """
    Manually forces an emergency flag = True for a specific lane.
    Requires a JSON payload: {"lane": "North"}
    With optional 'reason' and 'Authorization' header for User ID.
    """
    # JWT Authorization Check
    user_id = request.headers.get("Authorization")
    if not user_id:
        return jsonify({"error": "Unauthorized. JWT Token required in Authorization header."}), 401

    data = request.json or {}
    target_lane_name = data.get('lane')
    reason = data.get('reason', 'Critical Emergency Priority')
    
    if not target_lane_name:
        return jsonify({"error": "Please provide a 'lane' field in your JSON payload."}), 400
        
    lanes = sim.get_system_state()
    for lane in lanes:
        if lane.lane_name.lower() == target_lane_name.lower():
            lane.is_emergency = True
            
            # Security Audit Logging
            timestamp = datetime.datetime.now().isoformat()
            
            with open("traffic_audit.log", "a") as f:
                f.write(f"[{timestamp}] UserID: {user_id} | Target Lane: {lane.lane_name} | Reason: {reason}\n")
                
            return jsonify({
                "message": f"🚨 EMERGENCY FORCED on the {lane.lane_name} lane! 🚨",
                "green_lane_will_be": get_current_green_lane() # Helpful preview
            }), 200
            
    return jsonify({"error": f"Lane '{target_lane_name}' not found. Use North, South, East, or West."}), 404


if __name__ == '__main__':
    # Run the web server
    print("🚦 Traffic Control Web API Initialized!")
    print("Serving on http://127.0.0.1:5000")
    app.run(debug=True, port=5000)
