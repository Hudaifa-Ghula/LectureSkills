from __future__ import annotations

from pathlib import Path


class ResourceConverter:
    def __init__(self) -> None:
        self._markitdown = None

    def _load_markitdown(self):
        if self._markitdown is None:
            try:
                from markitdown import MarkItDown
            except ImportError:
                self._markitdown = False
            else:
                self._markitdown = MarkItDown()
        return self._markitdown

    def convert_files(self, file_paths: list[Path]) -> str:
        chunks: list[str] = []
        for path in file_paths:
            chunks.append(self.convert_file(path))
        return "\n\n".join(chunk for chunk in chunks if chunk).strip()

    def convert_file(self, path: Path) -> str:
        if path.suffix.lower() in {".md", ".txt"}:
            return path.read_text(encoding="utf-8", errors="ignore")

        client = self._load_markitdown()
        if client:
            result = client.convert(str(path))
            return getattr(result, "text_content", "") or getattr(result, "markdown", "")

        raise RuntimeError(f"Unsupported file or markitdown unavailable for: {path.name}")

    def save_merged_output(self, output_path: Path, content: str) -> None:
        output_path.write_text(content, encoding="utf-8")
