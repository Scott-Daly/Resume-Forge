# Resume Evaluation & Quality Gating Rubric

Every tailored resume must satisfy **all Hard Gating Criteria (100% pass)** before being compiled to `.docx` or submitted, followed by assessment against the **Scored Assessment Criteria**.

---

## 1. Hard Gating Criteria (Pass / Fail)

| Gate ID | Criterion | Requirement | Verification Method |
| :--- | :--- | :--- | :--- |
| **GATE-01** | **100% Evidence Traceability** | Every bullet in Experience / Project sections contains `<!-- evidence: ACH-xxx -->` mapping to a `verified: true` entry in `candidate/achievements.yml`. | `python scripts/validate_resume.py` |
| **GATE-02** | **Zero Fabricated Metrics** | No metrics, percentages, dollar amounts, or dates exist that are not documented verbatim in `candidate/`. | Automated diff & validator audit |
| **GATE-03** | **Zero Placeholder Leaks** | No unresolved tokens (`TODO`, `TBD`, `[REPLACE]`, `[COMPANY]`, `FIXME`, `UNVERIFIED`) remain anywhere in the document. | `python scripts/validate_resume.py` |
| **GATE-04** | **Strict Single-Column ATS Layout** | No multi-column CSS (`display: flex/grid`), raw HTML tables, `<style>` blocks, or image tags. | `python scripts/validate_resume.py` |
| **GATE-05** | **Mandatory ATS Section Headers** | Contains the 4 standard H2 sections: `Professional Summary`, `Technical Toolkit` (or `Technical & Core Skills`), `Professional Experience`, `Education & Certifications`. | `python scripts/validate_resume.py` |
| **GATE-06** | **Deterministic Export Build** | Markdown compiles cleanly with zero errors into the workspace's configured output format (`resume-config.json`: `.docx`, `.pdf`, Google Docs, or `.md`). | `python scripts/render_resume.py` |
| **GATE-07** | **Strict 1-Page Layout Budget** | Word count stays within target (<= 420 words target, <= 450 hard cap) and fits strictly on 1 page when rendered. | `validate_resume.py` (+ `verify_docx_page_count.ps1` for `.docx` on Windows) |

---

## 2. Scored Assessment Criteria (1 to 5 Points Each, Target >= 18 / 20)

- **A. ATS Keyword & Alignment Density (5 pts)**: Exact job-posting terminology integrated naturally into Summary and Technical Toolkit; unmet requirements documented in `gap-analysis.md`.
- **B. Action-Verb & Ownership Strength (5 pts)**: Every bullet opens with a high-impact active verb; zero passive phrases ("Responsible for", "Helped with").
- **C. Quantifiable Outcome Orientation (5 pts)**: Bullets follow Google's X-Y-Z formula (*Accomplished X as measured by Y by doing Z*) using verified metrics.
- **D. ATS Structural Readability (5 pts)**: Clean hierarchy, balanced 1–2 line bullets, consistent dates, and strong whitespace.
