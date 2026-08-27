import unittest
from pathlib import Path


REFERENCES = Path(__file__).resolve().parents[1] / "references"


class SkillContractTests(unittest.TestCase):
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
        self.assertIn(r"\texttt", text)
        self.assertIn(r"\textbf", text)

    def test_judging_rules_preserve_coverage_authority_policy(self):
        text = (REFERENCES / "judging-rules.md").read_text(encoding="utf-8")
        self.assertIn("20", text)
        self.assertIn("reference solution", text)

    def test_package_layout_preserves_public_artifact_policy(self):
        text = (REFERENCES / "package-layout.md").read_text(encoding="utf-8")
        self.assertIn("<slug>-problem.md", text)
        self.assertIn("<slug>-tests.zip", text)
        self.assertIn("only .in/.out", text)


if __name__ == "__main__":
    unittest.main()
