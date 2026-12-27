import { useState } from 'react'
import Graph from '../Graph.jsx'
import { Badge, inr, Loading, Table, useApi, useSettings } from '../lib.jsx'

const VIEWS = [['flagged', 'Flagged neighbourhood'], ['communities', 'Communities'], ['exposure', 'Risk exposure']]

export default function Network() {
  const { query } = useSettings()
  const [view, setView] = useState('flagged')
  const [minimum, setMinimum] = useState(25000)
  const [community, setCommunity] = useState(0)
  const state = useApi('/api/network', { ...query, view, minimum, community })
  const d = state.data
  return (
    <>
      <h1>Network explorer</h1>
      <div className="tabs">
        {VIEWS.map(([k, name]) => <button key={k} className={k === view ? 'on' : ''} onClick={() => { setView(k); setCommunity(0) }}>{name}</button>)}
      </div>
      {view !== 'exposure' && (
        <div className="player">
          <span>Minimum transfer {inr(minimum)}</span>
          <input type="range" min="0" max="200000" step="5000" value={minimum} onChange={(e) => { setMinimum(Number(e.target.value)); setCommunity(0) }} />
        </div>
      )}
      {!d ? <Loading state={state} /> : view === 'exposure' ? (
        <>
          <p>Accounts not rated HIGH that sit closest downstream of HIGH-risk money (personalised PageRank). Exposure is a lead, not a score against them.</p>
          <Table rows={d.exposure} columns={[
            { title: 'Account', render: (r) => r.account },
            { title: 'Exposure', render: (r) => r.exposure.toFixed(3) },
            { title: 'Own risk', render: (r) => <Badge level={r.level} /> },
          ]} />
        </>
      ) : (
        <>
          {view === 'communities' && d.communities.length > 0 && (
            <select value={community} onChange={(e) => setCommunity(Number(e.target.value))}>
              {d.communities.map((c, i) => <option key={i} value={i}>Community {i + 1}: {c.accounts} accounts, {c.flagged} flagged</option>)}
            </select>
          )}
          {d.edges.length === 0 ? <div className="note">No transfers to show at this minimum.</div> : (
            <div className="card">
              {d.total > d.edges.length && <p className="muted">Showing the {d.edges.length} largest of {d.total} transfers.</p>}
              <Graph nodes={d.nodes} edges={d.edges} height={620} />
            </div>
          )}
        </>
      )}
    </>
  )
}
