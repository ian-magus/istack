"""Static packaging/contract checks, not a claim of model compliance."""

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DESIGN_SKILLS = (
    "design-round", "design-tradeoff", "design-copy", "design-motion",
    "design-from-sketch", "design-mockups",
)


class DesignSkillPackaging(unittest.TestCase):
    def test_each_skill_is_explicit_and_standalone(self):
        for name in DESIGN_SKILLS:
            with self.subTest(skill=name):
                root = ROOT / "skills" / name
                text = (root / "SKILL.md").read_text()
                self.assertIn(f"\nname: {name}\n", text)
                self.assertIn("disable-model-invocation: true", text)
                self.assertIn("allow_implicit_invocation: false",
                              (root / "agents/openai.yaml").read_text())
                self.assertTrue((root / "references/provenance.md").is_file())
                lower = text.lower()
                for term in ("fictional", "refine", "rethink", "implementation", "server", "install"):
                    self.assertIn(term, lower)
                self.assertRegex(lower, r"at most two (?:design-changing )?questions")

    def test_all_entry_points_route_every_design_skill(self):
        for rel in ("README.md", "skills/istack/SKILL.md",
                    "skills/poteto-help/SKILL.md", "skills/poteto-mode/SKILL.md",
                    "skills/poteto-help/references/recipes.md"):
            with self.subTest(file=rel):
                text = (ROOT / rel).read_text()
                for name in DESIGN_SKILLS:
                    self.assertIn(name, text)

    def test_feedback_and_handoff_contract(self):
        text = (ROOT / "skills/design-round/SKILL.md").read_text().lower()
        for term in ("three numbered concepts", "same realistic fictional data",
                     "wait for", "maybe", "reject", "mix", "five bullets", "exclusions",
                     "acceptance criteria", "selection does not authorize implementation"):
            self.assertIn(term, text)

    def test_offline_mockup_constraints(self):
        text = (ROOT / "skills/design-mockups/SKILL.md").read_text().lower()
        for term in ("one self-contained html file", "inline css", "system fonts",
                     "same scale", "no scripts", "remote assets", "absolute path",
                     "not visually rendered"):
            self.assertIn(term, text)

    def test_readme_count_matches_actual_skills(self):
        actual = len(list((ROOT / "skills").glob("*/SKILL.md")))
        readme = (ROOT / "README.md").read_text()
        match = re.search(r"\*\*(\d+) skills\*\* under", readme)
        if match is None:
            self.fail("README must declare the skill count")
        else:
            self.assertEqual(int(match.group(1)), actual)

    def test_plugin_version_parity(self):
        paths = ("plugin.json", ".claude-plugin/plugin.json", ".cursor-plugin/plugin.json")
        versions = {json.loads((ROOT / p).read_text())["version"] for p in paths}
        self.assertEqual(len(versions), 1)


if __name__ == "__main__":
    unittest.main()
