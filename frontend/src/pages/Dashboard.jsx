import { useState } from "react";

import {
  GitBranch,
  Files,
  Database,
  Bot,
  ShieldCheck,
  Network,
  ArrowRight,
  LoaderCircle,
} from "lucide-react";

import { indexRepository } from "../services/api";

export default function Dashboard({
  repository,
  setRepository,
  setActive,
}) {
  const [url, setUrl] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleIndex(event) {
    event.preventDefault();

    setLoading(true);
    setError("");

    try {
      const result = await indexRepository(url.trim());
      setRepository(result);
    } catch (err) {
      const detail = err.response?.data?.detail;

      setError(
        typeof detail === "string"
          ? detail
          : "Repository indexing failed. Check the backend."
      );
    } finally {
      setLoading(false);
    }
  }

  const features = [
    {
      title: "AI Assistant",
      description: "Understand your codebase with grounded AI answers.",
      icon: Bot,
      page: "chat",
    },
    {
      title: "Security Audit",
      description: "Identify potential security and code quality issues.",
      icon: ShieldCheck,
      page: "security",
    },
    {
      title: "Architecture",
      description: "Explore dependencies and internal code relationships.",
      icon: Network,
      page: "architecture",
    },
  ];

  return (
    <div>
      <div className="hero">
        <span className="badge">
          AGENTIC CODEBASE INTELLIGENCE
        </span>

        <h1>Navigate. Understand. Improve.</h1>

        <p>
          Explore repositories, understand complex code,
          detect potential vulnerabilities and generate
          AI-powered recommendations.
        </p>
      </div>

      <section className="panel">
        <h2>
          <GitBranch size={23} /> Connect a repository
        </h2>

        <p>Enter a public GitHub repository URL to begin.</p>

        <form className="input-row" onSubmit={handleIndex}>
          <input
            type="url"
            placeholder="https://github.com/username/repository"
            value={url}
            onChange={(e) => setUrl(e.target.value)}
            required
          />

          <button disabled={loading}>
            {loading ? (
              <>
                <LoaderCircle className="spin" size={18} />
                Indexing...
              </>
            ) : (
              "Index Repository"
            )}
          </button>
        </form>

        {error && <div className="error">{error}</div>}

        {repository?.repository && (
          <div className="success">
            Connected: {repository.repository}
          </div>
        )}
      </section>

      <div className="stats-grid">
        <div className="stat-card">
          <Files />
          <span>Repository Files</span>
          <strong>{repository?.total_files ?? "â€”"}</strong>
        </div>

        <div className="stat-card">
          <Database />
          <span>Indexed Chunks</span>
          <strong>{repository?.total_chunks ?? "â€”"}</strong>
        </div>

        <div className="stat-card">
          <Bot />
          <span>Implemented MCP Tools</span>
          <strong>8</strong>
        </div>
      </div>

      <h2 className="section-title">
        Explore your codebase
      </h2>

      <div className="feature-grid">
        {features.map(
          ({ title, description, icon: Icon, page }) => (
            <button
              className="feature-card"
              key={page}
              onClick={() => setActive(page)}
            >
              <Icon size={27} />
              <h3>{title}</h3>
              <p>{description}</p>
              <ArrowRight size={19} />
            </button>
          )
        )}
      </div>
    </div>
  );
}
