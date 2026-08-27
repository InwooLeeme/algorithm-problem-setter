import io
import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

SCRIPT_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

import problem_package
from problem_package import PackageError, build_outputs, load_manifest, main, verify_problem


def write_sum_fixture(root: Path, wrong_output: bool = False) -> None:
    for directory in ("statement", "solutions", "judging", "tests"):
        (root / directory).mkdir()
    (root / "manifest.json").write_text(json.dumps({
        "slug": "sum",
        "time_limit_ms": 2000,
        "memory_limit_mb": 128,
        "reference_solution": "solutions/solution.cpp",
        "validator": "judging/validator.cpp",
        "generator": "judging/generator.cpp",
        "checker": "tokens",
        "tests_dir": "tests",
    }), encoding="utf-8")
    (root / "statement" / "problem.md").write_bytes(b"# Sum\n")
    (root / "README.txt").write_text("verified fixture\n", encoding="utf-8")
    (root / "solutions" / "solution.cpp").write_text(
        "#include <iostream>\n"
        "int main() { long long a, b; std::cin >> a >> b; std::cout << a + b << '\\n'; }\n",
        encoding="utf-8",
    )
    (root / "judging" / "validator.cpp").write_text(
        "#include <iostream>\n"
        "#include <string>\n"
        "int main() { long long a, b; std::string extra; "
        "return (std::cin >> a >> b) && !(std::cin >> extra) ? 0 : 1; }\n",
        encoding="utf-8",
    )
    (root / "judging" / "generator.cpp").write_text(
        "#include <iostream>\n"
        "int main() { std::cout << \"1 2\\n\"; }\n",
        encoding="utf-8",
    )
    (root / "judging" / "generator-script.txt").write_text("deterministic\n", encoding="utf-8")
    for index in range(1, 21):
        stem = f"{index:02d}"
        (root / "tests" / f"{stem}.in").write_text(f"{index} {index + 1}\n", encoding="utf-8")
        output = "0\n" if wrong_output and index == 1 else f"{2 * index + 1}\n"
        (root / "tests" / f"{stem}.out").write_text(output, encoding="utf-8")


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


class VerificationTests(unittest.TestCase):
    def test_verifies_all_twenty_test_pairs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_sum_fixture(root)

            report = verify_problem(root)

            self.assertTrue(report.ok)
            self.assertEqual(report.test_count, 20)

    def test_rejects_incorrect_expected_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_sum_fixture(root, wrong_output=True)

            with self.assertRaisesRegex(PackageError, "01.out"):
                verify_problem(root)

    def test_builds_statement_and_tests_zip_without_extra_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "problem"
            output_dir = Path(tmp) / "output"
            root.mkdir()
            write_sum_fixture(root)
            (root / "tests" / "extra-notes.txt").write_text("not a test pair\n", encoding="utf-8")

            result = build_outputs(root, output_dir)

            self.assertTrue(result.report.ok)
            self.assertEqual(result.statement_path.name, "sum-problem.md")
            self.assertEqual(result.tests_zip_path.name, "sum-tests.zip")
            self.assertEqual(
                result.statement_path.read_bytes(),
                (root / "statement" / "problem.md").read_bytes(),
            )
            with zipfile.ZipFile(result.tests_zip_path) as archive:
                names = archive.namelist()
                self.assertEqual(len(names), 40)
                self.assertEqual(
                    set(names),
                    {f"{index:02d}.{extension}" for index in range(1, 21) for extension in ("in", "out")},
                )
                self.assertNotIn("extra-notes.txt", names)

    def test_rejects_compile_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_sum_fixture(root)
            (root / "solutions" / "solution.cpp").write_text(
                "int main( { this is not valid c++\n", encoding="utf-8"
            )

            with self.assertRaisesRegex(PackageError, "compile"):
                verify_problem(root)

    def test_rejects_validator_rejection(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_sum_fixture(root)
            (root / "judging" / "validator.cpp").write_text(
                "int main() { return 1; }\n", encoding="utf-8"
            )

            with self.assertRaisesRegex(PackageError, "validator"):
                verify_problem(root)

    def test_rejects_reference_solution_runtime_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_sum_fixture(root)
            (root / "solutions" / "solution.cpp").write_text(
                "int main() { return 1; }\n", encoding="utf-8"
            )

            with self.assertRaisesRegex(PackageError, "failed"):
                verify_problem(root)

    def test_rejects_reference_solution_timeout(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_sum_fixture(root)
            manifest_path = root / "manifest.json"
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            manifest["time_limit_ms"] = 300
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
            (root / "solutions" / "solution.cpp").write_text(
                "#include <unistd.h>\n"
                "int main() { usleep(600000); return 0; }\n",
                encoding="utf-8",
            )

            with self.assertRaisesRegex(PackageError, "timed out"):
                verify_problem(root)

    def test_rejects_missing_required_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_sum_fixture(root)
            (root / "README.txt").unlink()

            with self.assertRaisesRegex(PackageError, "missing required"):
                verify_problem(root)

    def test_rejects_fewer_than_twenty_test_pairs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_sum_fixture(root)
            (root / "tests" / "20.in").unlink()
            (root / "tests" / "20.out").unlink()

            with self.assertRaisesRegex(PackageError, "at least 20"):
                verify_problem(root)


class CliTests(unittest.TestCase):
    def test_argument_errors_are_stdout_json_with_exit_code_one(self):
        stdout = io.StringIO()
        with patch.object(sys, "argv", ["problem_package"]), redirect_stdout(stdout):
            exit_code = main()

        self.assertEqual(exit_code, 1)
        payload = json.loads(stdout.getvalue())
        self.assertFalse(payload["ok"])
        self.assertIn("problem_root", payload["error"])

    def test_known_operating_errors_are_stdout_json_with_exit_code_one(self):
        for error in (OSError("disk full"), subprocess.SubprocessError("process failed")):
            with self.subTest(error=type(error).__name__):
                stdout = io.StringIO()
                with patch.object(sys, "argv", ["problem_package", "fixture"]), patch.object(
                    problem_package, "verify_problem", side_effect=error
                ), redirect_stdout(stdout):
                    exit_code = main()

                self.assertEqual(exit_code, 1)
                payload = json.loads(stdout.getvalue())
                self.assertFalse(payload["ok"])
                self.assertIn(str(error), payload["error"])

    def test_cli_builds_separate_fixture_outputs(self):
        root = Path(__file__).resolve().parent / "fixtures/sum-problem"
        with tempfile.TemporaryDirectory() as tmp:
            output_dir = Path(tmp) / "output"
            completed = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT_DIR / "problem_package.py"),
                    str(root),
                    "--output-dir",
                    str(output_dir),
                ],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                check=False,
            )
            self.assertEqual(completed.returncode, 0, completed.stderr)
            payload = json.loads(completed.stdout)
            self.assertTrue(payload["ok"])
            statement = Path(payload["statement"])
            tests_zip = Path(payload["tests_zip"])
            self.assertEqual(statement.name, "sum-problem.md")
            self.assertEqual(tests_zip.name, "sum-tests.zip")
            self.assertEqual(
                statement.read_bytes(),
                (root / "statement/problem.md").read_bytes(),
            )
            with zipfile.ZipFile(tests_zip) as archive:
                self.assertEqual(len(archive.namelist()), 40)
                self.assertTrue(all(name.endswith((".in", ".out")) for name in archive.namelist()))


if __name__ == "__main__":
    unittest.main()
