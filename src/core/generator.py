from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from src.core.ai_client import get_provider
from src.core.project import Project
from src.core.settings import AppSettings
from src.core.slide_schema import SlideValidationError, validate_slide_json


@dataclass
class GenerationArtifacts:
    outline_md: str
    notes_md: str
    slides: list[dict]


class LectureGenerator:
    OUTLINE_SINGLE_PASS_LIMIT = 20000
    OUTLINE_CHUNK_SIZE = 12000
    OUTLINE_CHUNK_OVERLAP = 800
    NOTES_SOURCE_LIMIT = 100000  # Large context window for slides and notes

    OUTLINE_SUMMARY_BATCH_LIMIT = 16000

    def __init__(self, skills_dir: Path) -> None:
        self.skills_dir = skills_dir

    def _load_skill(self, filename: str) -> str:
        path = self.skills_dir / filename
        if not path.exists():
            raise RuntimeError(f"Missing skill file: {filename}")
        return path.read_text(encoding="utf-8")

    def _chunk_text(self, text: str, chunk_size: int, overlap: int) -> list[str]:
        normalized = text.strip()
        if len(normalized) <= chunk_size:
            return [normalized] if normalized else []

        chunks: list[str] = []
        start = 0
        text_length = len(normalized)
        while start < text_length:
            end = min(start + chunk_size, text_length)
            if end < text_length:
                split_candidates = [
                    normalized.rfind("\n## ", start, end),
                    normalized.rfind("\n# ", start, end),
                    normalized.rfind("\n\n", start, end),
                    normalized.rfind(". ", start, end),
                ]
                split_at = max(candidate for candidate in split_candidates if candidate != -1) if any(
                    candidate != -1 for candidate in split_candidates
                ) else -1
                if split_at > start + (chunk_size // 2):
                    end = split_at + 1
            chunks.append(normalized[start:end].strip())
            if end >= text_length:
                break
            start = max(end - overlap, start + 1)
        return [chunk for chunk in chunks if chunk]

    def _build_outline_chunk_prompt(self, chunk_text: str, project: Project, chunk_index: int, chunk_count: int) -> str:
        parts = [
            f"Lecture title: {project.title}",
            f"Target duration: {project.duration_minutes} minutes",
            f"University: {project.university or 'N/A'}",
            f"Chunk: {chunk_index} of {chunk_count}",
        ]
        if project.language:
            parts.append(f"Language: {project.language}")
        parts += [
            "",
            "Source chunk:",
            chunk_text,
            "",
            "Return a concise chunk digest in Markdown with these headings:",
            "## Main Topics",
            "## Key Concepts",
            "## Important Examples",
            "## Teaching Notes",
        ]
        return "\n".join(parts)

    def _build_outline_synthesis_prompt(self, summaries: list[str], project: Project) -> str:
        parts = [
            f"Title: {project.title}",
            f"Duration: {project.duration_minutes} minutes",
            f"University: {project.university or 'N/A'}",
            f"Theme: {project.theme_name}",
        ]
        if project.language:
            parts.append(f"Language: {project.language}")
        parts += ["", "Chunk summaries:"]
        for index, summary in enumerate(summaries, start=1):
            parts += ["", f"### Chunk {index}", summary]
        return "\n".join(parts)

    def _build_outline_merge_prompt(self, summaries: list[str], project: Project, batch_index: int, batch_count: int) -> str:
        parts = [
            f"Lecture title: {project.title}",
            f"Target duration: {project.duration_minutes} minutes",
            f"Summary batch: {batch_index} of {batch_count}",
        ]
        if project.language:
            parts.append(f"Language: {project.language}")
        parts += ["", "Chunk summaries to merge:"]
        for index, summary in enumerate(summaries, start=1):
            parts += ["", f"### Summary {index}", summary]
        parts += [
            "",
            "Return a compressed Markdown digest with these headings:",
            "## Main Topics",
            "## Key Concepts",
            "## Important Examples",
            "## Teaching Notes",
            "Keep it concise while preserving the most teachable material.",
        ]
        return "\n".join(parts)

    def _batch_summaries(self, summaries: list[str], max_chars: int) -> list[list[str]]:
        batches: list[list[str]] = []
        current: list[str] = []
        current_len = 0
        for summary in summaries:
            addition = len(summary) + 16
            if current and current_len + addition > max_chars:
                batches.append(current)
                current = [summary]
                current_len = addition
            else:
                current.append(summary)
                current_len += addition
        if current:
            batches.append(current)
        return batches

    def _build_user_prompt(self, extracted_text: str, project: Project, outline: str = "", notes: str = "") -> str:
        parts = [
            f"Title: {project.title}",
            f"Duration: {project.duration_minutes} minutes",
            f"University: {project.university or 'N/A'}",
            f"Theme: {project.theme_name}",
        ]
        if project.language:
            parts.append(f"Language: {project.language}")
        parts += ["", "Source material:", extracted_text]
        if outline:
            parts += ["", "Approved outline:", outline]
        if notes:
            parts += ["", "Lecture notes:", notes]
        return "\n".join(parts)

    def _generate_text(self, project: Project, settings: AppSettings, system_prompt: str, user_prompt: str) -> str:
        if project.provider_name == "gemini":
            api_key = settings.gemini_api_key.strip()
        elif project.provider_name == "openrouter":
            api_key = settings.openrouter_api_key.strip()
        else:
            api_key = settings.groq_api_key.strip()
            # Friendly fallback for mis-saved Groq keys that ended up in the Gemini field.
            if not api_key and settings.gemini_api_key.strip().startswith("gsk_"):
                api_key = settings.gemini_api_key.strip()
        provider = get_provider(project.provider_name, api_key)
        return provider.generate(system_prompt, user_prompt, project.model_name)

    def generate_outline(self, extracted_text: str, project: Project, settings: AppSettings) -> str:
        if len(extracted_text) > self.OUTLINE_SINGLE_PASS_LIMIT:
            return self._generate_outline_chunked(extracted_text, project, settings)
        return self._generate_text(
            project,
            settings,
            self._load_skill("outline_generator.md"),
            self._build_user_prompt(extracted_text, project),
        )

    def _generate_outline_chunked(self, extracted_text: str, project: Project, settings: AppSettings) -> str:
        chunks = self._chunk_text(extracted_text, self.OUTLINE_CHUNK_SIZE, self.OUTLINE_CHUNK_OVERLAP)
        if not chunks:
            raise RuntimeError("No source text available for outline generation.")

        chunk_summaries: list[str] = []
        for index, chunk in enumerate(chunks, start=1):
            summary = self._generate_text(
                project,
                settings,
                self._load_skill("outline_generator.md"),
                self._build_outline_chunk_prompt(chunk, project, index, len(chunks)),
            )
            chunk_summaries.append(summary)

        while len(chunk_summaries) > 1:
            batches = self._batch_summaries(chunk_summaries, self.OUTLINE_SUMMARY_BATCH_LIMIT)
            if len(batches) == 1:
                break
            merged_summaries: list[str] = []
            for batch_index, batch in enumerate(batches, start=1):
                merged = self._generate_text(
                    project,
                    settings,
                    self._load_skill("outline_generator.md"),
                    self._build_outline_merge_prompt(batch, project, batch_index, len(batches)),
                )
                merged_summaries.append(merged)
            chunk_summaries = merged_summaries

        return self._generate_text(
            project,
            settings,
            self._load_skill("outline_generator.md"),
            self._build_outline_synthesis_prompt(chunk_summaries, project),
        )

    def generate_notes(self, extracted_text: str, outline_md: str, project: Project, settings: AppSettings) -> str:
        # Notes primarily work from the outline. Only send truncated source for reference.
        truncated = extracted_text[:self.NOTES_SOURCE_LIMIT]
        if len(extracted_text) > self.NOTES_SOURCE_LIMIT:
            truncated += "\n\n[Source material truncated. Focus on the approved outline above.]"
        return self._generate_text(
            project,
            settings,
            self._load_skill("lecture_notes_writer.md"),
            self._build_user_prompt(truncated, project, outline=outline_md),
        )

    def generate_slides(self, extracted_text: str, outline_md: str, notes_md: str, project: Project, settings: AppSettings) -> list[dict]:
        truncated = extracted_text[:self.NOTES_SOURCE_LIMIT]
        if len(extracted_text) > self.NOTES_SOURCE_LIMIT:
            truncated += "\n\n[Source material truncated. Use the outline and notes, but refer to this for raw facts.]"
        
        target_count = max(40, (project.duration_minutes // 60) * 45)
        extra_instruction = (
            f"\n\nCRITICAL: You MUST generate at least {target_count} slides for this {project.duration_minutes} minute lecture. "
            "A short deck of 15-20 slides is a FAILURE. Go deep into every sub-topic. "
            "Do NOT include example or theme preview slides."
        )
        
        response = self._generate_text(
            project,
            settings,
            self._load_skill("slide_content_creator.md"),
            self._build_user_prompt(truncated, project, outline=outline_md, notes=notes_md) + extra_instruction,
        )
        try:
            return validate_slide_json(response)
        except SlideValidationError:
            repair_prompt = (
                "Return corrected JSON only. The previous answer failed schema validation.\n\n"
                f"Original response:\n{response}"
            )
            repaired = self._generate_text(project, settings, self._load_skill("slide_content_creator.md"), repair_prompt)
            return validate_slide_json(repaired)

    def save_artifacts(self, project_dir: Path, artifacts: GenerationArtifacts) -> None:
        (project_dir / "outline.md").write_text(artifacts.outline_md, encoding="utf-8")
        (project_dir / "lecture_notes.md").write_text(artifacts.notes_md, encoding="utf-8")
        (project_dir / "slides_data.json").write_text(json.dumps(artifacts.slides, indent=2), encoding="utf-8")
