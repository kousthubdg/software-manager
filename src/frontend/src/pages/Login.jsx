import { useState } from 'react'
import { api } from '../api.js'
import { Field, Msg } from '../ui.jsx'

export default function Login({ onLogin }) {
  const [username, setU] = useState('admin')
  const [password, setP] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  const submit = async (e) => {
    e.preventDefault()
    setBusy(true)
    setError('')
    try {
      onLogin(await api('/api/auth/login', { method: 'POST', body: { username, password } }))
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="login-bg">
      <section className="login-hero" aria-label="Yellow Metal">
        <div className="logo big" aria-hidden="true">YM</div>
        <p className="eyebrow">Yellow Metal</p>
        <h1>Software<br />Manager</h1>
        <p className="lede">Install and run the services on this site.</p>
      </section>
      <form className="login" onSubmit={submit}>
        <p className="login-kicker">Sign in</p>
        <Field label="Username">
          <input value={username} onChange={(e) => setU(e.target.value)} autoComplete="username" />
        </Field>
        <Field label="Password">
          <input type="password" value={password} onChange={(e) => setP(e.target.value)} autoFocus autoComplete="current-password" />
        </Field>
        <Msg error={error} />
        <button className="primary wide" disabled={busy || !username || !password}>{busy ? 'Signing in…' : 'Sign in'}</button>
        <p className="note">First sign-in uses the password written at install
          (<code>initial-admin-password</code>).</p>
      </form>
    </div>
  )
}
