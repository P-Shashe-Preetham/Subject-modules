#!/usr/bin/env python3
"""
HIRA | Hybrid Incident Response Agent - Simulation Terminal
Academic Framework for Cyber Forensics & Artificial Intelligence (CFAI)
Designed to satisfy and demonstrate Course Outcomes CO1 - CO6.
"""

import os
import sys
import time
import random
import threading
import queue
import datetime

# Force stdout and stderr to use UTF-8 to prevent encoding issues on Windows
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

# Enable Virtual Terminal Processing on Windows for ANSI color support
def enable_ansi_support():
    if sys.platform == 'win32':
        import ctypes
        kernel32 = ctypes.windll.kernel32
        h_out = kernel32.GetStdHandle(-11) # STD_OUTPUT_HANDLE
        mode = ctypes.c_ulong()
        if kernel32.GetConsoleMode(h_out, ctypes.byref(mode)):
            kernel32.SetConsoleMode(h_out, mode.value | 0x0004) # ENABLE_VIRTUAL_TERMINAL_PROCESSING

enable_ansi_support()

# Import msvcrt on Windows for non-blocking key checking
try:
    import msvcrt
    WINDOWS_KEYPRESS_SUPPORT = True
except ImportError:
    WINDOWS_KEYPRESS_SUPPORT = False

# ANSI Color Code Constants
CLR_RESET   = "\033[0m"
CLR_BOLD    = "\033[1m"
CLR_DIM     = "\033[2m"
CLR_UNDER   = "\033[4m"

FG_RED      = "\033[91m"
FG_GREEN    = "\033[92m"
FG_YELLOW   = "\033[93m"
FG_BLUE     = "\033[94m"
FG_MAGENTA  = "\033[95m"
FG_CYAN     = "\033[96m"
FG_WHITE    = "\033[97m"
FG_GRAY     = "\033[90m"
FG_BOLD     = CLR_BOLD

# Global HIRA System State
class HIRAState:
    def __init__(self):
        self.threat_level = "SAFE"
        self.active_incidents = []
        self.escalation_queue = []
        self.blocked_today = 542
        self.auto_rate = 94.8
        self.mean_response_time = 18
        self.agent_load = 2.1
        self.endpoints_count = 1024
        self.endpoints_healthy = 1024
        self.log_buffer = queue.Queue(maxsize=150)
        self.incident_history = [
            {"time": "14:23:11", "type": "Brute Force Attack", "target": "AuthServer-01", "remediation": "IP Blocked", "mode": "AUTO"},
            {"time": "15:45:02", "type": "SQL Injection Attempt", "target": "WebGateway-04", "remediation": "Request Dropped", "mode": "AUTO"},
            {"time": "17:12:44", "type": "Port Scan", "target": "Router-02", "remediation": "IP Rate-Limited", "mode": "AUTO"}
        ]
        self.is_running = True

state = HIRAState()

# Network Graph Dataset for CO2: Threat Path Investigation
# Representing a corporate topology mapping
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

# Heuristic Values: Node Criticality & Vulnerability Weights (Used in A* search)
NODE_CRITICALITY = {
    "Internet": 0,
    "Firewall": 2,
    "WebServer": 5,
    "VPN_Gateway": 4,
    "LAN_Router": 3,
    "Endpoint_Subnet": 6,
    "AD_Controller": 9,  # High critical domain controller
    "DbServer": 10       # Ultimate high-value target
}

# Background Log Generator Data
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

# Logging System
def get_timestamp():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def add_log(level, source, message):
    log_str = f"[{get_timestamp()}] {FG_GRAY}[{source}]{CLR_RESET} "
    if level == "INFO":
        log_str += f"{FG_GREEN}[INFO]{CLR_RESET} {message}"
    elif level == "WARN":
        log_str += f"{FG_YELLOW}[WARN]{CLR_RESET} {message}"
    elif level == "ALERT":
        log_str += f"{FG_RED}[ALERT]{CLR_RESET} {message}"
    elif level == "AI-DECISION":
        log_str += f"{FG_MAGENTA}[AI-DECISION]{CLR_RESET} {message}"
    elif level == "HUMAN-ACTION":
        log_str += f"{FG_CYAN}[HUMAN]{CLR_RESET} {message}"
        
    if state.log_buffer.full():
        try:
            state.log_buffer.get_nowait()
        except queue.Empty:
            pass
    state.log_buffer.put(log_str)

# Background Thread Logger
def log_generator_worker():
    while state.is_running:
        log_type = random.choice(["info", "info", "info", "warn"])
        if log_type == "info":
            level, src, msg = random.choice(NOISE_LOGS)
        else:
            level, src, msg = random.choice(ANOMALY_LOGS)
        add_log(level, src, msg)
        time.sleep(random.uniform(2.0, 5.0))

log_thread = threading.Thread(target=log_generator_worker, daemon=True)
log_thread.start()

# Helper: Clear Screen & Header
def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def render_progress_bar(task_name, duration=1.2):
    steps = 20
    sleep_interval = duration / steps
    for i in range(steps + 1):
        percent = int((i / steps) * 100)
        filled = int(percent / 5)
        bar = "█" * filled + "░" * (20 - filled)
        sys.stdout.write(f"\r  {FG_CYAN}»{CLR_RESET} {task_name:<30} {FG_CYAN}[{bar}]{CLR_RESET} {percent}%")
        sys.stdout.flush()
        time.sleep(sleep_interval)
    print(f" {FG_GREEN}✔ DONE{CLR_RESET}")

def draw_header():
    clear_screen()
    print(f"""{FG_CYAN}{CLR_BOLD}
    ==================================================================
      _  _  ___  ____   __     (HIRA) Hybrid Incident Response
     | || ||_ _| |  _ \\ /  \\    Agent Simulation Terminal
     | __ | | |  | |_) | () |   
     |_||_||___| |_|\\_\\|_/\\_|   [Cyber Forensics & AI Project]
    =================================================================={CLR_RESET}""")
    tl_color = FG_GREEN
    if state.threat_level == "ELEVATED":
        tl_color = FG_YELLOW
    elif state.threat_level == "CRITICAL":
        tl_color = FG_RED
        
    active_inc_color = FG_GREEN if len(state.active_incidents) == 0 else FG_RED
    escalation_color = FG_GREEN if len(state.escalation_queue) == 0 else FG_YELLOW
    
    print(f" {FG_GRAY}│{CLR_RESET} STATUS: {FG_GREEN}{CLR_BOLD}ACTIVE{CLR_RESET}  {FG_GRAY}│{CLR_RESET} THREAT LEVEL: {tl_color}{CLR_BOLD}{state.threat_level}{CLR_RESET}  {FG_GRAY}│{CLR_RESET} AUTO-MITIGATION: {FG_CYAN}{state.auto_rate}%{CLR_RESET} ")
    print(f" {FG_GRAY}│{CLR_RESET} ENDPOINTS: {FG_WHITE}{state.endpoints_healthy}/{state.endpoints_count}{CLR_RESET}  {FG_GRAY}│{CLR_RESET} ACTIVE INCIDENTS: {active_inc_color}{len(state.active_incidents)}{CLR_RESET}  {FG_GRAY}│{CLR_RESET} ESCALATIONS: {escalation_color}{len(state.escalation_queue)}{CLR_RESET} ")
    print(f" {FG_GRAY}│{CLR_RESET} TOTAL BLOCKED: {FG_CYAN}{state.blocked_today}{CLR_RESET}  {FG_GRAY}│{CLR_RESET} AGENT LOAD: {FG_CYAN}{state.agent_load}%{CLR_RESET}  {FG_GRAY}│{CLR_RESET} MEAN RESPONSE: {FG_CYAN}{state.mean_response_time}s{CLR_RESET} ")
    print(f"{FG_CYAN}=================================================================={CLR_RESET}")

# ==================================================================
# CO1: PEAS & Knowledge Representation
# ==================================================================
def show_co1_peas():
    draw_header()
    print(f"\n{FG_BOLD}--- CO1: AGENT PEAS MODEL & KNOWLEDGE REPRESENTATION ---{CLR_RESET}")
    print("\nPEAS Description Matrix:")
    print(f"  {FG_CYAN}Performance Measure{CLR_RESET} : Response Time (MTTR), False Alarm Rate, Remediation Rate.")
    print(f"  {FG_CYAN}Environment{CLR_RESET}         : Networks, Hosts, Cloud servers, Directory services.")
    print(f"  {FG_CYAN}Actuators{CLR_RESET}           : Firewall ACL scripts, NIC isolation controls, token revocation.")
    print(f"  {FG_CYAN}Sensors{CLR_RESET}             : Event log parsers, system metrics, flow alerts, human inputs.")
    
    print("\nEnvironment Classification:")
    print("  • Partially Observable (encrypted data, zero-days)")
    print("  • Stochastic (network loads, malicious timings)")
    print("  • Sequential (attack steps build on previous stages)")
    print("  • Dynamic (adversaries adapt, connections drop)")
    print("  • Continuous (time/rates) | Multi-Agent (HIRA vs Attackers + Human)")
    
    print(f"\n{FG_BOLD}Knowledge Representation Schema (IF-THEN Rules):{CLR_RESET}")
    print("  1. IF RansomwareSignatureMatched AND Confidence > 85% THEN Initiate Host isolation")
    print("  2. IF TrafficVolumetricSpike AND ThresholdExceeded THEN Inject Block IP ACL Policies")
    print("  3. IF LowConfidenceAnomaly AND Score < 85% THEN Suspend Action AND Escalate to Analyst Workbench")
    
    input(f"\n{FG_GRAY}Press Enter to return to Main Menu...{CLR_RESET}")

# ==================================================================
# CO2: Threat Investigation & Attack-Path Analysis (Search Algorithms)
# ==================================================================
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
    # g(n) = distance from start (1 unit per link hop)
    # h(n) = criticality metric of node (NODE_CRITICALITY) to represent risk-guided search
    nodes_expanded = 0
    open_set = [(NODE_CRITICALITY[start], [start], 0)] # f(n), path, g(n)
    visited = set()
    
    while open_set:
        open_set.sort(key=lambda x: x[0]) # sort by f(n)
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

def show_co2_search():
    while True:
        draw_header()
        print(f"\n{FG_BOLD}--- CO2: THREAT DETECTION & ATTACK PATH GRAPH SEARCH ---{CLR_RESET}")
        print("Model Topology nodes:")
        print("  Internet <-> Firewall <-> [ WebServer / VPN_Gateway ] <-> LAN_Router <-> [ DbServer / AD_Controller / Endpoint_Subnet ]")
        print("\nGraph Search Modes:")
        print(f"  {FG_CYAN}[1]{CLR_RESET} Trace Path using Breadth-First Search (BFS)")
        print(f"  {FG_CYAN}[2]{CLR_RESET} Trace Path using Depth-First Search (DFS)")
        print(f"  {FG_CYAN}[3]{CLR_RESET} Trace Path using Risk-Guided A* Search")
        print(f"  {FG_WHITE}[4]{CLR_RESET} Back to Main Menu")
        
        choice = input(f"\n{FG_CYAN}Choose search mode [1-4]: {CLR_RESET}").strip()
        if choice == '4':
            break
            
        if choice in ['1', '2', '3']:
            start_node = input(f"Enter entry node (e.g. Internet, WebServer) [Default: Internet]: ").strip()
            if not start_node or start_node not in NETWORK_TOPOLOGY:
                start_node = "Internet"
                
            end_node = input(f"Enter target node (e.g. DbServer, AD_Controller) [Default: DbServer]: ").strip()
            if not end_node or end_node not in NETWORK_TOPOLOGY:
                end_node = "DbServer"
                
            print(f"\nTracing security audit route from {FG_CYAN}{start_node}{CLR_RESET} to {FG_RED}{end_node}{CLR_RESET}...")
            time.sleep(0.5)
            
            # Record CPU execution metrics
            start_time = time.perf_counter_ns()
            
            if choice == '1':
                path, expanded = bfs_search(NETWORK_TOPOLOGY, start_node, end_node)
                algo_name = "BFS (Shortest Hop Path)"
            elif choice == '2':
                path, expanded = dfs_search(NETWORK_TOPOLOGY, start_node, end_node)
                algo_name = "DFS (Deep Inspection Path)"
            else:
                path, expanded = a_star_search(NETWORK_TOPOLOGY, start_node, end_node)
                algo_name = "A* Risk-Guided Path (f(n) = g(n) + NodeCriticality)"
                
            end_time = time.perf_counter_ns()
            duration_us = (end_time - start_time) / 1000
            
            if path:
                print(f"\n{FG_GREEN}✔ Threat Investigation Complete!{CLR_RESET}")
                print(f"  {FG_BOLD}Algorithm:{CLR_RESET}      {algo_name}")
                print(f"  {FG_BOLD}Expanded Nodes:{CLR_RESET} {expanded}")
                print(f"  {FG_BOLD}Execution Time:{CLR_RESET} {duration_us:.2f} microseconds")
                print(f"  {FG_BOLD}Optimal Path:{CLR_RESET}   {FG_YELLOW} -> {CLR_RESET}".join([f"{FG_CYAN}{n}{CLR_RESET}" for n in path]))
                
                if choice == '3':
                    print(f"\n  {FG_BOLD}Heuristic Weights Evaluated:{CLR_RESET}")
                    for n in path:
                        print(f"    - {n:<18} (Risk weight: {NODE_CRITICALITY[n]})")
            else:
                print(f"\n{FG_RED}❌ Path not found. System isolated.{CLR_RESET}")
                
            input(f"\n{FG_GRAY}Press Enter to search again...{CLR_RESET}")

# ==================================================================
# CO3: Incident Scheduling & Resource Allocation (CSP Solver)
# ==================================================================
# CSP Constraint Satisfaction System
# Variables: Incidents needing assignment
# Domains: Analysts who can solve them
class CSPSolver:
    def __init__(self):
        self.variables = ["Incident_Low", "Incident_Medium", "Incident_High"]
        self.domains = {
            "Incident_Low": ["Analyst_1", "Analyst_2", "Analyst_3"],
            "Incident_Medium": ["Analyst_2", "Analyst_3"],
            "Incident_High": ["Analyst_3"] # Only Tier 3 certified analyst
        }
        self.analyst_capacities = {
            "Analyst_1": 1,
            "Analyst_2": 2,
            "Analyst_3": 1
        }
        self.steps = []

    def is_consistent(self, var, val, assignment):
        # Constraint 1: Check capacity limit of analyst
        current_load = list(assignment.values()).count(val)
        if current_load >= self.analyst_capacities[val]:
            self.steps.append(f"  - FAILS constraint: {val} exceeds incident capacity ({self.analyst_capacities[val]})")
            return False
            
        # Constraint 2: Mutual exclusion (No analyst assigned to both Incident_Medium and Incident_High due to cognitive overload rule)
        if var == "Incident_High" and val == "Analyst_3" and assignment.get("Incident_Medium") == "Analyst_3":
            self.steps.append(f"  - FAILS constraint: Analyst_3 cannot handle High and Medium simultaneously.")
            return False
        if var == "Incident_Medium" and val == "Analyst_3" and assignment.get("Incident_High") == "Analyst_3":
            self.steps.append(f"  - FAILS constraint: Analyst_3 cannot handle Medium and High simultaneously.")
            return False
            
        self.steps.append(f"  - PASSES all constraints for assignment {var} = {val}")
        return True

    def backtrack(self, assignment={}):
        if len(assignment) == len(self.variables):
            return assignment
            
        # Select unassigned variable
        unassigned = [v for v in self.variables if v not in assignment]
        var = unassigned[0]
        
        self.steps.append(f"Checking variable '{var}' domain: {self.domains[var]}")
        for value in self.domains[var]:
            self.steps.append(f"Trying assignment {var} = {value}")
            if self.is_consistent(var, value, assignment):
                assignment[var] = value
                result = self.backtrack(assignment)
                if result:
                    return result
                self.steps.append(f"Backtracking: Removing assignment {var} = {value}")
                del assignment[var]
        return None

def show_co3_csp():
    draw_header()
    print(f"\n{FG_BOLD}--- CO3: CSP INCIDENT SCHEDULER & RESOURCE ALLOCATOR ---{CLR_RESET}")
    print("Problem Formulation:")
    print("  Assign Incident Alerts (Low, Medium, High) to Responders under availability rules.")
    print("  Constraints:")
    print("    1. Analyst Tier Capability: Low->Any, Medium->Tier 2/3, High->Tier 3 only.")
    print("    2. Active Capacity Limits: Tier-1 (1 Max), Tier-2 (2 Max), Tier-3 (1 Max).")
    print("    3. Multi-tasking Limit: Tier-3 cannot manage both Medium & High alerts concurrently.")
    
    print(f"\n{FG_CYAN}Running Backtracking Search Solver...{CLR_RESET}\n")
    time.sleep(0.8)
    
    solver = CSPSolver()
    solution = solver.backtrack()
    
    for step in solver.steps:
        if "FAILS" in step:
            print(f"{FG_RED}{step}{CLR_RESET}")
        elif "PASSES" in step:
            print(f"{FG_GREEN}{step}{CLR_RESET}")
        else:
            print(step)
        time.sleep(0.08)
        
    if solution:
        print(f"\n{FG_GREEN}{CLR_BOLD}✔ CSP Solution Resolved successfully!{CLR_RESET}")
        print("  " + "="*45)
        for incident, analyst in solution.items():
            print(f"  | {FG_BOLD}{incident:<18}{CLR_RESET} assigned to => {FG_CYAN}{analyst:<12}{CLR_RESET} |")
        print("  " + "="*45)
    else:
        print(f"\n{FG_RED}❌ Failed to resolve allocation constraints.{CLR_RESET}")
        
    input(f"\n{FG_GRAY}Press Enter to return to Main Menu...{CLR_RESET}")

# ==================================================================
# CO4: Decision-Making (Utility-Based Reasoning)
# ==================================================================
def show_co4_utility():
    draw_header()
    print(f"\n{FG_BOLD}--- CO4: REMEDIATION DECISION UTILITY MATRIX ---{CLR_RESET}")
    print("Calculating utility trade-offs for candidate response actions.")
    
    print("\nRemediation Payoff Matrix (Utility Values):")
    print("  " + "-"*75)
    print("  Action Choice            | If Threat is Real   | If Threat is False Positive")
    print("  " + "-"*75)
    print("  A1: Isolate host device  | U(Real) = +80       | U(FalseAlarm) = -30")
    print("  A2: Block Source IP ACL  | U(Real) = +40       | U(FalseAlarm) = -5")
    print("  A3: Full System Offline  | U(Real) = +100      | U(FalseAlarm) = -300")
    print("  A4: Log Alert (No Block) | U(Real) = -1000     | U(FalseAlarm) = +10")
    print("  " + "-"*75)
    
    try:
        prob_input = input(f"\n{FG_CYAN}Enter estimated threat probability P(Real Threat) [0.0 - 1.0]: {CLR_RESET}").strip()
        p_real = float(prob_input) if prob_input else 0.4
        if not (0.0 <= p_real <= 1.0):
            p_real = 0.4
    except ValueError:
        p_real = 0.4
        
    p_false = 1.0 - p_real
    print(f"\nUsing P(Real) = {FG_YELLOW}{p_real:.2f}{CLR_RESET} | P(False Positive) = {FG_YELLOW}{p_false:.2f}{CLR_RESET}\n")
    
    # Calculate Expected Utilities:
    # EU(Action) = P(Real) * U(Real) + P(False) * U(False)
    actions = {
        "Isolate Host": (80, -30),
        "Block Source IP": (40, -5),
        "Full System Offline": (100, -300),
        "Log Alert Only": (-1000, 10)
    }
    
    eu_results = {}
    for act, (u_real, u_false) in actions.items():
        eu = (p_real * u_real) + (p_false * u_false)
        eu_results[act] = eu
        print(f"  • Expected Utility ({FG_CYAN}{act:<20}{CLR_RESET}): ({p_real:.2f} * {u_real:>4}) + ({p_false:.2f} * {u_false:>4}) = {FG_BOLD}{eu:.2f}{CLR_RESET}")
        time.sleep(0.1)
        
    # Select Maximum Expected Utility (MEU)
    meu_action = max(eu_results, key=eu_results.get)
    print(f"\n{FG_GREEN}{CLR_BOLD}★ Maximizing Action Selected: {meu_action} (EU: {eu_results[meu_action]:.2f}){CLR_RESET}")
    print(f"  {FG_GRAY}AI decision tree recommends executing {meu_action} playbook automatically.{CLR_RESET}")
    
    input(f"\n{FG_GRAY}Press Enter to return to Main Menu...{CLR_RESET}")

# ==================================================================
# CO5: Probabilistic Threat Assessment (Bayesian Inference)
# ==================================================================
def show_co5_bayesian():
    draw_header()
    print(f"\n{FG_BOLD}--- CO5: BAYESIAN RISK & THREAT ASSESSMENT ENGINE ---{CLR_RESET}")
    print("Updating probability of active compromise based on sequential alert symptoms.")
    print("Prior Probability of system breach: P(Intrusion) = 0.05\n")
    
    # Conditional Probabilities
    # Symptom 1: Volumetric outbound egress spike (E)
    # P(E|I) = 0.80, P(E|~I) = 0.15
    # Symptom 2: Failed login credential storm (L)
    # P(L|I) = 0.90, P(L|~I) = 0.10
    # Symptom 3: System binary creation in Temp folder (B)
    # P(B|I) = 0.75, P(B|~I) = 0.05
    
    print("Symptom Choices:")
    print("  [1] Outbound network egress spike  (P(Egress|Intrusion)=0.80, P(Egress|~Intrusion)=0.15)")
    print("  [2] Admin failed credential storm  (P(Logins|Intrusion)=0.90, P(Logins|~Intrusion)=0.10)")
    print("  [3] Temp folder executable execution (P(Binary|Intrusion)=0.75, P(Binary|~Intrusion)=0.05)")
    
    choices = input(f"\n{FG_CYAN}Select active symptoms observed (comma separated e.g. 1,3): {CLR_RESET}").strip()
    
    selected = []
    if choices:
        for c in choices.split(','):
            c_clean = c.strip()
            if c_clean in ['1', '2', '3']:
                selected.append(int(c_clean))
                
    if not selected:
        selected = [1]
        
    p_intrusion = 0.05
    print(f"\n{FG_BOLD}Calculating Bayes Theorem updates...{CLR_RESET}")
    print(f"  Initial Prior: P(Intrusion) = {p_intrusion:.4f}")
    print("  " + "-"*50)
    
    for symptom in selected:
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
        # Marginal probability P(Symptom) = P(S|I)*P(I) + P(S|~I)*P(~I)
        p_symptom = (p_cond_i * p_intrusion) + (p_cond_not_i * p_not_i)
        # Posterior P(I|S) = P(S|I)*P(I) / P(S)
        p_posterior = (p_cond_i * p_intrusion) / p_symptom
        
        print(f"  Symptom observed: {FG_CYAN}{name}{CLR_RESET}")
        print(f"    Formula: P(I|{name[:3]}) = [P({name[:3]}|I) * P(I)] / P({name[:3]})")
        print(f"             = [{p_cond_i} * {p_intrusion:.4f}] / {p_symptom:.4f}")
        print(f"    Updated Posterior P(Intrusion | Alerts) = {FG_YELLOW}{p_posterior:.4f}{CLR_RESET}")
        print("  " + "-"*50)
        p_intrusion = p_posterior # Posterior becomes next prior
        time.sleep(0.3)
        
    threat_verdict = "SAFE"
    threat_col = FG_GREEN
    if p_intrusion > 0.4:
        threat_verdict = "ELEVATED"
        threat_col = FG_YELLOW
    if p_intrusion > 0.8:
        threat_verdict = "CRITICAL"
        threat_col = FG_RED
        
    print(f"\n{FG_BOLD}Final Probabilistic Appraisal:{CLR_RESET}")
    print(f"  Breach Likelihood : {threat_col}{p_intrusion*100:.2f}%{CLR_RESET}")
    print(f"  Agent Classification : {threat_col}{threat_verdict}{CLR_RESET}")
    
    input(f"\n{FG_GRAY}Press Enter to return to Main Menu...{CLR_RESET}")

# ==================================================================
# Option 1: Live Threat Ingestion & Simulation Console
# ==================================================================
# Streams background logs and triggers playbooks
def show_live_logs():
    draw_header()
    print(f"\n{FG_BOLD}--- LIVE SYSTEM TELEMETRY INGESTION ---{CLR_RESET}")
    print(f"{FG_GRAY}Streaming telemetry logs. Press 'Enter' or any key to return to menu.{CLR_RESET}\n")
    
    while not state.log_buffer.empty():
        print(state.log_buffer.get())
        
    while True:
        if WINDOWS_KEYPRESS_SUPPORT:
            if msvcrt.kbhit():
                msvcrt.getch()
                break
        try:
            log = state.log_buffer.get(timeout=0.1)
            print(log)
        except queue.Empty:
            pass
        time.sleep(0.05)

def run_autonomous_playbook(title, steps):
    print(f"\n{FG_MAGENTA}{CLR_BOLD}[AI PLAYBOOK TRIGGERED]{CLR_RESET} {FG_BOLD}{title}{CLR_RESET}")
    print(f"{FG_GRAY}HIRA is executing autonomous containment parameters...{CLR_RESET}")
    time.sleep(0.5)
    for step_desc in steps:
        render_progress_bar(step_desc, duration=random.uniform(0.8, 1.2))
    print(f"\n{FG_GREEN}{CLR_BOLD}[PLAYBOOK MITIGATION SUCCESSFUL]{CLR_RESET}")

def trigger_scenario_menu():
    while True:
        draw_header()
        print(f"\n{FG_BOLD}--- ATTACK SIMULATOR CONSOLE ---{CLR_RESET}")
        print("Select a cyber campaign simulation to run:")
        print(f" {FG_RED}[1]{CLR_RESET} DDoS Wave Attack (Medium Severity)")
        print(f" {FG_RED}[2]{CLR_RESET} Ransomware Outbreak (High Severity)")
        print(f" {FG_YELLOW}[3]{CLR_RESET} Suspicious Data Exfiltration (Low-Confidence Alert)")
        print(f" {FG_WHITE}[4]{CLR_RESET} Back to Main Menu")
        
        choice = input(f"\n{FG_CYAN}Select Campaign [1-4]: {CLR_RESET}").strip()
        if choice == '1':
            execute_ddos_scenario()
            input(f"\n{FG_GRAY}Press Enter to return to Simulator...{CLR_RESET}")
        elif choice == '2':
            execute_ransomware_scenario()
            input(f"\n{FG_GRAY}Press Enter to return to Simulator...{CLR_RESET}")
        elif choice == '3':
            execute_exfil_scenario()
            input(f"\n{FG_GRAY}Press Enter to return to Simulator...{CLR_RESET}")
        elif choice == '4':
            break

def execute_ddos_scenario():
    print(f"\n{FG_RED}{CLR_BOLD}[ALERT]{CLR_RESET} Inbound egress flooding detected on outer subnets.")
    state.threat_level = "ELEVATED"
    state.agent_load = 48.6
    add_log("ALERT", "Firewall", "DDoS signature matches target threshold limit.")
    add_log("ALERT", "Firewall", "HTTP packet overload incoming from 185.220.101.4")
    time.sleep(1.0)
    
    playbook_steps = [
        "Tracing source IP connection nodes",
        "Validating traffic profiles",
        "Deploying blocklist on Edge router",
        "Re-routing verified incoming DNS requests"
    ]
    run_autonomous_playbook("DDoS Containment Playbook", playbook_steps)
    add_log("AI-DECISION", "HIRA-Core", "Autonomous block list deployed. Target network stable.")
    
    state.threat_level = "SAFE"
    state.blocked_today += 1
    state.agent_load = 2.4
    state.incident_history.append({
        "time": datetime.datetime.now().strftime("%H:%M:%S"),
        "type": "DDoS Mitigated",
        "target": "Firewall",
        "remediation": "IP ACL rules injected",
        "mode": "AUTO"
    })

def execute_ransomware_scenario():
    print(f"\n{FG_RED}{CLR_BOLD}[CRITICAL ALERT]{CLR_RESET} Ransomware script activity matching LockBit heuristic.")
    state.threat_level = "CRITICAL"
    state.agent_load = 85.3
    state.endpoints_healthy -= 1
    add_log("ALERT", "Endpoint_Subnet", "LockBit signature found on drive segment C://")
    time.sleep(1.0)
    
    playbook_steps = [
        "Quarantining Endpoint connection NIC",
        "Terminating parent cmd.exe process",
        "Revoking active user auth credentials",
        "Transmitting rollback data command"
    ]
    run_autonomous_playbook("Ransomware Containment Playbook", playbook_steps)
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
        "mode": "AUTO"
    })

def execute_exfil_scenario():
    print(f"\n{FG_YELLOW}{CLR_BOLD}[INCIDENT WARNING]{CLR_RESET} Heavy database upload transaction pattern.")
    state.threat_level = "ELEVATED"
    state.agent_load = 30.1
    add_log("WARN", "DbServer", "Large egress pipeline: 1.2GB backup stream sent to 198.51.100.12")
    time.sleep(1.2)
    
    # Bayesian + Decision matrix triggers escalation
    print(f"\n{FG_MAGENTA}[AI EVALUATION MATRIX]{CLR_RESET}")
    print(f"  Heuristics Type: Threat Data Exfiltration")
    print(f"  Bayesian Score  : {FG_YELLOW}58.4%{CLR_RESET} (Below autonomous remediation threshold: 85%)")
    print(f"  Action Utility  : Suspend transfer + escalate to human analyst (Highest EU)")
    
    add_log("AI-DECISION", "HIRA-Core", "Data exfiltration threat (58.4% risk) requires human oversight. Escalating.")
    
    incident = {
        "id": f"INC-{random.randint(1000, 9999)}",
        "type": "Suspicious Data Exfiltration",
        "target": "DbServer (Prod Database)",
        "confidence": 58.4,
        "payload": "EXPORT SCHEMA 'customers' -> TARGET IP: 198.51.100.12 | rate: 85MB/s",
        "timestamp": get_timestamp()
    }
    state.active_incidents.append(incident)
    state.escalation_queue.append(incident)
    print(f"\n{FG_YELLOW}{CLR_BOLD}★ Incident {incident['id']} successfully queued in Human Workbench.{CLR_RESET}")
    time.sleep(1.0)

# ==================================================================
# CO6: Explainability Trace, Analyst Portal, Ethics & Limitations
# ==================================================================
def show_analyst_workbench():
    while True:
        draw_header()
        print(f"\n{FG_BOLD}--- HUMAN ANALYST WORKBENCH (HYBRID INTERFACE) ---{CLR_RESET}")
        print("Collaborative workbench for human expert decision loops:\n")
        
        if len(state.escalation_queue) == 0:
            print(f"  {FG_GREEN}✔ Escalation Queue Clear. No pending reviews.{CLR_RESET}")
            print(f"  (Tip: Trigger 'Suspicious Data Exfiltration' in Scenario Simulator.)")
            input(f"\n{FG_GRAY}Press Enter to return to Main Menu...{CLR_RESET}")
            break
            
        for i, inc in enumerate(state.escalation_queue):
            print(f"  [{FG_CYAN}{i+1}{CLR_RESET}] {FG_BOLD}{inc['id']}{CLR_RESET} - {FG_YELLOW}{inc['type']}{CLR_RESET} (Confidence: {inc['confidence']}%)")
            
        print(f"  [{FG_WHITE}X{CLR_RESET}] Back to Main Menu")
        
        choice = input(f"\n{FG_CYAN}Select Incident for investigation [1-{len(state.escalation_queue)} or X]: {CLR_RESET}").strip()
        if choice.upper() == 'X':
            break
            
        try:
            index = int(choice) - 1
            if 0 <= index < len(state.escalation_queue):
                investigate_incident(index)
            else:
                print(f"{FG_RED}Invalid incident index.{CLR_RESET}")
                time.sleep(1.0)
        except ValueError:
            print(f"{FG_RED}Invalid option selected.{CLR_RESET}")
            time.sleep(1.0)

def investigate_incident(index):
    inc = state.escalation_queue[index]
    while True:
        draw_header()
        print(f"\n{FG_BOLD}--- FORENSIC DETAIL FOR INCIDENT: {FG_CYAN}{inc['id']}{CLR_RESET} ---")
        print(f"  {FG_BOLD}Timestamp:{CLR_RESET}      {inc['timestamp']}")
        print(f"  {FG_BOLD}Threat Category:{CLR_RESET} {FG_RED}{inc['type']}{CLR_RESET}")
        print(f"  {FG_BOLD}Confidence Score:{CLR_RESET} {FG_YELLOW}{inc['confidence']}%{CLR_RESET}")
        print(f"  {FG_BOLD}Targeted Assets:{CLR_RESET}  {inc['target']}")
        print(f"\n  {FG_BOLD}Forensic Payload Dump:{CLR_RESET}")
        print(f"  {FG_GRAY}[{inc['payload']}]{CLR_RESET}")
        
        # Display CO6 Explainability Trace
        print(f"\n{FG_MAGENTA}{CLR_BOLD}--- HIRA EXPLAINABILITY LEDGER ---{CLR_RESET}")
        print(f"  1. {FG_BOLD}Rules Fired (CO1){CLR_RESET}         : Match ExfilSignature. Score: 58.4% (Confidence < 85%)")
        print(f"  2. {FG_BOLD}Network Trace (CO2){CLR_RESET}        : Compromise path tracked: WebServer -> LAN_Router -> DbServer")
        print(f"  3. {FG_BOLD}Analyst Sched (CO3){CLR_RESET}        : CSP Solver assigned Analyst_3 (Tier-3 Specialist) to this queue slot")
        print(f"  4. {FG_BOLD}Risk Engine (CO5){CLR_RESET}          : Prior P(I)=0.05 updated via Bayes Theorem to Posterior P(I|Alert)=0.584")
        print(f"  5. {FG_BOLD}Strategy utility (CO4){CLR_RESET}    : Expected Utility selected: Escalate (EU: +85.0 vs Shutdown EU: -150.0)")
        print("-" * 66)
        
        print("Select analyst verification response:")
        print(f"  {FG_GREEN}[1]{CLR_RESET} APPROVE QUARANTINE (Execute block playbooks)")
        print(f"  {FG_GREEN}[2]{CLR_RESET} DISMISS AS FALSE POSITIVE (Allow connection pipe)")
        print(f"  {FG_YELLOW}[3]{CLR_RESET} OVERRIDE AND SHUTDOWN (Manual emergency shutdown)")
        print(f"  {FG_WHITE}[4]{CLR_RESET} Keep Suspended (Return to queue)")
        
        choice = input(f"\n{FG_CYAN}Decide Action [1-4]: {CLR_RESET}").strip()
        if choice == '1':
            print(f"\n{FG_CYAN}* Analyst approved quarantine. Isolating connection...{CLR_RESET}")
            add_log("HUMAN-ACTION", "Analyst-01", f"Quarantine approved for incident {inc['id']}.")
            render_progress_bar("Quarantining Destination Subnet", 1.2)
            state.blocked_today += 1
            state.escalation_queue.pop(index)
            state.active_incidents = [x for x in state.active_incidents if x['id'] != inc['id']]
            state.threat_level = "SAFE"
            state.agent_load = 2.1
            state.incident_history.append({
                "time": datetime.datetime.now().strftime("%H:%M:%S"),
                "type": inc['type'],
                "target": inc['target'],
                "remediation": "Quarantined (Analyst Approved)",
                "mode": "HYBRID"
            })
            print(f"\n{FG_GREEN}✔ Threat neutralized successfully.{CLR_RESET}")
            time.sleep(1.0)
            break
        elif choice == '2':
            print(f"\n{FG_CYAN}* Dismissing as false positive...{CLR_RESET}")
            add_log("HUMAN-ACTION", "Analyst-01", f"Dismissed incident {inc['id']} as false positive.")
            render_progress_bar("Restoring Database Pipe", 1.0)
            state.escalation_queue.pop(index)
            state.active_incidents = [x for x in state.active_incidents if x['id'] != inc['id']]
            state.threat_level = "SAFE"
            state.agent_load = 2.1
            state.incident_history.append({
                "time": datetime.datetime.now().strftime("%H:%M:%S"),
                "type": inc['type'] + " (FP)",
                "target": inc['target'],
                "remediation": "Allowed/Whitelisted",
                "mode": "HYBRID"
            })
            print(f"\n{FG_GREEN}✔ Connection restored.{CLR_RESET}")
            time.sleep(1.0)
            break
        elif choice == '3':
            print(f"\n{FG_RED}* EMERGENCY OVERRIDE TRIGGERED. SHUTTING DOWN ASSETS FOR FORENSICS...{CLR_RESET}")
            add_log("HUMAN-ACTION", "Analyst-01", f"EMERGENCY MANUAL RESET FOR {inc['id']}")
            render_progress_bar("Taking Database Offline", 1.5)
            state.escalation_queue.pop(index)
            state.active_incidents = [x for x in state.active_incidents if x['id'] != inc['id']]
            state.threat_level = "SAFE"
            state.endpoints_healthy -= 1
            state.agent_load = 1.0
            state.incident_history.append({
                "time": datetime.datetime.now().strftime("%H:%M:%S"),
                "type": inc['type'] + " (Emergency)",
                "target": inc['target'],
                "remediation": "Host Offline (Forensics)",
                "mode": "MANUAL"
            })
            print(f"\n{FG_RED}✔ Asset offline successfully.{CLR_RESET}")
            time.sleep(1.0)
            break
        elif choice == '4':
            break

def show_reports():
    draw_header()
    print(f"\n{FG_BOLD}--- HISTORICAL INCIDENT REPORT ---{CLR_RESET}")
    print(f"{FG_GRAY}History logs of recent autonomous and hybrid incidents remediated:{CLR_RESET}\n")
    print(f"  {CLR_UNDER}{'Time':<10} | {'Incident Type':<26} | {'Target':<22} | {'Remediation':<28} | {'Mode':<10}{CLR_RESET}")
    for item in reversed(state.incident_history):
        mode_color = FG_GREEN if item['mode'] == 'AUTO' else (FG_CYAN if item['mode'] == 'HYBRID' else FG_YELLOW)
        print(f"  {item['time']:<10} | {item['type']:<26} | {item['target']:<22} | {item['remediation']:<28} | {mode_color}{item['mode']:<10}{CLR_RESET}")
    input(f"\n{FG_GRAY}Press Enter to return to Main Menu...{CLR_RESET}")

def show_co6_ethics():
    draw_header()
    print(f"\n{FG_BOLD}--- CO6: ETHICS, LIMITATIONS, AND BIAS IN HYBRID AI ---{CLR_RESET}")
    print("\nCritical Considerations of HIRA Autonomous Deployments:")
    print(f"  1. {FG_RED}Collateral Damage & Downtime{CLR_RESET}:")
    print("     - Automatically isolating a server based on heuristics can stop operations.")
    print("     - Example: Quarantining a life-critical hospital host vs. stopping a scan.")
    
    print(f"\n  2. {FG_YELLOW}Algorithmic Biases{CLR_RESET}:")
    print("     - Rules and Bayesian priors are built by humans or historical profiles.")
    print("     - Can falsely flag legitimate high-frequency connections (e.g., scheduled database backups).")
    
    print(f"\n  3. {FG_CYAN}Human-in-the-Loop Override Safety (Hybrid Loop){CLR_RESET}:")
    print("     - AI handles simple high-confidence threats (DDoS, Ransomware sigs) at scale.")
    print("     - Human experts must adjudicate complex, low-confidence edge cases to maintain balance.")
    
    input(f"\n{FG_GRAY}Press Enter to return to Main Menu...{CLR_RESET}")

def reset_simulator():
    state.threat_level = "SAFE"
    state.active_incidents = []
    state.escalation_queue = []
    state.endpoints_healthy = 1024
    state.agent_load = 2.1
    state.blocked_today = 542
    print(f"\n{FG_GREEN}✔ HIRA Simulation State reset successfully.{CLR_RESET}")
    time.sleep(1.0)

# Main Application Menu Loop
def main():
    while True:
        draw_header()
        print(f"\n{FG_BOLD}--- MAIN SIMULATOR MENU ---{CLR_RESET}")
        print(f"  {FG_CYAN}[1]{CLR_RESET} Live Telemetry Log Ingestion Stream")
        print(f"  {FG_CYAN}[2]{CLR_RESET} Launch Attack Simulator (DDoS, Ransomware, Exfil)")
        print(f"  {FG_CYAN}[3]{CLR_RESET} CO1: Agent PEAS & Knowledge Representation Matrix")
        print(f"  {FG_CYAN}[4]{CLR_RESET} CO2: Threat Path Search Tracer (BFS / DFS / A* Algorithms)")
        print(f"  {FG_CYAN}[5]{CLR_RESET} CO3: CSP Incident Analyst Scheduler")
        print(f"  {FG_CYAN}[6]{CLR_RESET} CO4: expected Utility Response Decision Matrix")
        print(f"  {FG_CYAN}[7]{CLR_RESET} CO5: Bayesian Probability Risk Update Assessor")
        print(f"  {FG_CYAN}[8]{CLR_RESET} Open Human Analyst Workbench Queue (CO6 Integration)")
        print(f"  {FG_CYAN}[9]{CLR_RESET} View CO6 Ethics, Fairness & Bias Ledger")
        print(f"  {FG_CYAN}[10]{CLR_RESET} View Neutralized Threat Logs & Reports")
        print(f"  {FG_CYAN}[11]{CLR_RESET} Reset Simulation State")
        print(f"  {FG_WHITE}[12]{CLR_RESET} Exit")
        
        choice = input(f"\n{FG_CYAN}Select Action [1-12]: {CLR_RESET}").strip()
        if choice == '1':
            show_live_logs()
        elif choice == '2':
            trigger_scenario_menu()
        elif choice == '3':
            show_co1_peas()
        elif choice == '4':
            show_co2_search()
        elif choice == '5':
            show_co3_csp()
        elif choice == '6':
            show_co4_utility()
        elif choice == '7':
            show_co5_bayesian()
        elif choice == '8':
            show_analyst_workbench()
        elif choice == '9':
            show_co6_ethics()
        elif choice == '10':
            show_reports()
        elif choice == '11':
            reset_simulator()
        elif choice == '12':
            print(f"\n{FG_CYAN}Terminating Hybrid Incident Response Agent. Systems Secured.{CLR_RESET}\n")
            state.is_running = False
            break
        else:
            print(f"{FG_RED}Invalid option selected. Enter value between 1 and 12.{CLR_RESET}")
            time.sleep(1.0)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{FG_CYAN}Simulation interrupted. Exiting...{CLR_RESET}\n")
        state.is_running = False
