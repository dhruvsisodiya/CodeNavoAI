import os

import httpx
from dotenv import load_dotenv

load_dotenv()


class LLMService:

    def __init__(self):

        self.gemini_key = os.getenv("GEMINI_API_KEY")
        self.groq_key = os.getenv("GROQ_API_KEY")

        self.gemini_model = os.getenv(
            "GEMINI_MODEL", "gemini-3.5-flash-lite"
        )

        self.groq_model = os.getenv(
            "GROQ_MODEL", "openai/gpt-oss-120b"
        )

    def call_gemini(self, prompt):

        url = (
            "https://generativelanguage.googleapis.com/v1beta/"
            f"models/{self.gemini_model}:generateContent"
        )

        response = httpx.post(
            url,
            headers={"x-goog-api-key": self.gemini_key},
            json={
                "contents": [
                    {"parts": [{"text": prompt}]}
                ]
            },
            timeout=60,
        )

        response.raise_for_status()

        parts = response.json()["candidates"][0]["content"]["parts"]

        return "\n".join(
            part["text"] for part in parts if "text" in part
        )

    def call_groq(self, prompt):

        response = httpx.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {self.groq_key}"
            },
            json={
                "model": self.groq_model,
                "messages": [
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.2,
            },
            timeout=60,
        )

        response.raise_for_status()

        return response.json()["choices"][0]["message"]["content"]

    def generate(self, prompt):

        errors = []

        providers = [
            ("gemini", self.gemini_key, self.call_gemini),
            ("groq", self.groq_key, self.call_groq),
        ]

        for name, key, generate_answer in providers:

            if not key:
                continue

            try:

                answer = generate_answer(prompt)

                if not isinstance(answer, str) or not answer.strip():
                    raise ValueError("Invalid or empty response")

                return {
                    "answer": answer,
                    "provider": name,
                }

            except (
                httpx.HTTPError,
                ValueError,
                KeyError,
                IndexError,
                TypeError,
            ) as error:

                errors.append(
                    f"{name}: {type(error).__name__}"
                )

        raise RuntimeError(
            "No LLM provider available. " + ", ".join(errors)
        )