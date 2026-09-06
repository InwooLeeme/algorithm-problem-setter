import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[2]


class RepositoryHygieneTests(unittest.TestCase):
    def test_stale_handoff_document_is_not_published(self):
        self.assertFalse(
            (REPOSITORY_ROOT / "HANDOFF.md").exists(),
            "HANDOFF.md was for an in-progress implementation state and should not be published",
        )

    def test_github_actions_runs_full_unit_test_suite(self):
        workflow = REPOSITORY_ROOT / ".github" / "workflows" / "test.yml"

        self.assertTrue(workflow.is_file(), "GitHub Actions test workflow should exist")
        text = workflow.read_text(encoding="utf-8")
        self.assertIn("python3 -m unittest discover -s algorithm-problem-setter/tests -v", text)


if __name__ == "__main__":
    unittest.main()
