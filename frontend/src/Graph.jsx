import { useEffect, useRef } from 'react'
import cytoscape from 'cytoscape'

const COLORS = { HIGH: '#dc2626', MEDIUM: '#d97706', LOW: '#64748b', EXTERNAL: '#111827' }

/** Money-flow graph. `step` shows only the first N transfers without moving any account. */
export default function Graph({ nodes, edges, step = edges.length, height = 460 }) {
  const box = useRef(null)
  const cy = useRef(null)

  useEffect(() => {
    const labels = nodes.length <= 60
    cy.current = cytoscape({
      container: box.current,
      elements: [
        ...nodes.map((n) => ({ data: { id: n.id, level: n.level } })),
        ...edges.map((e) => ({ data: { ...e } })),
      ],
      style: [
        { selector: 'node', style: { 'background-color': (n) => COLORS[n.data('level')], width: 22, height: 22,
          label: labels ? 'data(id)' : '', 'font-size': 10, color: '#475569', 'text-margin-y': -6 } },
        { selector: 'node[level = "EXTERNAL"]', style: { shape: 'diamond' } },
        { selector: 'edge', style: { width: 1.4, 'line-color': '#94a3b8', 'target-arrow-color': '#94a3b8',
          'target-arrow-shape': 'triangle', 'curve-style': 'bezier' } },
        { selector: '.latest', style: { width: 3.5, 'line-color': '#1d4ed8', 'target-arrow-color': '#1d4ed8' } },
        { selector: '.hidden', style: { display: 'none' } },
      ],
      layout: { name: 'cose', animate: false, padding: 30, randomize: false, nodeRepulsion: () => 12000 },
      maxZoom: 1.6,
      wheelSensitivity: 0.2,
    })
    cy.current.fit(undefined, 30)
    return () => cy.current.destroy()
  }, [nodes, edges])

  useEffect(() => {
    const graph = cy.current
    graph.batch(() => {
      graph.elements().removeClass('hidden latest')
      edges.forEach((e, i) => {
        if (i >= step) graph.getElementById(e.id).addClass('hidden')
        if (i === step - 1 && step < edges.length) graph.getElementById(e.id).addClass('latest')
      })
      graph.nodes().forEach((n) => {
        if (n.connectedEdges().every((e) => e.hasClass('hidden'))) n.addClass('hidden')
      })
    })
  }, [step, nodes, edges])

  return (
    <>
      <div ref={box} className="graph" style={{ height }} />
      <div className="legend">
        {Object.entries(COLORS).map(([k, v]) => (
          <span key={k}><i style={{ background: v }} />{k === 'EXTERNAL' ? 'Outside this data' : k}</span>
        ))}
      </div>
    </>
  )
}
