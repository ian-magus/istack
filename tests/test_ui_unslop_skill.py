"""Static packaging/contract checks for the ui-unslop skill."""

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class UiUnslopSkillPackaging(unittest.TestCase):
    def test_skill_frontmatter_policy_and_rules(self):
        root = ROOT / "skills" / "ui-unslop"
        text = (root / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("\nname: ui-unslop\n", text)
        self.assertIn("disable-model-invocation: true", text)
        self.assertIn(
            "allow_implicit_invocation: false",
            (root / "agents" / "openai.yaml").read_text(encoding="utf-8"),
        )
        lower = text.lower()
        for rule in (
            "no colored left borders",
            "delete extra text",
            "never nest modals",
            "write plain copy",
            "critique it, then delete more",
            "badges are for exceptions",
            "no layout shift",
            "make the full row clickable",
            "study real apps",
            "use one skeleton",
        ):
            self.assertIn(rule, lower)

    def test_all_entry_points_route_ui_unslop(self):
        for rel in (
            "README.md",
            "skills/istack/SKILL.md",
            "skills/poteto-help/SKILL.md",
            "skills/poteto-mode/SKILL.md",
            "skills/poteto-help/references/recipes.md",
        ):
            with self.subTest(file=rel):
                self.assertIn("ui-unslop", (ROOT / rel).read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
