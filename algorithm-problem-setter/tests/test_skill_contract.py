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
        self.assertIn("three independent `latex` code blocks", text)
        self.assertIn("Do not use Writing Blocks", text)
        self.assertIn(r"\texttt", text)
        self.assertIn(r"\textbf", text)

    def test_judging_rules_preserve_coverage_authority_policy(self):
        text = (REFERENCES / "judging-rules.md").read_text(encoding="utf-8")
        self.assertIn("at least 20 deterministic `.in/.out` pairs", text)
        self.assertIn("compiled reference solution", text)
        self.assertIn("Re-run the reference solution and compare tokens before final output", text)

    def test_package_layout_preserves_public_artifact_policy(self):
        text = (REFERENCES / "package-layout.md").read_text(encoding="utf-8")
        self.assertIn("Copy `statement/problem.md` byte-for-byte to `<slug>-problem.md`", text)
        self.assertIn("The root of `<slug>-tests.zip` contains only matching .in/.out pairs", text)
        self.assertIn("Exclude solution, judging, manifest, and README", text)

    def test_package_layout_requires_matching_input_output_pairs(self):
        text = (REFERENCES / "package-layout.md").read_text(encoding="utf-8")
        self.assertIn("matching .in/.out pairs", text)


if __name__ == "__main__":
    unittest.main()
