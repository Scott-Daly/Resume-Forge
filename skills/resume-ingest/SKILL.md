---
name: resume-ingest
description: >-
  Ingests an existing resume (PDF, DOCX, Markdown, or pasted text), extracts verified
  facts into the candidate/ database files, performs an expert resume writer critique
  with actionable improvement recommendations, and builds the initial validated
  master-resume/master-resume.md after user verification.
---

# Resume Ingest: Existing Resume Scraping, Expert Audit & Master Resume Build

Use this skill after `resume-init` whenever a user uploads, drops in, or pastes an existing resume (`.pdf`, `.docx`, `.md`, `.txt`, or raw text) to bootstrap their `candidate/` database and build an expert-reviewed `master-resume/master-resume.md`.

> **Prerequisite**: The workspace must be initialized with `candidate/` and `master-resume/`. If missing, run the `resume-init` skill first.

---

## Operating Invariants (Non-Negotiable)
1. **Zero Fabrication**: Extract **only** facts explicitly present in the uploaded resume. Never invent metrics, dates, titles, employers, or skills to "improve" weak bullets.
2. **Unverified Until Confirmed**: Write newly scraped achievements to `candidate/achievements.yml` with `verified: false` first (or pause for explicit user confirmation before setting `verified: true`).
3. **Ask to Unlock Missing Metrics**: When a bullet describes a duty without a measurable result, **do not guess numbers** — flag it in the Expert Resume Writer Audit and ask the candidate a targeted question to surface real data.
4. **Preserve Raw Source**: Archive the original uploaded resume (or extracted text) in `candidate/source-notes/` so the raw provenance is never lost.

---

## Execution Protocol

### Step 1: Intake & Raw Source Archival
1. Accept the user's existing resume via:
   - An attached/referenced file (`.pdf`, `.docx`, `.md`, `.txt`), or
   - Pasted text in chat.
2. Read the full document cleanly (using your built-in file-reading tool for PDF/DOCX/text; if reading a `.docx` via shell, Python's stdlib `zipfile` + `xml.etree.ElementTree` can extract `word/document.xml` text without extra packages).
3. Save an untouched raw archive under `candidate/source-notes/imported-resume-<yyyymmdd>.md` (or copy the original file into `candidate/source-notes/` alongside an extracted Markdown transcript).

---

### Step 2: Scrape & Populate `candidate/` Database Files
Extract every verifiable fact from the raw resume and populate the workspace files (replacing `[REPLACE: ...]` placeholders while keeping unconfirmed gaps explicitly marked):

1. **`candidate/profile.md`**
   - Populate Identity (Full Name, Location, Email, Phone, LinkedIn, Portfolio/Website), Primary Discipline, inferred Target Roles, and current Professional Summary.
   - Leave any missing fields clearly noted as `(Not provided in uploaded resume)` rather than guessing.
2. **`candidate/skills.yml`**
   - Extract all explicitly listed skills, tools, languages, platforms, and methodologies into clean categories (`core_domains`, `tools_and_platforms`, `analytical_and_technical`, `communication_and_leadership` — or domain-appropriate categories).
3. **`candidate/certifications.md`**
   - Populate all degrees, coursework, licenses, and professional certifications verbatim with institutions and dates.
4. **`candidate/achievements.yml`**
   - Decompose every experience and project bullet into atomic `ACH-001`, `ACH-002`, ... entries:
     - `role`: `"Role Title | Company Name"`
     - `accomplishment`: Concrete action taken
     - `metric`: Measurable outcome (or `"Qualitative / no metric provided in source resume"` if none exists)
     - `timeframe`: Exact dates from the resume
     - `tools`: Explicitly referenced tools/platforms
     - `verified`: `false` (until confirmed by the user in Step 4)
5. **`candidate/interests.md`**
   - Pre-fill **Target Roles** and **Preferred Locations** inferred from the resume's header and recent roles, and flag **Work Environment Preferences** and **Red Flags** for the user to customize.
6. **`candidate/star-stories/`** *(optional seed)*
   - Identify the top 2–3 highest-impact achievements and note them as strong candidates for full STAR stories once verified.

---

### Step 3: Expert Resume Writer Evaluation & Recommendations
Before finalizing `master-resume/master-resume.md`, evaluate the uploaded resume as an **Expert Resume Writer & ATS Specialist** and present a structured diagnostic report:

1. **Overall Readiness Verdict** (`Strong Foundation` / `Needs Targeted Refinement` / `Needs Structural Overhaul`) + 2-sentence executive summary.
2. **ATS & 1-Page Structural Audit**:
   - Check single-column compliance, standard section headings (`Professional Summary`, `Technical Toolkit`, `Professional Experience`, `Education & Certifications`), date consistency, and word count vs. the 1-page target (250–350 words; hard cap 450 words).
   - Flag bloat, outdated roles, redundant sections, or formatting risks (tables, multi-column layouts, graphics).
3. **Bullet Quality & Impact Audit (X-Y-Z Formula)**:
   - Highlight the strongest existing bullets to keep prominent.
   - Identify weak, passive, or task-list bullets (e.g., *"Responsible for..."*, *"Helped with..."*) and show:
     - **Original Bullet**
     - **What's Weak** (passive verb, missing scope, no metric, vague outcome)
     - **Suggested Rewrite (Evidence-Safe)** *or* **Targeted Question to Unlock Real Metrics** (e.g., *"Roughly how many users/tickets/campaigns did this cover, or what % improvement did you see?"*)
4. **Summary & Positioning Critique**:
   - Evaluate whether the summary communicates target role, core specialization, and headline proof in 2 crisp sentences (35–50 words).
5. **Prioritized Recommendations Checklist**:
   - Rank the top 3–6 concrete edits (high impact first) so the user can approve all, cherry-pick, or supply missing metrics.

---

### Step 4: Candidate Verification & Approval Gate (Mandatory)
**Halt before building the final `master-resume/master-resume.md`** and ask the user to:
1. Review the populated `candidate/` files and confirm the extracted facts are accurate (so confirmed `ACH-XXX` entries can be flipped to `verified: true`).
2. Supply any real metrics, scale numbers, or missing details prompted by the Expert Resume Writer Audit (add any newly confirmed facts to `candidate/achievements.yml` and `candidate/skills.yml` first).
3. Approve which recommended improvements to apply to the initial master resume.

---

### Step 5: Build & Validate Initial `master-resume/master-resume.md`
Once the user confirms facts and approves recommendations:
1. Update `candidate/achievements.yml` (`verified: true` for all confirmed entries, plus any newly supplied verified metrics) and sync any edits to `candidate/profile.md`, `candidate/skills.yml`, and `candidate/certifications.md`.
2. Draft `master-resume/master-resume.md` using the lean 4-section ATS architecture:
   - Compact `# Full Name` + contact line
   - `## Professional Summary` (2 tight sentences)
   - `## Technical Toolkit` (3 non-redundant categories)
   - `## Professional Experience` (strong action verbs, blank line before every bullet list, `<!-- evidence: ACH-XXX -->` on every bullet)
   - `## Education & Certifications` (condensed listing)
3. Run the deterministic validator:
   ```bash
   python scripts/validate_resume.py master-resume/master-resume.md
   ```
   Resolve any errors until it passes with **0 errors**.
4. Offer the user their next steps:
   - Export `master-resume/master-resume.md` in their preferred format (`resume-config.json`) via `python scripts/render_resume.py master-resume/master-resume.md`
   - Run `reader-persona-tester` to pressure-test the new master resume
   - Paste a target job description to run `resume-tailor`
