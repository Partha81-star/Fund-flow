import { createContext, useContext, useEffect, useState } from 'react'

export const Settings = createContext(null)
export const useSettings = () => useContext(Settings)

/** Public demo only: this visitor's decision log lives in their own browser. */
export const localTrail = {
  read: () => {
    try {
      return JSON.parse(localStorage.getItem('fundflow-audit')) || []
    } catch {
      return []
    }
  },
  add: (entry) => localStorage.setItem('fundflow-audit', JSON.stringify([...localTrail.read(), entry])),
  latest: (caseId) => localTrail.read().filter((e) => e.case_id === caseId).pop() || null,
}

export const inr = (v) => '₹' + Math.round(v).toLocaleString('en-IN')
export const when = (iso) =>
  new Date(iso).toLocaleString('en-IN', { day: '2-digit', month: 'short', hour: '2-digit', minute: '2-digit', hour12: false })

export async function request(path, params = {}, options) {
  const query = new URLSearchParams(params).toString()
  const response = await fetch(`${path}${query ? '?' + query : ''}`, options)
  const body = await response.json().catch(() => ({}))
  if (!response.ok) {
    const error = new Error(typeof body.detail === 'string' ? body.detail : `Request failed (${response.status})`)
    error.status = response.status
    throw error
  }
  return body
}

export const post = (path, params, data) =>
  request(path, params, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data) })

/** Fetch JSON and refetch when the path or parameters change. Stale replies are ignored. */
export function useApi(path, params, version = 0) {
  const [state, setState] = useState({ data: null, error: '', key: '' })
  const key = path + JSON.stringify(params)
  useEffect(() => {
    let live = true
    if (!path) return undefined
    request(path, params)
      .then((data) => live && setState({ data, error: '', key }))
      .catch((e) => live && setState({ data: null, error: e.message, key }))
    return () => { live = false }
  }, [key, version])
  // Data from a previous request is never shown under new parameters.
  return state.key === key ? state : { data: null, error: '' }
}

export function Loading({ state }) {
  if (state.error) return <div className="note bad">{state.error}</div>
  return <div className="spinner" aria-label="Loading" />
}

export const Badge = ({ level }) => <span className={`badge ${level}`}>{level}</span>

export const Stat = ({ label, value }) => (
  <div className="card stat"><span>{label}</span><strong>{value}</strong></div>
)

export function Table({ columns, rows, onRow }) {
  return (
    <div className="table">
      <table>
        <thead><tr>{columns.map((c) => <th key={c.title}>{c.title}</th>)}</tr></thead>
        <tbody>
          {rows.map((row, i) => (
            <tr key={i} onClick={onRow && (() => onRow(row))} className={onRow ? 'click' : ''}>
              {columns.map((c) => <td key={c.title}>{c.render(row)}</td>)}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

export const transferColumns = [
  { title: 'Time', render: (r) => when(r.time) },
  { title: 'From', render: (r) => r.sender },
  { title: 'To', render: (r) => r.receiver },
  { title: 'Amount', render: (r) => inr(r.amount) },
  { title: 'Channel', render: (r) => r.channel },
  { title: 'Transfer ID', render: (r) => <code>{r.txn_id}</code> },
]
