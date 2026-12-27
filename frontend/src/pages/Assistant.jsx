import { useState } from 'react'
import { post, useSettings } from '../lib.jsx'

const EXAMPLES = ['How many high risk?', 'Top accounts', 'List cases', 'Common signals', 'How is the score calculated?']

/** Show the assistant's **bold** and `code` without rendering raw HTML. */
const format = (text) => text.split(/(\*\*[^*]+\*\*|`[^`]+`)/).map((part, i) => {
  if (part.startsWith('**')) return <strong key={i}>{part.slice(2, -2)}</strong>
  if (part.startsWith('`')) return <code key={i}>{part.slice(1, -1)}</code>
  return part
})

export default function Assistant() {
  const { query, chat, setChat } = useSettings()
  const [text, setText] = useState('')

  const ask = async (question) => {
    if (!question.trim()) return
    setText('')
    setChat((c) => [...c, { role: 'user', text: question }])
    const answer = await post('/api/chat', query, { question }).then((r) => r.answer).catch((e) => e.message)
    setChat((c) => [...c, { role: 'bot', text: answer }])
  }

  return (
    <>
      <h1>Case assistant</h1>
      <p className="muted">Rule-based answers from the loaded data. Nothing is sent to an external service.</p>
      <div className="chips">{EXAMPLES.map((q) => <button key={q} className="secondary" onClick={() => ask(q)}>{q}</button>)}</div>
      {chat.map((m, i) => <div key={i} className={`message ${m.role}`}>{format(m.text)}</div>)}
      <form className="ask" onSubmit={(e) => { e.preventDefault(); ask(text) }}>
        <input value={text} maxLength="500" placeholder="Ask about accounts, cases or signals" onChange={(e) => setText(e.target.value)} />
        <button>Send</button>
      </form>
    </>
  )
}
