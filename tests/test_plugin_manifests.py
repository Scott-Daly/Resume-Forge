#!/usr/bin/env python3
"""Verify cross-platform plugin manifests (Antigravity, Claude Code, Codex) and scaffolding."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PLUGIN_ROOT / "scaffold"))

import init_workspace  # noqa: E402


class TestPluginManifests(unittest.TestCase):
    def _load_json(self, rel_path: str) -> dict:
        path = PLUGIN_ROOT / rel_path
        self.assertTrue(path.exists(), f"Missing manifest: {rel_path}")
        return json.loads(path.read_text(encoding="utf-8"))

    def test_manifests_stay_in_sync(self) -> None:
        antigravity = self._load_json("plugin.json")
        claude = self._load_json(".claude-plugin/plugin.json")
        codex = self._load_json(".codex-plugin/plugin.json")
        marketplace = self._load_json(".claude-plugin/marketplace.json")

        for field in ("name", "version", "description"):
            self.assertEqual(antigravity[field], claude[field], f"Mismatch on {field}: antigravity vs claude")
            self.assertEqual(antigravity[field], codex[field], f"Mismatch on {field}: antigravity vs codex")

        self.assertEqual(antigravity["displayName"], claude["displayName"])
        codex_interface = codex["extensions"]["com.openai"]["interface"]
        self.assertEqual(antigravity["displayName"], codex_interface["displayName"])
        self.assertLessEqual(
            len(codex_interface["shortDescription"]),
            30,
            "Codex shortDescription must be <= 30 characters",
        )
        self.assertEqual(codex["skills"], "./skills/")

        plugin_entries = marketplace.get("plugins", [])
        self.assertTrue(plugin_entries, "marketplace.json must list at least one plugin")
        self.assertEqual(plugin_entries[0]["name"], antigravity["name"])
        self.assertEqual(plugin_entries[0]["description"], antigravity["description"])
        self.assertEqual(plugin_entries[0]["source"], "./")

    def test_skills_have_valid_frontmatter(self) -> None:
        expected_skills = {
            "resume-init",
            "resume-ingest",
            "resume-tailor",
            "reader-persona-tester",
        }
        skills_dir = PLUGIN_ROOT / "skills"
        found_skills = {p.name for p in skills_dir.iterdir() if p.is_dir()}
        self.assertEqual(found_skills, expected_skills)

        for skill_name in expected_skills:
            skill_md = skills_dir / skill_name / "SKILL.md"
            self.assertTrue(skill_md.exists(), f"Missing {skill_md}")
            text = skill_md.read_text(encoding="utf-8")
            self.assertTrue(text.startswith("---\n"), f"{skill_md} missing YAML frontmatter")
            self.assertIn(f"name: {skill_name}", text)
            self.assertIn("description:", text)

    def test_scaffold_creates_workspace_rules(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            target = Path(tmpdir)
            created, skipped = init_workspace.scaffold_workspace(
                target, preferred_format="markdown"
            )
            self.assertEqual(skipped, [])
            self.assertIn("resume-config.json", created)
            self.assertIn("AGENTS.md", created)
            self.assertIn("CLAUDE.md", created)

            self.assertEqual(
                (target / "AGENTS.md").read_text(encoding="utf-8"),
                (PLUGIN_ROOT / "rules" / "AGENTS.md").read_text(encoding="utf-8"),
            )
            self.assertEqual(
                (target / "CLAUDE.md").read_text(encoding="utf-8").strip(),
                "@AGENTS.md",
            )


if __name__ == "__main__":
    unittest.main()
