#!/usr/bin/env python3
"""
init_workspace.py - Bare-Bones Resume Writer Workspace Scaffolder
Standard library only.

Copies the starter workspace structure (candidate/, master-resume/, tailored-resumes/,
evals/, scripts/, templates/, tests/, Makefile, .gitignore) into a target directory
without overwriting existing files unless --force is specified, and writes
resume-config.json with the user's preferred final resume export format.
"""

import argparse
import json
import shutil
from pathlib import Path

SKIP_NAMES = {"init_workspace.py", "__pycache__"}

SUPPORTED_FORMATS = {
    "docx": "Microsoft Word (.docx)",
    "pdf": "PDF (.pdf)",
    "google-docs": "Google Docs (Drive-ready .docx / HTML export)",
    "markdown": "Markdown only (.md)",
}


def prompt_for_format() -> str:
    """Interactively ask the user for their preferred output format when --format is omitted."""
    print("Select your preferred final resume output format:")
    options = list(SUPPORTED_FORMATS.items())
    for idx, (key, label) in enumerate(options, start=1):
        print(f"  {idx}. {label} [{key}]")
    print("  5. Other (specify custom format)")

    while True:
        try:
            choice = input("Enter choice (1-5) [default: 1]: ").strip()
        except EOFError:
            return "docx"

        if not choice or choice == "1":
            return "docx"
        if choice == "2":
            return "pdf"
        if choice == "3":
            return "google-docs"
        if choice == "4":
            return "markdown"
        if choice == "5":
            custom = input("Enter your preferred format name (e.g., html, rtf, latex): ").strip().lower()
            return custom or "docx"
        if choice.lower() in SUPPORTED_FORMATS:
            return choice.lower()
        print("Invalid selection. Please enter 1-5.")


def write_workspace_config(target_dir: Path, preferred_format: str, force: bool = False) -> bool:
    """Write resume-config.json in the workspace root."""
    config_path = target_dir / "resume-config.json"
    if config_path.exists() and not force:
        return False

    config = {
        "preferred_format": preferred_format,
        "page_limit": 1,
    }
    config_path.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
    return True


def write_workspace_rules(
    plugin_root: Path, target_dir: Path, force: bool = False
) -> tuple[list[str], list[str]]:
    """Copy canonical operating principles into AGENTS.md and link CLAUDE.md for multi-agent support."""
    created: list[str] = []
    skipped: list[str] = []

    rules_src = plugin_root / "rules" / "AGENTS.md"
    agents_dest = target_dir / "AGENTS.md"
    if rules_src.exists():
        if agents_dest.exists() and not force:
            skipped.append("AGENTS.md")
        else:
            shutil.copy2(rules_src, agents_dest)
            created.append("AGENTS.md")

    claude_dest = target_dir / "CLAUDE.md"
    if claude_dest.exists() and not force:
        skipped.append("CLAUDE.md")
    else:
        claude_dest.write_text("@AGENTS.md\n", encoding="utf-8")
        created.append("CLAUDE.md")

    return created, skipped


def scaffold_workspace(
    target_dir: Path,
    preferred_format: str = "docx",
    force: bool = False,
) -> tuple[list[str], list[str]]:
    scaffold_root = Path(__file__).resolve().parent
    plugin_root = scaffold_root.parent
    target_dir = target_dir.resolve()
    target_dir.mkdir(parents=True, exist_ok=True)

    created: list[str] = []
    skipped: list[str] = []

    for src in sorted(scaffold_root.rglob("*")):
        rel = src.relative_to(scaffold_root)
        if any(part in SKIP_NAMES for part in rel.parts):
            continue

        dest = target_dir / rel
        if src.is_dir():
            dest.mkdir(parents=True, exist_ok=True)
            continue

        dest.parent.mkdir(parents=True, exist_ok=True)
        if dest.exists() and not force:
            skipped.append(str(rel))
            continue

        shutil.copy2(src, dest)
        created.append(str(rel))

    if write_workspace_config(target_dir, preferred_format, force=force):
        created.append("resume-config.json")
    else:
        skipped.append("resume-config.json")

    rules_created, rules_skipped = write_workspace_rules(
        plugin_root, target_dir, force=force
    )
    created.extend(rules_created)
    skipped.extend(rules_skipped)

    return created, skipped


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Scaffold a bare-bones Resume Writer workspace."
    )
    parser.add_argument(
        "--target",
        default=".",
        help="Target workspace directory (default: current directory).",
    )
    parser.add_argument(
        "--format",
        dest="preferred_format",
        default=None,
        help="Preferred final resume format: docx, pdf, google-docs, markdown, or custom.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing files in the target directory.",
    )
    args = parser.parse_args()

    preferred_format = (
        args.preferred_format.strip().lower()
        if args.preferred_format
        else prompt_for_format()
    )

    target = Path(args.target)
    created, skipped = scaffold_workspace(
        target,
        preferred_format=preferred_format,
        force=args.force,
    )

    print("================================================================")
    print(f"Resume Writer Workspace Scaffold -> {target.resolve()}")
    print(f"Preferred Export Format          : {preferred_format}")
    print("================================================================")
    print(f"Created : {len(created)} file(s)")
    for item in created:
        print(f"  + {item}")
    if skipped:
        print(f"Skipped : {len(skipped)} existing file(s) (use --force to overwrite)")
        for item in skipped:
            print(f"  = {item}")
    print("----------------------------------------------------------------")
    print("Next steps:")
    print("  1. Upload an existing resume (resume-ingest) or populate candidate/*")
    print("  2. Validate: python scripts/validate_resume.py --all")
    print("  3. Render  : python scripts/render_resume.py master-resume/master-resume.md")
    print("================================================================")


if __name__ == "__main__":
    main()
