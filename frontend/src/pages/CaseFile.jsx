import { useEffect, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import Graph from '../Graph.jsx'
import { Badge, inr, Loading, localTrail, post, request, Stat, Table, transferColumns, useApi, useSettings, when } from '../lib.jsx'

const TABS = ['Replay the money', 'Recovery plan', 'Evidence', 'Decision & report']

export default function CaseFile() {
  const { query } = useSettings()
  const { caseId } = useParams()
  const navigate = useNavigate()
  const list = useApi('/api/overview', query)
  const [tab, setTab] = useState(TABS[0])
  if (!list.data) return <Loading state={list} />
  const cases = list.data.cases
  if (!cases.length) return <><h1>Case file</h1><div className="note">There are no cases to investigate.</div></>
  const id = cases.some((c) => c.case_id === caseId) ? caseId : cases[0].case_id
  return (
    <>
      <h1>Case file</h1>
      <select className="wide" value={id} onChange={(e) => navigate(`/case/${e.target.value}`)}>
        {cases.map((c) => (
          <option key={c.case_id} value={c.case_id}>
            #{c.rank} · {c.case_id} · {c.level} {c.score.toFixed(2)} · {c.accounts} account(s)
          </option>
        ))}
      </select>
      <div className="tabs">
        {TABS.map((t) => <button key={t} className={t === tab ? 'on' : ''} onClick={() => setTab(t)}>{t}</button>)}
      </div>
      <Case key={id + JSON.stringify(query)} id={id} tab={tab} />
    </>
  )
}

function Case({ id, tab }) {
  const { query } = useSettings()
  const [version, setVersion] = useState(0)
  const [loaded, setLoaded] = useState(null)
  const [error, setError] = useState('')
  useEffect(() => {
    let live = true
    request(`/api/cases/${id}`, query)
      .then((d) => live && setLoaded(d))
      .catch((e) => live && setError(e.message))
    return () => { live = false }
  }, [version])
  if (!loaded) return <Loading state={{ error }} />
  return (
    <>
      <p><Badge level={loaded.level} /> <strong>{loaded.signals.join(', ')}</strong></p>
      {tab === TABS[0] && <Replay data={loaded} />}
      {tab === TABS[1] && <Recovery data={loaded} />}
      {tab === TABS[2] && <Evidence data={loaded} />}
      {tab === TABS[3] && <Decide data={loaded} onSaved={() => setVersion((v) => v + 1)} />}
    </>
  )
}

function Replay({ data }) {
  const total = data.transfers.length
  const [step, setStep] = useState(total)
  const [playing, setPlaying] = useState(false)
  useEffect(() => {
    if (!playing) return undefined
    if (step >= total) { setPlaying(false); return undefined }
    const timer = setTimeout(() => setStep(step + 1), 900)
    return () => clearTimeout(timer)
  }, [playing, step, total])
  const last = data.transfers[step - 1]
  return (
    <div className="card">
      <div className="player">
        <button onClick={() => { if (!playing && step >= total) setStep(1); setPlaying(!playing) }}>{playing ? 'Pause' : '▶ Play'}</button>
        <input type="range" min="1" max={total} value={step} onChange={(e) => { setPlaying(false); setStep(Number(e.target.value)) }} />
        <span>{step} / {total}</span>
      </div>
      <Graph nodes={data.graph.nodes} edges={data.graph.edges} step={step} />
      <p className="muted">{when(last.time)} · {last.sender} → {last.receiver} · {inr(last.amount)}</p>
    </div>
  )
}

function Recovery({ data }) {
  const { query } = useSettings()
  const [txn, setTxn] = useState(data.source)
  const state = useApi(`/api/cases/${data.case_id}/hold`, { ...query, txn })
  const d = state.data
  return (
    <>
      <p>Pick the victim's payment. The engine follows that money forward for 24 hours and shows <strong>how much to hold in each account</strong>, so genuine balances stay usable.</p>
      <select className="wide" value={txn} onChange={(e) => setTxn(e.target.value)}>
        {data.transfers.map((t) => <option key={t.txn_id} value={t.txn_id}>{t.txn_id} · {t.sender} → {t.receiver} · {inr(t.amount)}</option>)}
      </select>
      {!d ? <Loading state={state} /> : (
        <>
          <div className="grid three">
            <Stat label="Disputed amount" value={inr(d.amount)} />
            <Stat label={`Still traceable here (${Math.round((d.held / d.amount) * 100)}%)`} value={inr(d.held)} />
            <Stat label="Left this institution" value={inr(d.left)} />
          </div>
          {d.plan.length > 0 && <Table rows={d.plan} columns={[
            { title: 'Account', render: (p) => p.account },
            { title: 'Hold only', render: (p) => <strong>{inr(p.hold)}</strong> },
            { title: 'Account risk', render: (p) => <Badge level={p.level} /> },
          ]} />}
          {d.external.map((x) => <div className="note warn" key={x.account}>Blind spot: {inr(x.amount)} went to {x.account}. Request context from that institution.</div>)}
          <details>
            <summary>Traced trail ({d.trail.length} hops)</summary>
            <Table rows={d.trail} columns={[{ title: 'Hop', render: (r) => r.hop }, ...transferColumns, { title: 'Traced', render: (r) => inr(r.traced) }]} />
          </details>
          <p className="muted">Assumes received money is spent first. A hold is a recommendation for an authorised officer.</p>
        </>
      )}
    </>
  )
}

function Evidence({ data }) {
  return data.accounts.map((a) => (
    <details key={a.id} open={data.accounts.length === 1}>
      <summary>{a.id} · {a.score.toFixed(2)} <Badge level={a.level} /></summary>
      {a.signals.map((s) => (
        <div key={s.name}>
          <h3>{s.name} <small>+{s.weight.toFixed(2)}</small></h3>
          <Table rows={s.transfers} columns={transferColumns} />
        </div>
      ))}
    </details>
  ))
}

function Decide({ data, onSaved }) {
  const { query, analyst, isPublic } = useSettings()
  const latest = isPublic ? localTrail.latest(data.case_id) : data.decision
  const [decision, setDecision] = useState('Escalate')
  const [reason, setReason] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  const save = async (event) => {
    event.preventDefault()
    setBusy(true)
    setError('')
    try {
      const previous = isPublic ? localTrail.read().at(-1)?.hash : undefined
      const entry = await post(`/api/cases/${data.case_id}/decision`, query, { decision, reason, analyst, previous })
      if (isPublic) localTrail.add(entry)
      setReason('')
      onSaved()
    } catch (e) {
      setError(e.message)
    }
    setBusy(false)
  }

  const download = async () => {
    try {
      const report = await request(`/api/cases/${data.case_id}/report`, query)
      if (isPublic) report.analyst_decision = latest
      const url = URL.createObjectURL(new Blob([JSON.stringify(report, null, 2)], { type: 'application/json' }))
      const link = document.createElement('a')
      link.href = url
      link.download = `${data.case_id}.json`
      link.click()
      URL.revokeObjectURL(url)
    } catch (e) {
      setError(e.message)
    }
  }

  return (
    <div className="card">
      {latest && <div className="note">Latest decision: <strong>{latest.decision}</strong> by {latest.analyst}</div>}
      <form onSubmit={save}>
        <div className="radios">
          {['Escalate', 'Dismiss', 'Request context'].map((d) => (
            <label key={d} className="check"><input type="radio" checked={decision === d} onChange={() => setDecision(d)} />{d}</label>
          ))}
        </div>
        <textarea rows="3" maxLength="1000" placeholder="Reason (required to dismiss)" value={reason} onChange={(e) => setReason(e.target.value)} />
        {error && <div className="note bad">{error}</div>}
        <button disabled={busy}>Record decision</button>{' '}
        <button type="button" className="secondary" onClick={download}>Download draft case report</button>
      </form>
    </div>
  )
}
