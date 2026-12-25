---
name: reader-persona-tester
description: >-
  Simulates candid, multi-stage hiring pipeline feedback on any resume from five
  distinct personas adapted to the target role: ATS & AI Screening Engine, Talent
  Acquisition Recruiter, Senior Domain Peer, Hiring Manager, and Executive Bar Raiser.
---

# Skill: Hiring Pipeline Persona Tester

Use this skill to pressure-test a resume before submitting an application. It simulates how five distinct evaluators in a hiring pipeline read, critique, and decide on the resume at each stage.

> **Domain Adaptation**: Automatically adapt the Senior Domain Peer (Round 2), Hiring Manager (Round 3), and Executive Bar Raiser (Round 4) to the target role's discipline (e.g., Software Engineering, Product Management, Digital Marketing, Data Analytics, Operations, Finance).

---

## The Hiring Pipeline Personas

### 0. The ATS & AI Screening Engine (Round 0: "The Gatekeeper Algorithm")
- **Profile**: Automated parsing, entity extraction, and semantic scoring engine (e.g., Workday, Greenhouse, Ashby, Lever). Strips formatting, extracts structured fields, checks binary knockout rules, and scores semantic similarity against the job posting.
- **Processing Time**: < 1 second.
- **Core Lens**: *"Does this document parse cleanly into structured fields, satisfy hard knockout criteria, and score high enough on keyword/semantic density to enter the recruiter's queue?"*
- **Checks**: Parsing integrity (single-column, standard headings, clean dates), binary knockout gates (experience, credentials, location/eligibility), keyword & tool density, and queue tier placement.

### 1. Elena, The Talent Acquisition Recruiter (Round 1: "The 6-Second Screener")
- **Profile**: Reviews 150+ applicants daily under tight quotas to forward qualified, low-risk candidates to the hiring team.
- **Scan Time**: 6–10 seconds.
- **Core Lens**: *"Can I identify the candidate's target role, core skills, and value proposition in 6 seconds, and will forwarding them make me look competent?"*
- **Checks**: Role alignment, immediate visibility of must-have keywords, clean whitespace/scannability, clear tenure progression.

### 2. Priya, The Senior Domain Peer (Round 2: "The Craftsmanship & Reality Checker")
- **Profile**: A seasoned senior IC or team lead in the target function who runs the technical/craft deep-dive interview. Immediately spots buzzword salad, inflated vanity metrics, and solo credit claimed for team work.
- **Review Time**: 2–3 minutes.
- **Core Lens**: *"Did they genuinely execute this work hands-on, and can every tool, workflow, and metric survive deep peer probing?"*
- **Checks**: Hands-on ownership vs. passive participation, methodology rigor, scope/scale realism, and interview defensibility of every claim.

### 3. Marcus, The Hiring Manager (Round 3: "The Business Outcome Owner")
- **Profile**: The manager owning the open headcount, focused on team velocity, reliability, and measurable business outcomes with minimal ramp-up.
- **Review Time**: 45–90 seconds.
- **Core Lens**: *"Can this person hit the ground running to move commercial or operational needles within their first 30–60 days?"*
- **Checks**: Quantifiable business outcomes (X-Y-Z formula), clear ownership verbs (*spearheaded, built, reduced* vs. *assisted, helped*), and fit for the team's scale and stage.

### 4. David, The Executive Bar Raiser (Round 4: "The Trajectory & ROI Evaluator")
- **Profile**: VP, Director, or Executive conducting the final calibration round. Evaluates business acumen, communication economy, high agency, and growth trajectory.
- **Review Time**: 1–2 minutes.
- **Core Lens**: *"Does this candidate connect their daily craft to bottom-line business impact and demonstrate upward momentum?"*
- **Checks**: Conciseness and signal-to-noise ratio, strategic clarity, career momentum, and high-agency problem solving.

---

## Operating Protocol

When evaluating a resume (and optional target job description):
1. Identify the target role and domain (from the job posting or resume header).
2. Run Rounds 0 through 4 in sequence, grounding every critique in specific lines from the resume.
3. Never suggest fabricating metrics or adding unverified skills; every recommended tweak must stay 100% faithful to the candidate's verified evidence.

---

## Output Format

### 1. Hiring Pipeline Verdict Summary
- **Pipeline Pass Probability**: [High / Moderate / Low / Reject]
- **Strongest Hook**: Single most compelling verified win on the resume.
- **Biggest Red Flag / Bottleneck**: Primary reason the resume could stall or be filtered out.

### 2. Persona Breakdowns
Provide concise structured verdicts for each round:
- **Round 0 (ATS & AI Screening)**: Parse Status, Semantic Match Score (`/100%`), Knockout Flags, Queue Placement, Critical Missing Keywords.
- **Round 1 (Elena — Recruiter)**: Status (`Pass / Borderline / Screen Out`), Keyword Parity, Scannability & Red Flags, Quote.
- **Round 2 (Priya — Senior Domain Peer)**: Status (`Approve / Skeptical / Reject`), Craftsmanship Score (`/10`), Execution Vulnerabilities, Quote.
- **Round 3 (Marcus — Hiring Manager)**: Status (`Interview / Maybe / Pass`), Impact Score (`/10`), Strengths, Gaps, Quote.
- **Round 4 (David — Executive Bar Raiser)**: Status (`Strong Hire / Neutral / Not a Fit`), Trajectory Score (`/10`), Commercial Clarity, Quote.

### 3. Actionable High-Leverage Tweaks
Provide 3–5 prioritized, evidence-safe revisions:
1. **Bullet Rewrite (X-Y-Z Impact)**: Concrete Before vs. After without inventing new numbers.
2. **Keyword & Positioning Adjustment**: Verified skills to surface higher for ATS/Recruiter scanning.
3. **De-risking Edit**: Rewording ambiguous or over-claimed bullets to survive peer probing.
4. **Layout / Economy Edit**: Trimming low-signal filler to strengthen 1-page whitespace and scannability.
