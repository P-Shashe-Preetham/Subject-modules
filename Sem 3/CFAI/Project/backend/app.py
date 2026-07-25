import os
import sys
import time
import random
import threading
import datetime
from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app) # Enable Cross-Origin Resource Sharing for React frontend

# Global State Dictionary
state = {
    "threat_level": "SAFE",
    "active_incidents": [],
    "escalation_queue": [],
    "blocked_today": 542,
    "auto_rate": 94.8,
    "mean_response_time": 18,
    "agent_load": 2.1,
    "endpoints_count": 1024,
    "endpoints_healthy": 1024,
    "logs": [],
    "incident_history": [
        {"time": "14:23:11", "type": "Brute Force Attack", "target": "AuthServer-01", "remediation": "IP Blocked", "mode": "AUTO"},
        {"time": "15:45:02", "type": "SQL Injection Attempt", "target": "WebGateway-04", "remediation": "Request Dropped", "mode": "AUTO"},
        {"time": "17:12:44", "type": "Port Scan", "target": "Router-02", "remediation": "IP Rate-Limited", "mode": "AUTO"}
    ]
}

state_lock = threading.Lock()

# Network Graph Dataset for CO2 Search
NETWORK_TOPOLOGY = {
    "Internet": ["Firewall"],
    "Firewall": ["WebServer", "VPN_Gateway", "Internet"],
    "WebServer": ["LAN_Router", "Firewall"],
    "VPN_Gateway": ["LAN_Router", "Firewall"],
    "LAN_Router": ["WebServer", "VPN_Gateway", "DbServer", "AD_Controller", "Endpoint_Subnet"],
    "DbServer": ["LAN_Router"],
    "AD_Controller": ["LAN_Router"],
    "Endpoint_Subnet": ["LAN_Router"]
}

NODE_CRITICALITY = {
    "Internet": 0,
    "Firewall": 2,
    "WebServer": 5,
    "VPN_Gateway": 4,
    "LAN_Router": 3,
    "Endpoint_Subnet": 6,
    "AD_Controller": 9,
    "DbServer": 10
}

# Live Log Source Noise
NOISE_LOGS = [
    ("INFO", "Endpoint-34", "User login successful. Authentication complete."),
    ("INFO", "Firewall", "Inbound rule match: Allow TCP 443 from 192.168.1.102"),
    ("INFO", "AD_Controller", "Active Directory credentials synchronized for User-803"),
    ("INFO", "DbServer", "Database query execution completed: SELECT COUNT(*) FROM inventory"),
    ("INFO", "VPN_Gateway", "Tunnel established successfully for RemoteUser-14"),
    ("INFO", "Endpoint-76", "Antivirus scan completed. 0 threats detected."),
    ("INFO", "LAN_Router", "IP routing tables flushed and updated.")
]

ANOMALY_LOGS = [
    ("WARN", "Firewall", "Attempted port scan detected on ports: 80, 443, 8080"),
    ("WARN", "AD_Controller", "Failed AD authentication attempts (3) for account 'admin'"),
    ("WARN", "Endpoint_Subnet", "Suspicious PowerShell command invoked in hidden background window"),
    ("WARN", "DbServer", "Abnormally large database dump transaction initiated (82MB)")
]

def add_log(level, source, message):
    with state_lock:
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = {
            "timestamp": timestamp,
            "level": level,
            "source": source,
            "message": message
        }
        state["logs"].append(log_entry)
        # Keep logs list size reasonable
        if len(state["logs"]) > 200:
            state["logs"].pop(0)

# Initialize logs with some history
for i in range(15):
    level, src, msg = random.choice(NOISE_LOGS)
    add_log(level, src, msg)

def background_log_generator():
    while True:
        log_type = random.choice(["info", "info", "info", "warn"])
        if log_type == "info":
            level, src, msg = random.choice(NOISE_LOGS)
        else:
            level, src, msg = random.choice(ANOMALY_LOGS)
        add_log(level, src, msg)
        time.sleep(random.uniform(3.0, 6.0))

log_generator_thread = threading.Thread(target=background_log_generator, daemon=True)
log_generator_thread.start()

# --- CO2: Search Algorithms ---
def bfs_search(graph, start, goal):
    visited = []
    queue_list = [[start]]
    nodes_expanded = 0
    if start == goal:
        return [start], 0
    while queue_list:
        path = queue_list.pop(0)
        node = path[-1]
        nodes_expanded += 1
        if node not in visited:
            neighbors = graph.get(node, [])
            for neighbor in neighbors:
                new_path = list(path)
                new_path.append(neighbor)
                queue_list.append(new_path)
                if neighbor == goal:
                    return new_path, nodes_expanded
            visited.append(node)
    return None, nodes_expanded

def dfs_search(graph, start, goal):
    visited = []
    stack = [[start]]
    nodes_expanded = 0
    while stack:
        path = stack.pop()
        node = path[-1]
        nodes_expanded += 1
        if node not in visited:
            if node == goal:
                return path, nodes_expanded
            visited.append(node)
            neighbors = graph.get(node, [])
            for neighbor in reversed(neighbors):
                new_path = list(path)
                new_path.append(neighbor)
                stack.append(new_path)
    return None, nodes_expanded

def a_star_search(graph, start, goal):
    nodes_expanded = 0
    open_set = [(NODE_CRITICALITY[start], [start], 0)]
    visited = set()
    while open_set:
        open_set.sort(key=lambda x: x[0])
        f, path, g = open_set.pop(0)
        node = path[-1]
        nodes_expanded += 1
        if node == goal:
            return path, nodes_expanded
        if node not in visited:
            visited.add(node)
            for neighbor in graph.get(node, []):
                if neighbor not in visited:
                    new_g = g + 1
                    h = NODE_CRITICALITY[neighbor]
                    new_f = new_g + h
                    new_path = list(path)
                    new_path.append(neighbor)
                    open_set.append((new_f, new_path, new_g))
    return None, nodes_expanded

# --- CO3: CSP Scheduler ---
class CSPSolver:
    def __init__(self):
        self.variables = ["Incident_Low", "Incident_Medium", "Incident_High"]
        self.domains = {
            "Incident_Low": ["Analyst_1", "Analyst_2", "Analyst_3"],
            "Incident_Medium": ["Analyst_2", "Analyst_3"],
            "Incident_High": ["Analyst_3"]
        }
        self.analyst_capacities = {
            "Analyst_1": 1,
            "Analyst_2": 2,
            "Analyst_3": 1
        }
        self.steps = []

    def is_consistent(self, var, val, assignment):
        current_load = list(assignment.values()).count(val)
        if current_load >= self.analyst_capacities[val]:
            self.steps.append(f"  - Assignment: {var} = {val} FAILS: {val} capacity full.")
            return False
        if var == "Incident_High" and val == "Analyst_3" and assignment.get("Incident_Medium") == "Analyst_3":
            self.steps.append("  - Assignment: Incident_High = Analyst_3 FAILS: Analyst_3 cannot handle High + Medium.")
            return False
        if var == "Incident_Medium" and val == "Analyst_3" and assignment.get("Incident_High") == "Analyst_3":
            self.steps.append("  - Assignment: Incident_Medium = Analyst_3 FAILS: Analyst_3 cannot handle Medium + High.")
            return False
        self.steps.append(f"  - Assignment: {var} = {val} PASSES all constraints.")
        return True

    def backtrack(self, assignment=None):
        if assignment is None:
            assignment = {}
        if len(assignment) == len(self.variables):
            return assignment
        unassigned = [v for v in self.variables if v not in assignment]
        var = unassigned[0]
        self.steps.append(f"Analyzing domains for {var}: {self.domains[var]}")
        for value in self.domains[var]:
            self.steps.append(f"Testing assignment: {var} = {value}")
            if self.is_consistent(var, value, assignment):
                assignment[var] = value
                result = self.backtrack(assignment)
                if result:
                    return result
                self.steps.append(f"Backtracking: Removing {var} = {value}")
                del assignment[var]
        return None

# --- API Endpoints ---

@app.route("/api/status", methods=["GET"])
def get_status():
    with state_lock:
        return jsonify({
            "threat_level": state["threat_level"],
            "active_incidents_count": len(state["active_incidents"]),
            "escalations_count": len(state["escalation_queue"]),
            "blocked_today": state["blocked_today"],
            "auto_rate": state["auto_rate"],
            "mean_response_time": state["mean_response_time"],
            "agent_load": state["agent_load"],
            "endpoints_count": state["endpoints_count"],
            "endpoints_healthy": state["endpoints_healthy"]
        })

@app.route("/api/logs", methods=["GET"])
def get_logs():
    with state_lock:
        return jsonify(state["logs"])

@app.route("/api/search", methods=["POST"])
def post_search():
    data = request.json or {}
    start = data.get("start", "Internet")
    goal = data.get("goal", "DbServer")
    algo = data.get("algo", "bfs")
    
    if start not in NETWORK_TOPOLOGY or goal not in NETWORK_TOPOLOGY:
        return jsonify({"error": "Invalid start/goal node name"}), 400
        
    start_time = time.perf_counter_ns()
    if algo == "bfs":
        path, expanded = bfs_search(NETWORK_TOPOLOGY, start, goal)
        algo_name = "BFS (Shortest Hop Path)"
    elif algo == "dfs":
        path, expanded = dfs_search(NETWORK_TOPOLOGY, start, goal)
        algo_name = "DFS (Deep Inspection Path)"
    else:
        path, expanded = a_star_search(NETWORK_TOPOLOGY, start, goal)
        algo_name = "A* Risk-Guided Path"
    duration_us = (time.perf_counter_ns() - start_time) / 1000
    
    return jsonify({
        "algorithm": algo_name,
        "path": path,
        "expanded_count": expanded,
        "duration_us": round(duration_us, 2),
        "criticality": {n: NODE_CRITICALITY[n] for n in (path or [])}
    })

@app.route("/api/csp", methods=["GET"])
def get_csp():
    solver = CSPSolver()
    solution = solver.backtrack()
    return jsonify({
        "steps": solver.steps,
        "solution": solution
    })

@app.route("/api/utility", methods=["POST"])
def post_utility():
    data = request.json or {}
    p_real = float(data.get("p_real", 0.4))
    p_false = 1.0 - p_real
    
    actions = {
        "Isolate Host": {"real": 80, "false": -30},
        "Block Source IP": {"real": 40, "false": -5},
        "Full System Offline": {"real": 100, "false": -300},
        "Log Alert Only": {"real": -1000, "false": 10}
    }
    
    results = []
    for act, utils in actions.items():
        eu = (p_real * utils["real"]) + (p_false * utils["false"])
        results.append({
            "action": act,
            "u_real": utils["real"],
            "u_false": utils["false"],
            "expected_utility": round(eu, 2)
        })
        
    results.sort(key=lambda x: x["expected_utility"], reverse=True)
    return jsonify({
        "p_real": p_real,
        "p_false": round(p_false, 2),
        "results": results
    })

@app.route("/api/bayesian", methods=["POST"])
def post_bayesian():
    data = request.json or {}
    symptoms = data.get("symptoms", []) # List of indices: 1, 2, 3
    
    p_intrusion = 0.05
    steps = []
    
    # Syms definition
    syms_info = {
        1: {"name": "Outbound network egress spike", "p_cond_i": 0.80, "p_cond_not_i": 0.15},
        2: {"name": "Admin failed credential storm", "p_cond_i": 0.90, "p_cond_not_i": 0.10},
        3: {"name": "Temp folder executable execution", "p_cond_i": 0.75, "p_cond_not_i": 0.05}
    }
    
    for s in symptoms:
        s_int = int(s)
        if s_int in syms_info:
            info = syms_info[s_int]
            p_not_i = 1.0 - p_intrusion
            p_symptom = (info["p_cond_i"] * p_intrusion) + (info["p_cond_not_i"] * p_not_i)
            p_posterior = (info["p_cond_i"] * p_intrusion) / p_symptom
            
            steps.append({
                "symptom": info["name"],
                "prior": round(p_intrusion, 4),
                "cond_intrusion": info["p_cond_i"],
                "cond_normal": info["p_cond_not_i"],
                "marginal": round(p_symptom, 4),
                "posterior": round(p_posterior, 4)
            })
            p_intrusion = p_posterior
            
    return jsonify({
        "steps": steps,
        "final_probability": round(p_intrusion, 4)
    })

@app.route("/api/incidents", methods=["GET"])
def get_incidents():
    with state_lock:
        return jsonify({
            "active_incidents": state["active_incidents"],
            "escalation_queue": state["escalation_queue"]
        })

@app.route("/api/history", methods=["GET"])
def get_history():
    with state_lock:
        return jsonify(state["incident_history"])

@app.route("/api/trigger", methods=["POST"])
def post_trigger():
    data = request.json or {}
    campaign = data.get("campaign", "ddos")
    
    with state_lock:
        if campaign == "ddos":
            state["threat_level"] = "ELEVATED"
            state["agent_load"] = 48.6
            add_log("ALERT", "Firewall", "DDoS signature matches target threshold limit.")
            add_log("ALERT", "Firewall", "HTTP packet overload incoming from 185.220.101.4")
            add_log("AI-DECISION", "HIRA-Core", "Autonomous block list deployed. Target network stable.")
            state["threat_level"] = "SAFE"
            state["blocked_today"] += 1
            state["agent_load"] = 2.4
            state["incident_history"].append({
                "time": datetime.datetime.now().strftime("%H:%M:%S"),
                "type": "DDoS Mitigated",
                "target": "Firewall",
                "remediation": "IP ACL rules injected",
                "mode": "AUTO"
            })
            return jsonify({"status": "mitigated", "campaign": "ddos"})
            
        elif campaign == "ransomware":
            state["threat_level"] = "CRITICAL"
            state["agent_load"] = 85.3
            state["endpoints_healthy"] -= 1
            add_log("ALERT", "Endpoint_Subnet", "LockBit signature found on drive segment C://")
            add_log("AI-DECISION", "HIRA-Core", "Host successfully isolated. Backup snapshot rolling back.")
            state["threat_level"] = "SAFE"
            state["endpoints_healthy"] += 1
            state["blocked_today"] += 1
            state["agent_load"] = 2.1
            state["incident_history"].append({
                "time": datetime.datetime.now().strftime("%H:%M:%S"),
                "type": "Ransomware Isolated",
                "target": "Endpoint_Subnet",
                "remediation": "Host Quarantined & Restored",
                "mode": "AUTO"
            })
            return jsonify({"status": "mitigated", "campaign": "ransomware"})
            
        elif campaign == "exfiltration":
            state["threat_level"] = "ELEVATED"
            state["agent_load"] = 30.1
            add_log("WARN", "DbServer", "Large egress pipeline: 1.2GB backup stream sent to 198.51.100.12")
            add_log("AI-DECISION", "HIRA-Core", "Data exfiltration threat (58.4% risk) requires human oversight. Escalating.")
            
            incident = {
                "id": f"INC-{random.randint(1000, 9999)}",
                "type": "Suspicious Data Exfiltration",
                "target": "DbServer (Prod Database)",
                "confidence": 58.4,
                "payload": "EXPORT SCHEMA 'customers' -> TARGET IP: 198.51.100.12 | rate: 85MB/s",
                "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            state["active_incidents"].append(incident)
            state["escalation_queue"].append(incident)
            return jsonify({"status": "escalated", "campaign": "exfiltration", "incident": incident})

@app.route("/api/action", methods=["POST"])
def post_action():
    data = request.json or {}
    action = data.get("action")
    incident_id = data.get("incident_id")
    
    with state_lock:
        idx = next((i for i, inc in enumerate(state["escalation_queue"]) if inc["id"] == incident_id), None)
        if idx is None:
            return jsonify({"error": "Incident not found in escalation queue"}), 404
            
        inc = state["escalation_queue"].pop(idx)
        state["active_incidents"] = [x for x in state["active_incidents"] if x["id"] != incident_id]
        
        if action == "approve":
            add_log("HUMAN-ACTION", "Analyst-01", f"Quarantine approved for incident {inc['id']}.")
            state["blocked_today"] += 1
            state["threat_level"] = "SAFE"
            state["agent_load"] = 2.1
            state["incident_history"].append({
                "time": datetime.datetime.now().strftime("%H:%M:%S"),
                "type": inc["type"],
                "target": inc["target"],
                "remediation": "Quarantined (Analyst Approved)",
                "mode": "HYBRID"
            })
            return jsonify({"status": "resolved", "action": "quarantined"})
            
        elif action == "whitelist":
            add_log("HUMAN-ACTION", "Analyst-01", f"Dismissed incident {inc['id']} as false positive.")
            state["threat_level"] = "SAFE"
            state["agent_load"] = 2.1
            state["incident_history"].append({
                "time": datetime.datetime.now().strftime("%H:%M:%S"),
                "type": inc["type"] + " (FP)",
                "target": inc["target"],
                "remediation": "Allowed/Whitelisted",
                "mode": "HYBRID"
            })
            return jsonify({"status": "resolved", "action": "whitelisted"})
            
        elif action == "override":
            add_log("HUMAN-ACTION", "Analyst-01", f"EMERGENCY MANUAL RESET FOR {inc['id']}")
            state["endpoints_healthy"] -= 1
            state["threat_level"] = "SAFE"
            state["agent_load"] = 1.0
            state["incident_history"].append({
                "time": datetime.datetime.now().strftime("%H:%M:%S"),
                "type": inc["type"] + " (Emergency)",
                "target": inc["target"],
                "remediation": "Host Offline (Forensics)",
                "mode": "MANUAL"
            })
            return jsonify({"status": "resolved", "action": "offline"})

@app.route("/api/reset", methods=["POST"])
def post_reset():
    with state_lock:
        state["threat_level"] = "SAFE"
        state["active_incidents"] = []
        state["escalation_queue"] = []
        state["endpoints_healthy"] = 1024
        state["agent_load"] = 2.1
        state["blocked_today"] = 542
        state["logs"] = []
        # Re-initialize logs
        for i in range(10):
            level, src, msg = random.choice(NOISE_LOGS)
            add_log(level, src, msg)
        return jsonify({"status": "reset"})

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
