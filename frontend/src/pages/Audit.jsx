import { useEffect, useState } from 'react'
import { Loading, localTrail, post, Table, useApi, useSettings, when } from '../lib.jsx'

export default function Audit() {
  const { isPublic } = useSettings()
  const state = useApi('/api/audit', {})
  const [local, setLocal] = useState(null)
  useEffect(() => {
    if (!isPublic) return
    const entries = localTrail.read()
    post('/api/audit/verify', {}, { entries })
      .then(({ valid }) => setLocal({ valid, entries: valid ? entries : [] }))
      .catch(() => setLocal({ valid: false, entries: [] }))
  }, [isPublic])
  const d = isPublic ? local : state.data
  if (!d) return <Loading state={state} />
  return (
    <>
      <h1>Audit trail</h1>
      {!d.valid ? <div className="note bad">Hash chain is broken. The log was edited outside the application.</div>
        : d.entries.length === 0 ? <div className="note">No decisions recorded yet. Open a case file and record one.</div>
          : (
            <>
              <div className="note good">Hash chain verified: {d.entries.length} decision(s), no tampering detected.</div>
              <Table rows={d.entries} columns={[
                { title: 'Time', render: (e) => when(e.time) },
                { title: 'Case', render: (e) => <code>{e.case_id}</code> },
                { title: 'Decision', render: (e) => e.decision },
                { title: 'Reason', render: (e) => e.reason },
                { title: 'Analyst', render: (e) => e.analyst },
                { title: 'Hash', render: (e) => <code>{e.hash.slice(0, 12)}…</code> },
              ]} />
            </>
          )}
    </>
  )
}
