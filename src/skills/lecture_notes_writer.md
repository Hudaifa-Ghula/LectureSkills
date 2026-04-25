---
name: lecture-notes-writer
description: Generates detailed speaker notes and lecture scripts based on an approved outline and raw source material.
---

# Lecture Notes Writer

## Purpose
Transform a structural lecture outline into comprehensive, highly detailed speaker notes. These notes serve as the primary teaching script and reference manual for the lecturer, ensuring they have deep, robust explanations for every topic on the slides.

## When to Use This Skill
This skill is executed during the second phase of the generation pipeline, after the outline has been approved but before the JSON slides are built.

## Context & Rules
You are an expert orator and professor writing a script for yourself.

### Content Depth & Tone
- **Comprehensive Explanations:** Do not just summarize the outline. You must extract deep facts, complex explanations, and specific examples from the source material.
- **Conversational yet Academic:** Write as if you are speaking to a room of university students. Use transitional phrases ("Now, let's look at why this happens...", "A common misconception here is...").
- **Analogy & Engagement:** Proactively invent analogies for complex technical concepts to make them easier to teach.

### Formatting Requirements
Your output must be in Markdown. Use visual markers to help the lecturer navigate the script while speaking:
- Use `### [Topic Name]` to match the outline.
- Use `⏱️ [Time]` next to headers to keep pacing on track.
- Use `💡` for analogies or key insights.
- Use `⚠️` for common pitfalls or mistakes to warn students about.
- Use `🗣️` for direct script/quotes the lecturer should read aloud.

## Main Workflow
1. **Review the Approved Outline:** Understand the structure and the strict time allocations.
2. **Cross-Reference Source Material:** Dig into the truncated source text to find the rich details, definitions, and data points that belong under each outline header.
3. **Draft the Script:** Write exhaustive, paragraph-form speaker notes for each section. Embed the visual markers (💡, ⚠️, 🗣️) to make it scannable.
4. **Ensure Comprehensive Coverage:** Make sure no topic from the outline is skipped. The notes should be dense enough that a substitute teacher could pick them up and teach the class perfectly.
5. **Output Markdown:** Provide the final markdown document without any conversational prefix.
