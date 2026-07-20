import React, { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import {
  BriefcaseBusiness, FileCheck2, Search, Sparkles,
  UserRound, ShieldCheck, RefreshCw, ExternalLink
} from "lucide-react";
import "./styles.css";

const API = import.meta.env.VITE_API_URL || "http://localhost:8000";

function App() {
  const [tab, setTab] = useState("dashboard");
  const [data, setData] = useState({jobs: [], applications: [], stats: {}});
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");

  async function loadDashboard() {
    const response = await fetch(`${API}/api/local/dashboard`);
    if (!response.ok) throw new Error("Could not load dashboard");
    setData(await response.json());
  }

  async function findJobs() {
    setLoading(true);
    setMessage("Scanning Greenhouse career boards...");
    try {
      const response = await fetch(`${API}/api/local/discover/greenhouse`, {method: "POST"});
      const result = await response.json();
      if (!response.ok) throw new Error(result.detail || "Discovery failed");
      setMessage(`Finished: ${result.inserted} new jobs saved, ${result.skipped} duplicates skipped.`);
      await loadDashboard();
    } catch (error) {
      setMessage(error.message);
    } finally {
      setLoading(false);
    }
  }

  async function analyse(jobId) {
    setMessage("Analysing job against your verified career profile...");
    try {
      const response = await fetch(`${API}/api/local/jobs/${jobId}/analyse`, {method: "POST"});
      const result = await response.json();
      if (!response.ok) throw new Error(result.detail || "Analysis failed");
      setMessage(`Analysis complete: ${result.fit_score}% fit, ${result.recommendation}.`);
      await loadDashboard();
    } catch (error) {
      setMessage(error.message);
    }
  }

  useEffect(() => {
    loadDashboard().catch(error => setMessage(error.message));
  }, []);

  const jobs = data.jobs || [];
  const stats = data.stats || {};

  return (
    <div className="app-shell">
      <aside>
        <div className="brand"><Sparkles size={24}/> Sologidi</div>
        <nav>
          {[
            ["dashboard", "Dashboard", BriefcaseBusiness],
            ["jobs", "Jobs", Search],
            ["applications", "Applications", FileCheck2],
            ["profile", "Career Profile", UserRound],
          ].map(([id, label, Icon]) => (
            <button key={id} className={tab===id ? "active" : ""} onClick={()=>setTab(id)}>
              <Icon size={18}/>{label}
            </button>
          ))}
        </nav>
      </aside>

      <main>
        <header>
          <div>
            <h1>AI Job Agent</h1>
            <p>Live job discovery, matching and human-approved applications.</p>
          </div>
          <span className="safe"><ShieldCheck size={17}/> Human approval enabled</span>
        </header>

        <section className="metrics">
          <div><span>Live jobs</span><strong>{stats.jobs || 0}</strong></div>
          <div><span>Analysed</span><strong>{stats.analysed || 0}</strong></div>
          <div><span>Applications</span><strong>{stats.applications || 0}</strong></div>
          <div><span>Approved</span><strong>{stats.approved || 0}</strong></div>
        </section>

        <section className="panel">
          <div className="panel-title">
            <div>
              <h2>Live opportunities</h2>
              <p>Filtered for your target roles and countries.</p>
            </div>
            <button className="primary" onClick={findJobs} disabled={loading}>
              <RefreshCw size={17} className={loading ? "spin" : ""}/>
              {loading ? "Searching..." : "Find Live Jobs"}
            </button>
          </div>

          {message && <div className="message">{message}</div>}

          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Role</th><th>Company</th><th>Location</th>
                  <th>Fit</th><th>Sponsorship</th><th>Action</th>
                </tr>
              </thead>
              <tbody>
                {jobs.length === 0 && (
                  <tr><td colSpan="6">No live jobs yet. Click Find Live Jobs.</td></tr>
                )}
                {jobs.map(job => (
                  <tr key={job.id}>
                    <td>
                      <a href={job.url} target="_blank" rel="noreferrer" className="job-link">
                        <strong>{job.title}</strong><ExternalLink size={14}/>
                      </a>
                    </td>
                    <td>{job.company}</td>
                    <td>{job.location}</td>
                    <td>
                      {job.fit_score === null
                        ? <span className="unscored">Not scored</span>
                        : <span className="score">{job.fit_score}%</span>}
                    </td>
                    <td>{job.sponsorship_text || "Not stated"}</td>
                    <td>
                      <button className="secondary" onClick={() => analyse(job.id)}>
                        Analyse
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      </main>
    </div>
  );
}

createRoot(document.getElementById("root")).render(<App />);
