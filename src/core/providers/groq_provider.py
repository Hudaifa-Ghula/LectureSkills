from __future__ import annotations

class GroqProvider:
    def __init__(self, api_key: str) -> None:
        self.api_key = api_key

    def generate(self, system_prompt: str, user_prompt: str, model_name: str) -> str:
        if not self.api_key:
            raise RuntimeError("Groq API key is missing.")
        try:
            from groq import Groq
        except ImportError as exc:
            raise RuntimeError("groq is not installed.") from exc

        client = Groq(api_key=self.api_key)
        completion = client.chat.completions.create(
            model=model_name,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
        return completion.choices[0].message.content.strip()
