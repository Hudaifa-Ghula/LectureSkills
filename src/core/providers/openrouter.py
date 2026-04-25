from __future__ import annotations

import json
import urllib.request
import urllib.error


class OpenRouterProvider:
    """OpenRouter.ai provider — one API key, access to many models (some free)."""

    API_URL = "https://openrouter.ai/api/v1/chat/completions"

    def __init__(self, api_key: str) -> None:
        self.api_key = api_key

    def generate(self, system_prompt: str, user_prompt: str, model_name: str) -> str:
        if not self.api_key:
            raise RuntimeError("OpenRouter API key is missing.")

        payload = json.dumps({
            "model": model_name,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }).encode("utf-8")

        request = urllib.request.Request(
            self.API_URL,
            data=payload,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://github.com/lecturerskill",
                "X-Title": "LecturerSkill",
            },
            method="POST",
        )

        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                result = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace") if exc.fp else ""
            raise RuntimeError(f"OpenRouter API error {exc.code}: {body}") from exc
        except urllib.error.URLError as exc:
            raise RuntimeError(f"OpenRouter connection error: {exc.reason}") from exc

        choices = result.get("choices", [])
        if not choices:
            error_msg = result.get("error", {}).get("message", "No choices returned.")
            raise RuntimeError(f"OpenRouter error: {error_msg}\nFull response: {json.dumps(result)}")
        return choices[0].get("message", {}).get("content", "").strip()
