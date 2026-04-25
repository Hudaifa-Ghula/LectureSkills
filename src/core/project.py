from __future__ import annotations

import json
import shutil
import uuid
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def slugify(value: str) -> str:
    cleaned = "".join(ch.lower() if ch.isalnum() else "-" for ch in value.strip())
    return "-".join(part for part in cleaned.split("-") if part) or "project"


@dataclass
class Project:
    id: str
    title: str
    slug: str
    language: str = ""
    duration_minutes: int = 60
    university: str | None = None
    logo_path: str | None = None
    include_logo_on_title: bool = False
    theme_mode: str = "built_in"
    theme_name: str = "midnight_executive"
    custom_theme_path: str | None = None
    provider_name: str = "gemini"
    model_name: str = "gemini-2.0-flash"
    status: str = "draft"
    created_at: str = ""
    updated_at: str = ""

    @property
    def folder_name(self) -> str:
        return f"{self.slug}-{self.id[:8]}"


class ProjectManager:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.root.mkdir(parents=True, exist_ok=True)

    def create_project(self, title: str) -> Project:
        project = Project(
            id=str(uuid.uuid4()),
            title=title.strip() or "Untitled Lecture",
            slug=slugify(title),
            created_at=utc_now(),
            updated_at=utc_now(),
        )
        self.save_project(project)
        return project

    def list_projects(self) -> list[Project]:
        projects: list[Project] = []
        for folder in self.root.iterdir():
            if folder.is_dir():
                project = self.load_project(folder)
                if project:
                    projects.append(project)
        return sorted(projects, key=lambda item: item.updated_at, reverse=True)

    def get_project_path(self, project: Project) -> Path:
        return self.root / project.folder_name

    def save_project(self, project: Project) -> None:
        project.updated_at = utc_now()
        if not project.created_at:
            project.created_at = project.updated_at
        folder = self.get_project_path(project)
        (folder / "resources").mkdir(parents=True, exist_ok=True)
        (folder / "project.json").write_text(json.dumps(asdict(project), indent=2), encoding="utf-8")

    def load_project(self, folder: Path) -> Project | None:
        metadata_path = folder / "project.json"
        if not metadata_path.exists():
            return None
        try:
            data = json.loads(metadata_path.read_text(encoding="utf-8"))
            return Project(**data)
        except (OSError, json.JSONDecodeError, TypeError):
            return None

    def delete_project(self, project: Project) -> None:
        folder = self.get_project_path(project)
        if folder.exists():
            shutil.rmtree(folder)

    def copy_resources(self, project: Project, file_paths: list[str]) -> list[Path]:
        folder = self.get_project_path(project) / "resources"
        folder.mkdir(parents=True, exist_ok=True)
        copied: list[Path] = []
        for raw_path in file_paths:
            source = Path(raw_path)
            if not source.exists():
                continue
            target = folder / source.name
            shutil.copy2(source, target)
            copied.append(target)
        return copied
