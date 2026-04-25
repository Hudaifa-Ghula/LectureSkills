from __future__ import annotations

class GeminiProvider:
    def __init__(self, api_key: str) -> None:
        self.api_key = api_key

    def generate(self, system_prompt: str, user_prompt: str, model_name: str) -> str:
        if not self.api_key:
            raise RuntimeError("Gemini API key is missing.")
        try:
            import google.generativeai as genai
        except ImportError as exc:
            raise RuntimeError("google-generativeai is not installed.") from exc

        genai.configure(api_key=self.api_key)
        model = genai.GenerativeModel(model_name=model_name, system_instruction=system_prompt)
        response = model.generate_content(user_prompt)
        return getattr(response, "text", "").strip()
