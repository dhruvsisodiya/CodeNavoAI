import { useState } from "react";

import {
  ReactFlow,
  Background,
  Controls,
  MiniMap,
} from "@xyflow/react";

import "@xyflow/react/dist/style.css";

import dagre from "dagre";
import { LoaderCircle, Network } from "lucide-react";

import { getArchitecture } from "../services/api";

function layoutGraph(data) {
  const graph = new dagre.graphlib.Graph();

  graph.setDefaultEdgeLabel(() => ({}));

  graph.setGraph({
    rankdir: "LR",
    nodesep: 35,
    ranksep: 90,
  });

  data.nodes.forEach((node) => {
    graph.setNode(node.id, {
      width: 210,
      height: 60,
    });
  });

  data.edges.forEach((edge) => {
    graph.setEdge(edge.source, edge.target);
  });

  dagre.layout(graph);

  const nodes = data.nodes.map((node) => {
    const position = graph.node(node.id);

    return {
      id: node.id,
      position: {
        x: position.x - 105,
        y: position.y - 30,
      },
      data: {
        label: `${node.label} (${node.language})`,
      },
      sourcePosition: "right",
      targetPosition: "left",
      style: {
        width: 210,
        height: 60,
        background: "#172554",
        color: "#e2e8f0",
        border: "1px solid #3b82f6",
        borderRadius: 8,
        fontSize: 11,
      },
    };
  });

  const edges = data.edges.map((edge) => ({
    id: edge.id,
    source: edge.source,
    target: edge.target,
    style: {
      stroke: "#64748b",
    },
  }));

  return { nodes, edges };
}

export default function Architecture() {
  const [result, setResult] = useState(null);
  const [graph, setGraph] = useState({
    nodes: [],
    edges: [],
  });

  const [selected, setSelected] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleAnalyze() {
    setLoading(true);
    setError("");
    setResult(null);
    setSelected(null);

    try {
      const data = await getArchitecture();

      setGraph(layoutGraph(data));
      setResult(data);
    } catch (err) {
      const detail = err.response?.data?.detail;

      setError(
        typeof detail === "string"
          ? detail
          : "Architecture analysis failed."
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <div>
      <h1>Repository Architecture</h1>

      <p className="subtitle">
        Visualize internal dependencies across Python,
        JavaScript and TypeScript files.
      </p>

      <section className="panel">
        <h2>
          <Network size={23} />
          Dependency Graph
        </h2>

        <p>
          Explore statically detected imports and relationships.
        </p>

        <button onClick={handleAnalyze} disabled={loading}>
          {loading ? (
            <>
              <LoaderCircle className="spin" size={18} />
              Building Graph...
            </>
          ) : (
            "Analyze Architecture"
          )}
        </button>
      </section>

      {error && <div className="error">{error}</div>}

      {result && (
        <>
          <div className="stats-grid">
            <div className="stat-card">
              <span>Modules</span>
              <strong>{result.total_nodes}</strong>
            </div>

            <div className="stat-card">
              <span>Dependencies</span>
              <strong>{result.total_edges}</strong>
            </div>

            <div className="stat-card">
              <span>Circular Dependencies</span>
              <strong>
                {result.circular_dependencies?.length ?? 0}
              </strong>
            </div>
          </div>

          <section className="panel">
            <h2>Interactive Architecture Graph</h2>

            <div className="graph-container">
              <ReactFlow
                nodes={graph.nodes}
                edges={graph.edges}
                fitView
                nodesDraggable={false}
                nodesConnectable={false}
                colorMode="dark"
                minZoom={0.05}
                onNodeClick={(_, node) => {
                  setSelected(
                    result.nodes.find((item) => item.id === node.id)
                  );
                }}
              >
                <Background />
                <Controls />
                <MiniMap />
              </ReactFlow>
            </div>

            {selected && (
              <div className="notice">
                <strong>{selected.id}</strong>
                <p>Language: {selected.language}</p>
                <p>Incoming dependencies: {selected.incoming}</p>
                <p>Outgoing dependencies: {selected.outgoing}</p>
              </div>
            )}
          </section>

          <section className="panel">
            <h2>Most Connected Modules</h2>

            {result.important_modules?.map((module, index) => (
              <div className="timeline-step" key={index}>
                {index + 1}.{" "}
                {module.id || module.file || module.module ||
                  module.name || JSON.stringify(module)}
              </div>
            ))}
          </section>

          {result.has_circular_dependencies && (
            <section className="panel">
              <h2>Circular Dependency Groups</h2>

              {result.circular_dependencies.map((group, index) => (
                <pre key={index}>{JSON.stringify(group, null, 2)}</pre>
              ))}
            </section>
          )}
        </>
      )}
    </div>
  );
}