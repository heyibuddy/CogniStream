import React, { useEffect, useMemo, useState } from 'react'
import { Activity, Brain, Clock3, GitBranch, RefreshCw, Zap, ArrowUpRight, Search } from 'lucide-react'
import { ResponsiveContainer, AreaChart, Area, CartesianGrid, XAxis, YAxis, Tooltip, BarChart, Bar } from 'recharts'

const fmt = n => Number(n || 0).toLocaleString('en-IN')
const mins = n => `${Math.round(Number(n || 0) / 60 * 10) / 10}h`

function Metric({ icon: Icon, label, value, note }) {
  return <div className="metric"><div className="metric-top"><span>{label}</span><Icon size={18}/></div><div className="metric-value">{value}</div><div className="metric-note">{note}</div></div>
}

export default function App() {
  const [summary, setSummary] = useState(null)
  const [series, setSeries] = useState([])
  const [developers, setDevelopers] = useState([])
  const [events, setEvents] = useState([])
  const [days, setDays] = useState(14)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [query, setQuery] = useState('')

  async function load() {
    setLoading(true); setError('')
    try {
      const [s, t, d, e] = await Promise.all([
        fetch('/api/summary').then(r => { if (!r.ok) throw new Error('API unavailable'); return r.json() }),
        fetch(`/api/timeseries?days=${days}`).then(r => r.json()),
        fetch('/api/developers').then(r => r.json()),
        fetch('/api/events?limit=40').then(r => r.json())
      ])
      setSummary(s); setSeries(t); setDevelopers(d); setEvents(e)
    } catch (err) { setError('Could not connect to the API. Start the backend or run docker compose up.'); }
    finally { setLoading(false) }
  }
  useEffect(() => { load() }, [days])
  async function refresh() {
    await fetch('/api/refresh', { method: 'POST' })
    load()
  }
  const filtered = useMemo(() => developers.filter(d => d.developer_name.toLowerCase().includes(query.toLowerCase())), [developers, query])

  return <div className="shell">
    <aside className="sidebar">
      <div className="brand"><div className="brand-icon"><Activity size={22}/></div><div><b>CogniStream</b><small>ENGINEERING INTELLIGENCE</small></div></div>
      <div className="nav-label">WORKSPACE</div>
      <div className="nav-item active"><Activity size={17}/> Overview</div>
      <div className="nav-item"><Brain size={17}/> Flow-state analytics</div>
      <div className="nav-item"><GitBranch size={17}/> Developer activity</div>
      <div className="sidebar-bottom"><div className="status-dot"/> Demo environment <span>●</span></div>
    </aside>
    <main className="main">
      <header className="topbar"><div><div className="eyebrow">ENGINEERING ANALYTICS / OVERVIEW</div><h1>Developer flow & cognitive load</h1><p>Understand focus patterns, interruptions, and workflow friction.</p></div>
        <div className="actions"><select value={days} onChange={e => setDays(Number(e.target.value))}><option value="7">Last 7 days</option><option value="14">Last 14 days</option><option value="30">Last 30 days</option></select><button onClick={refresh}><RefreshCw size={15}/> Refresh data</button></div>
      </header>
      {error && <div className="alert">{error}</div>}
      {loading && <div className="loading">Loading CogniStream analytics…</div>}
      {summary && <>
        <div className="section-heading"><div><h2>Workspace pulse</h2><p>Aggregated activity across the demo engineering team</p></div><span className="live-pill"><i/> DATA CONNECTED</span></div>
        <section className="metrics">
          <Metric icon={Clock3} label="Focus time" value={mins(summary.focus_minutes)} note="Qualifying uninterrupted coding blocks"/>
          <Metric icon={Zap} label="Focus ratio" value={`${summary.focus_ratio}%`} note="Focus minutes / observed activity"/>
          <Metric icon={GitBranch} label="Context switches" value={fmt(summary.context_switches)} note="Application changes between events"/>
          <Metric icon={Brain} label="Interruptions" value={fmt(summary.interruptions)} note="Messages, meetings, reviews & updates"/>
        </section>
        <section className="charts">
          <div className="panel wide"><div className="panel-head"><div><h3>Focus & interruption trend</h3><p>Daily event volume and interruptions</p></div><span className="legend"><i/> Interruptions</span></div>
            <div className="chart"><ResponsiveContainer width="100%" height="100%"><AreaChart data={series}><defs><linearGradient id="focusFill" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#6c7cff" stopOpacity={0.35}/><stop offset="100%" stopColor="#6c7cff" stopOpacity={0}/></linearGradient></defs><CartesianGrid stroke="#202b40" vertical={false}/><XAxis dataKey="event_date" tick={{fill:'#8491a8',fontSize:11}} tickFormatter={v=>v.slice(5)}/><YAxis tick={{fill:'#8491a8',fontSize:11}}/><Tooltip contentStyle={{background:'#111a2b',border:'1px solid #283650',borderRadius:10,color:'#fff'}}/><Area type="monotone" dataKey="coding_events" name="Coding events" stroke="#7888ff" fill="url(#focusFill)" strokeWidth={2}/><Area type="monotone" dataKey="interruptions" name="Interruptions" stroke="#f6a65b" fill="none" strokeWidth={2}/></AreaChart></ResponsiveContainer></div>
          </div>
          <div className="panel"><div className="panel-head"><div><h3>Activity mix</h3><p>Observed event totals</p></div></div><div className="mix-list"><div><span><i className="blue"/> Coding events</span><b>{fmt(summary.coding_events)}</b></div><div><span><i className="orange"/> Interruptions</span><b>{fmt(summary.interruptions)}</b></div><div><span><i className="purple"/> Total events</span><b>{fmt(summary.total_events)}</b></div><div><span><i className="green"/> Active developers</span><b>{fmt(summary.active_developers)}</b></div></div><div className="mix-foot">Metrics are workflow proxies, not direct cognitive measurements.</div></div>
        </section>
        <section className="panel table-panel"><div className="panel-head"><div><h3>Developer focus overview</h3><p>Compare activity patterns across contributors</p></div><div className="search"><Search size={15}/><input value={query} onChange={e=>setQuery(e.target.value)} placeholder="Search developer"/></div></div>
          <div className="table-wrap"><table><thead><tr><th>DEVELOPER</th><th>FOCUS TIME</th><th>FOCUS RATIO</th><th>CONTEXT SWITCHES</th><th>INTERRUPTIONS</th><th>EVENTS</th></tr></thead><tbody>{filtered.map(d=><tr key={d.developer_id}><td><div className="person"><span>{d.developer_name.split(' ').map(x=>x[0]).join('').slice(0,2)}</span><b>{d.developer_name}</b></div></td><td>{mins(d.focus_minutes)}</td><td><div className="progress"><i style={{width:`${Math.min(100,d.focus_ratio)}%`}}/></div><small>{d.focus_ratio}%</small></td><td>{fmt(d.context_switches)}</td><td>{fmt(d.interruptions)}</td><td>{fmt(d.events)}</td></tr>)}</tbody></table></div>
        </section>
        <section className="panel table-panel"><div className="panel-head"><div><h3>Recent activity stream</h3><p>Latest normalized developer events</p></div><span className="muted">LATEST 40 EVENTS</span></div>
          <div className="table-wrap"><table><thead><tr><th>DEVELOPER</th><th>EVENT</th><th>SOURCE</th><th>REPOSITORY</th><th>TIME</th></tr></thead><tbody>{events.slice(0,12).map(e=><tr key={e.event_id}><td>{e.developer_name}</td><td><span className={`tag ${e.is_coding?'coding':'interrupt'}`}>{e.event_type.replaceAll('_',' ')}</span></td><td>{e.source}</td><td>{e.repository}</td><td>{new Date(e.event_time).toLocaleString()}</td></tr>)}</tbody></table></div>
        </section>
      </>}
      <footer>COGNISTREAM · SYNTHETIC DEMO DATA · BUILT FOR ENGINEERING ANALYTICS <span><ArrowUpRight size={13}/> API-powered dashboard</span></footer>
    </main>
  </div>
}
