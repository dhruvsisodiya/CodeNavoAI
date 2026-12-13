import json

from backend.app.services.llm_service import LLMService


class AgentPlanner:

    def __init__(self):
        self.llm = LLMService()

        self.allowed_actions = {
            "repository_info",
            "search_code",
            "explain_code"
        }

    def plan_steps(self, question: str):

        prompt = f"""
You are the task planner for CodeNavoAI.

Create a short execution plan for the user's question.

Available actions:

repository_info: Get indexed repository information.
search_code: Locate functions, classes or files.
explain_code: Explain code and algorithms.

Rules:
- Select only available actions.
- Select between one and three actions.
- Avoid duplicate actions.
- Return only a JSON array of action names.

Example:
["search_code", "explain_code"]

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
                    return valid_actions[:3]

        except (RuntimeError, ValueError, TypeError):
            pass

        return ["explain_code"]

    def plan(self, question: str):
        return self.plan_steps(question)[0]