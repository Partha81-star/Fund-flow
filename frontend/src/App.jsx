import { useState } from 'react'
import { NavLink, Route, Routes, useNavigate } from 'react-router-dom'
import { request, Settings, useApi } from './lib.jsx'
import Overview from './pages/Overview.jsx'
import CaseFile from './pages/CaseFile.jsx'
import Network from './pages/Network.jsx'
import Evaluation from './pages/Evaluation.jsx'
import Assistant from './pages/Assistant.jsx'
import Audit from './pages/Audit.jsx'

const PAGES = [
  ['/', 'Overview'], ['/case', 'Case file'], ['/network', 'Network explorer'],
  ['/evaluation', 'Evaluation'], ['/assistant', 'Assistant'], ['/audit', 'Audit trail'],
]

export default function App() {
  const [ds, setDs] = useState('demo')
  const [threshold, setThreshold] = useState(50000)
  const [draft, setDraft] = useState('50000')
  const [mask, setMask] = useState(false)
  const [analyst, setAnalyst] = useState('analyst')
  const [upload, setUpload] = useState({ busy: false, error: '' })
  const [chat, setChat] = useState([])
  const navigate = useNavigate()
  const isPublic = useApi('/api/config', {}).data?.public ?? false

  const applyThreshold = () => {
    const value = Math.min(1000000, Math.max(10000, Math.round(Number(draft) || 50000)))
    setDraft(String(value))
    setThreshold(value)
  }

  const load = async (event) => {
    const file = event.target.files[0]
    event.target.value = ''
    if (!file) return
    setUpload({ busy: true, error: '' })
    try {
      const form = new FormData()
      form.append('file', file)
      const result = await request('/api/upload', {}, { method: 'POST', body: form })
      setDs(result.ds)
      setChat([])
      setUpload({ busy: false, error: '' })
      navigate('/')
    } catch (e) {
      setUpload({ busy: false, error: e.message })
    }
  }

  return (
    <Settings.Provider value={{ query: { ds, threshold, mask }, analyst, chat, setChat, isPublic }}>
      <aside>
        <div className="brand">
          <svg width="34" height="34" viewBox="0 0 40 40">
            <path d="M8 30L20 10L32 28" stroke="#94a3b8" strokeWidth="2" fill="none" />
            <circle cx="8" cy="30" r="6" fill="#3b82f6" /><circle cx="20" cy="10" r="6" fill="#f59e0b" />
            <circle cx="32" cy="28" r="6" fill="#ef4444" />
          </svg>
          Fund Flow
        </div>
        <nav>{PAGES.map(([to, name]) => <NavLink key={to} to={to} end={to === '/'}>{name}</NavLink>)}</nav>
        <div className="settings">
          {isPublic ? (
            <small>Public demo on synthetic data. Decisions stay in your browser. CSV upload works when run locally.</small>
          ) : (<>
          <label className="file">
            {upload.busy ? 'Analysing…' : 'Upload transfers (CSV)'}
            <input type="file" accept=".csv" onChange={load} disabled={upload.busy} />
          </label>
          <small>txn_id, timestamp, sender, receiver, amount, channel</small>
          </>)}
          {upload.error && <div className="note bad">{upload.error}</div>}
          {ds !== 'demo' && <button className="ghost" onClick={() => { setDs('demo'); setChat([]) }}>Back to demo data</button>}
          <label>Structuring threshold (₹)
            <input type="number" step="5000" value={draft} onChange={(e) => setDraft(e.target.value)}
              onBlur={applyThreshold} onKeyDown={(e) => e.key === 'Enter' && applyThreshold()} />
          </label>
          <label className="check"><input type="checkbox" checked={mask} onChange={(e) => setMask(e.target.checked)} />Mask account IDs</label>
          <label>Analyst name<input value={analyst} maxLength="80" onChange={(e) => setAnalyst(e.target.value)} /></label>
        </div>
      </aside>
      <main>
        <Routes>
          <Route path="/" element={<Overview />} />
          <Route path="/case" element={<CaseFile />} />
          <Route path="/case/:caseId" element={<CaseFile />} />
          <Route path="/network" element={<Network />} />
          <Route path="/evaluation" element={<Evaluation />} />
          <Route path="/assistant" element={<Assistant />} />
          <Route path="/audit" element={<Audit />} />
        </Routes>
      </main>
    </Settings.Provider>
  )
}
