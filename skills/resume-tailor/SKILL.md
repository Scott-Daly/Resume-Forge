---
name: resume-tailor
description: >-
  Deterministic AI workflow skill that analyzes a target job posting, performs strict
  evidence-backed gap mapping against verified candidate data, and generates
  ATS-compliant tailored 1-page resumes exported in the workspace's preferred format
  (MS Word .docx, PDF, Google Docs, or Markdown).
---

# Resume Tailor: Deterministic Execution Workflow

This skill executes an end-to-end, evidence-grounded resume customization cycle. It guarantees **100% evidence traceability**, enforces a **zero-hallucination policy**, and preserves Markdown as the canonical source of truth.

> **Prerequisite**: The current workspace must contain an initialized `candidate/` directory (with `achievements.yml`, `skills.yml`, `profile.md`). If missing, run the `resume-init` skill first.

---

## Trigger Condition & Encapsulation Standard
Activate this skill whenever a target job description is provided for a specific role.

Every tailored resume application is **fully encapsulated in a single directory**:
`tailored-resumes/<company>-<position>-<date>/`

All assets related to that application must live exclusively within that folder:
1. `job-posting.md` — Raw target job description.
2. `job-analysis.md` — Structured breakdown of requirements and ATS keywords.
3. `gap-analysis.md` — Direct candidate mapping and honest bridge strategies.
4. `<candidate-name>-<yyyymmdd>.md` — The ATS-compliant tailored resume in Markdown (e.g., `alex-morgan-20260904.md`).
5. `<candidate-name>-<yyyymmdd>.<ext>` — Compiled export in the workspace's preferred format from `resume-config.json` (e.g., `.docx`, `.pdf`, Google Docs export, or Markdown-only; post-approval only).

---

## Operating Invariants (Non-Negotiable)
1. **Never fabricate facts**: Do not introduce skills, tools, employers, metrics, dates, or certifications not explicitly documented under `candidate/`.
2. **Explicit Gap Declaration**: If the job posting demands a qualification absent from `candidate/`, flag it in `gap-analysis.md`. Never guess, assume, or interpolate.
3. **Traceability Guarantee**: Every single bullet in Experience / Project sections must append an inline citation: `<!-- evidence: ACH-XXX -->` matching a `verified: true` entry in `candidate/achievements.yml`.
4. **ATS Compliance**: Retain a clean single-column Markdown format without raw HTML tables, styling wrappers, or images.
5. **Strict 1-Page Layout Budget & Mechanism**:
   - **Word Budget**: Target 250–350 words total (hard validator limit: 450 words).
   - **List Markdown Hygiene**: Always include an explicit blank line before every unordered list (`* `). Without this, Pandoc collapses bullets into a single inline paragraph.
   - **Reference Template**: Compile against `templates/resume-reference.docx` when present (otherwise Pandoc defaults apply).
   - **Automated Verification**: On Windows, `scripts/render_docx.ps1` runs `scripts/verify_docx_page_count.ps1` via Word COM to ensure `pages == 1`.
6. **Encapsulated Architecture**: Never save application artifacts into separate `job-postings/` or `dist/` folders.

---

## Execution Protocol

### Step 1: Job Intake, Triage & Analysis
1. Create directory `tailored-resumes/<company>-<position>-<date>/`.
2. Save the target job posting to `tailored-resumes/<company>-<position>-<date>/job-posting.md`.
3. Optionally run the automated triage check:
   ```bash
   python scripts/evaluate_job.py tailored-resumes/<company>-<position>-<date>/job-posting.md
   ```
   If the posting triggers a hard red flag defined in `candidate/interests.md`, warn the candidate and confirm before proceeding.
4. Generate `tailored-resumes/<company>-<position>-<date>/job-analysis.md` documenting:
   - **Company & Role Overview**: Mission, industry, team scope.
   - **Core ATS Keywords & Frequencies**: Hard skills, platforms, frameworks, methodologies.
   - **Required Qualifications (Must-Have)**: Experience, education, certifications.
   - **Preferred Qualifications (Nice-to-Have)**: Adjacent skills, domain experience.
   - **Key Performance Indicators (KPIs)**: Business outcomes the role is measured on.

### Step 2: Candidate Alignment & Gap Analysis
Cross-reference `job-analysis.md` against:
- `candidate/profile.md`
- `candidate/certifications.md`
- `candidate/skills.yml`
- `candidate/achievements.yml`
- `candidate/interests.md`

Generate `tailored-resumes/<company>-<position>-<date>/gap-analysis.md` with:
- **Direct Matches**: Target requirement -> Verified candidate skill -> Evidence ID (`ACH-xxx`).
- **Transferable / Adjacent Strengths**: Related candidate competencies with evidence IDs.
- **Identified Gaps (Unmet Requirements)**: Requirements with zero evidence in `candidate/`. Document honest talking points or bridge strategies for interviews.

### Step 3: Tailored Resume Synthesis (Strict 1-Page Budget)
Draft `tailored-resumes/<company>-<position>-<date>/<candidate-name>-<yyyymmdd>.md` using a lean 4-section ATS architecture:
1. **Header (`# Full Name`)**: Compact single/two-line contact header copied verbatim from `candidate/profile.md`.
2. **Professional Summary (`## Professional Summary`)**: 2 tight, high-signal sentences (35–50 words) anchored to target role keywords and verified outcomes.
3. **Professional Experience (`## Professional Experience`)**:
   - Select the most relevant, metrics-driven achievements from `candidate/achievements.yml` (typically 4–6 bullets total for 1-page fit).
   - Lead every bullet with a strong action verb and follow Google's X-Y-Z formula (*Accomplished X as measured by Y by doing Z*).
   - **Crucial**: Put a blank line before every bullet list.
   - Append `<!-- evidence: ACH-XXX -->` to every bullet.
4. **Education & Certifications (`## Education & Certifications`)**: Condensed listing from `candidate/certifications.md` without verbose descriptions.
5. **Technical Toolkit (`## Technical Toolkit`)**: Group verified skills from `candidate/skills.yml` into 3 clean, non-redundant categories prioritized to mirror the job posting's terminology.

### Step 4: Quality & ATS Validation Gate
Run the automated verification engine:
```bash
python scripts/validate_resume.py tailored-resumes/<company>-<position>-<date>/<candidate-name>-<yyyymmdd>.md
```
- Fix any line-level errors (missing evidence tags, unverified IDs, placeholders, missing headings, word-count overflow) until validation passes with **0 errors**.

### Step 5: Candidate Diff Review & Approval Gate (Mandatory)
- **Do not compile the final export until the candidate reviews and approves the tailored resume.**
- Present modifications relative to `master-resume/master-resume.md` using strikethroughs (`~~removed text~~`) and highlights (`<mark>**added text**</mark>`) in the Markdown file (or a dedicated `*-diff.md` preview) so IDE users can inspect changes in Markdown Preview, and summarize the exact diff clearly in chat/terminal for CLI users.
- Summarize the key tailoring choices and gaps in chat.
- **Halt execution here** and await explicit candidate approval.

### Step 6: Export Rendering & 1-Page Verification Gate
Once the candidate approves:
1. Finalize `<candidate-name>-<yyyymmdd>.md` into the clean ATS version (strip all `~~...~~` and `<mark>` diff markup) and re-run `scripts/validate_resume.py`.
2. Render to the workspace's preferred format configured in `resume-config.json` (`docx`, `pdf`, `google-docs`, `markdown`, or custom):
   ```bash
   python scripts/render_resume.py tailored-resumes/<company>-<position>-<date>/<candidate-name>-<yyyymmdd>.md
   ```
   *(Pass `--format <fmt>` to override `resume-config.json` for a single application.)*
3. Confirm the exported artifact is created (or, for `markdown`, validated cleanly) and meets the 1-page layout gate.

### Step 7: Recruiter Debrief & Interview Strategy
Present a concise debrief to the candidate:
1. **Tailoring Summary**: Keywords integrated and top evidence points highlighted.
2. **Gap Report**: Unmet requirements and honest framing for screening calls.
3. **Interview Preparation**: Relevant STAR stories from `candidate/star-stories/` to rehearse.
