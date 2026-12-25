---
name: resume-init
description: >-
  Scaffolds a fresh Resume Writer workspace (candidate database, master resume template,
  ATS validation and job-triage scripts, format-aware export renderer, and unit tests)
  in any target directory, asks for the user's preferred final resume format (MS Word,
  PDF, Google Docs, Markdown, etc.), and hands off to resume-ingest for onboarding.
---

# Resume Init: Workspace Scaffolding & Format Setup

Use this skill when a user wants to initialize a new Resume Writer workspace, set up their candidate evidence database, or bootstrap a fresh resume repository from scratch.

---

## Step 1: Ask for Preferred Final Resume Format

Before scaffolding, ask the user (using your interactive question tool if available, or directly in chat) what their preferred final export format is for resumes in this workspace:
- **Microsoft Word (`.docx`)** (`docx`)
- **PDF (`.pdf`)** (`pdf`)
- **Google Docs** (`google-docs` — exports a styled `.docx` ready for Google Drive import, or HTML fallback; also works with a Google Drive / Google Docs plugin or MCP integration if installed)
- **Markdown only (`.md`)** (`markdown` — zero external rendering dependencies)
- **Other** (custom Pandoc target such as `html`, `rtf`, `latex`)

---

## Step 2: Scaffold the Workspace

Locate the plugin's bundled `scaffold/init_workspace.py` script relative to this skill file (`../../scaffold/init_workspace.py`, or `${CLAUDE_PLUGIN_ROOT}/scaffold/init_workspace.py` in Claude Code) and run it with the user's chosen format:

```bash
python "<plugin_dir>/scaffold/init_workspace.py" --target "." --format "<chosen_format>"
```

Options:
- `--target <path>`: Destination workspace directory (defaults to current working directory).
- `--format <format>`: Saves `preferred_format` into `resume-config.json` (`docx`, `pdf`, `google-docs`, `markdown`, or custom). If omitted in an interactive terminal, the script prompts for it.
- `--force`: Overwrite existing files (only use if the user explicitly asks to reset existing files).

Verify the created structure includes:
- `resume-config.json` (records `preferred_format` and `page_limit`)
- `AGENTS.md` and `CLAUDE.md` (workspace-level operating principles for Antigravity, Codex, and Claude Code)
- `candidate/` (`profile.md`, `achievements.yml`, `skills.yml`, `certifications.md`, `interests.md`, `source-notes/`, `star-stories/`)
- `master-resume/master-resume.md`
- `tailored-resumes/`
- `evals/rubric.md`
- `scripts/` (`validate_resume.py`, `evaluate_job.py`, `render_resume.py`, `render_docx.ps1`, `render_docx.sh`, `verify_docx_page_count.ps1`)
- `templates/README.md`
- `tests/` (`test_validation.py`, `test_evaluation.py`)
- `Makefile` and `.gitignore`

---

## Step 3: Check Prerequisites for the Chosen Format

1. **Python 3.10+** (always required; standard library only — no `pip install` needed).
2. **Format-specific tools**:
   - **`markdown`**: No additional tools needed.
   - **`docx`**: Requires **Pandoc** (`winget install JohnMacFarlane.Pandoc`, `brew install pandoc`, or `sudo apt-get install pandoc`). Microsoft Word on Windows is optional for automated 1-page COM verification.
   - **`pdf`**: Requires **Pandoc** plus a PDF engine (`weasyprint`, `typst`, `xelatex`/`pdflatex`, `wkhtmltopdf`) or **LibreOffice** (`soffice`).
   - **`google-docs`**: **Pandoc** is recommended to generate styled `.docx` files for direct Google Drive → *Open with Google Docs* import (otherwise falls back to plain HTML). If the user wants direct Google Docs creation from their agent environment, mention any available Google Drive / Google Docs plugin or MCP integration.

---

## Step 4: Guided Candidate Onboarding (Handoff to `resume-ingest`)

After scaffolding completes, offer the user two paths to populate `candidate/` and build `master-resume/master-resume.md`:

1. **Upload an Existing Resume (Recommended — invokes `resume-ingest`)**: Ask the user to attach/drop an existing resume (`.pdf`, `.docx`, `.md`, `.txt`) or paste its text. Hand off to the **`resume-ingest`** skill to archive the raw source in `candidate/source-notes/`, scrape verified facts into `candidate/*.md` and `candidate/*.yml`, run an **Expert Resume Writer Audit** with concrete improvement recommendations, and build the initial validated `master-resume/master-resume.md` after user confirmation.
2. **Interactive Interview (Starting from Scratch)**: Walk through identity/contact info (`candidate/profile.md`), target roles & red flags (`candidate/interests.md`), core skills (`candidate/skills.yml`), education/certifications (`candidate/certifications.md`), and quantified achievements (`candidate/achievements.yml` + `candidate/star-stories/`), then draft and validate `master-resume/master-resume.md` with:

```bash
python scripts/validate_resume.py master-resume/master-resume.md
```

Confirm 0 errors before the user runs their first `resume-tailor` pass.
