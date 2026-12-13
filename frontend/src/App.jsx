import { useEffect, useState } from "react";

import Sidebar from "./components/Sidebar";
import Dashboard from "./pages/Dashboard";
import AIWorkspace from "./pages/AIWorkspace";
import Security from "./pages/Security";
import Architecture from "./pages/Architecture";

import { getRepository } from "./services/api";

import "./App.css";

export default function App() {
  const [active, setActive] = useState("dashboard");
  const [repository, setRepository] = useState(null);

  useEffect(() => {
    getRepository()
      .then((data) => {
        if (data.indexed) {
          setRepository(data);
        }
      })
      .catch(() => {});
  }, []);

  function renderWorkspace() {
    if (active === "dashboard") {
      return (
        <Dashboard
          repository={repository}
          setRepository={setRepository}
          setActive={setActive}
        />
      );
    }

    if (active === "security" || active === "fixes") {
      return <Security key={active} mode={active} />;
    }

    if (active === "architecture") {
      return <Architecture />;
    }

    return <AIWorkspace key={active} mode={active} />;
  }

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

        {renderWorkspace()}
      </main>
    </div>
  );
}