import { useEffect, useState } from 'react'
import './style.css'

const empty = { name: '', starts_at: '', duration: 60, capacity: 20, room_id: '', category_id: '' }
const initialFilters = { start: '', end: '', room_id: '', category_id: '' }

async function api(path, options) {
  const response = await fetch(path, options)
  if (!response.ok) {
    const data = await response.json().catch(() => ({}))
    throw new Error(data.error || 'Request failed. Please try again.')
  }
  return response.status === 204 ? null : response.json()
}

export default function App() {
  const [tab, setTab] = useState('classes')
  const [options, setOptions] = useState({ rooms: [], categories: [] })
  const [classes, setClasses] = useState([])
  const [form, setForm] = useState(empty)
  const [editing, setEditing] = useState(null)
  const [filters, setFilters] = useState(initialFilters)
  const [report, setReport] = useState(null)
  const [error, setError] = useState('')

  async function load() {
    try {
      const [o, c] = await Promise.all([api('/api/options'), api('/api/classes')])
      setOptions(o); setClasses(c); setError('')
    } catch (e) { setError(e.message) }
  }
  useEffect(() => { load() }, [])
  const change = (setter) => (event) => setter(old => ({ ...old, [event.target.name]: event.target.value }))
  async function save(event) {
    event.preventDefault()
    try {
      await api(editing ? `/api/classes/${editing}` : '/api/classes', { method: editing ? 'PUT' : 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(form) })
      setForm(empty); setEditing(null); await load()
    } catch (e) { setError(e.message) }
  }
  async function remove(item) {
    if (!window.confirm(`Delete ${item.name}?`)) return
    try { await api(`/api/classes/${item.id}`, { method: 'DELETE' }); if (editing === item.id) { setEditing(null); setForm(empty) }; await load() } catch (e) { setError(e.message) }
  }
  async function runReport(event) {
    event.preventDefault()
    if (filters.start && filters.end && filters.start > filters.end) { setError('Start date must be before end date.'); return }
    try { setReport(await api(`/api/report?${new URLSearchParams(filters)}`)); setError('') } catch (e) { setError(e.message) }
  }
  const select = (label, name, value, setter, items, optional = false) => <label>{label}<select required={!optional} name={name} value={value} onChange={change(setter)}><option value="">{optional ? 'All' : 'Select one'}</option>{items.map(x => <option key={x.id} value={x.id}>{x.name}</option>)}</select></label>
  return <main>
    <header><div><p className="eyebrow">Purdue student club</p><h1>Gym Club</h1></div><span>Class management</span></header>
    <nav><button className={tab === 'classes' ? 'active' : ''} onClick={() => setTab('classes')}>Classes</button><button className={tab === 'report' ? 'active' : ''} onClick={() => setTab('report')}>Active Sessions</button></nav>
    {error && <p role="alert" className="error">{error}</p>}
    {tab === 'classes' ? <div className="layout"><section><div className="heading"><div><h2>Classes</h2><p>Manage the club schedule.</p></div><span>{classes.length} total</span></div>
      <div className="tablewrap"><table><thead><tr><th>Class</th><th>Date and time</th><th>Room</th><th>Capacity</th><th></th></tr></thead><tbody>{classes.map(x => <tr key={x.id}><td><strong>{x.name}</strong><small>{x.category} · {x.duration} min</small></td><td>{x.starts_at.replace('T', ' ')}</td><td>{x.room}</td><td>{x.capacity}</td><td className="actions"><button onClick={() => { setEditing(x.id); setForm(x) }}>Edit</button><button onClick={() => remove(x)}>Delete</button></td></tr>)}</tbody></table>{classes.length === 0 && <p>No classes yet.</p>}</div></section>
      <section className="form"><h2>{editing ? 'Edit class' : 'Add a class'}</h2><form onSubmit={save}><label>Class name<input required maxLength="120" name="name" value={form.name} onChange={change(setForm)} /></label><label>Date and time<input required type="datetime-local" name="starts_at" value={form.starts_at} onChange={change(setForm)} /></label><div className="pair"><label>Duration (min)<input required type="number" min="1" max="1440" name="duration" value={form.duration} onChange={change(setForm)} /></label><label>Capacity<input required type="number" min="1" max="1000" name="capacity" value={form.capacity} onChange={change(setForm)} /></label></div>{select('Room', 'room_id', form.room_id, setForm, options.rooms)}{select('Category', 'category_id', form.category_id, setForm, options.categories)}<div className="buttons"><button className="primary">{editing ? 'Save changes' : 'Add class'}</button>{editing && <button type="button" onClick={() => { setEditing(null); setForm(empty) }}>Cancel</button>}</div></form></section></div> : <section><div className="heading"><div><h2>Active Sessions</h2><p>Filter the schedule and review totals.</p></div></div><form className="reportfilters" onSubmit={runReport}><label>From<input type="date" name="start" value={filters.start} onChange={change(setFilters)} /></label><label>To<input type="date" name="end" value={filters.end} onChange={change(setFilters)} /></label>{select('Room', 'room_id', filters.room_id, setFilters, options.rooms, true)}{select('Category', 'category_id', filters.category_id, setFilters, options.categories, true)}<button className="primary">Show sessions</button></form>{report && <><div className="stats"><div><strong>{report.count}</strong><span>Classes</span></div><div><strong>{report.average_duration ?? '—'}</strong><span>Average minutes</span></div><div><strong>{report.total_capacity}</strong><span>Total capacity</span></div></div><div className="tablewrap"><table><thead><tr><th>Class</th><th>Date and time</th><th>Room</th><th>Duration</th><th>Capacity</th></tr></thead><tbody>{report.classes.map(x => <tr key={x.id}><td><strong>{x.name}</strong><small>{x.category}</small></td><td>{x.starts_at.replace('T', ' ')}</td><td>{x.room}</td><td>{x.duration} min</td><td>{x.capacity}</td></tr>)}</tbody></table>{report.count === 0 && <p>No classes match these filters.</p>}</div></>}</section>}
  </main>
}
