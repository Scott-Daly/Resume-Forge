# Templates Directory

This folder holds optional style templates for Word (`.docx`) rendering via Pandoc.

## Custom Reference Doc (`resume-reference.docx`)

If `templates/resume-reference.docx` is present, `scripts/render_docx.ps1` and `scripts/render_docx.sh` pass `--reference-doc=templates/resume-reference.docx` to apply custom typography, line spacing, margins, and heading styles.

### How to Create a Custom Reference Doc
1. Export Pandoc's default reference template:
   ```bash
   pandoc -o templates/resume-reference.docx --print-default-data-file reference.docx
   ```
2. Open `templates/resume-reference.docx` in Microsoft Word or LibreOffice.
3. Customize the built-in styles for a crisp 1-page ATS layout:
   - **Page Margins**: 0.5 in – 0.6 in all around.
   - **Normal**: Calibri, Arial, or Georgia (9.5–10.5 pt), line spacing 1.05–1.15.
   - **Heading 1**: 16–18 pt bold, minimal bottom spacing.
   - **Heading 2**: 11–12 pt bold with subtle bottom border.
   - **Heading 3**: 10–10.5 pt bold.
   - **List Bullet**: 0.2 in – 0.25 in hanging indent.
4. Save the file. Pandoc will automatically apply it on every render.

If `templates/resume-reference.docx` is omitted, the render scripts cleanly fall back to Pandoc's default styling.
