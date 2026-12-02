import { useState } from 'react'
import { Pencil, Plus, RefreshCw, Scissors, Trash2 } from 'lucide-react'
import { api, can } from '../api.js'
import { Card, Empty, Field, Menu, Modal, Msg, PageHeader, Progress, ago, confirmDialog, toast, useAction, usePoll } from '../ui.jsx'

const podOk = (p) => p.state === 'running' && !p.crashloop && p.health !== 'unhealthy'

function PodSummary({ pods }) {
  const active = (pods || []).filter((p) => p.desired !== 'stopped')
  if (!active.length) return <span className="muted">Idle</span>
  const ok = active.filter(podOk).length
  const bad = active.length - ok
  return (
    <div style={{ minWidth: 148 }}>
      <Progress done={ok} total={active.length} label={`${ok}/${active.length} healthy`}
        tone={ok === active.length ? 'ok' : ok ? 'warn' : 'bad'} />
      {bad > 0 && <div className="sub bad-text">{bad} not healthy</div>}
    </div>
  )
}

function Presence({ status }) {
  const on = status === 'online'
  const off = status === 'offline'
  const raw = on ? 'Online' : off ? 'Offline' : String(status || 'Unknown').replace(/_/g, ' ')
  const label = raw.charAt(0).toUpperCase() + raw.slice(1)
  return <span className={`presence ${on ? 'on' : off ? 'off' : 'wait'}`}><i />{label}</span>
}

function meaningfulError(node) {
  if (!node || node.status === 'online') return ''
  const err = String(node.last_error || '').trim()
  if (!err || /^(ok|none|null|online|offline|-)$/i.test(err)) return ''
  if (/127\.0\.0\.1|Edit connection/i.test(err)) {
    return err.length > 320 ? `${err.slice(0, 318)}…` : err
  }
  if (/unreachable|connection refused|timed out|10061|10060|all connection attempts failed|no connection could be made/i.test(err)) {
    return 'Cannot reach the agent. On this PC choose Edit connection and set the IP to 127.0.0.1. Do not add a second node.'
  }
  const line = err.split('\n').map((s) => s.trim()).find(Boolean) || ''
  return line.length > 160 ? `${line.slice(0, 158)}…` : line
}

function NodeForm({ title, initial, onClose, onSaved }) {
  const [form, setForm] = useState({
    name: initial?.name || '',
    ip: initial?.ip || '127.0.0.1',
    port: initial?.port || 2997,
    token: '',
  })
  const [error, setError] = useState('')
  const [busy, run] = useAction(setError)
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value })
  const editing = Boolean(initial?.id)
  const ready = form.name && form.ip && (editing || form.token)
  const save = () => run(async () => {
    setError('')
    const body = { name: form.name, ip: form.ip.trim(), port: Number(form.port), token: form.token || undefined }
    if (editing) {
      await api(`/api/nodes/${initial.id}`, { method: 'PUT', body })
      toast(`Updated ${form.name}`)
    } else {
      const r = await api('/api/nodes', { method: 'POST', body: { ...body, token: form.token } })
      toast(`Added ${form.name}: ${r.info?.cpus || '?'} CPU, ${r.info?.disk_free_gb ?? '?'} GB free`)
    }
    onSaved()
  })
  return (
    <Modal title={title} onClose={onClose}
      footer={<>
        <button onClick={onClose}>Cancel</button>
        <button className="primary" disabled={busy || !ready} onClick={save}>
          {busy ? 'Saving…' : editing ? 'Save' : 'Add node'}
        </button>
      </>}>
      <p className="dialog-text">
        {editing
          ? 'On this same PC, set the IP to 127.0.0.1, then Save.'
          : 'Install on the computer first. It prints a token — paste it here. On this same PC, use 127.0.0.1.'}
      </p>
      <form className="stack-sm" onSubmit={(e) => { e.preventDefault(); if (ready) save() }}>
        <Field label="Name"><input value={form.name} onChange={set('name')} placeholder="e.g. manager" /></Field>
        <div className="row gap">
          <div className="grow"><Field label="IP address" hint="Same PC: 127.0.0.1">
            <input value={form.ip} onChange={set('ip')} placeholder="127.0.0.1" /></Field></div>
          <div style={{ width: 120 }}><Field label="Agent port">
            <input type="number" value={form.port} onChange={set('port')} /></Field></div>
        </div>
        <Field label="Node token" hint={editing ? 'Leave blank to keep the current token' : 'Printed when the computer was installed'}>
          <input type="password" value={form.token} onChange={set('token')}
            placeholder={editing ? 'Unchanged' : 'Paste token'} autoComplete="off" /></Field>
        <button type="submit" hidden />
      </form>
      <Msg error={error} />
    </Modal>
  )
}

export default function Nodes() {
  const [nodes, reload, loadError] = usePoll(() => api('/api/nodes'), 5000)
  const [adding, setAdding] = useState(false)
  const [editing, setEditing] = useState(null)
  const [busy, run] = useAction()
  const online = (nodes || []).filter((n) => n.status === 'online').length

  return (
    <div className="stack">
      <PageHeader title="Nodes"
        description={nodes ? `${online} online · ${Math.max(0, nodes.length - online)} offline` : 'Computers that run the services on this site.'}
        actions={<>
          <button onClick={reload}><RefreshCw size={15} /> Refresh</button>
          {can('admin') && <button className="primary" onClick={() => setAdding(true)}><Plus size={15} /> Add node</button>}
        </>} />
      <Card flush>
        <Msg error={loadError} />
        {!nodes?.length ? <Empty title={nodes ? 'No nodes yet' : 'Loading…'}
          action={nodes && can('admin') && <button className="primary" onClick={() => setAdding(true)}><Plus size={15} /> Add node</button>}>
          {nodes ? 'After install, add this PC with IP 127.0.0.1 and the printed token.' : ''}
        </Empty> : (
          <table className="tbl">
            <thead><tr>
              <th>Node</th><th>Status</th><th>Services</th><th>Resources</th><th>Last seen</th><th />
            </tr></thead>
            <tbody>
              {nodes.map((n) => {
                const i = n.info || {}
                const reach = meaningfulError(n)
                return (
                  <tr key={n.id}>
                    <td>
                      <b>{n.name}</b>
                      <div className="sub mono">{n.ip}:{n.port}</div>
                    </td>
                    <td>
                      <Presence status={n.status} />
                      {reach && <div className="sub bad-text" style={{ maxWidth: 280 }}>{reach}</div>}
                    </td>
                    <td><PodSummary pods={n.pods || []} /></td>
                    <td className="nowrap muted small">
                      {i.cpus != null ? `${i.cpus} CPU` : '—'}
                      {i.mem_mb ? ` · ${(i.mem_mb / 1024).toFixed(1)} GB RAM` : ''}
                      {i.disk_free_gb != null ? ` · ${i.disk_free_gb} GB free` : ''}
                    </td>
                    <td className="nowrap">{ago(n.last_seen)}</td>
                    <td className="actions">
                      {can('admin') && (
                        <button className={n.status === 'online' ? 'sm' : 'sm brand'} onClick={() => setEditing(n)}>
                          <Pencil size={14} /> Edit connection
                        </button>
                      )}
                      <button className="icon" title="Refresh" aria-label="Refresh" disabled={busy}
                        onClick={() => run(async () => { await api(`/api/nodes/${n.id}/refresh`, { method: 'POST' }); reload() })}>
                        <RefreshCw size={15} />
                      </button>
                      <Menu items={[
                        can('operator') && { label: 'Clean unused images', icon: Scissors, disabled: busy, onClick: async () => {
                          if (!await confirmDialog({ title: `Clean images on ${n.name}?`, message: 'Removes unused older images. Running services are not affected.', confirmLabel: 'Clean' })) return
                          run(async () => {
                            const r = await api(`/api/nodes/${n.id}/prune`, { method: 'POST' })
                            toast(`Removed ${r.removed?.length ?? 0} images`)
                          })
                        } },
                        can('admin') && { label: 'Remove node', icon: Trash2, danger: true, onClick: async () => {
                          if (!await confirmDialog({
                            title: `Remove ${n.name}?`,
                            message: 'If this PC is offline, choose Edit connection and set 127.0.0.1. Do not add another node for the same PC. Remove is only after you edit the deployment that uses this computer and move its services off it. Containers on the machine are not deleted.',
                            confirmLabel: 'Remove node', danger: true,
                          })) return
                          run(async () => { await api(`/api/nodes/${n.id}`, { method: 'DELETE' }); toast(`Removed ${n.name}`); reload() })
                        } },
                      ]} />
                    </td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        )}
      </Card>
      {adding && <NodeForm title="Add node" onClose={() => setAdding(false)} onSaved={() => { setAdding(false); reload() }} />}
      {editing && <NodeForm title="Edit connection" initial={editing} onClose={() => setEditing(null)}
        onSaved={() => { setEditing(null); reload() }} />}
    </div>
  )
}
