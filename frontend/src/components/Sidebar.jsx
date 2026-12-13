import {
  LayoutDashboard,
  MessageSquare,
  Search,
  ShieldCheck,
  Network,
  FlaskConical,
  Bot,
  GitBranch,
  Wrench,
  Code2,
} from "lucide-react";

const items = [
  { id: "dashboard", label: "Overview", icon: LayoutDashboard },
  { id: "chat", label: "AI Assistant", icon: MessageSquare },
  { id: "search", label: "Code Search", icon: Search },
  { id: "security", label: "Security Audit", icon: ShieldCheck },
  { id: "fixes", label: "AI Fixes", icon: Wrench },
  { id: "architecture", label: "Architecture", icon: Network },
  { id: "tests", label: "Test Generator", icon: FlaskConical },
  { id: "agent", label: "AI Agent", icon: Bot },
];

export default function Sidebar({ active, setActive }) {
  return (
    <aside className="sidebar">
      <div className="brand">
        <div className="brand-icon">
          <Code2 size={26} />
        </div>

        <div>
          <h2>CodeNavoAI</h2>
          <span>Codebase Intelligence</span>
        </div>
      </div>

      <div className="nav-heading">WORKSPACE</div>

      <nav>
        {items.map(({ id, label, icon: Icon }) => (
          <button
            key={id}
            className={`nav-item ${active === id ? "active" : ""}`}
            onClick={() => setActive(id)}
          >
            <Icon size={19} />
            {label}
          </button>
        ))}
      </nav>

      <div className="sidebar-footer">
        <a
          href="https://github.com/dhruvsisodiya/CodeNavoAI"
          target="_blank"
          rel="noreferrer"
        >
          <GitBranch size={18} />
          GitHub Repository
        </a>

        <small>CodeNavoAI v0.5.0</small>
      </div>
    </aside>
  );
}
