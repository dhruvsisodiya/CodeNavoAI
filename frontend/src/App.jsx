import { lazy, Suspense, useEffect, useState } from "react";
import Sidebar from "./components/Sidebar";
import Dashboard from "./pages/Dashboard";
import { getRepository } from "./services/api";
import "./App.css";

const AIWorkspace = lazy(() => import("./pages/AIWorkspace"));
const Security = lazy(() => import("./pages/Security"));
const Architecture = lazy(() => import("./pages/Architecture"));

export default function App() {
  const [active, setActive] = useState("dashboard");
  const [repository, setRepository] = useState(null);

  useEffect(() => {
    getRepository()
      .then((data) => {
        if (data.indexed) setRepository(data);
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

        <Suspense
          fallback={
            <div className="panel">
              Loading workspace...
            </div>
          }
        >
          {renderWorkspace()}
        </Suspense>
      </main>
    </div>
  );
}