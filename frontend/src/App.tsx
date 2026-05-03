import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { 
  Send, 
  Activity, 
  DollarSign, 
  Clock, 
  Cpu, 
  Layers,
  History,
  TrendingUp
} from 'lucide-react';
import { 
  XAxis, 
  YAxis, 
  Tooltip, 
  ResponsiveContainer,
  AreaChart,
  Area
} from 'recharts';
import { motion, AnimatePresence } from 'framer-motion';

const API_BASE = "http://localhost:8000";

interface LogEntry {
  id: number;
  query: string;
  response: string;
  model_used: string;
  complexity: string;
  latency: number;
  tokens: number;
  cost: number;
  timestamp: string;
}

interface Metric {
  model_name: string;
  total_calls: number;
  avg_latency: number;
  total_cost: number;
}

function App() {
  const [query, setQuery] = useState('');
  const [logs, setLogs] = useState<LogEntry[]>([]);
  const [metrics, setMetrics] = useState<Metric[]>([]);
  const [loading, setLoading] = useState(false);
  const [activeLog, setActiveLog] = useState<LogEntry | null>(null);
  const [streamingText, setStreamingText] = useState('');

  const fetchData = async () => {
    try {
      const [logsRes, metricsRes] = await Promise.all([
        axios.get(`${API_BASE}/logs`),
        axios.get(`${API_BASE}/metrics`)
      ]);
      setLogs(logsRes.data);
      setMetrics(metricsRes.data);
    } catch (error) {
      console.error("Error fetching data:", error);
    }
  };

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 5000);
    return () => clearInterval(interval);
  }, []);

  const handleRoute = async () => {
    if (!query.trim()) return;
    setLoading(true);
    setStreamingText('');
    setActiveLog(null);
    
    try {
      const response = await fetch(`${API_BASE}/route`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query })
      });

      if (!response.body) return;
      
      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let accumulatedResponse = '';

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;
        
        const chunk = decoder.decode(value, { stream: true });
        accumulatedResponse += chunk;
        setStreamingText(accumulatedResponse);
      }
      
      setQuery('');
      setTimeout(fetchData, 1000); // Wait for DB sync
    } catch (error) {
      alert("Error routing query. Please check your connections.");
    } finally {
      setLoading(false);
    }
  };

  const totalCost = metrics.reduce((acc, m) => acc + m.total_cost, 0);
  const avgLatency = metrics.length > 0 
    ? metrics.reduce((acc, m) => acc + m.avg_latency, 0) / metrics.length 
    : 0;
  const totalCalls = metrics.reduce((acc, m) => acc + m.total_calls, 0);

  return (
    <div className="app-container">
      <header>
        <div className="logo">
          <Layers size={32} />
          <span>SmartRouter AI</span>
        </div>
        <div className="log-meta">
          <span>Status: <span style={{color: '#22d3ee'}}>Operational</span></span>
        </div>
      </header>

      <div className="stats-grid">
        <div className="glass-card">
          <div className="metrics-label"><Cpu size={16} /> Total Queries</div>
          <div className="metrics-value">{totalCalls}</div>
        </div>
        <div className="glass-card">
          <div className="metrics-label"><Clock size={16} /> Avg Latency</div>
          <div className="metrics-value">{avgLatency.toFixed(2)}s</div>
        </div>
        <div className="glass-card">
          <div className="metrics-label"><DollarSign size={16} /> Total Cost</div>
          <div className="metrics-value">${totalCost.toFixed(5)}</div>
        </div>
        <div className="glass-card">
          <div className="metrics-label"><Activity size={16} /> Efficiency</div>
          <div className="metrics-value">98.4%</div>
        </div>
      </div>

      <div className="grid">
        <div className="glass-card input-section">
          <h3 style={{marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: '0.5rem'}}>
            <Send size={18} /> Route New Query
          </h3>
          <div className="input-group">
            <textarea 
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Enter your prompt here..."
            />
            <button onClick={handleRoute} disabled={loading || !query.trim()}>
              {loading ? <div className="loader"></div> : <><Send size={18} /> Route Query</>}
            </button>
          </div>
        </div>

        <div className="glass-card">
          <h3 style={{marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: '0.5rem'}}>
            <TrendingUp size={18} /> Latency Trend
          </h3>
          <div style={{width: '100%', height: '200px'}}>
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={logs.slice(0, 10).reverse()}>
                <defs>
                  <linearGradient id="colorLatency" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#6366f1" stopOpacity={0.3}/>
                    <stop offset="95%" stopColor="#6366f1" stopOpacity={0}/>
                  </linearGradient>
                </defs>
                <XAxis dataKey="id" hide />
                <Tooltip 
                  contentStyle={{background: '#111827', border: '1px solid #374151', borderRadius: '8px'}}
                  itemStyle={{color: '#fff'}}
                />
                <Area type="monotone" dataKey="latency" stroke="#6366f1" fillOpacity={1} fill="url(#colorLatency)" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      <div className="grid">
        <div className="glass-card">
          <h3 style={{marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: '0.5rem'}}>
            <History size={18} /> Routing Logs
          </h3>
          <div style={{maxHeight: '400px', overflowY: 'auto'}}>
            <AnimatePresence>
              {logs.map((log) => (
                <motion.div 
                  key={log.id} 
                  className="log-item"
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  onClick={() => { setActiveLog(log); setStreamingText(''); }}
                  style={{cursor: 'pointer', background: (activeLog?.id === log.id && !streamingText) ? 'rgba(255,255,255,0.05)' : 'transparent'}}
                >
                  <div className="log-header">
                    <span className="log-query">{log.query}</span>
                    <span className={`badge badge-${log.complexity.toLowerCase()}`}>{log.complexity}</span>
                  </div>
                  <div className="log-meta">
                    <span><Cpu size={12} /> {log.model_used}</span>
                    <span><Clock size={12} /> {log.latency.toFixed(2)}s</span>
                  </div>
                </motion.div>
              ))}
            </AnimatePresence>
          </div>
        </div>

        <div className="glass-card">
          <h3 style={{marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: '0.5rem'}}>
            <Activity size={18} /> Live Output
          </h3>
          <div style={{fontSize: '0.9rem', color: '#cbd5e1', lineHeight: '1.6'}}>
            {loading || streamingText ? (
              <div>
                <div style={{color: '#94a3b8', marginBottom: '0.5rem'}}>Streaming active route...</div>
                <div style={{background: 'rgba(0,0,0,0.2)', padding: '1rem', borderRadius: '0.5rem', whiteSpace: 'pre-wrap'}}>
                  {streamingText}
                  <motion.span 
                    animate={{ opacity: [0, 1, 0] }}
                    transition={{ repeat: Infinity, duration: 0.8 }}
                    style={{ borderLeft: '2px solid var(--primary)', marginLeft: '2px' }}
                  />
                </div>
              </div>
            ) : activeLog ? (
              <div>
                <div style={{color: '#94a3b8', marginBottom: '0.5rem'}}>Model: {activeLog.model_used}</div>
                <div style={{background: 'rgba(0,0,0,0.2)', padding: '1rem', borderRadius: '0.5rem', whiteSpace: 'pre-wrap'}}>
                  {activeLog.response}
                </div>
              </div>
            ) : (
              <div style={{textAlign: 'center', marginTop: '4rem', color: '#64748b'}}>
                Select a log or send a query to see output
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;
