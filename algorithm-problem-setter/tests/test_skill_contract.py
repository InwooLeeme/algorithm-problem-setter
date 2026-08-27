import unittest
from pathlib import Path


REFERENCES = Path(__file__).resolve().parents[1] / "references"
SKILL = Path(__file__).resolve().parents[1] / "SKILL.md"


class SkillContractTests(unittest.TestCase):
    def test_skill_frontmatter_declares_name_and_description(self):
        text = SKILL.read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\nname: algorithm-problem-setter\n"))
        self.assertIn("description:", text)

    def test_skill_names_all_approval_gates(self):
        text = SKILL.read_text(encoding="utf-8")
        for gate in ("Problem design", "Statement", "Solutions", "Judging plan", "Package"):
            with self.subTest(gate=gate):
                self.assertIn(gate, text)

    def test_skill_describes_separate_package_outputs(self):
        text = SKILL.read_text(encoding="utf-8")
        for required_text in (
            "scripts/problem_package.py",
            "--output-dir",
            "<slug>-problem.md",
            "<slug>-tests.zip",
        ):
            with self.subTest(required_text=required_text):
                self.assertIn(required_text, text)

    def test_required_reference_documents_exist(self):
        for name in (
            "statement-rules.md",
            "code-rules.md",
            "judging-rules.md",
            "package-layout.md",
        ):
            with self.subTest(name=name):
                self.assertTrue((REFERENCES / name).is_file())

    def test_statement_rules_preserve_latex_policy(self):
        text = (REFERENCES / "statement-rules.md").read_text(encoding="utf-8")
        self.assertIn("three independent `latex` code blocks", text)
        self.assertIn("Do not use Writing Blocks", text)
        self.assertIn(r"Do not use `\texttt` or `\textbf`.", text)

    def test_judging_rules_preserve_coverage_authority_policy(self):
        text = (REFERENCES / "judging-rules.md").read_text(encoding="utf-8")
        self.assertIn("at least 20 deterministic `.in/.out` pairs", text)
        self.assertIn("compiled reference solution", text)
        self.assertIn("Re-run the reference solution and compare tokens before final output", text)

    def test_package_layout_preserves_public_artifact_policy(self):
        text = (REFERENCES / "package-layout.md").read_text(encoding="utf-8")
        self.assertIn("Copy `statement/problem.md` byte-for-byte to `<slug>-problem.md`", text)
        self.assertIn("only .in/.out", text)
        self.assertIn("matching .in/.out pairs", text)
        self.assertIn("Exclude solution, judging, manifest, and README", text)

    def test_package_layout_requires_matching_input_output_pairs(self):
        text = (REFERENCES / "package-layout.md").read_text(encoding="utf-8")
        self.assertIn("matching .in/.out pairs", text)


if __name__ == "__main__":
    unittest.main()
