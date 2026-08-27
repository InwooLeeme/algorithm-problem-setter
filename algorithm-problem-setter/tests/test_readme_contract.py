import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
README_PATH = REPOSITORY_ROOT / "README.md"


class ReadmeContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readme = README_PATH.read_text(encoding="utf-8") if README_PATH.is_file() else ""

    def test_root_readme_exists(self):
        self.assertTrue(README_PATH.is_file(), "저장소 루트에 README.md가 있어야 합니다")

    def test_readme_documents_installation_and_usage(self):
        for required_text in (
            "# Algorithm Problem Setter",
            "## 설치",
            "## 사용법",
            "$algorithm-problem-setter",
            "한 번",
        ):
            with self.subTest(required_text=required_text):
                self.assertIn(required_text, self.readme)

    def test_readme_documents_outputs_and_packaging(self):
        for required_text in (
            "<slug>-problem.md",
            "<slug>-tests.zip",
            "scripts/problem_package.py",
            "--output-dir",
        ):
            with self.subTest(required_text=required_text):
                self.assertIn(required_text, self.readme)

    def test_readme_documents_windows_constraints(self):
        for required_text in ("Windows", "WSL2", "g++", "memory_limit_enforced"):
            with self.subTest(required_text=required_text):
                self.assertIn(required_text, self.readme)


if __name__ == "__main__":
    unittest.main()
