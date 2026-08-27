import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

from problem_package import PackageError, load_manifest


class ManifestTests(unittest.TestCase):
    def test_loads_valid_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "manifest.json").write_text(json.dumps({
                "slug": "range-sum",
                "time_limit_ms": 2000,
                "memory_limit_mb": 128,
                "reference_solution": "solutions/solution.cpp",
                "validator": "judging/validator.cpp",
                "generator": "judging/generator.cpp",
                "checker": "tokens",
                "tests_dir": "tests"
            }), encoding="utf-8")

            manifest = load_manifest(root)

            self.assertEqual(manifest.slug, "range-sum")
            self.assertEqual(manifest.time_limit_ms, 2000)
            self.assertEqual(manifest.checker, "tokens")

    def test_rejects_path_escape(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "manifest.json").write_text(json.dumps({
                "slug": "bad",
                "time_limit_ms": 2000,
                "memory_limit_mb": 128,
                "reference_solution": "../solution.cpp",
                "validator": "judging/validator.cpp",
                "generator": "judging/generator.cpp",
                "checker": "tokens",
                "tests_dir": "tests"
            }), encoding="utf-8")

            with self.assertRaises(PackageError):
                load_manifest(root)

    def test_rejects_slug_that_can_escape_output_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "manifest.json").write_text(json.dumps({
                "slug": "../bad",
                "time_limit_ms": 2000,
                "memory_limit_mb": 128,
                "reference_solution": "solutions/solution.cpp",
                "validator": "judging/validator.cpp",
                "generator": "judging/generator.cpp",
                "checker": "tokens",
                "tests_dir": "tests"
            }), encoding="utf-8")

            with self.assertRaisesRegex(PackageError, "slug"):
                load_manifest(root)


if __name__ == "__main__":
    unittest.main()
