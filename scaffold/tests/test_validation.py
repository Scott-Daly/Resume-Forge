#!/usr/bin/env python3
"""
test_validation.py - Unit Test Suite for Resume ATS & Evidence Validator
"""

import shutil
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from validate_resume import ResumeValidator


class TestResumeValidator(unittest.TestCase):
    def setUp(self):
        self.temp_workspace = Path(tempfile.mkdtemp(prefix="resume_validator_test_"))
        candidate_dir = self.temp_workspace / "candidate"
        candidate_dir.mkdir(parents=True, exist_ok=True)
        (candidate_dir / "achievements.yml").write_text(
            '- id: "ACH-001"\n'
            '  role: "Specialist | Company A"\n'
            '  accomplishment: "Led campaigns"\n'
            '  metric: "+20% growth"\n'
            '  verified: true\n',
            encoding="utf-8",
        )
        self.validator = ResumeValidator(self.temp_workspace)

    def tearDown(self):
        shutil.rmtree(self.temp_workspace, ignore_errors=True)

    def _write_temp_resume(self, content: str) -> Path:
        path = self.temp_workspace / "test-resume.md"
        path.write_text(content, encoding="utf-8")
        return path

    def test_valid_resume_passes(self):
        path = self._write_temp_resume(
            """# Alex Morgan

Austin, TX | alex@example.com

## Professional Summary

Results-driven specialist with verified track record of growth.

## Technical Toolkit

* **Tools**: Python, SQL, Analytics

## Professional Experience

### Company A | Austin, TX
**Specialist** | 2024 – Present

* Led campaigns resulting in +20% growth. <!-- evidence: ACH-001 -->

## Education & Certifications

### State University
**B.S. in Business** | 2023
"""
        )
        errors, warnings = self.validator.validate_file(path)
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])

    def test_detects_missing_mandatory_heading(self):
        path = self._write_temp_resume(
            """# Alex Morgan
Austin, TX | alex@example.com

## Professional Summary
Experienced specialist.

## Professional Experience
### Company A
**Specialist** | 2024

* Led campaigns resulting in +20% growth. <!-- evidence: ACH-001 -->

## Technical Toolkit
* Python, SQL
"""
        )
        errors, _ = self.validator.validate_file(path)
        self.assertTrue(any("Education & Certifications" in e for e in errors))

    def test_detects_forbidden_placeholders(self):
        path = self._write_temp_resume(
            """# Alex Morgan
Austin, TX | alex@example.com

## Professional Summary
TODO: Write summary.

## Technical Toolkit
* Python, SQL

## Professional Experience
### Company A
**Specialist** | 2024

* Achieved [REPLACE_METRIC] in sales. <!-- evidence: ACH-001 -->

## Education & Certifications
* Cert A
"""
        )
        errors, _ = self.validator.validate_file(path)
        self.assertTrue(any("TODO" in e for e in errors))
        self.assertTrue(any("REPLACE" in e for e in errors))

    def test_detects_disallowed_ats_html_tables(self):
        path = self._write_temp_resume(
            """# Alex Morgan
Austin, TX | alex@example.com

## Professional Summary
Experienced specialist.

## Technical Toolkit
<table><tr><td>Python</td></tr></table>

## Professional Experience
### Company A
**Specialist** | 2024

* Led campaigns resulting in +20% growth. <!-- evidence: ACH-001 -->

## Education & Certifications
* Cert A
"""
        )
        errors, _ = self.validator.validate_file(path)
        self.assertTrue(any("Raw HTML <table> is not allowed" in e for e in errors))

    def test_detects_missing_evidence_in_experience_bullet(self):
        path = self._write_temp_resume(
            """# Alex Morgan
Austin, TX | alex@example.com

## Professional Summary
Experienced specialist.

## Technical Toolkit
* Python, SQL

## Professional Experience
### Company A
**Specialist** | 2024

* Led campaigns resulting in +20% growth without evidence tag.

## Education & Certifications
* Cert A
"""
        )
        errors, _ = self.validator.validate_file(path)
        self.assertTrue(any("lacks an evidence comment" in e for e in errors))

    def test_detects_invalid_or_unverified_evidence_id(self):
        path = self._write_temp_resume(
            """# Alex Morgan
Austin, TX | alex@example.com

## Professional Summary
Experienced specialist.

## Technical Toolkit
* Python, SQL

## Professional Experience
### Company A
**Specialist** | 2024

* Led secret project generating $10M revenue. <!-- evidence: ACH-999 -->

## Education & Certifications
* Cert A
"""
        )
        errors, _ = self.validator.validate_file(path)
        self.assertTrue(any("Evidence ID 'ACH-999' is not recognized" in e for e in errors))


if __name__ == "__main__":
    unittest.main()
