import json

from backend.app.services.llm_service import LLMService


class AgentPlanner:

    def __init__(self):
        self.llm = LLMService()

        self.allowed_actions = {
            "repository_info",
            "search_code",
            "explain_code",
            "analyze_repository",
            "suggest_fixes"
        }

    def plan_steps(self, question: str):

        prompt = f"""
You are the task planner for CodeNavoAI.

Create an execution plan for the user's question.

Available actions:

repository_info:
Get indexed repository information.

search_code:
Locate functions, classes or files.

explain_code:
Explain code, features and algorithms.

analyze_repository:
Detect potential security vulnerabilities,
bugs and code quality issues.

suggest_fixes:
Review static analysis findings, explain issues
and suggest possible code improvements.

Rules:
- Select only available actions.
- Select between one and five actions.
- Avoid duplicate actions.
- Return only a JSON array of action names.
- suggest_fixes already performs static analysis.
- Do not select analyze_repository before
  suggest_fixes unless a full analysis report
  is explicitly requested.

Examples:

Find and explain a function:
["search_code", "explain_code"]

Check for security vulnerabilities:
["analyze_repository"]

Suggest fixes for security issues:
["suggest_fixes"]

Explain the architecture and suggest improvements:
["explain_code", "suggest_fixes"]

User question:
{question}
"""

        try:
            result = self.llm.generate(prompt)

            answer = result["answer"].strip()

            if answer.startswith("```"):
                answer = answer.replace("```json", "")
                answer = answer.replace("```", "").strip()

            actions = json.loads(answer)

            if isinstance(actions, list):

                valid_actions = []

                for action in actions:
                    if (
                        isinstance(action, str)
                        and action in self.allowed_actions
                        and action not in valid_actions
                    ):
                        valid_actions.append(action)

                if valid_actions:
                    return valid_actions[:5]

        except (RuntimeError, ValueError, TypeError):
            pass

        return ["explain_code"]

    def plan(self, question: str):
        return self.plan_steps(question)[0]