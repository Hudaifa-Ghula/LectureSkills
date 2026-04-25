from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass
class AppSettings:
    default_provider: str = "gemini"
    default_model_gemini: str = "gemini-2.0-flash"
    default_model_groq: str = "llama-3.3-70b-versatile"
    default_model_openrouter: str = "google/gemini-2.0-flash-exp:free"
    projects_root: str = "projects"
    last_open_project_id: str | None = None
    gemini_api_key: str = ""
    groq_api_key: str = ""
    openrouter_api_key: str = ""
    university_name: str = ""
    university_logo_path: str = ""


class SettingsManager:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self.save(AppSettings())

    def load(self) -> AppSettings:
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return AppSettings()
        return AppSettings(**{**asdict(AppSettings()), **data})

    def save(self, settings: AppSettings) -> None:
        self.path.write_text(json.dumps(asdict(settings), indent=2), encoding="utf-8")
