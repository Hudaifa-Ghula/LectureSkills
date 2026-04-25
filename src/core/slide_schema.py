from __future__ import annotations

import json
from dataclasses import dataclass


@dataclass
class SlideValidationError(Exception):
    message: str

    def __str__(self) -> str:
        return self.message


def _require_str(value: object, field_name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise SlideValidationError(f"Field '{field_name}' must be a non-empty string.")
    return value.strip()


def _optional_str(value: object) -> str | None:
    if value is None:
        return None
    if not isinstance(value, str):
        raise SlideValidationError("Optional text fields must be strings.")
    stripped = value.strip()
    return stripped or None


def _require_bullets(value: object) -> list[str]:
    if not isinstance(value, list):
        raise SlideValidationError("Field 'bullets' must be an array.")
    bullets = [_require_str(item, "bullets[]") for item in value]
    if not 1 <= len(bullets) <= 5:
        raise SlideValidationError("Field 'bullets' must have between 1 and 5 items.")
    return bullets


def validate_slide_json(raw_json: str) -> list[dict]:
    try:
        payload = json.loads(raw_json)
    except json.JSONDecodeError as exc:
        raise SlideValidationError(f"Invalid JSON: {exc.msg}") from exc

    if not isinstance(payload, list):
        raise SlideValidationError("Slide JSON root must be an array.")
    if not payload:
        raise SlideValidationError("Slide JSON array must not be empty.")

    normalized: list[dict] = []
    for item in payload:
        if not isinstance(item, dict):
            raise SlideValidationError("Each slide must be an object.")
        slide_type = _require_str(item.get("type"), "type").lower()
        slide: dict = {"type": slide_type}

        if slide_type == "title":
            slide["title"] = _require_str(item.get("title"), "title")
            slide["subtitle"] = _optional_str(item.get("subtitle"))
            slide["footer"] = _optional_str(item.get("footer"))
        elif slide_type in ("section", "interlude"):
            slide["title"] = _require_str(item.get("title"), "title")
            slide["timing"] = _optional_str(item.get("timing"))
        elif slide_type == "content":
            slide["title"] = _require_str(item.get("title"), "title")
            slide["bullets"] = _require_bullets(item.get("bullets"))
        elif slide_type == "interactive":
            slide["title"] = _require_str(item.get("title"), "title")
            slide["instruction"] = _require_str(item.get("instruction"), "instruction")
        elif slide_type == "closing":
            slide["title"] = _require_str(item.get("title"), "title")
            if "bullets" in item:
                slide["bullets"] = _require_bullets(item.get("bullets"))
        elif slide_type == "quote":
            slide["text"] = _require_str(item.get("text"), "text")
            slide["attribution"] = _optional_str(item.get("attribution"))
        else:
            raise SlideValidationError(f"Unknown slide type: {slide_type}")

        notes = _optional_str(item.get("speaker_notes"))
        if notes:
            slide["speaker_notes"] = notes
        normalized.append(slide)

    if normalized[0]["type"] != "title":
        raise SlideValidationError("First slide must be a title slide.")
    if normalized[-1]["type"] != "closing":
        raise SlideValidationError("Last slide must be a closing slide.")
    if not any(slide["type"] in {"content", "interactive"} for slide in normalized):
        raise SlideValidationError("At least one content or interactive slide is required.")
    return normalized
