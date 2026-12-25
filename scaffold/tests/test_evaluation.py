#!/usr/bin/env python3
"""
test_evaluation.py - Unit Test Suite for Job Evaluation & Degree Audit Engine
"""

import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from evaluate_job import check_degree_requirements


class TestJobEvaluation(unittest.TestCase):
    def test_strict_degree_hard_gate(self):
        text = "Requirements: Bachelor's degree in Computer Science required. 3 years experience."
        audit = check_degree_requirements(text.lower())
        self.assertEqual(audit["status"], "STRICT_HARD_GATE_RISK")
        self.assertTrue(audit["is_hard_gate"])
        self.assertFalse(audit["can_bridge"])

    def test_degree_with_equivalency(self):
        text = "Bachelor's degree or equivalent practical experience in product management."
        audit = check_degree_requirements(text.lower())
        self.assertEqual(audit["status"], "EQUIVALENCY_STATED")
        self.assertFalse(audit["is_hard_gate"])
        self.assertTrue(audit["can_bridge"])

    def test_staffing_agency_contract_role(self):
        text = "Staffing agency placement. Analyst role. Bachelor's Degree required. 6-12 month contract."
        audit = check_degree_requirements(text.lower())
        self.assertEqual(audit["status"], "STAFFING_CONTRACT_FLEXIBLE")
        self.assertFalse(audit["is_hard_gate"])
        self.assertTrue(audit["can_bridge"])

    def test_no_degree_mentioned(self):
        text = "Operations Coordinator. Experience with SQL, Excel, and workflow automation."
        audit = check_degree_requirements(text.lower())
        self.assertEqual(audit["status"], "NONE_DETECTED")
        self.assertFalse(audit["is_hard_gate"])


if __name__ == "__main__":
    unittest.main()
