import React, { useEffect, useMemo, useState } from "react";
import { createRoot } from "react-dom/client";
import { Download, ExternalLink, FileCheck2, RefreshCw, Search, ShieldCheck, Sparkles } from "lucide-react";
import "./styles.css";

const API = import.meta.env.VITE_API_URL || "http://localhost:8000";
async function api(path, options = {}) {
  const response = await fetch(`${API}${path}`, {headers: {"Content-Type": "application/json"}, ...options});
  if (!response.ok) { const payload = await response.json().catch(() => ({})); throw new Error(payload.detail || "Request failed"); }
  return response.headers.get("content-type")?.includes("json") ? response.json() : response;
}

function App() {
  const [tab, setTab] = useState("jobs");
  const [data, setData] = useState({jobs: [], applications: [], stats: {}});
  const [selectedJob, setSelectedJob] = useState(null);
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");
  const applicationsByJob = useMemo(() => Object.fromEntries((data.applications || []).map(item => [item.job_id, item])), [data]);
  async function loadDashboard() { setData(await api("/api/local/dashboard")); }
  async function act(label, work) { setLoading(true); setMessage(label); try { await work(); await loadDashboard(); } catch (error) { setMessage(error.message); } finally { setLoading(false); } }
  async function findJobs() { await act("Scanning Greenhouse career boards…", async () => { const result = await api("/api/local/discover/greenhouse", {method: "POST"}); setMessage(`Saved ${result.inserted} new jobs; skipped ${result.skipped} duplicates.`); }); }
  async function analyse(jobId) { await act("Analysing against the verified career profile…", async () => { const result = await api(`/api/local/jobs/${jobId}/analyse`, {method: "POST"}); setMessage(`Analysis complete: ${result.fit_score}% — ${result.recommendation}.`); }); }
  async function prepare(jobId) { await act("Preparing fact-checked application materials…", async () => { await api(`/api/local/jobs/${jobId}/prepare`, {method: "POST"}); setTab("applications"); setMessage("Documents and outreach copy are ready for human review."); }); }
  async function updateStatus(id, status) { await act(`Moving application to ${status}…`, async () => { await api(`/api/local/applications/${id}/status`, {method: "PATCH", body: JSON.stringify({status})}); }); }
  useEffect(() => { loadDashboard().catch(error => setMessage(error.message)); }, []);
  const jobs = data.jobs || [], applications = data.applications || [], stats = data.stats || {};
  return <div className="app-shell"><aside><div className="brand"><Sparkles size={24}/> Sologidi</div><nav>
    <button className={tab === "jobs" ? "active" : ""} onClick={() => setTab("jobs")}><Search size={18}/>Jobs</button>
    <button className={tab === "applications" ? "active" : ""} onClick={() => setTab("applications")}><FileCheck2 size={18}/>Applications</button>
  </nav></aside><main><header><div><h1>AI Job Agent v5</h1><p>Discover, analyse, prepare and review. Submission always remains manual.</p></div><span className="safe"><ShieldCheck size={17}/>Human approval required</span></header>
    <section className="metrics"><div><span>Live jobs</span><strong>{stats.jobs || 0}</strong></div><div><span>Analysed</span><strong>{stats.analysed || 0}</strong></div><div><span>Applications</span><strong>{stats.applications || 0}</strong></div><div><span>Approved</span><strong>{stats.approved || 0}</strong></div></section>
    {message && <div className="message">{message}</div>}
    {tab === "jobs" && <section className="panel"><div className="panel-title"><div><h2>Live opportunities</h2><p>Greenhouse roles filtered for target roles and countries.</p></div><button className="primary" onClick={findJobs} disabled={loading}><RefreshCw size={17}/>{loading ? "Working…" : "Find Live Jobs"}</button></div><div className="cards">
      {jobs.length === 0 && <p>No live jobs yet.</p>}{jobs.map(job => <article className="job-card" key={job.id}><div><a href={job.url} target="_blank" rel="noreferrer"><h3>{job.title} <ExternalLink size={14}/></h3></a><p>{job.company} · {job.location}</p></div><div className="badges"><span>{job.fit_score == null ? "Not analysed" : `${job.fit_score}% fit`}</span><span>{job.sponsorship_text || "Sponsorship not stated"}</span></div><div className="actions"><button onClick={() => setSelectedJob(selectedJob === job.id ? null : job.id)}>Details</button><button onClick={() => analyse(job.id)} disabled={loading}>Analyse</button><button className="primary" onClick={() => prepare(job.id)} disabled={loading || job.fit_score == null}>Prepare</button></div>{selectedJob === job.id && <div className="detail"><p>{job.description}</p>{applicationsByJob[job.id] && <p>Application status: <strong>{applicationsByJob[job.id].status}</strong></p>}</div>}</article>)}
    </div></section>}
    {tab === "applications" && <section className="panel"><div className="panel-title"><div><h2>Application review</h2><p>Download documents, review outreach, then approve or request changes.</p></div></div><div className="cards">
      {applications.length === 0 && <p>No prepared applications yet.</p>}{applications.map(item => <article className="application-card" key={item.id}><h3>Application #{item.id}</h3><p>Status: <strong>{item.status}</strong></p><div className="actions"><a className="button" href={`${API}/api/local/applications/${item.id}/documents/cv`}><Download size={15}/>CV</a><a className="button" href={`${API}/api/local/applications/${item.id}/documents/cover-letter`}><Download size={15}/>Cover letter</a></div><label>Recruiter email<textarea readOnly value={item.recruiter_email || ""}/></label><label>LinkedIn message<textarea readOnly value={item.linkedin_message || ""}/></label><label>Short introduction<textarea readOnly value={item.short_introduction || ""}/></label><div className="actions">{item.status === "ready_for_review" && <><button onClick={() => updateStatus(item.id, "draft")}>Request changes</button><button onClick={() => updateStatus(item.id, "rejected")}>Reject</button><button className="primary" onClick={() => updateStatus(item.id, "approved")}>Approve</button></>}{item.status === "approved" && <><span className="manual"><ShieldCheck size={16}/>Approved. Submit manually, then record it here.</span><button onClick={() => updateStatus(item.id, "submitted")}>Mark submitted</button></>}</div></article>)}
    </div></section>}
  </main></div>;
}
createRoot(document.getElementById("root")).render(<App/>);
