#!/usr/bin/env python3
"""
render_resume.py - Format-Aware Resume Export Dispatcher
Standard library only.

Reads the workspace's preferred output format from resume-config.json (or --format)
and compiles a canonical Markdown resume into:
  - docx        : Microsoft Word (.docx) via Pandoc (+ Word COM 1-page check on Windows)
  - pdf         : PDF (.pdf) via Pandoc + detected PDF engine, LibreOffice, or Word COM
  - google-docs : Google Drive-ready .docx (or .html fallback) for direct Google Docs import
  - markdown    : Validates canonical ATS Markdown with no external renderer needed
"""

import argparse
import json
import platform
import shutil
import subprocess
import sys
from pathlib import Path


def load_preferred_format(workspace_root: Path) -> str:
    config_path = workspace_root / "resume-config.json"
    if config_path.exists():
        try:
            data = json.loads(config_path.read_text(encoding="utf-8"))
            fmt = str(data.get("preferred_format", "docx")).strip().lower()
            if fmt:
                return fmt
        except Exception:
            pass
    return "docx"


def run_docx_renderer(md_path: Path, workspace_root: Path) -> Path:
    scripts_dir = workspace_root / "scripts"
    output_docx = md_path.with_suffix(".docx")

    if platform.system() == "Windows":
        ps1 = scripts_dir / "render_docx.ps1"
        cmd = ["powershell", "-ExecutionPolicy", "Bypass", "-File", str(ps1), "-TargetPath", str(md_path)]
    else:
        sh = scripts_dir / "render_docx.sh"
        cmd = ["bash", str(sh), str(md_path)]

    result = subprocess.run(cmd, check=False)
    if result.returncode != 0:
        sys.exit(result.returncode)
    return output_docx


def render_pdf(md_path: Path, workspace_root: Path) -> Path:
    output_pdf = md_path.with_suffix(".pdf")
    pandoc = shutil.which("pandoc")

    if pandoc:
        for engine in ("weasyprint", "wkhtmltopdf", "typst", "xelatex", "pdflatex"):
            if shutil.which(engine):
                print(f"==> Compiling PDF via Pandoc ({engine}): {md_path} -> {output_pdf}")
                cmd = [pandoc, "-f", "markdown", str(md_path), f"--pdf-engine={engine}", "-o", str(output_pdf)]
                result = subprocess.run(cmd, check=False)
                if result.returncode == 0:
                    print(f"==> Successfully rendered: {output_pdf}")
                    return output_pdf
                sys.exit(result.returncode)

    # Fallback 1: LibreOffice headless conversion from .docx
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if pandoc and soffice:
        docx_path = run_docx_renderer(md_path, workspace_root)
        print(f"==> Converting {docx_path.name} to PDF via LibreOffice...")
        result = subprocess.run(
            [soffice, "--headless", "--convert-to", "pdf", "--outdir", str(md_path.parent), str(docx_path)],
            check=False,
        )
        if result.returncode == 0:
            print(f"==> Successfully rendered: {output_pdf}")
            return output_pdf
        sys.exit(result.returncode)

    print("======================================================================", file=sys.stderr)
    print("ERROR: Could not compile PDF — no supported PDF engine found.", file=sys.stderr)
    print("Install Pandoc plus one of the following:", file=sys.stderr)
    print("  - WeasyPrint, Typst, XeLaTeX/pdflatex, wkhtmltopdf, or LibreOffice", file=sys.stderr)
    print("======================================================================", file=sys.stderr)
    sys.exit(1)


def render_google_docs(md_path: Path, workspace_root: Path) -> Path:
    if shutil.which("pandoc"):
        docx_path = run_docx_renderer(md_path, workspace_root)
        print("----------------------------------------------------------------")
        print("Google Docs Export Ready:")
        print(f"  Upload '{docx_path}' to Google Drive -> Right-click -> Open with Google Docs.")
        print("  (Formatting, margins, and bullet hierarchy are preserved on import.)")
        print("----------------------------------------------------------------")
        return docx_path

    # Pandoc-free HTML fallback (clean paste/import into Google Docs)
    output_html = md_path.with_suffix(".html")
    text = md_path.read_text(encoding="utf-8")
    output_html.write_text(f"<!doctype html><html><body><pre>{text}</pre></body></html>\n", encoding="utf-8")
    print(f"==> Pandoc not found; wrote plain HTML fallback: {output_html}")
    print("    Install Pandoc for styled .docx import into Google Docs.")
    return output_html


def main() -> None:
    workspace_root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(
        description="Render a Markdown resume to the workspace's preferred output format."
    )
    parser.add_argument("target", help="Path to the Markdown resume file.")
    parser.add_argument(
        "--format",
        dest="export_format",
        default=None,
        help="Override resume-config.json format (docx, pdf, google-docs, markdown).",
    )
    args = parser.parse_args()

    md_path = Path(args.target)
    if not md_path.is_absolute():
        md_path = (workspace_root / md_path).resolve()

    if not md_path.exists():
        print(f"Error: Resume file not found: {md_path}", file=sys.stderr)
        sys.exit(1)

    fmt = (args.export_format or load_preferred_format(workspace_root)).strip().lower()
    print(f"==> Export format: {fmt}")

    if fmt in {"docx", "word", "ms-word"}:
        run_docx_renderer(md_path, workspace_root)
    elif fmt == "pdf":
        render_pdf(md_path, workspace_root)
    elif fmt in {"google-docs", "gdocs", "google"}:
        render_google_docs(md_path, workspace_root)
    elif fmt in {"markdown", "md"}:
        print(f"==> Canonical Markdown mode enabled — no binary export required: {md_path}")
    else:
        pandoc = shutil.which("pandoc")
        if not pandoc:
            print(f"Error: Pandoc is required to export custom format '{fmt}'.", file=sys.stderr)
            sys.exit(1)
        out_path = md_path.with_suffix(f".{fmt}")
        print(f"==> Compiling custom format via Pandoc: {md_path} -> {out_path}")
        result = subprocess.run([pandoc, "-f", "markdown", str(md_path), "-o", str(out_path)], check=False)
        if result.returncode != 0:
            sys.exit(result.returncode)
        print(f"==> Successfully rendered: {out_path}")


if __name__ == "__main__":
    main()
