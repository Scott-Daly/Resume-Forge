#!/usr/bin/env python3
"""
evaluate_job.py - Generic Automated Job Posting Triage & Evaluation Engine
Standard library only: re, sys, pathlib

Dynamically reads candidate/skills.yml and candidate/interests.md to score an
incoming job posting on a 100-point rubric, detect common red flags, audit
degree requirements, and recommend Go / Conditional / Pass before tailoring.
"""

import re
import sys
from pathlib import Path
from typing import Dict, List, Tuple

RED_FLAG_PATTERNS = [
    (r"\b100%\s*commission\b", "Commission-only compensation"),
    (r"\bcommission\s*only\b", "Commission-only compensation"),
    (r"\bdoor\s*(?:to|-)?\s*door\b", "Door-to-door canvassing / field sales"),
    (r"\bcanvass(?:ing)?\b", "Canvassing / field outreach"),
    (r"\bkiosk\b", "In-store kiosk retail sales"),
    (r"\bmultilevel\b|\bmlm\b", "Multi-level marketing / direct sales structure"),
]


def load_candidate_skills(workspace_root: Path) -> List[Tuple[str, str]]:
    """Parse candidate/skills.yml into (keyword, category) tuples without external deps."""
    skills_path = workspace_root / "candidate" / "skills.yml"
    if not skills_path.exists():
        return []

    results: List[Tuple[str, str]] = []
    current_category = "General"

    for raw_line in skills_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.endswith(":") and not line.startswith("-"):
            current_category = line[:-1].replace("_", " ").title()
            continue
        if line.startswith("- "):
            item = line[2:].strip().strip('"').strip("'")
            if not item or item.lower().startswith("example "):
                continue
            # Extract base term before parentheses (e.g., "Google Analytics 4 (GA4)" -> both)
            base = re.sub(r"\s*\([^)]*\)", "", item).strip()
            if base:
                results.append((base.lower(), current_category))
            parens = re.findall(r"\(([^)]+)\)", item)
            for p in parens:
                for token in re.split(r"[/,&]", p):
                    tok = token.strip()
                    if 2 <= len(tok) <= 30:
                        results.append((tok.lower(), current_category))

    # Deduplicate preserving order
    seen = set()
    unique: List[Tuple[str, str]] = []
    for kw, cat in results:
        if kw not in seen:
            seen.add(kw)
            unique.append((kw, cat))
    return unique


def load_markdown_section_bullets(md_path: Path, heading_keyword: str) -> List[str]:
    """Extract bullet items under a markdown ## heading matching heading_keyword."""
    if not md_path.exists():
        return []

    items: List[str] = []
    in_section = False
    for raw_line in md_path.read_text(encoding="utf-8").splitlines():
        stripped = raw_line.strip()
        if stripped.startswith("## "):
            in_section = heading_keyword.lower() in stripped.lower()
            continue
        if in_section and (stripped.startswith("- ") or stripped.startswith("* ")):
            text = stripped[2:].strip()
            if text and "[REPLACE" not in text.upper():
                # Strip bold markers and trailing parentheticals
                clean = re.sub(r"\*\*", "", text)
                clean = re.sub(r"\s*\([^)]*\)", "", clean).strip()
                if clean:
                    items.append(clean.lower())
    return items


def check_degree_requirements(content_lower: str) -> Dict:
    """Evaluates whether a job demands a 4-year degree as a hard filter or flexible requirement."""
    degree_patterns = [
        r"\bbachelor'?s?\b",
        r"\b4-year\s+degree\b",
        r"\bbs\s*/\s*ba\b",
        r"\bba\s*/\s*bs\b",
        r"\bundergraduate\s+degree\b",
        r"\bcollege\s+degree\b",
        r"\bmaster'?s?\b",
    ]

    has_degree_mention = any(re.search(p, content_lower) for p in degree_patterns)
    if not has_degree_mention:
        return {
            "status": "NONE_DETECTED",
            "message": "No college degree requirement detected.",
            "is_hard_gate": False,
            "can_bridge": True,
        }

    is_preferred = bool(
        re.search(
            r"(?:degree[^\.\n]*?(?:preferred|a plus|desired|bonus))|(?:preferred[^\.\n]*?degree)",
            content_lower,
        )
    )
    has_equivalency = bool(
        re.search(
            r"(?:or equivalent|equivalent practical|equivalent experience|or related experience|combination of education)",
            content_lower,
        )
    )
    is_staffing_or_contract = bool(
        re.search(r"(?:staffing|recruiting|contract|contract-to-hire)", content_lower)
    )

    if is_preferred:
        return {
            "status": "PREFERRED_ONLY",
            "message": "Degree listed as preferred / 'a plus' (not a hard filter).",
            "is_hard_gate": False,
            "can_bridge": True,
        }
    if has_equivalency:
        return {
            "status": "EQUIVALENCY_STATED",
            "message": "Degree listed with 'or equivalent experience' clause.",
            "is_hard_gate": False,
            "can_bridge": True,
        }
    if is_staffing_or_contract:
        return {
            "status": "STAFFING_CONTRACT_FLEXIBLE",
            "message": "Contract/staffing role; recruiter screening can often bridge degree preferences with demonstrated execution.",
            "is_hard_gate": False,
            "can_bridge": True,
        }
    return {
        "status": "STRICT_HARD_GATE_RISK",
        "message": "Degree listed as required with no explicit equivalency clause. Verify candidate degree policy before investing effort.",
        "is_hard_gate": True,
        "can_bridge": False,
    }


def evaluate_job(posting_path: Path, workspace_root: Path) -> Dict:
    content = posting_path.read_text(encoding="utf-8")
    content_lower = content.lower()

    interests_path = workspace_root / "candidate" / "interests.md"
    target_roles = load_markdown_section_bullets(interests_path, "Target Roles")
    preferred_locations = load_markdown_section_bullets(interests_path, "Preferred Locations")
    candidate_skills = load_candidate_skills(workspace_root)

    # 1. Red Flag Scan
    red_flags = []
    for pattern, desc in RED_FLAG_PATTERNS:
        if re.search(pattern, content_lower):
            red_flags.append(desc)

    # 1.1 Degree Audit
    degree_audit = check_degree_requirements(content_lower)

    # 2. Dimension 1: Role Alignment (Max 35)
    role_score = 15
    matched_role = None
    for role in target_roles:
        if role in content_lower:
            role_score = 35
            matched_role = role
            break

    if red_flags:
        role_score = 0

    # 3. Dimension 2: Skills & Tool Overlap (Max 30)
    matched_skills = []
    for skill_kw, category in candidate_skills:
        pattern = r"\b" + re.escape(skill_kw) + r"\b"
        if re.search(pattern, content_lower):
            matched_skills.append((skill_kw, category))

    unique_skill_count = len(matched_skills)
    if unique_skill_count >= 8:
        skill_score = 30
    elif unique_skill_count >= 5:
        skill_score = 25
    elif unique_skill_count >= 3:
        skill_score = 20
    elif unique_skill_count >= 1:
        skill_score = 12
    else:
        skill_score = 5

    # 4. Dimension 3: Location & Workplace Model (Max 20)
    location_score = 10
    location_notes = []
    if "remote" in content_lower and (not preferred_locations or "remote" in preferred_locations):
        location_score = 20
        location_notes.append("Remote position")
    elif preferred_locations and any(loc in content_lower for loc in preferred_locations if loc != "remote"):
        location_score = 20
        location_notes.append("Matches candidate preferred location")
    elif "hybrid" in content_lower:
        location_score = 10
        location_notes.append("Hybrid role (verify commute compatibility)")
    else:
        location_score = 5
        location_notes.append("Location outside preferred list or unspecified")

    # 5. Dimension 4: Growth & Scope (Max 15)
    growth_score = 10
    growth_notes = []
    if any(term in content_lower for term in ["mentor", "growth", "career path", "training", "collaborative"]):
        growth_score = 15
        growth_notes.append("Mentions growth, mentorship, or collaborative team")
    elif any(term in content_lower for term in ["ownership", "impact", "scale", "experiment"]):
        growth_score = 12
        growth_notes.append("Highlights ownership and measurable impact")

    total_score = role_score + skill_score + location_score + growth_score
    if red_flags:
        total_score = min(total_score, 45)

    if total_score >= 80 and not red_flags:
        verdict = "GREEN LIGHT (Strong Fit)"
        recommendation = "High Priority: Tailor resume and render .docx."
    elif total_score >= 60 and not red_flags:
        verdict = "YELLOW LIGHT (Selective Fit)"
        recommendation = "Conditional Tailor: Proceed with explicit bridge strategies for identified gaps."
    else:
        verdict = "RED LIGHT (Poor Fit / Hard Disqualifier)"
        recommendation = "Pass / Do Not Tailor: Review red flags or low alignment before investing effort."

    return {
        "file": posting_path.name,
        "total_score": total_score,
        "verdict": verdict,
        "recommendation": recommendation,
        "red_flags": red_flags,
        "degree_audit": degree_audit,
        "scores": {
            "role": (role_score, 35),
            "skills": (skill_score, 30),
            "location": (location_score, 20),
            "growth": (growth_score, 15),
        },
        "matched_role": matched_role,
        "matched_skills": matched_skills,
        "location_notes": location_notes,
        "growth_notes": growth_notes,
    }


def print_evaluation_report(report: Dict) -> None:
    print("=" * 68)
    print(f"JOB POSTING TRIAGE & EVALUATION REPORT: {report['file']}")
    print("=" * 68)
    print(f"VERDICT:        {report['verdict']}")
    print(f"FIT SCORE:      {report['total_score']} / 100")
    print(f"ACTION:         {report['recommendation']}")
    print("-" * 68)

    print("SCORE BREAKDOWN:")
    for dim, (score, max_score) in report["scores"].items():
        print(f"  - {dim.capitalize():<12}: {score:2d} / {max_score:2d} pts")
    print("-" * 68)

    if report["red_flags"]:
        print("RED FLAGS DETECTED:")
        for flag in report["red_flags"]:
            print(f"  [!] {flag}")
        print("-" * 68)

    print(f"MATCHED TARGET ROLE: {report['matched_role'] or 'None (update candidate/interests.md)'}")
    print(f"MATCHED SKILLS ({len(report['matched_skills'])} detected from candidate/skills.yml):")
    for kw, cat in report["matched_skills"]:
        print(f"  - {kw:<24} ({cat})")
    print("-" * 68)

    print("LOCATION ASSESSMENT:")
    for note in report["location_notes"]:
        print(f"  - {note}")
    print("-" * 68)

    print("EDUCATION & DEGREE AUDIT:")
    print(f"  - Status : {report['degree_audit']['status']}")
    print(f"  - Details: {report['degree_audit']['message']}")
    print("=" * 68)


def main() -> None:
    workspace_root = Path(__file__).resolve().parent.parent
    if len(sys.argv) < 2:
        print("Usage: python scripts/evaluate_job.py <path-to-job-posting.md>")
        sys.exit(1)

    posting_path = Path(sys.argv[1])
    if not posting_path.exists():
        posting_path = workspace_root / sys.argv[1]

    if not posting_path.exists():
        print(f"Error: Job posting not found at {sys.argv[1]}")
        sys.exit(1)

    report = evaluate_job(posting_path, workspace_root)
    print_evaluation_report(report)


if __name__ == "__main__":
    main()
