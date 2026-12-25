#!/usr/bin/env python3
"""
validate_resume.py - Deterministic ATS and Evidence Verification Engine
Standard library only: re, sys, pathlib

Validates that resumes conform to strict ATS standards, contain no unpopulated
placeholders, preserve mandatory structural headers, and strictly anchor all
bullet claims to verified candidate evidence IDs (ACH-xxx).
"""

import re
import sys
from pathlib import Path
from typing import List, Tuple, Set, Optional

# Required H2 section categories for ATS compliance
MANDATORY_SECTION_GROUPS = [
    ["Professional Summary"],
    ["Technical and Core Skills", "Technical & Core Skills", "Technical Toolkit"],
    ["Work Experience", "Professional Experience"],
    ["Education and Certifications", "Education & Certifications"],
]

# Patterns representing unresolved placeholders or hallucination leaks
FORBIDDEN_PLACEHOLDERS = [
    r"\bTODO\b",
    r"\bTBD\b",
    r"\bFIXME\b",
    r"\bUNVERIFIED\b",
    r"\[(?:REPLACE|INSERT|COMPANY|ROLE|METRIC|DATE|NAME|TITLE)[^\]]*\]",
    r"\bXXX+\b",
    r"<\s*insert\b[^>]*>",
]

# Formatting constructs that break ATS parsers or compromise rendering
DISALLOWED_ATS_PATTERNS = [
    (r"<\s*table\b", "Raw HTML <table> is not allowed; ATS parsers struggle with nested tables."),
    (r"<\s*tr\b", "Raw HTML <tr> row detected."),
    (r"<\s*td\b", "Raw HTML <td> cell detected."),
    (r"<\s*style\b", "Embedded <style> block is not allowed in ATS Markdown."),
    (r"display\s*:\s*(?:flex|grid)", "Multi-column CSS flex/grid layout breaks linear ATS scanning."),
    (r"!\[.*?\]\(.*?\)", "Embedded markdown images are disallowed; ATS ignores images."),
    (r"<\s*img\b", "HTML <img> tags are disallowed; ATS ignores images."),
]

EVIDENCE_COMMENT_REGEX = re.compile(r"<!--\s*evidence:\s*([^>]+?)\s*-->", re.IGNORECASE)
EVIDENCE_ID_REGEX = re.compile(r"ACH-[A-Za-z0-9_-]+", re.IGNORECASE)


def load_verified_achievement_ids(workspace_root: Path) -> Tuple[Set[str], bool]:
    """Parse candidate/achievements.yml to extract all verified achievement IDs."""
    achievements_file = workspace_root / "candidate" / "achievements.yml"
    verified_ids: Set[str] = set()

    if not achievements_file.exists():
        return verified_ids, False

    current_id = None
    is_verified = False

    with open(achievements_file, "r", encoding="utf-8") as f:
        for line in f:
            line_str = line.strip()
            id_match = re.search(r'id:\s*["\']?(ACH-[A-Za-z0-9_-]+)["\']?', line_str, re.IGNORECASE)
            if id_match:
                if current_id and is_verified:
                    verified_ids.add(current_id)
                current_id = id_match.group(1)
                is_verified = False

            verified_match = re.search(r"verified:\s*(true|false)", line_str, re.IGNORECASE)
            if verified_match:
                is_verified = verified_match.group(1).lower() == "true"

        if current_id and is_verified:
            verified_ids.add(current_id)

    return verified_ids, True


class ResumeValidator:
    def __init__(self, workspace_root: Optional[Path] = None):
        self.workspace_root = workspace_root or Path(__file__).resolve().parent.parent
        self.verified_ids, self.catalog_exists = load_verified_achievement_ids(self.workspace_root)

    def validate_file(self, file_path: Path, lint_only: bool = False) -> Tuple[List[str], List[str]]:
        """
        Validates a single markdown resume file.
        Returns: (errors: List[str], warnings: List[str])
        """
        errors: List[str] = []
        warnings: List[str] = []

        if not file_path.exists():
            return [f"File not found: {file_path}"], []

        with open(file_path, "r", encoding="utf-8") as f:
            lines = f.readlines()

        full_content = "".join(lines)
        found_headings: List[str] = []
        evidence_ids_found: Set[str] = set()
        in_experience_section = False

        for idx, line in enumerate(lines, start=1):
            stripped = line.strip()

            # 1. Check for Headings
            h2_match = re.match(r"^##\s+(.+)$", stripped)
            if h2_match:
                heading_name = h2_match.group(1).strip()
                found_headings.append(heading_name)
                lower_h = heading_name.lower()
                if "experience" in lower_h or "project" in lower_h:
                    in_experience_section = True
                elif any(k in lower_h for k in ["education", "toolkit", "skills", "summary"]):
                    in_experience_section = False

            # 2. Check for Forbidden Placeholders
            for pattern in FORBIDDEN_PLACEHOLDERS:
                if re.search(pattern, stripped, re.IGNORECASE):
                    errors.append(f"Line {idx}: Unresolved placeholder matching '{pattern}': {stripped}")

            # 3. Check for Disallowed ATS constructs
            for pattern, reason in DISALLOWED_ATS_PATTERNS:
                if re.search(pattern, stripped, re.IGNORECASE):
                    errors.append(f"Line {idx}: Disallowed ATS formatting: {reason} [Line: {stripped}]")

            # 4. Check for Evidence Citations in Experience/Project bullet points
            if stripped.startswith("* ") or stripped.startswith("- "):
                comment_blocks = EVIDENCE_COMMENT_REGEX.findall(stripped)
                eids = [eid for block in comment_blocks for eid in EVIDENCE_ID_REGEX.findall(block)]
                if eids:
                    for eid in eids:
                        evidence_ids_found.add(eid)
                        if self.catalog_exists and eid not in self.verified_ids:
                            errors.append(
                                f"Line {idx}: Evidence ID '{eid}' is not recognized or not verified in candidate/achievements.yml!"
                            )
                else:
                    if in_experience_section and not lint_only:
                        errors.append(
                            f"Line {idx}: Bullet point in Experience lacks an evidence comment (e.g. <!-- evidence: ACH-XXX -->): {stripped}"
                        )

        # 5. Check for Mandatory Headings
        for group in MANDATORY_SECTION_GROUPS:
            matched = any(any(variant.lower() in h.lower() for variant in group) for h in found_headings)
            if not matched:
                errors.append(f"Missing mandatory section heading matching any of: {group}")

        # 6. Check that candidate header exists (Level 1 heading)
        if not re.search(r"^#\s+\S+", full_content, re.MULTILINE):
            errors.append("Resume is missing top-level candidate name header ('# Full Name')")

        # 7. Summary metrics
        if not lint_only and len(evidence_ids_found) == 0:
            warnings.append("No evidence tags (<!-- evidence: ACH-XXX -->) were detected in the resume.")

        # 8. Strict 1-Page Layout Budget Check (Target: <= 420 words, Hard Cap: 450 words)
        clean_text = EVIDENCE_COMMENT_REGEX.sub("", full_content)
        words = re.findall(r"\b\w+\b", clean_text)
        word_count = len(words)
        if word_count > 450:
            errors.append(
                f"GATE-07 Failure: Resume is {word_count} words (max allowed: 450 words). Risk of spilling onto page 2 in Word docx."
            )
        elif word_count > 420:
            warnings.append(
                f"Resume word count is {word_count} words (target <= 420 words for guaranteed 1-page layout). Consider tightening."
            )

        return errors, warnings


def main() -> None:
    workspace_root = Path(__file__).resolve().parent.parent
    validator = ResumeValidator(workspace_root)

    args = sys.argv[1:]
    lint_only = "--lint-only" in args
    check_all = "--all" in args
    clean_args = [a for a in args if not a.startswith("--")]

    files_to_check: List[Path] = []

    if check_all:
        master_resume = workspace_root / "master-resume" / "master-resume.md"
        if master_resume.exists():
            files_to_check.append(master_resume)

        tailored_dir = workspace_root / "tailored-resumes"
        if tailored_dir.exists():
            for p in sorted(tailored_dir.glob("*/*.md")):
                if p.name not in {"job-posting.md", "job-analysis.md", "gap-analysis.md", "persona-evaluation.md"} and not p.name.endswith("-diff.md"):
                    files_to_check.append(p)
    elif clean_args:
        for p in clean_args:
            target = Path(p)
            if not target.is_absolute():
                target = (workspace_root / target).resolve()
            files_to_check.append(target)
    else:
        master_resume = workspace_root / "master-resume" / "master-resume.md"
        if master_resume.exists():
            files_to_check.append(master_resume)

    if not files_to_check:
        print("No resume files found to validate.")
        sys.exit(0)

    total_errors = 0
    total_warnings = 0

    print("================================================================")
    print("Resume ATS & Evidence Verification Engine")
    print(f"Verified Evidence Catalog Size: {len(validator.verified_ids)} IDs loaded")
    print("================================================================")

    for fpath in files_to_check:
        rel_path = fpath.relative_to(workspace_root) if fpath.is_relative_to(workspace_root) else fpath
        print(f"\nScanning: {rel_path}")
        errors, warnings = validator.validate_file(fpath, lint_only=lint_only)

        if warnings:
            for w in warnings:
                print(f"  [WARNING] {w}")
                total_warnings += 1

        if errors:
            for e in errors:
                print(f"  [ERROR] {e}")
                total_errors += 1
            print(f"FAILED: {rel_path} ({len(errors)} error(s))")
        else:
            print(f"PASSED: {rel_path} (ATS compliant, verified evidence linked)")

    print("\n----------------------------------------------------------------")
    print(f"Summary: {len(files_to_check)} file(s) checked | Errors: {total_errors} | Warnings: {total_warnings}")
    print("----------------------------------------------------------------")

    if total_errors > 0:
        sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
