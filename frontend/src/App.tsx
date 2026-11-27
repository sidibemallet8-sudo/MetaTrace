import { FormEvent, useCallback, useEffect, useState } from 'react';
import { Link, NavLink, Route, Routes, useParams } from 'react-router-dom';
import { Activity, Boxes, CircleAlert, GitBranch, RefreshCw, ShieldCheck, Waves } from 'lucide-react';

const API = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
type Trace = { trace_id: string; service_name: string; started_at: string | null; span_count: number; error_count: number };
type Project = { id: number; name: string; description: string; created_at?: string };
type Repository = { id: number; name: string; project_id: number | null };

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API}${path}`, { ...init, headers: { ...(init?.body ? { 'Content-Type': 'application/json' } : {}), ...init?.headers } });
  if (!response.ok) {
    let message = `API returned ${response.status}`;
    try { message = (await response.json()).detail || message; } catch { /* use status */ }
    throw new Error(message);
  }
  return response.json();
}

function useTraces() {
  const [items, setItems] = useState<Trace[]>([]);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);
  const reload = useCallback(() => {
    setLoading(true);
    request<{ items: Trace[] }>('/api/v1/traces').then(v => { setItems(v.items); setError(''); }).catch(e => setError(e.message)).finally(() => setLoading(false));
  }, []);
  useEffect(() => { reload(); }, [reload]);
  return { items, error, loading, reload };
}

function Layout({ children }: { children: React.ReactNode }) {
  return <div className="shell"><aside><div className="brand"><div className="mark"><Waves /></div><div><b>META TRACE</b><small>SOFTWARE INTELLIGENCE</small></div></div><p className="label">WORKSPACE</p><nav><NavLink to="/" end><Activity />Overview</NavLink><NavLink to="/traces"><Waves />Trace explorer</NavLink><NavLink to="/projects"><Boxes />Projects</NavLink><NavLink to="/repositories"><GitBranch />Repositories</NavLink><NavLink to="/investigations"><ShieldCheck />Investigations</NavLink></nav><div className="note"><b>● Evidence first</b><small>No evidence, no conclusion.</small></div></aside><main><header><span>Workspace　/　<b>Investigation environment</b></span><i>● LOCAL INSTANCE</i></header>{children}</main></div>;
}

function Table({ rows }: { rows: Trace[] }) {
  return <div className="table"><table><thead><tr><th>TRACE ID</th><th>SERVICE</th><th>STARTED</th><th>SPANS</th><th>ERRORS</th></tr></thead><tbody>{rows.map(t => <tr key={t.trace_id}><td><Link to={`/traces/${t.trace_id}`}>{t.trace_id}</Link></td><td>{t.service_name}</td><td>{t.started_at ? new Date(t.started_at).toLocaleString() : '—'}</td><td>{t.span_count}</td><td className={t.error_count ? 'bad' : ''}>{t.error_count}</td></tr>)}</tbody></table></div>;
}

function Dashboard() {
  const { items, error, loading, reload } = useTraces();
  return <section className="page"><div className="heading"><div><small>OBSERVABILITY / OVERVIEW</small><h1>Understand what happened.</h1><p>Connect runtime evidence to source code and software changes.</p></div><button onClick={reload}><RefreshCw size={15} /> Refresh</button></div><div className="banner"><Waves /><div><b>Understand every action. Prove every cause.</b><p>Facts are kept separate from hypotheses. Metrics below come from stored telemetry only.</p></div><strong>NO EVIDENCE, NO CONCLUSION</strong></div><div className="metrics"><Metric label="Traces received" value={loading ? '—' : items.length} /><Metric label="Spans recorded" value={loading ? '—' : items.reduce((a, t) => a + t.span_count, 0)} /><Metric label="Error spans" value={loading ? '—' : items.reduce((a, t) => a + t.error_count, 0)} /><Metric label="Projects" value="See projects" /></div><div className="section-title"><div><h2>Recent traces</h2><p>Latest trace groups received by OTLP.</p></div><Link to="/traces">Explore traces →</Link></div>{error && <ErrorBox message={`${error}. Start the API at ${API}.`} />}{loading ? <div className="empty">Loading telemetry…</div> : items.length ? <Table rows={items} /> : <div className="empty"><Activity /><h3>No telemetry yet</h3><p>Send OTLP HTTP JSON spans to begin. Dashboard metrics are intentionally not fabricated.</p><code>POST {API}/api/v1/otlp/v1/traces</code></div>}<div className="foot"><div><h3>Investigation pipeline</h3><p>USER ACTION　→　TRACE　→　SOURCE　→　CHANGE</p><small>A trace alone does not establish a source function or cause.</small></div><div><h3>Evidence classifications</h3><p><em>OBSERVED</em>　<em>CORRELATED</em>　<em>HYPOTHESIS</em>　<em>CONFIRMED BY TEST</em></p></div></div></section>;
}

function Metric({ label, value }: { label: string; value: string | number }) { return <div className="metric"><small>{label}</small><b>{value}</b><span>Calculated from available data</span></div>; }
function ErrorBox({ message }: { message: string }) { return <div className="error"><CircleAlert /> {message}</div>; }

function Traces() {
  const { items, error, loading } = useTraces();
  return <section className="page"><div className="heading"><div><small>RUNTIME / OTLP</small><h1>Trace explorer</h1><p>Browse received distributed traces.</p></div></div>{error && <ErrorBox message={error} />}{loading ? <div className="empty">Loading…</div> : items.length ? <Table rows={items} /> : <div className="empty"><Waves /><h3>No traces available</h3><p>Send OTLP JSON to <code>/api/v1/otlp/v1/traces</code>.</p></div>}</section>;
}

function TraceDetail() {
  const { id = '' } = useParams();
  const [data, setData] = useState<any>();
  const [error, setError] = useState('');
  useEffect(() => { request<any>(`/api/v1/traces/${id}`).then(setData).catch(e => setError(e.message)); }, [id]);
  return <section className="page"><Link to="/traces">← Trace explorer</Link><h1>Trace details</h1><p className="mono">{id}</p>{error && <ErrorBox message={error} />}{!data && !error ? <div className="empty">Loading trace…</div> : data && <div className="table"><table><thead><tr><th>SPAN ID</th><th>SERVICE</th><th>OPERATION</th><th>START</th><th>STATUS</th></tr></thead><tbody>{data.spans.map((s: any) => <tr key={s.span_id}><td>{s.span_id}</td><td>{s.service_name}</td><td>{s.name}<small className="sub">Parent: {s.parent_span_id || 'not provided'}</small><details><summary>Attributes</summary><pre>{JSON.stringify(s.attributes, null, 2)}</pre></details></td><td>{s.start_time ? new Date(s.start_time).toLocaleTimeString() : 'unknown'}</td><td>{s.status_code === 2 ? 'ERROR' : s.status_code === 1 ? 'OK' : 'UNSET'}</td></tr>)}</tbody></table></div>}</section>;
}

function Projects() {
  const [items, setItems] = useState<Project[]>([]);
  const [name, setName] = useState('');
  const [description, setDescription] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const reload = useCallback(() => { request<Project[]>('/api/v1/projects').then(setItems).catch(e => setError(e.message)); }, []);
  useEffect(() => { reload(); }, [reload]);
  async function submit(event: FormEvent) {
    event.preventDefault(); setBusy(true); setError('');
    try { await request('/api/v1/projects', { method: 'POST', body: JSON.stringify({ name, description }) }); setName(''); setDescription(''); reload(); }
    catch (e: any) { setError(e.message); } finally { setBusy(false); }
  }
  return <section className="page"><div className="heading"><div><small>WORKSPACE / ORGANIZATION</small><h1>Projects</h1><p>Group local repositories and organize work.</p></div></div>{error && <ErrorBox message={error} />}<form className="form-card" onSubmit={submit}><h2>Create a project</h2><label>Project name<input required maxLength={120} value={name} onChange={e => setName(e.target.value)} placeholder="Payments platform" /></label><label>Description<textarea maxLength={4000} value={description} onChange={e => setDescription(e.target.value)} placeholder="Optional context" /></label><button disabled={busy}>{busy ? 'Creating…' : 'Create project'}</button></form><div className="section-title"><div><h2>Registered projects</h2><p>{items.length} project{items.length === 1 ? '' : 's'} in this workspace.</p></div><button className="secondary" onClick={reload}>Refresh</button></div>{items.length ? <div className="table"><table><thead><tr><th>NAME</th><th>DESCRIPTION</th><th>ID</th></tr></thead><tbody>{items.map(p => <tr key={p.id}><td>{p.name}</td><td>{p.description || '—'}</td><td>{p.id}</td></tr>)}</tbody></table></div> : <div className="empty"><Boxes /><h3>No projects yet</h3><p>Create a project to organize this local workspace.</p></div>}</section>;
}

function Repositories() {
  const [items, setItems] = useState<Repository[]>([]);
  const [projects, setProjects] = useState<Project[]>([]);
  const [name, setName] = useState('');
  const [path, setPath] = useState('');
  const [projectId, setProjectId] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const reload = useCallback(() => {
    Promise.all([request<Repository[]>('/api/v1/repositories'), request<Project[]>('/api/v1/projects')])
      .then(([repos, projs]) => { setItems(repos); setProjects(projs); setError(''); }).catch(e => setError(e.message));
  }, []);
  useEffect(() => { reload(); }, [reload]);
  async function submit(event: FormEvent) {
    event.preventDefault(); setBusy(true); setError('');
    try { await request('/api/v1/repositories', { method: 'POST', body: JSON.stringify({ name, path, project_id: projectId ? Number(projectId) : null }) }); setName(''); setPath(''); reload(); }
    catch (e: any) { setError(e.message); } finally { setBusy(false); }
  }
  return <section className="page"><div className="heading"><div><small>SOURCE / LOCAL GIT</small><h1>Repositories</h1><p>Register authorized local Git repositories for read-only inspection.</p></div></div>{error && <ErrorBox message={error} />}<div className="notice">Repository paths must be relative to the configured <code>REPOSITORY_ROOT</code>. Source code is inspected, never executed. Static symbols do not establish runtime execution.</div><form className="form-card" onSubmit={submit}><h2>Register a repository</h2><label>Display name<input required maxLength={120} value={name} onChange={e => setName(e.target.value)} placeholder="payments-api" /></label><label>Repository path<input required maxLength={500} value={path} onChange={e => setPath(e.target.value)} placeholder="payments-api" /><small>Example: if REPOSITORY_ROOT is ./repositories, place the repository in ./repositories/payments-api and enter payments-api.</small></label><label>Project<select value={projectId} onChange={e => setProjectId(e.target.value)}><option value="">No project</option>{projects.map(p => <option key={p.id} value={p.id}>{p.name}</option>)}</select></label><button disabled={busy}>{busy ? 'Registering…' : 'Register repository'}</button></form><div className="section-title"><div><h2>Registered repositories</h2><p>{items.length} repository{items.length === 1 ? '' : 'ies'}.</p></div><button className="secondary" onClick={reload}>Refresh</button></div>{items.length ? <div className="table"><table><thead><tr><th>NAME</th><th>PROJECT</th><th>INSPECTION</th></tr></thead><tbody>{items.map(r => <tr key={r.id}><td>{r.name}</td><td>{projects.find(p => p.id === r.project_id)?.name || '—'}</td><td><Link to={`/repositories/${r.id}`}>View files, symbols & commits →</Link></td></tr>)}</tbody></table></div> : <div className="empty"><GitBranch /><h3>No repositories registered</h3><p>Place an authorized Git repository beneath the configured root and register it above.</p></div>}</section>;
}

function RepositoryDetail() {
  const { id = '' } = useParams();
  const [tab, setTab] = useState<'files' | 'symbols' | 'commits'>('files');
  const [data, setData] = useState<any[]>([]);
  const [error, setError] = useState('');
  useEffect(() => { setError(''); setData([]); request<any>(`/api/v1/repositories/${id}/${tab}`).then(value => setData(value[tab])).catch(e => setError(e.message)); }, [id, tab]);
  return <section className="page"><Link to="/repositories">← Repositories</Link><div className="heading"><div><small>READ-ONLY SOURCE INSPECTION</small><h1>Repository #{id}</h1><p>Observed repository facts only; no runtime linkage is inferred.</p></div></div><div className="tabs">{(['files', 'symbols', 'commits'] as const).map(value => <button className={tab === value ? 'selected' : ''} key={value} onClick={() => setTab(value)}>{value}</button>)}</div>{error && <ErrorBox message={error} />}{!error && !data.length ? <div className="empty">Loading repository data…</div> : data.length > 0 && <div className="table"><table><thead><tr>{tab === 'files' ? <th>PATH</th> : tab === 'symbols' ? <><th>NAME</th><th>KIND</th><th>FILE</th><th>LINE</th><th>PROVENANCE</th></> : <><th>COMMIT</th><th>MESSAGE</th><th>AUTHOR</th><th>DATE</th></>}</tr></thead><tbody>{data.map((row, i) => <tr key={row.sha || `${row.file}:${row.line}` || i}>{tab === 'files' ? <td>{row}</td> : tab === 'symbols' ? <><td>{row.name}</td><td>{row.kind}</td><td>{row.file}</td><td>{row.line}</td><td>{row.relationship}</td></> : <><td><code>{row.short_sha}</code></td><td>{row.message}</td><td>{row.author}</td><td>{row.committed_at}</td></>}</tr>)}</tbody></table></div>}</section>;
}

function Investigations() { return <section className="page"><small>META TRACE / WORKSPACE</small><h1>Investigations</h1><div className="empty"><ShieldCheck /><h3>Not implemented yet</h3><p>Investigation records and evidence ledgers are planned; no causal conclusions are presented without evidence.</p></div></section>; }

export default function App() {
  return <Layout><Routes><Route path="/" element={<Dashboard />} /><Route path="/traces" element={<Traces />} /><Route path="/traces/:id" element={<TraceDetail />} /><Route path="/projects" element={<Projects />} /><Route path="/repositories" element={<Repositories />} /><Route path="/repositories/:id" element={<RepositoryDetail />} /><Route path="/investigations" element={<Investigations />} /><Route path="*" element={<Dashboard />} /></Routes></Layout>;
}
