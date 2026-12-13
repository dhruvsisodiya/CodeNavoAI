import { useState } from "react";
import { LoaderCircle, ShieldCheck } from "lucide-react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

import {
  analyzeRepository,
  suggestFixes,
} from "../services/api";

export default function Security({ mode }) {
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [filter, setFilter] = useState("ALL");

  const isFixes = mode === "fixes";

  async function runAnalysis() {
    setLoading(true);
    setError("");
    setResult(null);

    try {
      const data = isFixes
        ? await suggestFixes()
        : await analyzeRepository();

      setResult(data);
    } catch (err) {
      const detail = err.response?.data?.detail;

      setError(
        typeof detail === "string"
          ? detail
          : "Analysis failed."
      );
    } finally {
      setLoading(false);
    }
  }

  const issues = (result?.issues || []).filter(
    (issue) => filter === "ALL" || issue.severity === filter
  );

  return (
    <div>
      <h1>
        {isFixes ? "AI Fix Recommendations" : "Security Audit"}
      </h1>

      <p className="subtitle">
        {isFixes
          ? "Generate recommendations for detected findings."
          : "Analyze Python code using Bandit and Ruff."}
      </p>

      <section className="panel">
        <h2>
          <ShieldCheck size={23} />
          {isFixes ? "Generate Recommendations" : "Static Analysis"}
        </h2>

        <p>
          Findings require manual review. Suggested fixes are not
          automatically applied.
        </p>

        <button onClick={runAnalysis} disabled={loading}>
          {loading ? (
            <>
              <LoaderCircle className="spin" size={18} />
              Processing...
            </>
          ) : isFixes ? (
            "Generate Fixes"
          ) : (
            "Run Security Audit"
          )}
        </button>
      </section>

      {error && <div className="error">{error}</div>}

      {result?.status === "no_python_files" && (
        <div className="notice">
          No supported Python files found.
        </div>
      )}

      {result && !isFixes && (
        <>
          <div className="stats-grid">
            <div className="stat-card">
              <span>Total Findings</span>
              <strong>{result.total_issues ?? 0}</strong>
            </div>

            <div className="stat-card">
              <span>Security Findings</span>
              <strong>{result.security_issues ?? 0}</strong>
            </div>

            <div className="stat-card">
              <span>Quality Findings</span>
              <strong>{result.quality_issues ?? 0}</strong>
            </div>
          </div>

          <section className="panel">
            <h2>Analysis Findings</h2>

            <select
              value={filter}
              onChange={(e) => setFilter(e.target.value)}
            >
              {[
                "ALL",
                "HIGH",
                "MEDIUM",
                "LOW",
                "UNCLASSIFIED",
              ].map((severity) => (
                <option key={severity}>{severity}</option>
              ))}
            </select>

            <div className="table-container">
              <table>
                <thead>
                  <tr>
                    <th>Severity</th>
                    <th>File</th>
                    <th>Line</th>
                    <th>Rule</th>
                    <th>Tool</th>
                  </tr>
                </thead>

                <tbody>
                  {issues.map((issue, index) => (
                    <tr key={index}>
                      <td>
                        <span className={`severity ${issue.severity}`}>
                          {issue.severity}
                        </span>
                      </td>
                      <td>{issue.file}</td>
                      <td>{issue.line}</td>
                      <td>{issue.rule}</td>
                      <td>{issue.tool}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {!issues.length && <p>No matching findings.</p>}
          </section>
        </>
      )}

      {result && isFixes && (
        <section className="panel markdown">
          <h2>AI Recommendations</h2>

          {result.provider && (
            <span className="badge">
              Provider: {result.provider}
            </span>
          )}

          <ReactMarkdown remarkPlugins={[remarkGfm]}>
            {result.answer || "No recommendations available."}
          </ReactMarkdown>
        </section>
      )}
    </div>
  );
}