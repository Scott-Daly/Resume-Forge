#!/usr/bin/env bash
# ==============================================================================
# render_docx.sh - Deterministic Pandoc Resume to Word (.docx) Compiler
# ==============================================================================
set -euo pipefail

usage() {
  echo "Usage: $0 <path-to-markdown-resume>"
  echo "Example: $0 master-resume/master-resume.md"
  echo "         $0 tailored-resumes/acme-engineer-2026-09-04/alex-morgan-20260904.md"
  exit 1
}

if [ $# -lt 1 ]; then
  echo "Error: Missing required argument." >&2
  usage
fi

INPUT_FILE="$1"

if [ ! -f "$INPUT_FILE" ]; then
  echo "Error: Input file '$INPUT_FILE' not found." >&2
  exit 1
fi

if ! command -v pandoc >/dev/null 2>&1; then
  echo "======================================================================" >&2
  echo "ERROR: 'pandoc' is not installed or not found in system PATH." >&2
  echo "----------------------------------------------------------------------" >&2
  echo "Pandoc is required to compile Markdown resumes to Word (.docx)." >&2
  echo "Installation instructions:" >&2
  echo "  - Windows: winget install JohnMacFarlane.Pandoc (or choco install pandoc)" >&2
  echo "  - macOS:   brew install pandoc" >&2
  echo "  - Linux:   sudo apt-get install pandoc (or dnf/pacman)" >&2
  echo "======================================================================" >&2
  exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORKSPACE_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

TARGET_DIR="$(dirname "$INPUT_FILE")"
BASE_NAME="$(basename "$INPUT_FILE" .md)"
OUTPUT_DOCX="$TARGET_DIR/${BASE_NAME}.docx"

REFERENCE_DOC="$WORKSPACE_ROOT/templates/resume-reference.docx"
PANDOC_ARGS=("-f" "markdown" "-t" "docx")

if [ -f "$REFERENCE_DOC" ]; then
  echo "==> Applying style template: templates/resume-reference.docx"
  PANDOC_ARGS+=("--reference-doc=$REFERENCE_DOC")
else
  echo "==> Notice: templates/resume-reference.docx not found; using pandoc standard defaults."
fi

echo "==> Compiling: $INPUT_FILE -> $OUTPUT_DOCX"
pandoc "$INPUT_FILE" -o "$OUTPUT_DOCX" "${PANDOC_ARGS[@]}"
echo "==> Successfully rendered: $OUTPUT_DOCX"
