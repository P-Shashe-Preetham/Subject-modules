import time
import random
import threading
import queue
import datetime
from dataclasses import dataclass, asdict
from typing import List, Dict, Any, Optional, Tuple

from flask import Flask, jsonify, request, send_from_directory


# -----------------------------
# Backend: HIRA Simulation State
# -----------------------------
@dataclass
class HIRAIncident:
    id: str
    type: str
    target: str
    confidence: float
    payload: str
    timestamp: str


class HIRAState:
    def __init__(self):
        self.threat_level = "SAFE"
        self.active_incidents: List[Dict[str, Any]] = []
        self.escalation_queue: List[Dict[str, Any]] = []
        self.blocked_today = 542
        self.auto_rate = 94.8
        self.mean_response_time = 18
        self.agent_load = 2.1
        self.endpoints_count = 1024
        self.endpoints_healthy = 1024
        self.log_buffer: queue.Queue = queue.Queue(maxsize=150)
        self.incident_history: List[Dict[str, Any]] = [
            {"time": "14:23:11", "type": "Brute Force Attack", "target": "AuthServer-01", "remediation": "IP Blocked", "mode": "AUTO"},
            {"time": "15:45:02", "type": "SQL Injection Attempt", "target": "WebGateway-04", "remediation": "Request Dropped", "mode": "AUTO"},
            {"time": "17:12:44", "type": "Port Scan", "target": "Router-02", "remediation": "IP Rate-Limited", "mode": "AUTO"},
        ]
        self.is_running = True


state = HIRAState()

NETWORK_TOPOLOGY = {
    "Internet": ["Firewall"],
    "Firewall": ["WebServer", "VPN_Gateway", "Internet"],
    "WebServer": ["LAN_Router", "Firewall"],
    "VPN_Gateway": ["LAN_Router", "Firewall"],
    "LAN_Router": ["WebServer", "VPN_Gateway", "DbServer", "AD_Controller", "Endpoint_Subnet"],
    "DbServer": ["LAN_Router"],
    "AD_Controller": ["LAN_Router"],
    "Endpoint_Subnet": ["LAN_Router"],
}

NODE_CRITICALITY = {
    "Internet": 0,
    "Firewall": 2,
    "WebServer": 5,
    "VPN_Gateway": 4,
    "LAN_Router": 3,
    "Endpoint_Subnet": 6,
    "AD_Controller": 9,
    "DbServer": 10,
}

NOISE_LOGS = [
    ("INFO", "Endpoint-34", "User login successful. Authentication complete."),
    ("INFO", "Firewall", "Inbound rule match: Allow TCP 443 from 192.168.1.102"),
    ("INFO", "AD_Controller", "Active Directory credentials synchronized for User-803"),
    ("INFO", "DbServer", "Database query execution completed: SELECT COUNT(*) FROM inventory"),
    ("INFO", "VPN_Gateway", "Tunnel established successfully for RemoteUser-14"),
    ("INFO", "Endpoint-76", "Antivirus scan completed. 0 threats detected."),
    ("INFO", "LAN_Router", "IP routing tables flushed and updated."),
]

ANOMALY_LOGS = [
    ("WARN", "Firewall", "Attempted port scan detected on ports: 80, 443, 8080"),
    ("WARN", "AD_Controller", "Failed AD authentication attempts (3) for account 'admin'"),
    ("WARN", "Endpoint_Subnet", "Suspicious PowerShell command invoked in hidden background window"),
    ("WARN", "DbServer", "Abnormally large database dump transaction initiated (82MB)"),
]


# -----------------------------
# Helpers
# -----------------------------

def get_timestamp() -> str:
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def add_log(level: str, source: str, message: str):
    log_str = f"[{get_timestamp()}] [{source}] {level}: {message}"
    if state.log_buffer.full():
        try:
            state.log_buffer.get_nowait()
        except queue.Empty:
            pass
    state.log_buffer.put(log_str)


def log_generator_worker():
    while state.is_running:
        level_src_msg = random.choice(NOISE_LOGS + ANOMALY_LOGS)
        # Bias toward INFO noise
        if random.random() < 0.75:
            level, src, msg = random.choice(NOISE_LOGS)
        else:
            level, src, msg = random.choice(ANOMALY_LOGS)
        add_log(level, src, msg)
        time.sleep(random.uniform(2.0, 5.0))


log_thread = threading.Thread(target=log_generator_worker, daemon=True)
log_thread.start()


def render_progress_steps(steps: List[str]):
    # Simulation only; no sleeps needed for web responsiveness.
    return steps


# -----------------------------
# Search Algorithms (CO2)
# -----------------------------

def bfs_search(graph: Dict[str, List[str]], start: str, goal: str):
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


def dfs_search(graph: Dict[str, List[str]], start: str, goal: str):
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


def a_star_search(graph: Dict[str, List[str]], start: str, goal: str):
    nodes_expanded = 0
    open_set: List[Tuple[float, List[str], int]] = [(NODE_CRITICALITY[start], [start], 0)]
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


# -----------------------------
# CSP Solver (CO3)
# -----------------------------

class CSPSolver:
    def __init__(self):
        self.variables = ["Incident_Low", "Incident_Medium", "Incident_High"]
        self.domains = {
            "Incident_Low": ["Analyst_1", "Analyst_2", "Analyst_3"],
            "Incident_Medium": ["Analyst_2", "Analyst_3"],
            "Incident_High": ["Analyst_3"],
        }
        self.analyst_capacities = {
            "Analyst_1": 1,
            "Analyst_2": 2,
            "Analyst_3": 1,
        }
        self.steps: List[str] = []

    def is_consistent(self, var: str, val: str, assignment: Dict[str, str]):
        current_load = list(assignment.values()).count(val)
        if current_load >= self.analyst_capacities[val]:
            self.steps.append(f"FAILS: {val} exceeds capacity")
            return False

        if var == "Incident_High" and val == "Analyst_3" and assignment.get("Incident_Medium") == "Analyst_3":
            self.steps.append("FAILS: Analyst_3 cannot handle Medium & High")
            return False
        if var == "Incident_Medium" and val == "Analyst_3" and assignment.get("Incident_High") == "Analyst_3":
            self.steps.append("FAILS: Analyst_3 cannot handle High & Medium")
            return False

        self.steps.append(f"PASSES: {var}={val}")
        return True

    def backtrack(self, assignment: Optional[Dict[str, str]] = None):
        if assignment is None:
            assignment = {}

        if len(assignment) == len(self.variables):
            return assignment

        unassigned = [v for v in self.variables if v not in assignment]
        var = unassigned[0]

        for value in self.domains[var]:
            if self.is_consistent(var, value, assignment):
                assignment[var] = value
                result = self.backtrack(assignment)
                if result:
                    return result
                del assignment[var]
        return None


# -----------------------------
# CO4 Utility Decision
# -----------------------------

def compute_utility(p_real: float):
    p_false = 1.0 - p_real
    actions = {
        "Isolate Host": (80, -30),
        "Block Source IP": (40, -5),
        "Full System Offline": (100, -300),
        "Log Alert Only": (-1000, 10),
    }
    eu_results = {}
    for act, (u_real, u_false) in actions.items():
        eu_results[act] = (p_real * u_real) + (p_false * u_false)
    meu_action = max(eu_results, key=eu_results.get)
    return {
        "p_real": p_real,
        "p_false": p_false,
        "expected_utilities": eu_results,
        "selected_action": meu_action,
        "selected_eu": eu_results[meu_action],
    }


# -----------------------------
# CO5 Bayesian
# -----------------------------

def bayes_update(symptoms: List[int], prior: float = 0.05):
    p_intrusion = prior
    trace = []

    for symptom in symptoms:
        if symptom == 1:
            name = "Egress Spike"
            p_cond_i = 0.80
            p_cond_not_i = 0.15
        elif symptom == 2:
            name = "Credential Storm"
            p_cond_i = 0.90
            p_cond_not_i = 0.10
        else:
            name = "Temp Binary execution"
            p_cond_i = 0.75
            p_cond_not_i = 0.05

        p_not_i = 1.0 - p_intrusion
        p_symptom = (p_cond_i * p_intrusion) + (p_cond_not_i * p_not_i)
        p_posterior = (p_cond_i * p_intrusion) / p_symptom

        trace.append({
            "symptom": symptom,
            "name": name,
            "prior": p_intrusion,
            "p_cond_i": p_cond_i,
            "p_cond_not_i": p_cond_not_i,
            "p_symptom": p_symptom,
            "posterior": p_posterior,
        })

        p_intrusion = p_posterior

    if p_intrusion > 0.8:
        verdict = "CRITICAL"
    elif p_intrusion > 0.4:
        verdict = "ELEVATED"
    else:
        verdict = "SAFE"

    return {
        "prior": prior,
        "final_p_intrusion": p_intrusion,
        "verdict": verdict,
        "trace": trace,
    }


# -----------------------------
# Scenarios (Attack Simulator)
# -----------------------------

def trigger_ddos():
    state.threat_level = "ELEVATED"
    state.agent_load = 48.6
    add_log("ALERT", "Firewall", "DDoS signature matches target threshold limit.")
    add_log("ALERT", "Firewall", "HTTP packet overload incoming from 185.220.101.4")

    # Playbook simulation
    for step in render_progress_steps([
        "Tracing source IP connection nodes",
        "Validating traffic profiles",
        "Deploying blocklist on Edge router",
        "Re-routing verified incoming DNS requests",
    ]):
        add_log("INFO", "HIRA-Core", step)

    add_log("AI-DECISION", "HIRA-Core", "Autonomous block list deployed. Target network stable.")

    state.threat_level = "SAFE"
    state.blocked_today += 1
    state.agent_load = 2.4
    state.incident_history.append({
        "time": datetime.datetime.now().strftime("%H:%M:%S"),
        "type": "DDoS Mitigated",
        "target": "Firewall",
        "remediation": "IP ACL rules injected",
        "mode": "AUTO",
    })


def trigger_ransomware():
    state.threat_level = "CRITICAL"
    state.agent_load = 85.3
    state.endpoints_healthy -= 1
    add_log("ALERT", "Endpoint_Subnet", "LockBit signature found on drive segment C://")

    for step in render_progress_steps([
        "Quarantining Endpoint connection NIC",
        "Terminating parent cmd.exe process",
        "Revoking active user auth credentials",
        "Transmitting rollback data command",
    ]):
        add_log("INFO", "HIRA-Core", step)

    add_log("AI-DECISION", "HIRA-Core", "Host successfully isolated. Backup snapshot rolling back.")

    state.threat_level = "SAFE"
    state.endpoints_healthy += 1
    state.blocked_today += 1
    state.agent_load = 2.1
    state.incident_history.append({
        "time": datetime.datetime.now().strftime("%H:%M:%S"),
        "type": "Ransomware Isolated",
        "target": "Endpoint_Subnet",
        "remediation": "Host Quarantined & Restored",
        "mode": "AUTO",
    })


def trigger_exfil():
    state.threat_level = "ELEVATED"
    state.agent_load = 30.1
    add_log("WARN", "DbServer", "Large egress pipeline: 1.2GB backup stream sent to 198.51.100.12")

    add_log("AI-DECISION", "HIRA-Core", "Data exfiltration threat (58.4% risk) requires human oversight. Escalating.")

    incident = {
        "id": f"INC-{random.randint(1000, 9999)}",
        "type": "Suspicious Data Exfiltration",
        "target": "DbServer (Prod Database)",
        "confidence": 58.4,
        "payload": "EXPORT SCHEMA 'customers' -> TARGET IP: 198.51.100.12 | rate: 85MB/s",
        "timestamp": get_timestamp(),
    }
    state.active_incidents.append(incident)
    state.escalation_queue.append(incident)


def reset_simulator():
    state.threat_level = "SAFE"
    state.active_incidents = []
    state.escalation_queue = []
    state.endpoints_healthy = 1024
    state.agent_load = 2.1
    state.blocked_today = 542


def state_snapshot():
    return {
        "threat_level": state.threat_level,
        "active_incidents": state.active_incidents,
        "escalation_queue": state.escalation_queue,
        "blocked_today": state.blocked_today,
        "auto_rate": state.auto_rate,
        "mean_response_time": state.mean_response_time,
        "agent_load": state.agent_load,
        "endpoints_count": state.endpoints_count,
        "endpoints_healthy": state.endpoints_healthy,
        "incident_history": state.incident_history,
    }


# -----------------------------
# Flask App
# -----------------------------
app = Flask(__name__, static_folder="static", static_url_path="")


@app.get("/api/state")
def api_state():
    return jsonify(state_snapshot())


@app.get("/api/logs/stream")
def api_logs_stream():
    # Return up to N logs
    try:
        n = int(request.args.get("n", "20"))
    except ValueError:
        n = 20

    logs = []
    while len(logs) < n and not state.log_buffer.empty():
        try:
            logs.append(state.log_buffer.get_nowait())
        except queue.Empty:
            break
    return jsonify({"logs": logs, "remaining": state.log_buffer.qsize()})


@app.post("/api/scenario/ddos")
def api_ddos():
    trigger_ddos()
    return jsonify({"ok": True, "state": state_snapshot()})


@app.post("/api/scenario/ransomware")
def api_ransomware():
    trigger_ransomware()
    return jsonify({"ok": True, "state": state_snapshot()})


@app.post("/api/scenario/exfil")
def api_exfil():
    trigger_exfil()
    return jsonify({"ok": True, "state": state_snapshot()})


@app.post("/api/reset")
def api_reset():
    reset_simulator()
    add_log("INFO", "HIRA-Core", "Simulation state reset from web console.")
    return jsonify({"ok": True, "state": state_snapshot()})


@app.post("/api/co2/search")
def api_co2_search():
    body = request.get_json(force=True) or {}
    mode = str(body.get("mode", "a_star")).lower()
    start = body.get("start", "Internet")
    goal = body.get("goal", "DbServer")

    if start not in NETWORK_TOPOLOGY or goal not in NETWORK_TOPOLOGY:
        return jsonify({"ok": False, "error": "Invalid start/goal"}), 400

    if mode in ["bfs", "breadth"]:
        path, expanded = bfs_search(NETWORK_TOPOLOGY, start, goal)
        algo_name = "BFS"
    elif mode in ["dfs", "depth"]:
        path, expanded = dfs_search(NETWORK_TOPOLOGY, start, goal)
        algo_name = "DFS"
    else:
        path, expanded = a_star_search(NETWORK_TOPOLOGY, start, goal)
        algo_name = "A* (risk-guided)"

    return jsonify({"ok": True, "algo": algo_name, "path": path, "expanded": expanded})


@app.post("/api/co3/csp")
def api_co3_csp():
    solver = CSPSolver()
    sol = solver.backtrack()
    return jsonify({"ok": True, "solution": sol, "steps": solver.steps})


@app.post("/api/co4/utility")
def api_co4_utility():
    body = request.get_json(force=True) or {}
    try:
        p_real = float(body.get("p_real", 0.4))
    except (TypeError, ValueError):
        p_real = 0.4
    p_real = max(0.0, min(1.0, p_real))
    return jsonify({"ok": True, **compute_utility(p_real)})


@app.post("/api/co5/bayes")
def api_co5_bayes():
    body = request.get_json(force=True) or {}
    symptoms = body.get("symptoms", [1])
    prior = body.get("prior", 0.05)
    try:
        prior = float(prior)
    except (TypeError, ValueError):
        prior = 0.05

    # sanitize symptoms
    clean = []
    for s in symptoms:
        try:
            si = int(s)
        except (TypeError, ValueError):
            continue
        if si in (1, 2, 3):
            clean.append(si)
    if not clean:
        clean = [1]

    return jsonify({"ok": True, **bayes_update(clean, prior=prior)})


@app.post("/api/analyst/decision")
def api_analyst_decision():
    body = request.get_json(force=True) or {}
    idx = body.get("index")
    action = str(body.get("action", "keep")).lower()

    if not isinstance(idx, int) or idx < 0 or idx >= len(state.escalation_queue):
        return jsonify({"ok": False, "error": "Invalid index"}), 400

    inc = state.escalation_queue[idx]
    # remove from queue regardless of decision
    state.escalation_queue.pop(idx)
    state.active_incidents = [x for x in state.active_incidents if x.get("id") != inc.get("id")]

    if action == "approve":
        state.blocked_today += 1
        state.threat_level = "SAFE"
        state.agent_load = 2.1
        state.incident_history.append({
            "time": datetime.datetime.now().strftime("%H:%M:%S"),
            "type": inc["type"],
            "target": inc["target"],
            "remediation": "Quarantined (Analyst Approved)",
            "mode": "HYBRID",
        })
        add_log("HUMAN-ACTION", "Analyst-01", f"Quarantine approved for incident {inc['id']}.")
    elif action == "dismiss":
        state.threat_level = "SAFE"
        state.agent_load = 2.1
        state.incident_history.append({
            "time": datetime.datetime.now().strftime("%H:%M:%S"),
            "type": inc["type"] + " (FP)",
            "target": inc["target"],
            "remediation": "Allowed/Whitelisted",
            "mode": "HYBRID",
        })
        add_log("HUMAN-ACTION", "Analyst-01", f"Dismissed incident {inc['id']} as false positive.")
    elif action == "override":
        state.threat_level = "SAFE"
        state.endpoints_healthy -= 1
        state.agent_load = 1.0
        state.incident_history.append({
            "time": datetime.datetime.now().strftime("%H:%M:%S"),
            "type": inc["type"] + " (Emergency)",
            "target": inc["target"],
            "remediation": "Host Offline (Forensics)",
            "mode": "MANUAL",
        })
        add_log("HUMAN-ACTION", "Analyst-01", f"EMERGENCY MANUAL RESET FOR {inc['id']}")
    else:
        # keep suspended: put it back
        state.escalation_queue.insert(idx, inc)

    return jsonify({"ok": True, "state": state_snapshot()})


@app.get("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


@app.get("/static/<path:path>")
def static_files(path):
    return send_from_directory(app.static_folder, path)


if __name__ == "__main__":
    # For local run: python app.py
    app.run(host="127.0.0.1", port=5000, debug=True)

