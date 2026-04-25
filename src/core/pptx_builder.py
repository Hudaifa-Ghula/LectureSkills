from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_VERTICAL_ANCHOR
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE
from pptx.util import Inches, Pt

from src.core.project import Project


class PptxBuilder:
    def _theme_key(self, theme_path: Path | None, project: Project | None) -> str:
        if project and project.theme_mode == "built_in" and project.theme_name:
            return project.theme_name
        if theme_path:
            return theme_path.stem.lower()
        return "midnight_executive"

    def _find_layout(self, presentation: Presentation, candidates: list[str], fallback_index: int) -> object:
        for layout in presentation.slide_layouts:
            if layout.name and layout.name.strip().lower() in {candidate.lower() for candidate in candidates}:
                return layout
        index = min(fallback_index, len(presentation.slide_layouts) - 1)
        return presentation.slide_layouts[index]

    def _pick_layouts(self, presentation: Presentation) -> dict[str, object]:
        return {
            "title": self._find_layout(presentation, ["Title Slide", "Title"], 0),
            "section": self._find_layout(presentation, ["Section Header", "Section"], 1),
            "interlude": self._find_layout(presentation, ["Section Header", "Section"], 1),
            "content": self._find_layout(presentation, ["Title and Content", "Content"], 1),
            "interactive": self._find_layout(presentation, ["Title and Content", "Content"], 1),
            "closing": self._find_layout(presentation, ["Title and Content", "Closing"], 1),
            "quote": self._find_layout(presentation, ["Title and Content", "Content"], 1),
        }

    def _set_title(self, slide, text: str) -> None:
        if slide.shapes.title:
            slide.shapes.title.text = text
            return
        raise RuntimeError("Template doesn't have usable layouts")

    def _iter_text_shapes(self, slide):
        for shape in slide.shapes:
            if getattr(shape, "has_text_frame", False):
                yield shape

    def _apply_font(self, shape, font_name: str, color: RGBColor, size_pt: int | None = None) -> None:
        for paragraph in shape.text_frame.paragraphs:
            for run in paragraph.runs:
                run.font.name = font_name
                run.font.color.rgb = color
                if size_pt:
                    run.font.size = Pt(size_pt)
            if not paragraph.runs:
                paragraph.font.name = font_name
                paragraph.font.color.rgb = color
                if size_pt:
                    paragraph.font.size = Pt(size_pt)

    def _set_body(self, slide, bullets: list[str]) -> None:
        for placeholder in slide.placeholders:
            if placeholder.placeholder_format.idx != 0 and hasattr(placeholder, "text_frame"):
                text_frame = placeholder.text_frame
                text_frame.clear()
                for index, bullet in enumerate(bullets):
                    paragraph = text_frame.paragraphs[0] if index == 0 else text_frame.add_paragraph()
                    paragraph.text = bullet
                    if len(bullets) == 1:
                        paragraph.alignment = PP_ALIGN.CENTER
                
                if len(bullets) == 1:
                    text_frame.vertical_anchor = MSO_VERTICAL_ANCHOR.MIDDLE
                return
        if bullets:
            raise RuntimeError("Template doesn't have usable layouts")

    def _set_interactive_body(self, slide, instruction: str) -> None:
        for placeholder in slide.placeholders:
            if placeholder.placeholder_format.idx != 0 and hasattr(placeholder, "text_frame"):
                text_frame = placeholder.text_frame
                text_frame.clear()
                paragraph = text_frame.paragraphs[0]
                paragraph.text = instruction
                paragraph.alignment = PP_ALIGN.CENTER
                if paragraph.runs:
                    for run in paragraph.runs:
                        run.font.italic = True
                else:
                    paragraph.font.italic = True
                return
        raise RuntimeError("Template doesn't have usable layouts")

    def _set_quote_body(self, slide, text: str, attribution: str | None) -> None:
        for placeholder in slide.placeholders:
            if placeholder.placeholder_format.idx != 0 and hasattr(placeholder, "text_frame"):
                text_frame = placeholder.text_frame
                text_frame.clear()
                
                # Main quote text
                p = text_frame.paragraphs[0]
                p.text = f'"{text}"'
                p.alignment = PP_ALIGN.CENTER
                p.font.italic = True
                
                # Attribution
                if attribution:
                    p2 = text_frame.add_paragraph()
                    p2.text = f"— {attribution}"
                    p2.alignment = PP_ALIGN.CENTER
                
                text_frame.vertical_anchor = MSO_VERTICAL_ANCHOR.MIDDLE
                return
        raise RuntimeError("Template doesn't have usable layouts")

    def _apply_built_in_theme(self, slide, slide_type: str, theme_key: str, presentation: Presentation) -> None:
        if theme_key == "midnight_executive":
            bg = slide.background.fill
            bg.solid()
            bg.fore_color.rgb = RGBColor(0x1E, 0x27, 0x61)

            if slide_type in ["title", "section", "interlude", "closing"]:
                bar = slide.shapes.add_shape(
                    MSO_AUTO_SHAPE_TYPE.RECTANGLE,
                    0, presentation.slide_height - Inches(0.5),
                    presentation.slide_width, Inches(0.5)
                )
                bar.fill.solid()
                bar.fill.fore_color.rgb = RGBColor(0xCA, 0xDC, 0xFC)
                bar.line.fill.background()

            for shape in self._iter_text_shapes(slide):
                size = 36 if shape == slide.shapes.title else 22
                self._apply_font(shape, "Georgia" if shape == slide.shapes.title else "Calibri", RGBColor(255, 255, 255), size)

        elif theme_key == "coral_energy":
            bg = slide.background.fill
            bg.solid()
            bg.fore_color.rgb = RGBColor(0x2F, 0x3C, 0x7E)

            if slide_type in ["title", "section", "interlude"]:
                stripe = slide.shapes.add_shape(
                    MSO_AUTO_SHAPE_TYPE.RECTANGLE,
                    0, 0, Inches(0.5), presentation.slide_height
                )
                stripe.fill.solid()
                stripe.fill.fore_color.rgb = RGBColor(0xF9, 0x61, 0x67)
                stripe.line.fill.background()

            for shape in self._iter_text_shapes(slide):
                size = 40 if shape == slide.shapes.title else 20
                self._apply_font(shape, "Arial Black" if shape == slide.shapes.title else "Arial", RGBColor(0xF9, 0xE7, 0x95), size)

        elif theme_key == "charcoal_minimal":
            bg = slide.background.fill
            bg.solid()
            bg.fore_color.rgb = RGBColor(0xF2, 0xF2, 0xF2)

            if slide.shapes.title and slide_type in ["title", "section", "interlude"]:
                title_shape = slide.shapes.title
                line = slide.shapes.add_shape(
                    MSO_AUTO_SHAPE_TYPE.RECTANGLE,
                    title_shape.left, title_shape.top + title_shape.height,
                    Inches(2), Inches(0.08)
                )
                line.fill.solid()
                line.fill.fore_color.rgb = RGBColor(0x36, 0x45, 0x4F)
                line.line.fill.background()

            for shape in self._iter_text_shapes(slide):
                size = 32 if shape == slide.shapes.title else 20
                self._apply_font(shape, "Segoe UI", RGBColor(0x21, 0x21, 0x21), size)

        elif theme_key == "ocean_gradient":
            bg = slide.background.fill
            bg.solid()
            bg.fore_color.rgb = RGBColor(0x02, 0x80, 0x90)

            if slide_type in ["title", "section", "interlude", "closing"]:
                triangle = slide.shapes.add_shape(
                    MSO_AUTO_SHAPE_TYPE.RIGHT_TRIANGLE,
                    presentation.slide_width - Inches(3), presentation.slide_height - Inches(3),
                    Inches(3), Inches(3)
                )
                triangle.rotation = 90
                triangle.fill.solid()
                triangle.fill.fore_color.rgb = RGBColor(0x00, 0xA8, 0x96)
                triangle.line.fill.background()

            for shape in self._iter_text_shapes(slide):
                size = 34 if shape == slide.shapes.title else 22
                self._apply_font(shape, "Trebuchet MS", RGBColor(0xF0, 0xF3, 0xBD), size)
        else:
            bg = slide.background.fill
            bg.solid()
            bg.fore_color.rgb = RGBColor(255, 255, 255)
            for shape in self._iter_text_shapes(slide):
                size = 28 if shape == slide.shapes.title else 20
                self._apply_font(shape, "Calibri", RGBColor(0x33, 0x33, 0x33), size)

    def _insert_logo(self, slide, project: Project | None) -> None:
        if not project or not project.include_logo_on_title or not project.logo_path:
            return
        logo_path = Path(project.logo_path)
        if not logo_path.exists():
            return
        slide.shapes.add_picture(str(logo_path), Inches(8.5), Inches(0.4), width=Inches(1.0))

    def build(self, slides: list[dict], output_path: Path, theme_path: Path | None = None, project: Project | None = None) -> None:
        presentation = Presentation(str(theme_path)) if theme_path and theme_path.exists() else Presentation()
        layouts = self._pick_layouts(presentation)
        theme_key = self._theme_key(theme_path, project)

        for index, slide_data in enumerate(slides):
            layout = layouts.get(slide_data["type"], presentation.slide_layouts[0])
            slide = presentation.slides.add_slide(layout)
            self._set_title(slide, slide_data.get("title", ""))

            if slide_data["type"] == "title":
                subtitle = slide_data.get("subtitle")
                if subtitle:
                    for placeholder in slide.placeholders:
                        if placeholder.placeholder_format.idx != 0 and hasattr(placeholder, "text"):
                            placeholder.text = subtitle
                            break
                if slide_data.get("footer"):
                    self._set_body(slide, [slide_data["footer"]])
                if project:
                    self._insert_logo(slide, project)
            elif slide_data["type"] in {"content", "closing"}:
                self._set_body(slide, slide_data.get("bullets", []))
            elif slide_data["type"] == "interactive":
                self._set_interactive_body(slide, slide_data.get("instruction", ""))
            elif slide_data["type"] == "quote":
                self._set_quote_body(slide, slide_data.get("text", ""), slide_data.get("attribution"))

            if not project or project.theme_mode == "built_in":
                self._apply_built_in_theme(slide, slide_data["type"], theme_key, presentation)
            elif index == 0 and project.include_logo_on_title:
                self._insert_logo(slide, project)

        output_path.parent.mkdir(parents=True, exist_ok=True)
        presentation.save(str(output_path))
