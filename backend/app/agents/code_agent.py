import asyncio
from typing import TypedDict

from langgraph.graph import StateGraph, START, END

from backend.app.services.mcp_client import MCPClient
from backend.app.agents.planner import AgentPlanner


class AgentState(TypedDict, total=False):
    question: str
    plan: list
    current_step: int
    indexed: bool
    repository: str | None
    sources: list
    answer: str
    provider: str | None
    steps: list
    results: list
    analysis: dict
    fixes: dict


class CodeAgent:

    def __init__(self):
        self.mcp_client = MCPClient()
        self.planner = AgentPlanner()
        self.graph = self.build_graph()

    async def plan(self, state: AgentState):

        actions = await asyncio.to_thread(
            self.planner.plan_steps,
            state["question"]
        )

        return {
            "plan": actions,
            "current_step": 0,
            "steps": [f"Created plan: {actions}"]
        }

    async def check_repository(self, state: AgentState):

        result = await self.mcp_client.call_tool(
            "repository_info", {}
        )

        return {
            "indexed": result.get("indexed", False),
            "repository": result.get("repository"),
            "steps": state["steps"] + [
                "Checked repository status"
            ]
        }

    async def execute_step(self, state: AgentState):

        action = state["plan"][state["current_step"]]

        updates = {
            "current_step": state["current_step"] + 1
        }

        answer = ""

        try:

            if action == "repository_info":

                result = {
                    "indexed": state["indexed"],
                    "repository": state.get("repository")
                }

                answer = (
                    f"Indexed repository: {state['repository']}"
                    if state["indexed"]
                    else "No repository is indexed."
                )

            elif not state["indexed"]:

                result = {
                    "error": "Please index a repository first."
                }

                answer = result["error"]

            elif action == "search_code":

                result = await self.mcp_client.call_tool(
                    "search_code",
                    {
                        "query": state["question"],
                        "top_k": 5
                    }
                )

                sources = result.get("sources", [])
                updates["sources"] = sources

                answer = result.get(
                    "error",
                    f"Found {len(sources)} relevant code chunks."
                )

            elif action == "explain_code":

                result = await self.mcp_client.call_tool(
                    "explain_code",
                    {
                        "question": state["question"],
                        "top_k": 5
                    }
                )

                answer = result.get(
                    "answer",
                    result.get("error", "")
                )

                updates["provider"] = result.get("provider")
                updates["sources"] = result.get("sources", [])

            elif action == "analyze_repository":

                result = await self.mcp_client.call_tool(
                    "analyze_repository", {}
                )

                updates["analysis"] = result

                if "error" in result:

                    answer = result["error"]

                elif result.get("status") == "no_python_files":

                    answer = "No supported Python files found."

                else:

                    answer = (
                        "Static analysis completed.\n"
                        f"Analyzed files: "
                        f"{result.get('analyzed_files', 0)}\n"
                        f"Total findings: "
                        f"{result.get('total_issues', 0)}\n"
                        f"Security findings: "
                        f"{result.get('security_issues', 0)}\n"
                        f"Code quality findings: "
                        f"{result.get('quality_issues', 0)}"
                    )

            elif action == "suggest_fixes":

                result = await self.mcp_client.call_tool(
                    "suggest_fixes",
                    {"max_issues": 5}
                )

                updates["fixes"] = result

                if "error" in result:

                    answer = result["error"]

                else:

                    answer = result.get(
                        "answer",
                        "No recommendations available."
                    )

                    updates["provider"] = result.get(
                        "provider"
                    )

            else:

                result = {"error": "Unsupported action"}
                answer = result["error"]

        except Exception:

            result = {"error": "Tool execution failed"}
            answer = result["error"]

        status = "Failed" if "error" in result else "Executed"

        updates["steps"] = state["steps"] + [
            f"{status}: {action}"
        ]

        updates["answer"] = "\n\n".join(
            text for text in [
                state.get("answer", ""),
                answer
            ] if text
        )

        updates["results"] = state["results"] + [
            {
                "action": action,
                "result": result
            }
        ]

        return updates

    def route_next_step(self, state: AgentState):

        if state["current_step"] < len(state["plan"]):
            return "continue"

        return "finish"

    def build_graph(self):

        workflow = StateGraph(AgentState)

        workflow.add_node("plan", self.plan)

        workflow.add_node(
            "check_repository",
            self.check_repository
        )

        workflow.add_node(
            "execute_step",
            self.execute_step
        )

        workflow.add_edge(START, "plan")

        workflow.add_edge(
            "plan",
            "check_repository"
        )

        workflow.add_edge(
            "check_repository",
            "execute_step"
        )

        workflow.add_conditional_edges(
            "execute_step",
            self.route_next_step,
            {
                "continue": "execute_step",
                "finish": END
            }
        )

        return workflow.compile()

    async def run(self, question: str):

        return await self.graph.ainvoke({
            "question": question,
            "steps": [],
            "results": [],
            "sources": [],
            "analysis": {},
            "fixes": {},
            "provider": None,
            "answer": ""
        })