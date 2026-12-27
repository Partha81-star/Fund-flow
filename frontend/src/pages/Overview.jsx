import { useNavigate } from 'react-router-dom'
import { Badge, inr, Loading, Stat, Table, useApi, useSettings } from '../lib.jsx'

export default function Overview() {
  const { query } = useSettings()
  const navigate = useNavigate()
  const state = useApi('/api/overview', query)
  const d = state.data
  if (!d) return <Loading state={state} />
  const top = Math.max(1, ...d.signals.map((s) => s.count))
  return (
    <>
      <h1>Network risk overview</h1>
      <p className="muted">Find the mule network behind a transfer, not just the odd transfer. Source: {d.source}, {d.accounts.toLocaleString('en-IN')} accounts.</p>
      <div className="grid four">
        <Stat label="Transfers analysed" value={d.transfers.toLocaleString('en-IN')} />
        <Stat label="High-risk accounts" value={d.high} />
        <Stat label="Open cases" value={d.cases.length} />
        <Stat label="Value in case evidence" value={inr(d.value)} />
      </div>
      <div className="grid split">
        <section>
          <h2>Review queue</h2>
          {d.cases.length === 0 ? <div className="note">No account reached the review threshold.</div> : (
            <Table rows={d.cases} onRow={(c) => navigate(`/case/${c.case_id}`)} columns={[
              { title: '#', render: (c) => c.rank },
              { title: 'Case', render: (c) => <code>{c.case_id}</code> },
              { title: 'Risk', render: (c) => <Badge level={c.level} /> },
              { title: 'Score', render: (c) => c.score.toFixed(2) },
              { title: 'Accounts', render: (c) => c.accounts },
              { title: 'Evidence value', render: (c) => inr(c.value) },
              { title: 'Signals', render: (c) => c.signals.join(', ') },
            ]} />
          )}
        </section>
        <section>
          <h2>Signals firing</h2>
          <div className="card">
            {d.signals.map((s) => (
              <div className="bar" key={s.name}>
                <span>{s.name}</span><div><i style={{ width: `${(s.count / top) * 100}%` }} /></div><b>{s.count}</b>
              </div>
            ))}
          </div>
          {d.suppressed > 0 && <div className="note">{d.suppressed} payroll-like burst(s) recognised as legitimate and not flagged for velocity.</div>}
        </section>
      </div>
    </>
  )
}
