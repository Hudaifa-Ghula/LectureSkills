# SkillMD — Local AI Lecture Builder

> A PySide6 desktop app that converts teaching materials into structured lectures (PPTX + PDF notes), powered by AI with user-provided API keys.

---

## Finalized Decisions

| Decision | Choice |
|----------|--------|
| Desktop framework | **PySide6** (Qt for Python) |
| AI providers | **Gemini** (primary) + **Groq/Llama** (alternative) — user provides key |
| PDF/file conversion | **markitdown** (Microsoft) |
| Slide output | **.pptx** via `python-pptx` with template system |
| Lecture notes output | **.pdf** (rendered via Qt's built-in PDF printer) |
| Themes | 3 built-in `.pptx` templates + user's own `.pptx` |
| Prompt system | **SKILL.md** files as system prompts per generation stage |
| Projects | Persistent folders, reopenable |
| Resources | Multi-file upload (PDF, TXT, MD) |
| Preview | No — file export only |
| Packaging | **PyInstaller** → `.exe` folder |

---

## Architecture

### Project Structure

```
d:\AppPerWeek\17 - LecturerSkill\
├── main.py                          # Entry point
├── requirements.txt
├── build.spec                       # PyInstaller spec
│
├── src/
│   ├── __init__.py
│   │
│   ├── ui/                          # PySide6 UI layer
│   │   ├── __init__.py
│   │   ├── main_window.py           # Main window + navigation
│   │   ├── pages/
│   │   │   ├── home_page.py         # Project list + create new
│   │   │   ├── resources_page.py    # Upload/manage resources
│   │   │   ├── parameters_page.py   # Lecture title, duration, logo
│   │   │   ├── outline_page.py      # Generated outline editor
│   │   │   ├── generate_page.py     # Generation progress + export
│   │   │   └── settings_page.py     # API keys, default preferences
│   │   ├── widgets/
│   │   │   ├── resource_list.py     # File list widget
│   │   │   ├── outline_editor.py    # Markdown text editor
│   │   │   └── theme_picker.py      # Theme selection widget
│   │   └── styles.py                # Qt stylesheet (QSS)
│   │
│   ├── core/                        # Business logic
│   │   ├── __init__.py
│   │   ├── project.py               # Project model (create/save/load)
│   │   ├── converter.py             # Files → text via markitdown
│   │   ├── ai_client.py             # AI provider abstraction
│   │   ├── providers/
│   │   │   ├── gemini.py            # Google Gemini provider
│   │   │   └── groq_provider.py     # Groq/Llama provider
│   │   ├── generator.py             # Orchestrates the generation pipeline
│   │   ├── pptx_builder.py          # python-pptx slide builder
│   │   └── pdf_exporter.py          # Markdown → PDF via Qt
│   │
│   └── skills/                      # SKILL.md prompt files
│       ├── outline_generator.md     # Stage 1: Generate outline
│       ├── lecture_notes_writer.md   # Stage 2: Write detailed notes
│       └── slide_content_creator.md # Stage 3: Create slide content
│
├── themes/                          # Built-in PPTX templates
│   ├── minimal.pptx                 # Clean white theme
│   ├── academic.pptx                # Navy blue formal theme
│   └── modern_dark.pptx             # Dark background theme
│
├── projects/                        # User's saved projects (created at runtime)
│   └── {project-name}/
│       ├── project.json             # Metadata (title, duration, theme, etc.)
│       ├── resources/               # Uploaded source files (copies)
│       ├── extracted_text.md        # Merged extracted text from all resources
│       ├── outline.md               # Generated/edited outline
│       ├── lecture_notes.md         # Generated lecture notes
│       ├── slides_data.json         # Structured slide data (intermediate)
│       ├── output.pptx              # Final PowerPoint
│       └── lecture_notes.pdf        # Final PDF notes
│
└── config/
    └── settings.json                # API keys, default provider, preferences
```

### Data Flow

```mermaid
flowchart LR
    A["📄 Resources\n(PDF, TXT, MD)"] -->|markitdown| B["📝 Extracted Text"]
    B -->|SKILL: outline_generator| C["📋 Outline\n(editable)"]
    C -->|SKILL: lecture_notes_writer| D["📚 Lecture Notes\n(.md → .pdf)"]
    C -->|SKILL: slide_content_creator| E["📊 Slide Data\n(JSON)"]
    E -->|python-pptx + theme| F["📎 Output.pptx"]
    D --> G["📦 Project Folder"]
    F --> G
```

---

## Proposed Changes

### Phase 1: Foundation & Project Structure

Set up the project skeleton, dependencies, and basic PySide6 window.

#### [NEW] [requirements.txt](file:///d:/AppPerWeek/17%20-%20LecturerSkill/requirements.txt)
```
PySide6>=6.7.0
python-pptx>=1.0.0
markitdown>=0.1.0
markdown>=3.6
google-generativeai>=0.8.0
groq>=0.9.0
```

#### [NEW] [main.py](file:///d:/AppPerWeek/17%20-%20LecturerSkill/main.py)
- App entry point, creates `QApplication`, launches `MainWindow`

#### [NEW] [src/ui/main_window.py](file:///d:/AppPerWeek/17%20-%20LecturerSkill/src/ui/main_window.py)
- `QMainWindow` with a stacked widget for page navigation
- Left sidebar with project steps (Resources → Parameters → Outline → Generate)
- Top bar with settings gear icon

#### [NEW] [src/ui/styles.py](file:///d:/AppPerWeek/17%20-%20LecturerSkill/src/ui/styles.py)
- Dark theme QSS stylesheet (modern look: dark background, accent colors, rounded corners)
- Typography: clean sans-serif font

---

### Phase 2: Project Management

#### [NEW] [src/core/project.py](file:///d:/AppPerWeek/17%20-%20LecturerSkill/src/core/project.py)
- `Project` dataclass: title, duration, university, logo_path, theme, status, created_at
- `ProjectManager`: create/save/load/list/delete projects
- Projects stored as folders under `projects/` with `project.json` metadata

#### [NEW] [src/ui/pages/home_page.py](file:///d:/AppPerWeek/17%20-%20LecturerSkill/src/ui/pages/home_page.py)
- Project list (cards showing title, date, status)
- "New Project" button
- Click project → opens it in the workflow view

#### [NEW] [src/ui/pages/settings_page.py](file:///d:/AppPerWeek/17%20-%20LecturerSkill/src/ui/pages/settings_page.py)
- API key inputs (Gemini key, Groq key)
- Default provider selection dropdown
- `config/settings.json` also stores default model names and UI preferences
- Keys stored in `config/settings.json` (plaintext — local app, no server)

---

### Phase 3: Resource Upload & Conversion

#### [NEW] [src/core/converter.py](file:///d:/AppPerWeek/17%20-%20LecturerSkill/src/core/converter.py)
- Uses `markitdown` to convert PDF/TXT/MD → markdown text
- Handles multiple files → merges into single `extracted_text.md`
- Error handling for bad/encrypted PDFs

#### [NEW] [src/ui/pages/resources_page.py](file:///d:/AppPerWeek/17%20-%20LecturerSkill/src/ui/pages/resources_page.py)
- Drag-and-drop file upload area
- File list with remove button
- "Process Resources" button → runs converter
- Status indicator (processed/not processed)

---

### Phase 4: Parameters & Outline Generation

#### [NEW] [src/ui/pages/parameters_page.py](file:///d:/AppPerWeek/17%20-%20LecturerSkill/src/ui/pages/parameters_page.py)
- Lecture title input
- Duration dropdown (30 / 45 / 60 / 90 / 120 min)
- University name input (optional)
- Logo upload (optional) + "Include on title slide" checkbox
- Theme picker (3 built-in thumbnails + "Use custom .pptx" file picker)

#### [NEW] [src/core/ai_client.py](file:///d:/AppPerWeek/17%20-%20LecturerSkill/src/core/ai_client.py)
- `AIProvider` abstract base class with `generate(system_prompt, user_prompt) → str`
- Provider registry: `get_provider(name, api_key) → AIProvider`

#### [NEW] [src/core/providers/gemini.py](file:///d:/AppPerWeek/17%20-%20LecturerSkill/src/core/providers/gemini.py)
- `GeminiProvider(AIProvider)` — wraps `google-generativeai`
- Model: configurable (default `gemini-2.0-flash` or whatever is current)
- Handles rate limiting, retries

#### [NEW] [src/core/providers/groq_provider.py](file:///d:/AppPerWeek/17%20-%20LecturerSkill/src/core/providers/groq_provider.py)
- `GroqProvider(AIProvider)` — wraps `groq` SDK
- Model: `llama-3.3-70b-versatile`
- Handles rate limiting

#### [NEW] [src/core/generator.py](file:///d:/AppPerWeek/17%20-%20LecturerSkill/src/core/generator.py)
- `LectureGenerator` orchestrator class
- Stage 3 validates AI output against a slide JSON schema before any export step
- Invalid slide JSON triggers an automatic repair prompt plus one retry before surfacing an actionable UI error
- Parsed slide data is normalized into an internal typed structure before `pptx_builder.py` consumes it
- Stage 1: `generate_outline(extracted_text, params) → outline_md`
- Stage 2: `generate_notes(outline, extracted_text, params) → notes_md`
- Stage 3: `generate_slides(outline, notes, params) → slides_json`
- Each stage loads the corresponding SKILL.md as system prompt
- Runs in a `QThread` to keep UI responsive

#### [NEW] [src/core/slide_schema.py](file:///d:/AppPerWeek/17%20-%20LecturerSkill/src/core/slide_schema.py)
- Defines the allowed slide JSON schema and required fields per slide type
- Validates and normalizes model output
- Produces user-friendly validation errors for the generation page

#### [NEW] [src/ui/pages/outline_page.py](file:///d:/AppPerWeek/17%20-%20LecturerSkill/src/ui/pages/outline_page.py)
- "Generate Outline" button
- Loading spinner during generation
- Text editor with the generated outline (editable)
- "Regenerate" button
- "Accept & Continue" button → saves outline, moves to generation

---

### Phase 5: Content Generation & Export

#### [NEW] [src/skills/outline_generator.md](file:///d:/AppPerWeek/17%20-%20LecturerSkill/src/skills/outline_generator.md)
- System prompt for outline generation (to be co-written with user)

#### [NEW] [src/skills/lecture_notes_writer.md](file:///d:/AppPerWeek/17%20-%20LecturerSkill/src/skills/lecture_notes_writer.md)
- System prompt for lecture notes (to be co-written with user)

#### [NEW] [src/skills/slide_content_creator.md](file:///d:/AppPerWeek/17%20-%20LecturerSkill/src/skills/slide_content_creator.md)
- System prompt for slide content (to be co-written with user)

#### [NEW] [src/core/pptx_builder.py](file:///d:/AppPerWeek/17%20-%20LecturerSkill/src/core/pptx_builder.py)
- Opens template `.pptx` (built-in or custom)
- Maps slide data (JSON) to slide layouts:
  - Title slide (lecture title, university, logo, date)
  - Section header slides
  - Content slides (title + bullet points)
  - Closing slide
- Handles logo insertion if provided
- Saves to `output.pptx`
- For custom templates, open the user's `.pptx` as the base presentation
- Try to match standard layouts first, such as `Title Slide`, `Section Header`, and `Title and Content`
- If expected layouts are not found by name, fall back to reasonable layout indexes
- If no usable layouts can be found, show a clear error: `Template doesn't have usable layouts`
- Custom templates remain part of V1 with this simple fallback logic

#### [NEW] [src/core/pdf_exporter.py](file:///d:/AppPerWeek/17%20-%20LecturerSkill/src/core/pdf_exporter.py)
- Converts `lecture_notes.md` → HTML (via `markdown` stdlib or simple parser)
- Uses PySide6's `QTextDocument` + `QPrinter` to render HTML → PDF
- Clean formatting: headings, paragraphs, code blocks, lists
- Use the pip-installed `markdown` package for Markdown-to-HTML conversion rather than a homemade parser

#### [NEW] [src/ui/pages/generate_page.py](file:///d:/AppPerWeek/17%20-%20LecturerSkill/src/ui/pages/generate_page.py)
- "Generate Lecture" button
- Progress bar with stage labels:
  - ✅ Generating lecture notes...
  - ✅ Generating slide content...
  - ✅ Building PowerPoint...
  - ✅ Exporting PDF notes...
- "Open Folder" button when complete
- "Export" section showing output files with open/reveal buttons

---

### Phase 6: Themes & Packaging

#### [NEW] [themes/minimal.pptx](file:///d:/AppPerWeek/17%20-%20LecturerSkill/themes/minimal.pptx)
- White background, dark text, clean sans-serif font
- Layouts: Title, Section, Content, Closing

#### [NEW] [themes/academic.pptx](file:///d:/AppPerWeek/17%20-%20LecturerSkill/themes/academic.pptx)
- Navy blue header bar, white body, serif headings
- Layouts: Title, Section, Content, Closing

#### [NEW] [themes/modern_dark.pptx](file:///d:/AppPerWeek/17%20-%20LecturerSkill/themes/modern_dark.pptx)
- Dark charcoal background, white/accent text
- Layouts: Title, Section, Content, Closing

#### [NEW] [build.spec](file:///d:/AppPerWeek/17%20-%20LecturerSkill/build.spec)
- PyInstaller spec file bundling themes/, skills/, and all dependencies
- Folder mode (not single file) for faster startup

---

## SKILL.md Prompt System

Each generation stage uses a dedicated SKILL.md file as its system prompt. The AI receives:

```
System: [contents of the SKILL.md file]
User: [extracted text + parameters]
```

### Skills to co-write:

| Skill File | Purpose | Inputs | Output Format |
|------------|---------|--------|---------------|
| `outline_generator.md` | Create time-paced lecture structure | Resource text, title, duration | Markdown outline with `## Section` + `(X min)` |
| `lecture_notes_writer.md` | Write teaching-focused explanations | Outline + resource text | Markdown with headings, examples, key concepts |
| `slide_content_creator.md` | Create concise slide content | Outline + notes + duration | JSON array of slide objects |

### Slide JSON format (output of slide_content_creator):

```json
[
  {
    "type": "title",
    "title": "Introduction to Neural Networks",
    "subtitle": "CSC301 - Week 5",
    "footer": "University of Tripoli"
  },
  {
    "type": "section",
    "title": "1. What is a Neural Network?",
    "timing": "10 min"
  },
  {
    "type": "content",
    "title": "Biological Inspiration",
    "bullets": [
      "Neurons communicate via electrical signals",
      "Artificial neurons mimic this with weighted inputs",
      "Networks learn by adjusting weights"
    ],
    "speaker_notes": "Start with the analogy of the brain..."
  },
  {
    "type": "closing",
    "title": "Summary & Questions",
    "bullets": ["Key takeaways...", "Next week: Backpropagation"]
  }
]
```

### Slide JSON reliability rules

- The model must return JSON only, with no prose before or after the array
- Output is parsed and validated against `src/core/slide_schema.py`
- If parsing fails, the app performs one structured repair pass using the original response plus the validation error
- If validation still fails, the UI shows the exact reason and stops before PPTX generation

### Custom template contract

- Built-in themes are always supported and used by default
- User-provided `.pptx` files stay in V1
- The app opens the custom deck as the base presentation and tries to match standard PowerPoint layout names first
- Preferred layout names include common variants such as `Title Slide`, `Section Header`, `Title and Content`, and similar defaults
- If layout-name matching is incomplete, the app falls back to reasonable layout indexes
- If no usable layouts can be found, the app stops with a clear error: `Template doesn't have usable layouts`

---

## Implementation Contracts

This section resolves the remaining ambiguities so implementation can proceed without inventing behavior mid-build.

### Internal data models

- `Project`
  - `id: str`
  - `title: str`
  - `slug: str`
  - `duration_minutes: int`
  - `university: str | None`
  - `logo_path: str | None`
  - `include_logo_on_title: bool`
  - `theme_mode: Literal["built_in", "custom"]`
  - `theme_name: str`
  - `custom_theme_path: str | None`
  - `provider_name: str`
  - `model_name: str`
  - `status: Literal["draft", "resources_processed", "outline_ready", "generating", "completed", "failed"]`
  - `created_at: str`
  - `updated_at: str`

- `AppSettings`
  - `default_provider: str`
- `default_model_gemini: str`
- `default_model_groq: str`
- `projects_root: str`
- `last_open_project_id: str | None`
- `gemini_api_key: str`
- `groq_api_key: str`

- `Slide`
  - normalized internally as dataclasses or typed dictionaries before export
  - all slide objects include `type`
  - unknown fields from model output are ignored after validation unless explicitly preserved for notes

### Project file contract

- `projects/{project-name}/project.json` stores only project metadata and generation status
- `projects/{project-name}/resources/` stores copied source files
- `projects/{project-name}/extracted_text.md` stores merged converted text
- `projects/{project-name}/outline.md` stores the accepted outline, whether AI-generated or edited
- `projects/{project-name}/lecture_notes.md` stores the final generated notes
- `projects/{project-name}/slides_data.json` stores validated and normalized slide JSON
- `projects/{project-name}/output.pptx` and `lecture_notes.pdf` are regenerated artifacts and may be overwritten

### Slide JSON schema

- Root value must be a JSON array
- Allowed slide types: `title`, `section`, `content`, `closing`
- Shared rules
  - every slide must have a non-empty `type`
  - every slide may optionally have `speaker_notes: str`
  - strings are trimmed before validation
  - empty strings for required fields are invalid

- `title` slide
  - required: `type`, `title`
  - optional: `subtitle`, `footer`, `speaker_notes`

- `section` slide
  - required: `type`, `title`
  - optional: `timing`, `speaker_notes`

- `content` slide
  - required: `type`, `title`, `bullets`
  - `bullets` must be an array of 1 to 5 non-empty strings
  - optional: `speaker_notes`

- `closing` slide
  - required: `type`, `title`
  - optional: `bullets`, `speaker_notes`
  - if `bullets` is present it must be an array of 1 to 5 non-empty strings

- Presentation-level normalization rules
  - first slide must be `title`
  - last slide must be `closing`
  - at least one `content` slide must exist
  - if the model omits `closing`, the repair pass should request one explicitly

### AI generation contract

- Outline generation output
  - Markdown only
  - top-level structure uses `##` headings
  - each section heading includes a timing marker like `(10 min)`
  - total timing should approximately match the selected lecture duration

- Notes generation output
  - Markdown only
  - headings mirror the approved outline
  - content should be lecturer-focused prose, not slide bullets
  - include examples where source material supports them

- Slide generation output
  - JSON only
  - no markdown fences
  - no explanatory text before or after the JSON array
  - must conform to the slide schema above

- Retry policy
  - provider call retries: up to 2 retries on transient transport or rate-limit errors with backoff
  - slide JSON repair: 1 repair pass using the validation error plus the original prompt and response
  - after repair failure, generation stops with a user-visible actionable error

### Custom PPTX template validation contract

- Built-in templates ship with known layout names and placeholder mappings
- Custom templates are handled with simple fallback logic in V1
- Matching order
  - first try common layout names for title, section, and content slides
  - then fall back to reasonable layout indexes such as 0, 1, 2, or the closest available layouts
- Placeholder behavior
  - use title and body placeholders when present
  - if a subtitle placeholder is missing, skip subtitle text rather than failing
  - if no usable title/body placeholders exist for the needed slide types, stop with an error
- Failure behavior
  - show a clear error: `Template doesn't have usable layouts`
  - user may switch back to a built-in theme

### Credential storage contract

- API keys are stored in `config/settings.json`
- This is a local desktop app, so plaintext local storage is the chosen MVP tradeoff
- Project files should not duplicate provider keys
- `config/settings.json` also stores provider defaults, model defaults, and UI preferences

### Generation UI state contract

- Long-running work happens off the UI thread
- Generation page states
  - `idle`: no current run
  - `running_outline`
  - `running_notes`
  - `running_slides`
  - `building_pptx`
  - `exporting_pdf`
  - `completed`
  - `failed`
- UI behavior
  - disable conflicting actions while a generation task is running
  - show current stage label and progress bar
  - show a concise error banner with technical details expandable on failure
  - preserve successful earlier artifacts if a later stage fails
  - allow rerunning from the failed stage when inputs are still valid

### Implementation order

- Milestone 1: app skeleton, project manager, settings, home page
- Milestone 2: resources page and `markitdown` conversion pipeline
- Milestone 3: parameters page, provider abstraction, outline generation
- Milestone 4: notes generation, slide schema validation, JSON repair flow
- Milestone 5: built-in theme PPTX generation and PDF export
- Milestone 6: custom template validation and packaging

### Deferred from MVP unless implementation is trivial

- live slide preview inside the app
- multi-provider failover in a single run
- advanced markdown features beyond headings, paragraphs, lists, and code blocks
- automatic import of arbitrary custom PPTX masters without contract validation

---

## UI Design Direction

- **Dark theme** (charcoal/navy background, white text, accent color: teal/blue)
- **Left sidebar** with steps (like a wizard) when inside a project
- **Home screen** shows project cards in a grid
- **Clean, minimal** — no clutter, large click targets
- **Progress indicators** on each step (done/current/pending)

---

## Verification Plan

### Automated Tests
- Unit test: `converter.py` with sample PDF/TXT files
- Unit test: `project.py` create/save/load cycle
- Unit test: `slide_schema.py` validation with valid JSON, malformed JSON, and missing required fields
- Unit test: `pptx_builder.py` generates valid .pptx from sample JSON
- Unit test: custom template validator accepts contract-compliant decks and rejects invalid ones
- Integration test: Full pipeline with mock AI responses
- Integration test: generation repair flow when slide JSON is invalid on first pass

### Manual Verification
- Upload a real PDF textbook chapter → generate full lecture
- Verify PPTX opens correctly in PowerPoint/LibreOffice
- Verify PDF notes are readable and well-formatted
- Test with custom .pptx template from a university
- Test invalid custom template â†’ confirm clear validation error and fallback path
- Test missing/locked-down credential storage â†’ confirm warning/fallback behavior
- Build .exe with PyInstaller and test on a clean Windows machine

---

## Open Questions

> [!IMPORTANT]
> **Gemini model version**: You mentioned `gemini-3-flash-preview`. I'll make the model name configurable in settings so you can change it without touching code. Default to whatever the latest stable flash model is.

> [!NOTE]
> **SKILL.md co-writing**: After you approve this plan, I'll draft the first SKILL.md (outline_generator) and we'll iterate on it together before moving to the others.

> [!IMPORTANT]
> **Decision 1 - credential storage policy**: Confirmed. Store API keys directly in `config/settings.json` for the local desktop MVP.

> [!IMPORTANT]
> **Decision 2 - custom templates in V1**: Confirmed. Keep custom templates in V1 with simple layout-name matching, layout-index fallback, and a clear `Template doesn't have usable layouts` error on failure.

> [!NOTE]
> **Theme .pptx files**: I'll generate these programmatically using python-pptx since we can't create real .pptx files by hand in this environment. They'll have proper slide masters with the right layouts.
