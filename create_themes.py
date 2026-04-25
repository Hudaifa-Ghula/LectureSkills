from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent
THEMES_DIR = ROOT / "themes"


def hex_to_rgb(hex_str: str) -> RGBColor:
    hex_str = hex_str.lstrip('#')
    return RGBColor(int(hex_str[0:2], 16), int(hex_str[2:4], 16), int(hex_str[4:6], 16))


def _set_slide_colors(slide, background: RGBColor) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = background


def _set_title_and_body(slide, title: str, body: str | None = None) -> None:
    if slide.shapes.title:
        slide.shapes.title.text = title
    if body:
        for placeholder in slide.placeholders:
            if placeholder.placeholder_format.idx != 0 and hasattr(placeholder, "text"):
                placeholder.text = body
                break


def _apply_midnight_executive(slide, presentation) -> None:
    bg = hex_to_rgb("1E2761")
    accent = hex_to_rgb("CADCFC")
    text = hex_to_rgb("FFFFFF")
    
    _set_slide_colors(slide, bg)
    
    bar = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.RECTANGLE,
        0, presentation.slide_height - Inches(0.5),
        presentation.slide_width, Inches(0.5)
    )
    bar.fill.solid()
    bar.fill.fore_color.rgb = accent
    bar.line.fill.background()
    
    for shape in slide.shapes:
        if getattr(shape, "has_text_frame", False):
            for paragraph in shape.text_frame.paragraphs:
                for run in paragraph.runs:
                    run.font.name = "Georgia" if shape == slide.shapes.title else "Calibri"
                    run.font.color.rgb = text if shape != bar else bg
                    run.font.size = Pt(36 if shape == slide.shapes.title else 22)


def _apply_coral_energy(slide, presentation) -> None:
    bg = hex_to_rgb("2F3C7E")
    accent = hex_to_rgb("F96167")
    text = hex_to_rgb("F9E795")
    
    _set_slide_colors(slide, bg)
    
    stripe = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.RECTANGLE,
        0, 0, Inches(0.5), presentation.slide_height
    )
    stripe.fill.solid()
    stripe.fill.fore_color.rgb = accent
    stripe.line.fill.background()
    
    for shape in slide.shapes:
        if getattr(shape, "has_text_frame", False):
            for paragraph in shape.text_frame.paragraphs:
                for run in paragraph.runs:
                    run.font.name = "Arial Black" if shape == slide.shapes.title else "Arial"
                    run.font.color.rgb = text
                    run.font.size = Pt(40 if shape == slide.shapes.title else 20)


def _apply_charcoal_minimal(slide, presentation) -> None:
    bg = hex_to_rgb("F2F2F2")
    accent = hex_to_rgb("36454F")
    text = hex_to_rgb("212121")
    
    _set_slide_colors(slide, bg)
    
    if slide.shapes.title:
        title_shape = slide.shapes.title
        line = slide.shapes.add_shape(
            MSO_AUTO_SHAPE_TYPE.RECTANGLE,
            title_shape.left, title_shape.top + title_shape.height,
            Inches(2), Inches(0.08)
        )
        line.fill.solid()
        line.fill.fore_color.rgb = accent
        line.line.fill.background()
    
    for shape in slide.shapes:
        if getattr(shape, "has_text_frame", False):
            for paragraph in shape.text_frame.paragraphs:
                for run in paragraph.runs:
                    run.font.name = "Segoe UI"
                    run.font.color.rgb = text
                    run.font.size = Pt(32 if shape == slide.shapes.title else 20)


def _apply_ocean_gradient(slide, presentation) -> None:
    bg = hex_to_rgb("028090")
    accent = hex_to_rgb("00A896")
    text = hex_to_rgb("F0F3BD")
    
    _set_slide_colors(slide, bg)
    
    triangle = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.RIGHT_TRIANGLE,
        presentation.slide_width - Inches(3), presentation.slide_height - Inches(3),
        Inches(3), Inches(3)
    )
    triangle.rotation = 90
    triangle.fill.solid()
    triangle.fill.fore_color.rgb = accent
    triangle.line.fill.background()
    
    for shape in slide.shapes:
        if getattr(shape, "has_text_frame", False):
            for paragraph in shape.text_frame.paragraphs:
                for run in paragraph.runs:
                    run.font.name = "Trebuchet MS"
                    run.font.color.rgb = text
                    run.font.size = Pt(34 if shape == slide.shapes.title else 22)


def _build_theme(filename: str, styler) -> None:
    presentation = Presentation()
    layouts = presentation.slide_layouts

    title_slide = presentation.slides.add_slide(layouts[0])
    _set_title_and_body(title_slide, "Title Slide", "Theme preview")
    styler(title_slide, presentation)

    section_slide = presentation.slides.add_slide(layouts[2 if len(layouts) > 2 else 1])
    _set_title_and_body(section_slide, "Section Header", "Example section")
    styler(section_slide, presentation)

    content_slide = presentation.slides.add_slide(layouts[1 if len(layouts) > 1 else 0])
    _set_title_and_body(content_slide, "Title and Content", "First point\nSecond point")
    styler(content_slide, presentation)

    closing_slide = presentation.slides.add_slide(layouts[1 if len(layouts) > 1 else 0])
    _set_title_and_body(closing_slide, "Closing", "Summary and questions")
    styler(closing_slide, presentation)

    THEMES_DIR.mkdir(parents=True, exist_ok=True)
    presentation.save(str(THEMES_DIR / filename))


def main() -> None:
    # Delete old themes
    if THEMES_DIR.exists():
        for old_theme in THEMES_DIR.glob("*.pptx"):
            old_theme.unlink()
            
    _build_theme("midnight_executive.pptx", _apply_midnight_executive)
    _build_theme("coral_energy.pptx", _apply_coral_energy)
    _build_theme("charcoal_minimal.pptx", _apply_charcoal_minimal)
    _build_theme("ocean_gradient.pptx", _apply_ocean_gradient)
    print("Created new themes in", THEMES_DIR)


if __name__ == "__main__":
    main()
