# Resume Writer — Universal Agent Plugin

A drop-in universal plugin for **Google Antigravity**, **Claude Code**, and **OpenAI Codex** providing an **evidence-grounded, zero-hallucination resume tailoring pipeline**. Install this plugin in your preferred agent environment, initialize a bare-bones workspace in any project folder with your preferred export format (**MS Word `.docx`**, **PDF**, **Google Docs**, or **Markdown**), and tailor ATS-compliant 1-page resumes backed by verified career evidence.

---

## Prerequisites & Dependencies

Install the required tools **before** installing and running this plugin. No `pip` or `npm` packages are needed — all Python scripts use the standard library only.

| Dependency | Requirement | Used For | Installation |
| :--- | :--- | :--- | :--- |
| **Python 3.10+** | **Required** | Workspace scaffolding (`init_workspace.py`), ATS/evidence validation (`validate_resume.py`), job triage (`evaluate_job.py`), format export (`render_resume.py`), and unit tests | **Windows**: `winget install Python.Python.3.12`<br>**macOS**: `brew install python`<br>**Linux**: `sudo apt-get install python3` |
| **Pandoc** | **Required for `.docx`, `.pdf`, & Google Docs export** *(not needed for Markdown-only)* | Compiling canonical Markdown resumes into `.docx`, `.pdf`, or Google Drive-ready `.docx` files | **Windows**: `winget install JohnMacFarlane.Pandoc` (or `choco install pandoc`)<br>**macOS**: `brew install pandoc`<br>**Linux**: `sudo apt-get install pandoc` |
| **PDF Engine or LibreOffice** | **Required only for `.pdf` export** | Rendering `.pdf` via Pandoc (`weasyprint`, `typst`, `xelatex`/`pdflatex`, `wkhtmltopdf`) or LibreOffice (`soffice --headless`) | Install any one PDF engine or LibreOffice |
| **Microsoft Word** *(Windows only)* | **Optional** | Automated 1-page layout verification for `.docx` via Word COM (`verify_docx_page_count.ps1`). Gracefully skipped if Word is not installed. | Microsoft Office / Microsoft 365 |
| **GNU Make / Bash** | **Optional** | Convenience shortcuts in `Makefile` (`make validate`, `make test`, `make render`) and `render_docx.sh`. Not needed on Windows PowerShell. | Pre-installed on macOS/Linux; Git Bash or WSL on Windows |

### Install Python & Pandoc

- **Windows (PowerShell via `winget`)**:
  ```powershell
  winget install Python.Python.3.12
  winget install JohnMacFarlane.Pandoc
  ```
  *(Restart your terminal after installing so `python` and `pandoc` are on your `PATH`.)*

- **macOS (Homebrew)**:
  ```bash
  brew install python pandoc
  ```

- **Linux (Debian / Ubuntu)**:
  ```bash
  sudo apt-get update && sudo apt-get install -y python3 pandoc
  ```

### Verify Your Environment
Run these checks in your terminal before continuing:
```bash
python --version   # Expect 3.10+ (use `python3 --version` on macOS/Linux)
pandoc --version   # Needed for .docx / .pdf / Google Docs export
```

> **Windows Note:** If `python --version` opens the Microsoft Store instead of printing a version, install Python 3.10+ (checking *"Add Python to PATH"*) and disable the `python.exe` / `python3.exe` entries under **Settings → Apps → Advanced app settings → App execution aliases**.

---

## Installation

This repository ships manifests for **Antigravity** (`plugin.json`), **Claude Code** (`.claude-plugin/plugin.json` + `.claude-plugin/marketplace.json`), and **OpenAI Codex** (`.codex-plugin/plugin.json`), all sharing the same `skills/` and `scaffold/` directories.

### Google Antigravity
Copy or clone this repository into your global Antigravity plugins directory:

- **Windows (PowerShell)**:
  ```powershell
  Copy-Item -Recurse . "$env:USERPROFILE\.gemini\config\plugins\resume-writer"
  ```
- **macOS / Linux**:
  ```bash
  cp -r . ~/.gemini/config/plugins/resume-writer
  ```

Antigravity automatically discovers `plugin.json`, `rules/AGENTS.md`, and all bundled skills (`resume-init`, `resume-ingest`, `resume-tailor`, `reader-persona-tester`).

### Claude Code
Load directly from a local checkout:
```bash
claude --plugin-dir /path/to/Proto-Resume-Writer-Plugin
```
Or install via the Claude Code plugin marketplace inside a Claude Code session:
```text
/plugin marketplace add <owner>/<repo>
/plugin install resume-writer@resume-writer-marketplace
```
Once installed, invoke skills with `/resume-writer:resume-init`, `/resume-writer:resume-ingest`, `/resume-writer:resume-tailor`, and `/resume-writer:reader-persona-tester` (or naturally in chat). Running `resume-init` also scaffolds `CLAUDE.md` (importing `AGENTS.md`) into your workspace so operating principles stay enforced automatically.

### OpenAI Codex
Install via the Codex CLI or interactive `/plugins` menu:
```bash
codex plugin marketplace add /path/to/Proto-Resume-Writer-Plugin
```
*(Or pass the GitHub repository URL to `codex plugin marketplace add`.)* Codex loads `.codex-plugin/plugin.json` and indexes `skills/` automatically, and `resume-init` scaffolds `AGENTS.md` into your workspace root so operating principles apply in every session.

---

## Quick Start

1. Open an empty folder (e.g., `my-resumes/`) in Antigravity, Claude Code, or Codex.
2. Prompt the agent:
   > *"Initialize a new Resume Writer workspace in this folder"*
3. The **`resume-init`** skill asks for your **preferred final resume format** (`docx`, `pdf`, `google-docs`, `markdown`, or custom) and runs `scaffold/init_workspace.py` to create your bare-bones workspace:
   - `resume-config.json` — Stores your chosen `preferred_format` and `page_limit`
   - `AGENTS.md` & `CLAUDE.md` — Workspace-level operating principles auto-loaded by Codex, Claude Code, and Antigravity
   - `candidate/` — Single source of truth (`profile.md`, `achievements.yml`, `skills.yml`, `certifications.md`, `interests.md`, `source-notes/`, `star-stories/`)
   - `master-resume/master-resume.md` — Canonical ATS Markdown template
   - `tailored-resumes/` — Encapsulated per-application folders (`<company>-<position>-<date>/`)
   - `evals/rubric.md` — Hard gating rules & 20-point quality rubric
   - `scripts/` — Zero-dependency ATS validator, job triage engine, and format-aware renderer (`render_resume.py`)
   - `templates/README.md` — Optional Pandoc style reference guide
   - `tests/` — Unit tests for validation and triage scripts
4. Upload or paste your existing resume and invoke **`resume-ingest`** to scrape verified details into `candidate/`, get an expert resume writer critique with recommended improvements, and generate your initial validated `master-resume/master-resume.md` (or populate `candidate/` manually).
5. Tailor for any role by pasting a job description and invoking **`resume-tailor`**, or pressure-test any draft with **`reader-persona-tester`**.

---

## Plugin Structure

```text
resume-writer/
├── plugin.json                         # Antigravity plugin manifest
├── .claude-plugin/
│   ├── plugin.json                     # Claude Code plugin manifest
│   └── marketplace.json                # Claude Code marketplace catalog entry
├── .codex-plugin/
│   └── plugin.json                     # OpenAI Codex plugin manifest (Agent Plugins schema)
├── README.md                           # Prerequisites, multi-agent installation & usage docs
├── rules/
│   └── AGENTS.md                       # Canonical operating principles (loaded by Antigravity & scaffolded to workspaces)
├── skills/
│   ├── resume-init/SKILL.md            # Asks preferred format & scaffolds a fresh candidate workspace
│   ├── resume-ingest/SKILL.md          # Scrapes an existing resume into candidate/, runs expert critique & builds master-resume.md
│   ├── resume-tailor/SKILL.md          # End-to-end job intake -> gap map -> tailor -> validate -> review -> export
│   └── reader-persona-tester/SKILL.md  # Role-agnostic 5-stage hiring pipeline simulator
├── tests/
│   └── test_plugin_manifests.py        # Verifies cross-platform manifest sync, skills & workspace scaffolding
└── scaffold/                           # Bare-bones workspace template copied by resume-init
    ├── init_workspace.py               # Zero-dependency workspace scaffolder (writes resume-config.json, AGENTS.md, CLAUDE.md)
    ├── Makefile
    ├── .gitignore
    ├── candidate/
    ├── evals/
    ├── master-resume/
    ├── scripts/                        # validate_resume.py, evaluate_job.py, render_resume.py, render_docx.*
    ├── tailored-resumes/
    ├── templates/
    └── tests/
```
