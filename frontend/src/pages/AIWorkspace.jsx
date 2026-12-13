import { useState } from "react";
import { Send, LoaderCircle, FileCode } from "lucide-react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

import {
  askQuestion,
  searchCode,
  generateTests,
  runAgent,
} from "../services/api";

const configurations = {
  chat: {
    title: "AI Assistant",
    description: "Understand your repository with AI-powered answers.",
    placeholder: "How does this project work?",
    action: askQuestion,
  },
  search: {
    title: "Hybrid Code Search",
    description: "Search using semantic and keyword retrieval.",
    placeholder: "Find recommendation functions...",
    action: searchCode,
  },
  tests: {
    title: "AI Test Generator",
    description: "Generate unit tests using repository context.",
    placeholder: "Generate tests for the recommendation engine...",
    action: generateTests,
  },
  agent: {
    title: "Agentic AI Workspace",
    description: "Execute multi-step tasks using LangGraph and MCP.",
    placeholder: "Analyze the repository and suggest security fixes...",
    action: runAgent,
  },
};

export default function AIWorkspace({ mode }) {
  const config = configurations[mode];

  const [question, setQuestion] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleSubmit(event) {
    event.preventDefault();

    if (!question.trim()) return;

    setLoading(true);
    setError("");
    setResult(null);

    try {
      setResult(await config.action(question.trim()));
    } catch (err) {
      const detail = err.response?.data?.detail;

      setError(
        typeof detail === "string"
          ? detail
          : "Request failed. Check the backend."
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <div>
      <h1>{config.title}</h1>
      <p className="subtitle">{config.description}</p>

      <form className="panel" onSubmit={handleSubmit}>
        <textarea
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder={config.placeholder}
          rows={4}
          maxLength={2000}
          required
        />

        <button disabled={loading}>
          {loading ? (
            <>
              <LoaderCircle className="spin" size={18} />
              Processing...
            </>
          ) : (
            <>
              <Send size={18} />
              Submit
            </>
          )}
        </button>
      </form>

      {error && <div className="error">{error}</div>}

      {result && (
        <>
          {result.provider && (
            <div className="badge">
              Provider: {result.provider}
            </div>
          )}

          {mode === "tests" && (
            <div className="notice">
              Generated tests are illustrative and have not been executed.
            </div>
          )}

          {result.steps?.length > 0 && (
            <section className="panel">
              <h2>Agent Execution Timeline</h2>

              {result.steps.map((step, index) => (
                <div className="timeline-step" key={index}>
                  {index + 1}. {step}
                </div>
              ))}
            </section>
          )}

          {result.answer && (
            <section className="panel markdown">
              <ReactMarkdown remarkPlugins={[remarkGfm]}>
                {result.answer}
              </ReactMarkdown>
            </section>
          )}

          {result.sources?.length > 0 && (
            <section className="panel">
              <h2>Retrieved Sources</h2>

              {result.sources.map((source, index) => (
                <details className="source-card" key={index}>
                  <summary>
                    <FileCode size={17} />

                    [{source.source_id ?? index + 1}] {source.file}

                    <span>
                      Lines {source.start_line}–{source.end_line}
                    </span>
                  </summary>

                  {source.code && <pre>{source.code}</pre>}
                </details>
              ))}
            </section>
          )}

          {mode === "search" && !result.sources?.length && (
            <div className="notice">No matching sources found.</div>
          )}
        </>
      )}
    </div>
  );
}