import { useState } from 'react'
import { Loading, Table, useApi, useSettings } from '../lib.jsx'

export default function Evaluation() {
  const { query } = useSettings()
  const [days, setDays] = useState(30)
  const [budget, setBudget] = useState(20)
  const state = useApi('/api/evaluation', { ds: query.ds, days, budget })
  const d = state.data
  return (
    <>
      <h1>Does the graph approach help?</h1>
      <p>Three ways of choosing which accounts an analyst reviews, on the same review budget, measured on a later held-out period.</p>
      <div className="grid two">
        <label>Held-out period: {days} days<input type="range" min="14" max="45" value={days} onChange={(e) => setDays(Number(e.target.value))} /></label>
        <label>Review budget: {budget} accounts<input type="range" min="10" max="60" value={budget} onChange={(e) => setBudget(Number(e.target.value))} /></label>
      </div>
      {!d ? <Loading state={state} /> : d.reason ? <div className="note">{d.reason}</div> : (
        <>
          <div className="card">
            {d.rows.map((r) => (
              <div className="bar" key={r.Approach}>
                <span>{r.Approach}</span>
                <div><i style={{ width: `${r.Precision * 100}%` }} /></div>
                <b>{Math.round(r.Precision * 100)}%</b>
              </div>
            ))}
            <p className="muted">Share of reviewed accounts that were true cases.</p>
          </div>
          <Table rows={d.rows} columns={[
            { title: 'Approach', render: (r) => r.Approach },
            { title: 'Reviewed', render: (r) => r.Reviewed },
            { title: 'True cases found', render: (r) => r['True cases found'] },
            { title: 'False escalations', render: (r) => r['False escalations'] },
            { title: 'Recall', render: (r) => `${Math.round(r.Recall * 100)}%` },
          ]} />
          <div className="note warn">{d.positives} labelled accounts were active in the period. On synthetic data this is a simulation: we injected the patterns the signals look for, so it is not evidence of real-world accuracy.</div>
        </>
      )}
    </>
  )
}
