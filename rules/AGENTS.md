# Resume Writer Plugin — Operating Principles

Apply these rules whenever operating inside a Resume Writer workspace (a directory containing `candidate/achievements.yml`) or executing any `resume-*` / `reader-persona-tester` skill.

---

## 1. Zero Hallucination & Evidence Integrity (Strict Constraint)
- **Never fabricate** credentials, companies, job titles, start/end dates, scope of work, tools, or performance metrics.
- **Single Source of Truth**: All candidate facts must originate exclusively from verified files under `candidate/`:
  - `candidate/profile.md`
  - `candidate/certifications.md`
  - `candidate/skills.yml`
  - `candidate/achievements.yml`
  - `candidate/star-stories/`
- Every bullet point generated in an Experience or Projects section of any resume must include an inline evidence citation linking back to a verified accomplishment ID:
  ```markdown
  * Engineered automated deployment pipeline reducing release times by 40% across 12 services. <!-- evidence: ACH-001 -->
  ```
- **Unverified items**: If an achievement has `verified: false` in `candidate/achievements.yml`, it MUST NOT be used in a resume until verified by the candidate.

---

## 2. Canonical Format & Strict 1-Page Layout
- **Markdown is the canonical source of truth** for all resumes and supporting documents.
- **Never directly edit compiled binary outputs (`.docx`, `.pdf`).**
- All final exports must be compiled deterministically alongside their Markdown source files in the workspace's configured format (`resume-config.json`: `docx`, `pdf`, `google-docs`, `markdown`, or custom) via `python scripts/render_resume.py <path-to-resume.md>`.
- **Strict 1-Page Layout**: Resumes must fit cleanly onto a single page (target 250–350 words; hard validator cap 450 words).
- **Markdown Bullet Hygiene**: Always include an explicit blank line before every unordered bullet list (`* `) so Pandoc renders clean bullet items rather than collapsing them into an inline paragraph.

---

## 3. Explicit Gap Handling & Encapsulated Applications
- Every tailored application is **strictly encapsulated in a single directory**: `tailored-resumes/<company>-<position>-<date>/`. Never create separate `job-postings/` or `dist/` directories.
- **Clear Failure Mode**: If a target job requires a tool, platform, certification, or skill absent from `candidate/`, **register it as an explicit gap** in `gap-analysis.md`.
- **Never assume or interpolate** that the candidate knows an unlisted tool or has equivalent experience unless explicitly documented in `candidate/skills.yml` or `candidate/achievements.yml`.

---

## 4. Mandatory Tailoring Pipeline Order
1. **Intake & Analyze**: Save target job description to `tailored-resumes/<company>-<position>-<date>/job-posting.md` and generate `job-analysis.md`.
2. **Map & Gap**: Cross-reference against `candidate/` -> `gap-analysis.md`.
3. **Tailor**: Draft `<candidate-name>-<yyyymmdd>.md` with inline evidence tags, blank lines before bullet lists, and 1-page word budget.
4. **Validate**: Run `python scripts/validate_resume.py <path-to-resume.md>` until 0 errors.
5. **Candidate Review Gate (Mandatory)**: Show modifications relative to `master-resume/master-resume.md` using strikethroughs (`~~removed~~`) and highlights (`<mark>**added**</mark>`) (in IDE Markdown Preview or directly in chat/terminal) and **halt for candidate approval** before compiling the final export.
6. **Render & Verify (Post-Approval Only)**: Clean diff markup from the Markdown file and export in the workspace's preferred format (`resume-config.json`) via `python scripts/render_resume.py <path-to-resume.md>`.
7. **Debrief**: Provide interview prep and talking points grounded in `candidate/star-stories/` and `gap-analysis.md`.
