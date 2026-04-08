# 🚦 Multi-Agent Traffic Control System

An intelligent, autonomous traffic management solution designed to optimize urban mobility. This system leverages multi-agent collaboration to reduce congestion and enhance intersection safety through real-time data processing and predictive algorithms.

**Developed by:** **Sayok Biswas**  
*First Year CSE Student at PSIT*

---

## 🛠 Technical Features

### **Predictive Flow Logic**
The core engine utilizes dynamic weight-based scheduling. By analyzing real-time vehicle density at each junction, the system predicts upcoming congestion peaks and adjusts signal timings preemptively to maintain smooth traffic throughput.

### **Weather Physics**
A realistic simulation layer that accounts for environmental factors. Rain, fog, or icy conditions dynamically modify vehicle parameters such as:
*   **Braking Distances:** Increased friction coefficients based on precipitation levels.
*   **Acceleration Profiles:** Reduced traction influencing how quickly agents clear junctions.

### **Pedestrian Safety Locks**
Safety is paramount. The system features a hard-coded synchronization lock that prevents vehicle green lights during active pedestrian crossing intervals, ensuring zero-collision scenarios at all signal-controlled crosswalks.

### **JWT Security**
Robust authentication for backend management. The API layer is secured using **JSON Web Tokens (JWT)**, ensuring:
*   Encrypted communication between the controller and dashboard.
*   Role-based access control for administrative overrides.

---

## 🚀 Installation

To set up the environment and install necessary dependencies, run the following command:

```bash
pip install flask flask-jwt-extended python-dotenv
```

---

## 📂 Project Structure

```text
SCALER-HACKATHON/
├── app.py           # Flask Entry point & REST API Configuration
├── agent.py         # Autonomous Agent Logic (Vehicles/Pedestrians)
├── controller.py    # Traffic Signal Coordination Engine
└── simulation.py    # Environment & Physics Simulator
```

---

*Phase 1 Prototype for Scaler Hackathon*
