# LecturerSkill - Developer & Agent Guide

Welcome to **LecturerSkill**, a premium workflow for transforming raw educational material into professional, information-dense, and visually stunning lecture materials.

This guide is intended to be the **starting point** for users who want to run the Agent-Driven Workflow manually using an AI assistant (like Claude or Gemini) inside their chat environment, without needing to run the full application GUI.

## 📁 File System Explanation

The repository is structured to separate the core AI intelligence from the presentation builder:

```text
LecturerSkill/
├── start.md                # This guide. Your starting point for the Agent-Driven workflow.
├── projects/               # USER RESOURCES GO HERE (Place your PDFs, documents, etc. in a folder here)
├── src/
│   ├── core/               # Slide building logic
│   │   ├── pptx_builder.py # PowerPoint generation using python-pptx
│   │   └── slide_schema.py # JSON validation schema for slide content
│   └── skills/             # System prompts for the AI agent
│       ├── outline_generator.md
│       ├── lecture_notes_writer.md
│       └── slide_content_creator.md
├── someSkillsThatCouldBeUseful/
│   └── slidesSkill.md      # Advanced design themes and layout guidance
└── requirements.txt        # Full Python dependencies (GUI included)
```

## 🚀 The Agent-Driven Workflow

If you want the AI agent to prepare slides for you, follow this step-by-step workflow. **Users should direct the agent to execute these steps:**

### Step 1: Provide the Source Material
Place your source material (e.g., PDF files, text documents) inside the `projects/` directory. Tell the AI agent which file to use as the source.

### Step 2: Outline Generation
Ask the agent to generate an outline based on your source material using the instructions in `src/skills/outline_generator.md`. You should specify the target duration (e.g., 60 minutes) for the lecture.

### Step 3: User Approval
The agent will present the generated outline to you. **You must review and accept the outline** before proceeding. You can request changes to the pacing, content, or interactive moments.

### Step 4: Slides Generation
Once the outline is approved, ask the agent to generate the slides based on a theme you choose. 
The agent will:
1. Generate the detailed speaker notes using `src/skills/lecture_notes_writer.md`.
2. Generate the JSON slide content using `src/skills/slide_content_creator.md`, incorporating design principles from `someSkillsThatCouldBeUseful/slidesSkill.md`.
3. You must **choose a specific visual theme** (e.g., `midnight_executive`, `ocean_gradient`, `coral_energy`) at this stage for the builder to use.

### Step 5: PowerPoint Compilation
Finally, the agent will write and run a short Python script to instantiate the `PptxBuilder` class from `src/core/pptx_builder.py`, pass the generated JSON and chosen theme, and output the final `.pptx` file into your `projects/` directory.

## 📦 Requirements

To use this streamlined workflow, you do not need to install the full GUI dependencies (like PySide6). However, to allow the AI to extract text from your PDFs and generate the final PowerPoint file, you must install these minimal requirements:

```bash
pip install python-pptx markitdown
```
*(Note: `python-pptx` builds the PowerPoint file, and `markitdown` enables robust text extraction from your source PDFs).*
