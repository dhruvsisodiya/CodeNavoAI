import { useState } from "react";

import Sidebar from "./components/Sidebar";
import Dashboard from "./pages/Dashboard";

import "./App.css";

export default function App() {
  const [active, setActive] = useState("dashboard");
  const [repository, setRepository] = useState(null);

  return (
    <div className="app-layout">
      <Sidebar active={active} setActive={setActive} />

      <main className="main-content">
        <header className="topbar">
          <span>CodeNavoAI Workspace</span>

          <span className="badge">
            {repository?.repository
              ? "Repository Connected"
              : "No Repository Selected"}
          </span>
        </header>

        {active === "dashboard" ? (
          <Dashboard
            repository={repository}
            setRepository={setRepository}
            setActive={setActive}
          />
        ) : (
          <section className="panel">
            <h1>Workspace under development</h1>
            <p>This feature will be connected in the next batch.</p>
          </section>
        )}
      </main>
    </div>
  );
}