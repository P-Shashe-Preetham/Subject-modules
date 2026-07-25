import React, { useState, useEffect, useRef } from 'react';
import { 
  Shield, ShieldAlert, Terminal, Network, Briefcase, Percent, 
  Brain, History, RefreshCw, Play, CheckCircle2, AlertTriangle, 
  Activity, Cpu, Server, UserCheck, ShieldOff, Scale
} from 'lucide-react';
import ClickSpark from './components/ClickSpark';
import LogoLoop from './components/LogoLoop';
import Prism from './components/Prism';
import StaggeredMenu from './components/StaggeredMenu';
import './App.css';

const API_BASE = ''; // Proxy handles routing to Flask

// Network topology for CO2 pathfinder
const NETWORK_TOPOLOGY = {
  Internet: ['Firewall'],
  Firewall: ['DMZ_Router', 'LAN_Router'],
  DMZ_Router: ['WebServer', 'MailServer'],
  WebServer: ['LAN_Router'],
  MailServer: ['LAN_Router'],
  LAN_Router: ['DbServer', 'ADController', 'WorkstationA', 'WorkstationB'],
  ADController: ['DbServer', 'WorkstationA', 'WorkstationB'],
  DbServer: [],
  WorkstationA: [],
  WorkstationB: []
};

// StaggeredMenu navigation items
const menuItems = [
  { label: 'Dashboard', ariaLabel: 'Go to Dashboard', link: '#' },
  { label: 'PEAS', ariaLabel: 'View Agent PEAS Model', link: '#' },
  { label: 'Search', ariaLabel: 'Attack Path Search', link: '#' },
  { label: 'CSP', ariaLabel: 'CSP Resource Solver', link: '#' },
  { label: 'Utility', ariaLabel: 'Expected Utility', link: '#' },
  { label: 'Bayesian', ariaLabel: 'Bayesian Risk', link: '#' },
  { label: 'Workbench', ariaLabel: 'Analyst Workbench', link: '#' }
];

const socialItems = [
  { label: 'GitHub', link: 'https://github.com' },
  { label: 'Reports', link: '#' },
  { label: 'Docs', link: '#' }
];

// LogoLoop tech ticker items
const techLogos = [
  { node: <span style={{ fontFamily: 'monospace', fontSize: '13px', fontWeight: 700, color: '#06b6d4', letterSpacing: '1px' }}>BFS</span>, title: 'Breadth-First Search' },
  { node: <span style={{ fontFamily: 'monospace', fontSize: '13px', fontWeight: 700, color: '#10b981', letterSpacing: '1px' }}>DFS</span>, title: 'Depth-First Search' },
  { node: <span style={{ fontFamily: 'monospace', fontSize: '13px', fontWeight: 700, color: '#f59e0b', letterSpacing: '1px' }}>A★</span>, title: 'A* Search' },
  { node: <span style={{ fontFamily: 'monospace', fontSize: '13px', fontWeight: 700, color: '#d946ef', letterSpacing: '1px' }}>CSP</span>, title: 'Constraint Satisfaction' },
  { node: <span style={{ fontFamily: 'monospace', fontSize: '13px', fontWeight: 700, color: '#ef4444', letterSpacing: '1px' }}>MEU</span>, title: 'Maximum Expected Utility' },
  { node: <span style={{ fontFamily: 'monospace', fontSize: '13px', fontWeight: 700, color: '#06b6d4', letterSpacing: '1px' }}>BAYES</span>, title: 'Bayesian Inference' },
  { node: <span style={{ fontFamily: 'monospace', fontSize: '13px', fontWeight: 700, color: '#10b981', letterSpacing: '1px' }}>PEAS</span>, title: 'Performance Environment Actuators Sensors' },
  { node: <span style={{ fontFamily: 'monospace', fontSize: '13px', fontWeight: 700, color: '#f59e0b', letterSpacing: '1px' }}>HIRA</span>, title: 'Hybrid Incident Response Agent' },
  { node: <span style={{ fontFamily: 'monospace', fontSize: '13px', fontWeight: 700, color: '#d946ef', letterSpacing: '1px' }}>SOC</span>, title: 'Security Operations Center' },
  { node: <span style={{ fontFamily: 'monospace', fontSize: '13px', fontWeight: 700, color: '#ef4444', letterSpacing: '1px' }}>IDS</span>, title: 'Intrusion Detection System' },
  { node: <span style={{ fontFamily: 'monospace', fontSize: '13px', fontWeight: 700, color: '#06b6d4', letterSpacing: '1px' }}>SIEM</span>, title: 'Security Information & Event Management' },
  { node: <span style={{ fontFamily: 'monospace', fontSize: '13px', fontWeight: 700, color: '#10b981', letterSpacing: '1px' }}>MTTR</span>, title: 'Mean Time To Respond' },
];

export default function App() {
  const [activeTab, setActiveTab] = useState('dashboard');
  const [status, setStatus] = useState({
    threat_level: "SAFE",
    active_incidents_count: 0,
    escalations_count: 0,
    blocked_today: 542,
    auto_rate: 94.8,
    mean_response_time: 18,
    agent_load: 2.1,
    endpoints_count: 1024,
    endpoints_healthy: 1024
  });
  
  const [logs, setLogs] = useState([]);
  const [history, setHistory] = useState([]);
  const [runningPlaybook, setRunningPlaybook] = useState(null);
  const [playbookProgress, setPlaybookProgress] = useState(0);
  const [playbookSteps, setPlaybookSteps] = useState([]);
  const [currentStepIndex, setCurrentStepIndex] = useState(-1);
  const terminalEndRef = useRef(null);

  // CO2 State
  const [searchStart, setSearchStart] = useState('Internet');
  const [searchGoal, setSearchGoal] = useState('DbServer');
  const [searchAlgo, setSearchAlgo] = useState('bfs');
  const [searchResults, setSearchResults] = useState(null);

  // CO3 State
  const [cspSteps, setCspSteps] = useState([]);
  const [cspSolution, setCspSolution] = useState(null);
  const [cspRunning, setCspRunning] = useState(false);

  // CO4 State
  const [utilityProb, setUtilityProb] = useState(0.40);
  const [utilityResults, setUtilityResults] = useState([]);

  // CO5 State
  const [selectedSymptoms, setSelectedSymptoms] = useState([]);
  const [bayesianSteps, setBayesianSteps] = useState([]);
  const [bayesianProb, setBayesianProb] = useState(0.05);

  // CO6 Workbench State
  const [escalations, setEscalations] = useState([]);
  const [selectedIncident, setSelectedIncident] = useState(null);
  const [actionSuccessMsg, setActionSuccessMsg] = useState('');

  // Fetch metrics & logs on mount & polling
  useEffect(() => {
    fetchStatus();
    fetchLogs();
    fetchHistory();
    fetchEscalations();

    const interval = setInterval(() => {
      fetchStatus();
      fetchLogs();
      fetchHistory();
      fetchEscalations();
    }, 3000);

    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    if (activeTab === 'utility') {
      fetchUtility();
    }
  }, [utilityProb, activeTab]);

  useEffect(() => {
    fetchBayesian();
  }, [selectedSymptoms]);

  useEffect(() => {
    // Scroll terminal to bottom
    if (terminalEndRef.current) {
      terminalEndRef.current.scrollIntoView({ behavior: 'smooth' });
    }
  }, [logs]);

  const fetchStatus = async () => {
    try {
      const res = await fetch(`${API_BASE}/api/status`);
      const data = await res.json();
      setStatus(data);
    } catch (e) {
      console.error("Status fetch error", e);
    }
  };

  const fetchLogs = async () => {
    try {
      const res = await fetch(`${API_BASE}/api/logs`);
      const data = await res.json();
      setLogs(data);
    } catch (e) {
      console.error("Logs fetch error", e);
    }
  };

  const fetchHistory = async () => {
    try {
      const res = await fetch(`${API_BASE}/api/history`);
      const data = await res.json();
      setHistory(data);
    } catch (e) {
      console.error("History fetch error", e);
    }
  };

  const fetchEscalations = async () => {
    try {
      const res = await fetch(`${API_BASE}/api/incidents`);
      const data = await res.json();
      setEscalations(data.escalation_queue || []);
    } catch (e) {
      console.error("Escalations fetch error", e);
    }
  };

  const resetState = async () => {
    try {
      await fetch(`${API_BASE}/api/reset`, { method: 'POST' });
      fetchStatus();
      fetchLogs();
      fetchHistory();
      fetchEscalations();
      setSearchResults(null);
      setCspSolution(null);
      setCspSteps([]);
    } catch (e) {
      console.error("Reset error", e);
    }
  };

  // Run Campaign simulations
  const triggerCampaign = async (campaign) => {
    setRunningPlaybook(campaign);
    setPlaybookProgress(0);
    setCurrentStepIndex(-1);
    
    let steps = [];
    if (campaign === 'ddos') {
      steps = ["Scanning source IP vectors", "Confirming packet floods", "Injecting block ACLs", "DNS routing update"];
    } else if (campaign === 'ransomware') {
      steps = ["Isolating Endpoint NIC", "Killing cmd.exe payload", "Revoking admin auth tokens", "Executing snapshot rollbacks"];
    } else {
      steps = ["Evaluating data stream size", "Detecting unauthorized target IP", "Failing autonomous validation rules", "Escalating anomaly to Workbench"];
    }
    setPlaybookSteps(steps);

    // Run front-end animation before backend submission
    for (let i = 0; i < steps.length; i++) {
      setCurrentStepIndex(i);
      for (let p = 0; p <= 100; p += 20) {
        setPlaybookProgress((i * 25) + (p * 0.25));
        await new Promise(r => setTimeout(r, 100));
      }
    }

    try {
      await fetch(`${API_BASE}/api/trigger`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ campaign })
      });
      fetchStatus();
      fetchLogs();
      fetchHistory();
      fetchEscalations();
    } catch (e) {
      console.error("Trigger campaign error", e);
    }
    
    setRunningPlaybook(null);
  };

  // CO2 Pathfinder
  const runSearch = async () => {
    try {
      const res = await fetch(`${API_BASE}/api/search`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ start: searchStart, goal: searchGoal, algo: searchAlgo })
      });
      const data = await res.json();
      setSearchResults(data);
    } catch (e) {
      console.error("Search error", e);
    }
  };

  // CO3 CSP Scheduler
  const runCsp = async () => {
    setCspRunning(true);
    setCspSteps([]);
    setCspSolution(null);
    try {
      const res = await fetch(`${API_BASE}/api/csp`);
      const data = await res.json();
      
      // Animate steps
      for (let i = 0; i < data.steps.length; i++) {
        setCspSteps(prev => [...prev, data.steps[i]]);
        await new Promise(r => setTimeout(r, 150));
      }
      setCspSolution(data.solution);
    } catch (e) {
      console.error("CSP solver error", e);
    }
    setCspRunning(false);
  };

  // CO4 Utility
  const fetchUtility = async () => {
    try {
      const res = await fetch(`${API_BASE}/api/utility`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ p_real: parseFloat(utilityProb) })
      });
      const data = await res.json();
      setUtilityResults(data.results || []);
    } catch (e) {
      console.error("Utility error", e);
    }
  };

  // CO5 Bayesian risk
  const fetchBayesian = async () => {
    try {
      const res = await fetch(`${API_BASE}/api/bayesian`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ symptoms: selectedSymptoms })
      });
      const data = await res.json();
      setBayesianSteps(data.steps || []);
      setBayesianProb(data.final_probability);
    } catch (e) {
      console.error("Bayesian fetch error", e);
    }
  };

  const toggleSymptom = (id) => {
    if (selectedSymptoms.includes(id)) {
      setSelectedSymptoms(selectedSymptoms.filter(x => x !== id));
    } else {
      setSelectedSymptoms([...selectedSymptoms, id]);
    }
  };

  // CO6 Workbench actions
  const executeWorkbenchAction = async (action, incidentId) => {
    try {
      const res = await fetch(`${API_BASE}/api/action`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ action, incident_id: incidentId })
      });
      const data = await res.json();
      setActionSuccessMsg(`Action successful: Threat ${data.action}!`);
      setSelectedIncident(null);
      fetchStatus();
      fetchLogs();
      fetchHistory();
      fetchEscalations();
      setTimeout(() => setActionSuccessMsg(''), 4000);
    } catch (e) {
      console.error("Action submit error", e);
    }
  };

  return (
    <>
    <ClickSpark sparkColor="#06b6d4" sparkSize={12} sparkRadius={20} sparkCount={10} duration={500} />
    <div className="app-container">
      {/* Staggered Navigation Menu Overlay */}
      <div style={{ position: 'fixed', top: 0, left: 0, width: '100vw', height: '100vh', zIndex: 9999, pointerEvents: 'none' }}>
        <StaggeredMenu
          position="right"
          items={menuItems}
          socialItems={socialItems}
          displaySocials={true}
          displayItemNumbering={true}
          menuButtonColor="#06b6d4"
          openMenuButtonColor="#000"
          changeMenuColorOnOpen={true}
          colors={['#0e3a4a', '#06b6d4']}
          accentColor="#06b6d4"
        />
      </div>

      {/* Top Header */}
      <header className="main-header" style={{ position: 'relative' }}>
        {/* Prism WebGL background accent */}
        <div style={{ position: 'absolute', right: 0, top: 0, width: '180px', height: '100%', opacity: 0.4, pointerEvents: 'none', zIndex: 0 }}>
          <Prism
            animationType="rotate"
            timeScale={0.4}
            height={3.5}
            baseWidth={5.5}
            scale={3.2}
            hueShift={1.4}
            colorFrequency={1.2}
            noise={0.15}
            glow={1.2}
            bloom={1.1}
          />
        </div>

        <div className="header-brand" style={{ position: 'relative', zIndex: 1 }}>
          <Shield className="brand-icon glowing-cyan" />
          <div>
            <h1>HIRA</h1>
            <p>Hybrid Incident Response Agent Console</p>
          </div>
        </div>
        
        {/* Status Bar */}
        <div className="header-status-panel" style={{ position: 'relative', zIndex: 1 }}>
          <div className="status-metric">
            <span className="label">Status:</span>
            <span className="val active-green">ACTIVE</span>
          </div>
          <div className="status-metric">
            <span className="label">Threat Level:</span>
            <span className={`val ${status.threat_level === 'SAFE' ? 'active-green' : (status.threat_level === 'ELEVATED' ? 'active-yellow' : 'active-red')}`}>
              {status.threat_level}
            </span>
          </div>
          <div className="status-metric">
            <span className="label">Blocked Threats:</span>
            <span className="val text-cyan">{status.blocked_today}</span>
          </div>
          <div className="status-metric">
            <span className="label">Mean Response:</span>
            <span className="val text-cyan">{status.mean_response_time}s</span>
          </div>
          <div className="status-metric">
            <button onClick={resetState} className="btn-reset">
              <RefreshCw className="btn-icon" /> Reset Dashboard
            </button>
          </div>
        </div>
      </header>

      {/* AI Concepts Ticker */}
      <div style={{ height: '36px', background: 'rgba(6,182,212,0.05)', borderBottom: '1px solid rgba(6,182,212,0.12)', overflow: 'hidden', position: 'relative' }}>
        <LogoLoop
          logos={techLogos}
          speed={60}
          direction="left"
          logoHeight={16}
          gap={48}
          hoverSpeed={0}
          fadeOut={true}
          fadeOutColor="#0b0f19"
          ariaLabel="AI and cybersecurity concepts"
        />
      </div>

      {/* Main Layout Grid */}
      <div className="main-layout">
        
        {/* Sidebar Tabs */}
        <aside className="sidebar-nav">
          <button className={`nav-item ${activeTab === 'dashboard' ? 'active' : ''}`} onClick={() => setActiveTab('dashboard')}>
            <Terminal className="nav-icon" /> Dashboard Console
          </button>
          <button className={`nav-item ${activeTab === 'peas' ? 'active' : ''}`} onClick={() => setActiveTab('peas')}>
            <Briefcase className="nav-icon" /> CO1: Agent PEAS Model
          </button>
          <button className={`nav-item ${activeTab === 'search' ? 'active' : ''}`} onClick={() => setActiveTab('search')}>
            <Network className="nav-icon" /> CO2: Attack Path Search
          </button>
          <button className={`nav-item ${activeTab === 'csp' ? 'active' : ''}`} onClick={() => setActiveTab('csp')}>
            <UserCheck className="nav-icon" /> CO3: CSP Resource Solver
          </button>
          <button className={`nav-item ${activeTab === 'utility' ? 'active' : ''}`} onClick={() => setActiveTab('utility')}>
            <Scale className="nav-icon" /> CO4: Expected Utility
          </button>
          <button className={`nav-item ${activeTab === 'bayesian' ? 'active' : ''}`} onClick={() => setActiveTab('bayesian')}>
            <Percent className="nav-icon" /> CO5: Bayesian Risk Updates
          </button>
          <button className={`nav-item ${activeTab === 'workbench' ? 'active' : ''}`} onClick={() => setActiveTab('workbench')}>
            <Brain className="nav-icon" /> CO6: Analyst Workbench
            {escalations.length > 0 && <span className="badge-notification">{escalations.length}</span>}
          </button>
        </aside>

        {/* Dynamic Tab Window Content */}
        <main className="dashboard-content">
          {activeTab === 'dashboard' && (
            <div className="tab-dashboard">
              {/* Gauges row */}
              <div className="gauges-row">
                <div className="metric-card">
                  <Activity className="card-icon text-green" />
                  <div className="metric-info">
                    <h3>{status.endpoints_healthy}/{status.endpoints_count}</h3>
                    <p>Healthy Endpoints</p>
                  </div>
                </div>
                <div className="metric-card">
                  <Cpu className="card-icon text-cyan" />
                  <div className="metric-info">
                    <h3>{status.agent_load}%</h3>
                    <p>Agent Thread Load</p>
                  </div>
                </div>
                <div className="metric-card">
                  <Percent className="card-icon text-magenta" />
                  <div className="metric-info">
                    <h3>{status.auto_rate}%</h3>
                    <p>Autonomous Rate</p>
                  </div>
                </div>
                <div className="metric-card">
                  <ShieldAlert className="card-icon text-yellow" />
                  <div className="metric-info">
                    <h3>{escalations.length}</h3>
                    <p>Escalations Pending</p>
                  </div>
                </div>
              </div>

              {/* Action panels and logs */}
              <div className="dashboard-grid">
                {/* Simulator Trigger box */}
                <div className="control-panel-card">
                  <h2>Launch Security Threat Campaign Simulator</h2>
                  <p className="card-subtitle">Choose a scenario to test HIRA's autonomous playbooks</p>
                  
                  <div className="campaign-buttons">
                    <button className="btn-campaign ddos" onClick={() => triggerCampaign('ddos')} disabled={runningPlaybook}>
                      <Play className="btn-icon" /> Inject DDoS Wave (Medium)
                    </button>
                    <button className="btn-campaign ransomware" onClick={() => triggerCampaign('ransomware')} disabled={runningPlaybook}>
                      <Play className="btn-icon" /> Inject Ransomware Payload (Critical)
                    </button>
                    <button className="btn-campaign exfil" onClick={() => triggerCampaign('exfiltration')} disabled={runningPlaybook}>
                      <Play className="btn-icon" /> Trigger Data Exfiltration (Low-Conf)
                    </button>
                  </div>

                  {runningPlaybook && (
                    <div className="playbook-runner-overlay">
                      <h4>Executing Autonomous Containment Playbook</h4>
                      <div className="progress-outer">
                        <div className="progress-inner" style={{ width: `${playbookProgress}%` }}></div>
                      </div>
                      <div className="progress-step-list">
                        {playbookSteps.map((step, index) => (
                          <div key={index} className={`step-item ${index < currentStepIndex ? 'done' : (index === currentStepIndex ? 'active' : 'pending')}`}>
                            <CheckCircle2 className="step-icon" /> {step}
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>

                {/* Console Log display */}
                <div className="console-log-card">
                  <div className="card-title-bar">
                    <h2>Live System Telemetry Stream</h2>
                    <span className="ping-dot"></span>
                  </div>
                  <div className="terminal-view">
                    {logs.map((log, idx) => (
                      <div key={idx} className="terminal-line">
                        <span className="time">[{log.timestamp}]</span>
                        <span className="src"> [{log.source}]</span>
                        <span className={`lvl ${log.level}`}>[{log.level}]</span>
                        <span className="msg"> {log.message}</span>
                      </div>
                    ))}
                    <div ref={terminalEndRef} />
                  </div>
                </div>
              </div>
            </div>
          )}

          {activeTab === 'peas' && (
            <div className="tab-peas">
              <h2>CO1: Design of Intelligent Agent (PEAS)</h2>
              <p className="description">Structured PEAS model specification and production matching schema representation for the Hybrid Incident Response Agent.</p>
              
              <div className="peas-table-container">
                <table className="peas-table">
                  <thead>
                    <tr>
                      <th>Agent Type</th>
                      <th>Performance Measure</th>
                      <th>Environment</th>
                      <th>Actuators</th>
                      <th>Sensors</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr>
                      <td className="highlight-column">Hybrid Response Agent</td>
                      <td>
                        <ul>
                          <li>Response Speed (MTTR)</li>
                          <li>False Alarm Rate</li>
                          <li>Endpoint Health Index</li>
                          <li>Mitigated Threats Count</li>
                        </ul>
                      </td>
                      <td>
                        <ul>
                          <li>LAN / WAN subnets</li>
                          <li>Database Servers</li>
                          <li>AD Domain Controllers</li>
                          <li>End-User Terminals</li>
                        </ul>
                      </td>
                      <td>
                        <ul>
                          <li>Firewall ACL injectors</li>
                          <li>NIC Isolation scripts</li>
                          <li>Token revocations</li>
                          <li>Human Analyst Workbench</li>
                        </ul>
                      </td>
                      <td>
                        <ul>
                          <li>Log event parsers</li>
                          <li>Network flow analyzers</li>
                          <li>System process monitors</li>
                          <li>Analyst override queues</li>
                        </ul>
                      </td>
                    </tr>
                  </tbody>
                </table>
              </div>

              <div className="rule-base-box">
                <h3>Production System Knowledge Base (Rule Schema)</h3>
                <pre>
{`RULE 01: [DDoS Block]
IF Protocol = "TCP" AND ConnectionsPerSec > 10000 AND Endpoint = "Firewall"
THEN BlockSourceIp(IP) AND UpdateThreatLevel("ELEVATED")

RULE 02: [Host Isolation]
IF AlertSignature = "Ransomware.LockBit" AND ConfidenceScore > 85%
THEN DisconnectNIC(Endpoint) AND RevokeTokens(User) AND RollbackSnapshots(Endpoint)

RULE 03: [Human Escalation Workbench]
IF EventAnomalyMatched = TRUE AND ConfidenceScore <= 85%
THEN SuspendAction() AND QueueAnalystWorkbench(Alert)`}
                </pre>
              </div>
            </div>
          )}

          {activeTab === 'search' && (
            <div className="tab-search">
              <h2>CO2: Threat Path Investigation & Analysis</h2>
              <p className="description">Perform graph search algorithms (BFS, DFS, or A*) to identify attacker compromise hops and trace lateral movements across the topology.</p>
              
              <div className="search-control-row">
                <div className="control-group">
                  <label>Start Node:</label>
                  <select value={searchStart} onChange={e => setSearchStart(e.target.value)}>
                    {Object.keys(NETWORK_TOPOLOGY).map(n => <option key={n} value={n}>{n}</option>)}
                  </select>
                </div>
                <div className="control-group">
                  <label>Target Node:</label>
                  <select value={searchGoal} onChange={e => setSearchGoal(e.target.value)}>
                    {Object.keys(NETWORK_TOPOLOGY).map(n => <option key={n} value={n}>{n}</option>)}
                  </select>
                </div>
                <div className="control-group">
                  <label>Search Type:</label>
                  <select value={searchAlgo} onChange={e => setSearchAlgo(e.target.value)}>
                    <option value="bfs">Breadth-First Search (BFS)</option>
                    <option value="dfs">Depth-First Search (DFS)</option>
                    <option value="a_star">A* Risk-Guided Pathfinder</option>
                  </select>
                </div>
                <button className="btn-action" onClick={runSearch}>
                  <Network className="btn-icon" /> Trace Attack Route
                </button>
              </div>

              {/* Dynamic Path Visualization */}
              <div className="graph-visual-box">
                <h3>Topology Network Map & Discovery State</h3>
                <div className="nodes-network-grid">
                  {Object.keys(NETWORK_TOPOLOGY).map(node => {
                    const isInPath = searchResults?.path?.includes(node);
                    const isStart = searchStart === node;
                    const isGoal = searchGoal === node;
                    return (
                      <div key={node} className={`node-item ${isInPath ? 'active-path' : ''} ${isStart ? 'start-node' : ''} ${isGoal ? 'goal-node' : ''}`}>
                        <Server className="node-icon" />
                        <span className="node-label">{node}</span>
                        {searchResults?.criticality[node] !== undefined && (
                          <span className="node-weight">Risk: {searchResults.criticality[node]}</span>
                        )}
                      </div>
                    );
                  })}
                </div>
              </div>

              {searchResults && (
                <div className="search-results-panel">
                  <h3>Search Profile Results</h3>
                  <div className="results-metrics">
                    <div className="metric">
                      <span className="lbl">Algorithm Selected:</span>
                      <span className="val text-cyan">{searchResults.algorithm}</span>
                    </div>
                    <div className="metric">
                      <span className="lbl">Nodes Expanded:</span>
                      <span className="val text-yellow">{searchResults.expanded_count}</span>
                    </div>
                    <div className="metric">
                      <span className="lbl">Execution Profiling:</span>
                      <span className="val text-green">{searchResults.duration_us} microseconds</span>
                    </div>
                  </div>
                  <div className="path-display">
                    <strong>Trace Path:</strong>
                    <div className="path-breadcrumbs">
                      {searchResults.path ? (
                        searchResults.path.map((n, i) => (
                          <React.Fragment key={n}>
                            <span className="path-node">{n}</span>
                            {i < searchResults.path.length - 1 && <span className="arrow">→</span>}
                          </React.Fragment>
                        ))
                      ) : (
                        <span className="text-red">Unreachable node path connection.</span>
                      )}
                    </div>
                  </div>
                </div>
              )}
            </div>
          )}

          {activeTab === 'csp' && (
            <div className="tab-csp">
              <h2>CO3: CSP Incident Analyst Resource Allocation</h2>
              <p className="description">Schedule analyst incident tasks matching capabilities and capacities without conflicts using backtracking Constraint Satisfaction.</p>
              
              <div className="csp-solver-control">
                <button className="btn-action" onClick={runCsp} disabled={cspRunning}>
                  {cspRunning ? 'Solving Constraints...' : 'Execute Backtracking CSP Scheduler'}
                </button>
              </div>

              <div className="csp-grid">
                <div className="csp-logs-card">
                  <h3>Backtracking Recursion Log Traces</h3>
                  <div className="csp-terminal">
                    {cspSteps.map((step, idx) => (
                      <div key={idx} className={`csp-line ${step.includes('FAILS') ? 'fail' : (step.includes('PASSES') ? 'success' : '')}`}>
                        {step}
                      </div>
                    ))}
                    {cspSteps.length === 0 && <div className="placeholder">Run solver to review step-by-step backtrack validations.</div>}
                  </div>
                </div>

                <div className="csp-solution-card">
                  <h3>Final Allocation Mapping</h3>
                  {cspSolution ? (
                    <table className="solution-table">
                      <thead>
                        <tr>
                          <th>Incident Alert Variable</th>
                          <th>Responder Assignment Domain</th>
                          <th>Tier Capabilities Checked</th>
                        </tr>
                      </thead>
                      <tbody>
                        {Object.entries(cspSolution).map(([inc, ana]) => (
                          <tr key={inc}>
                            <td>{inc}</td>
                            <td className="text-cyan">{ana}</td>
                            <td>
                              <span className="badge-ok">Passed Rules</span>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  ) : (
                    <div className="no-solution">No assignment loaded.</div>
                  )}
                </div>
              </div>
            </div>
          )}

          {activeTab === 'utility' && (
            <div className="tab-utility">
              <h2>CO4: Expected Utility Response Action selection</h2>
              <p className="description">Evaluate expected utility values for containment strategies based on estimated threat confidence weights ($0.0 \to 1.0$).</p>
              
              <div className="utility-slider-row">
                <label>Estimated Threat Probability $P(\text{Intrusion})$: <strong>{(utilityProb * 100).toFixed(0)}%</strong></label>
                <input 
                  type="range" 
                  min="0.0" 
                  max="1.0" 
                  step="0.05" 
                  value={utilityProb} 
                  onChange={e => setUtilityProb(parseFloat(e.target.value))} 
                />
              </div>

              <div className="utility-results-grid">
                {utilityResults.map((res, index) => (
                  <div key={res.action} className={`utility-card ${index === 0 ? 'recommended' : ''}`}>
                    {index === 0 && <span className="rec-badge">Maximum Utility (MEU)</span>}
                    <h3>{res.action}</h3>
                    <div className="utility-math">
                      <div className="math-row">
                        <span>P(Real) * U(Real):</span>
                        <span>{utilityProb.toFixed(2)} * {res.u_real}</span>
                      </div>
                      <div className="math-row">
                        <span>P(False) * U(False):</span>
                        <span>{(1 - utilityProb).toFixed(2)} * {res.u_false}</span>
                      </div>
                      <div className="math-row total">
                        <span>Expected Utility:</span>
                        <span className="text-cyan font-bold">{res.expected_utility}</span>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {activeTab === 'bayesian' && (
            <div className="tab-bayesian">
              <h2>CO5: Bayesian Probabilistic Risk assessment</h2>
              <p className="description">Apply sequential Bayesian updating to estimate breach likelihood based on observed security event indicators.</p>
              
              <div className="bayesian-layout">
                <div className="symptoms-checklist">
                  <h3>Toggle Observed Security Indicators</h3>
                  <div className="check-item" onClick={() => toggleSymptom(1)}>
                    <input type="checkbox" checked={selectedSymptoms.includes(1)} readOnly />
                    <div>
                      <strong>Volumetric Egress Spike (Symptom 1)</strong>
                      <p>P(Spike | Intrusion) = 80% vs P(Spike | ~Intrusion) = 15%</p>
                    </div>
                  </div>
                  <div className="check-item" onClick={() => toggleSymptom(2)}>
                    <input type="checkbox" checked={selectedSymptoms.includes(2)} readOnly />
                    <div>
                      <strong>Failed Login Storm (Symptom 2)</strong>
                      <p>P(Storm | Intrusion) = 90% vs P(Storm | ~Intrusion) = 10%</p>
                    </div>
                  </div>
                  <div className="check-item" onClick={() => toggleSymptom(3)}>
                    <input type="checkbox" checked={selectedSymptoms.includes(3)} readOnly />
                    <div>
                      <strong>Suspicious Temp Binary (Symptom 3)</strong>
                      <p>P(Binary | Intrusion) = 75% vs P(Binary | ~Intrusion) = 5%</p>
                    </div>
                  </div>
                </div>

                <div className="bayesian-calculator-view">
                  <h3>Mathematical Proof Traces (Bayes' Theorem)</h3>
                  <div className="bayesian-steps">
                    <div className="step-card prior">
                      <span>Initial prior probability P(Intrusion):</span>
                      <strong className="text-yellow">5.0%</strong>
                    </div>
                    {bayesianSteps.map((step, idx) => (
                      <div key={idx} className="step-card">
                        <h4>Symptom Check: {step.symptom}</h4>
                        <p className="math">
                          P(I | Alert) = P(Alert | I) * P(I) / P(Alert)<br/>
                          = [{step.cond_intrusion} * {step.prior.toFixed(4)}] / {step.marginal.toFixed(4)}
                        </p>
                        <p className="posterior">Posterior Probability: <strong className="text-cyan">{(step.posterior * 100).toFixed(2)}%</strong></p>
                      </div>
                    ))}
                  </div>

                  <div className="final-verdict-box">
                    <h3>Final Probabilistic Breach Risk</h3>
                    <div className="verdict-percentage">
                      {(bayesianProb * 100).toFixed(2)}%
                    </div>
                    <p className="label">
                      Threat Appraisal Status: &nbsp;
                      <span className={`badge ${bayesianProb > 0.8 ? 'badge-red' : (bayesianProb > 0.4 ? 'badge-yellow' : 'badge-green')}`}>
                        {bayesianProb > 0.8 ? 'CRITICAL' : (bayesianProb > 0.4 ? 'ELEVATED' : 'SAFE')}
                      </span>
                    </p>
                  </div>
                </div>
              </div>
            </div>
          )}

          {activeTab === 'workbench' && (
            <div className="tab-workbench">
              <h2>CO6: Analyst Workbench & Collaborative AI Portal</h2>
              <p className="description">Collaborative human-in-the-loop review queue. Evaluate security events flagged as low-confidence and audit explainability logs.</p>
              
              {actionSuccessMsg && (
                <div className="banner-success">
                  <CheckCircle2 className="icon" /> {actionSuccessMsg}
                </div>
              )}

              <div className="workbench-layout">
                {/* Pending queue */}
                <div className="incidents-queue-list">
                  <h3>Escalation Incident Tickets</h3>
                  <div className="queue-items">
                    {escalations.length === 0 ? (
                      <div className="queue-empty-box">
                        <CheckCircle2 className="icon-large" />
                        <p>All queue categories clear. No items pending human verification.</p>
                        <span>(Tip: Trigger "Data Exfiltration" in Dashboard menu to populate)</span>
                      </div>
                    ) : (
                      escalations.map(inc => (
                        <div key={inc.id} className={`queue-card ${selectedIncident?.id === inc.id ? 'selected' : ''}`} onClick={() => setSelectedIncident(inc)}>
                          <div className="card-top">
                            <strong>{inc.id}</strong>
                            <span className="badge-alert">{inc.confidence}% Conf</span>
                          </div>
                          <p className="type">{inc.type}</p>
                          <p className="target">{inc.target}</p>
                        </div>
                      ))
                    )}
                  </div>
                </div>

                {/* Forensics and Explainability Panel */}
                <div className="forensic-detail-panel">
                  {selectedIncident ? (
                    <div className="forensic-sheet">
                      <div className="sheet-header">
                        <h3>Forensic payload detail: {selectedIncident.id}</h3>
                        <span className="time">{selectedIncident.timestamp}</span>
                      </div>
                      
                      <div className="meta-grid">
                        <div className="meta">
                          <span className="lbl">Target Asset:</span>
                          <span className="val">{selectedIncident.target}</span>
                        </div>
                        <div className="meta">
                          <span className="lbl">Threat Type:</span>
                          <span className="val text-red">{selectedIncident.type}</span>
                        </div>
                        <div className="meta">
                          <span className="lbl">Classification Conf:</span>
                          <span className="val text-yellow">{selectedIncident.confidence}%</span>
                        </div>
                      </div>

                      <div className="payload-dump">
                        <strong>Raw Payload Log stream:</strong>
                        <pre>{selectedIncident.payload}</pre>
                      </div>

                      {/* Explainability trace ledger */}
                      <div className="explainability-audit-card">
                        <h3>HIRA Explainability Trace Ledger</h3>
                        <ul className="explain-list">
                          <li>
                            <strong className="text-magenta">CO1 Rules matching:</strong> Fired Exfiltration-Heuristic rule profile. Confidence threshold check failed (58.4% &lt; 85%), triggering escalation.
                          </li>
                          <li>
                            <strong className="text-cyan">CO2 Compromise Graph trace:</strong> Traversal route parsed: <code>WebServer</code> &rarr; <code>LAN_Router</code> &rarr; <code>DbServer</code>.
                          </li>
                          <li>
                            <strong className="text-yellow">CO3 CSP Resource scheduler:</strong> CSP engine dispatched <code>Analyst_3</code> (Tier-3 responder) to investigate.
                          </li>
                          <li>
                            <strong className="text-green">CO5 Bayesian assessment:</strong> Prior breach probability (5%) updated to posterior P(I|Symptoms) = 58.4% based on egress traffic indicators.
                          </li>
                          <li>
                            <strong className="text-magenta">CO4 utility expected payoff:</strong> Expected Utility calculated for *Escalate to Workbench* (Payoff +85) exceeded *Shutdown* (Payoff -150) or *Do Nothing* (Payoff -350).
                          </li>
                        </ul>
                      </div>

                      <div className="action-row">
                        <button className="btn-approve" onClick={() => executeWorkbenchAction('approve', selectedIncident.id)}>
                          Approve Quarantine
                        </button>
                        <button className="btn-whitelist" onClick={() => executeWorkbenchAction('whitelist', selectedIncident.id)}>
                          Dismiss (False Positive)
                        </button>
                        <button className="btn-override" onClick={() => executeWorkbenchAction('override', selectedIncident.id)}>
                          Override & Shutdown Server
                        </button>
                      </div>
                    </div>
                  ) : (
                    <div className="select-placeholder">
                      <ShieldOff className="icon-huge" />
                      <p>Select a ticket from the escalation queue to inspect forensics payloads and decision trace ledger.</p>
                    </div>
                  )}
                </div>
              </div>
            </div>
          )}

          {activeTab === 'ethics' && (
            <div className="tab-ethics">
              <h2>CO6: Ethics, Bias, and Autonomous Limits</h2>
              <p className="description">Analyze values, safety limits, and ethical trade-offs in automated cyber defense agents.</p>
              
              <div className="ethics-content-grid">
                <div className="ethics-card-large">
                  <h3>1. Mitigation Downtime vs. Breach Protection</h3>
                  <p>
                    Autonomous agents operating at network edge interfaces can cause substantial business disruption when executing blocking actuators. 
                    If HIRA automatically isolates an active production database server, the threat propagation ceases immediately, but legitimate banking transactions, inventory systems, or health applications go offline.
                  </p>
                  <p>
                    <strong>Agent Policy:</strong> Crucial production resources should utilize lower automated thresholds and require collaborative human workbench authentication (Hybrid Loop) before taking assets completely offline.
                  </p>
                </div>

                <div className="ethics-card-large">
                  <h3>2. Heuristics & Prior Probability Biases</h3>
                  <p>
                    Rule matching variables and Bayesian priors are inherently shaped by human experience or training data distributions. 
                    This creates algorithmic biases where legitimate operations (e.g. scheduled database schema backups, high-speed nightly file synchronization) are incorrectly flagged as malicious data exfiltration.
                  </p>
                  <p>
                    <strong>Mitigation strategy:</strong> Maintain regular log audit updates to recalculate prior likelihood models and implement explainable decision ledgers so analysts can identify and whitelist system alerts.
                  </p>
                </div>
              </div>
            </div>
          )}

          {activeTab === 'reports' && (
            <div className="tab-reports">
              <h2>Neutralized Threat Logs & History Reports</h2>
              <p className="description">Audit trail record of simulated autonomous playbooks and human analyst intervention records.</p>
              
              <div className="reports-table-box">
                <table className="reports-table">
                  <thead>
                    <tr>
                      <th>Time Logged</th>
                      <th>Incident Type</th>
                      <th>Target Asset</th>
                      <th>Remediation Action</th>
                      <th>Decision Mode</th>
                    </tr>
                  </thead>
                  <tbody>
                    {history.map((item, index) => (
                      <tr key={index}>
                        <td>{item.time}</td>
                        <td className="text-red">{item.type}</td>
                        <td>{item.target}</td>
                        <td className="text-green">{item.remediation}</td>
                        <td>
                          <span className={`badge ${item.mode === 'AUTO' ? 'badge-green' : (item.mode === 'HYBRID' ? 'badge-cyan' : 'badge-yellow')}`}>
                            {item.mode}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </main>

      </div>
    </div>
    </>
  );
}
