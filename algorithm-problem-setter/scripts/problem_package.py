from __future__ import annotations

import argparse
import json
import re
import subprocess
import tempfile
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import NoReturn

from runner import MEMORY_LIMIT_ENFORCED, run_process


class PackageError(RuntimeError):
    pass


class _ArgumentParser(argparse.ArgumentParser):
    def error(self, message: str) -> NoReturn:
        raise PackageError(message)


@dataclass(frozen=True)
class Manifest:
    slug: str
    time_limit_ms: int
    memory_limit_mb: int
    reference_solution: Path
    validator: Path
    generator: Path
    checker: str
    tests_dir: Path


@dataclass(frozen=True)
class VerificationReport:
    ok: bool
    test_count: int
    regenerated_outputs: int
    memory_limit_enforced: bool


@dataclass(frozen=True)
class BuildResult:
    report: VerificationReport
    statement_path: Path
    tests_zip_path: Path


def _relative_path(value: object, field: str) -> Path:
    if not isinstance(value, str) or not value:
        raise PackageError(f"{field} must be a non-empty string")
    path = Path(value)
    if path.is_absolute() or ".." in path.parts:
        raise PackageError(f"{field} must stay inside the problem root")
    return path


def load_manifest(root: Path) -> Manifest:
    path = root / "manifest.json"
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise PackageError(f"cannot read manifest: {exc}") from exc

    required = {
        "slug", "time_limit_ms", "memory_limit_mb", "reference_solution",
        "validator", "generator", "checker", "tests_dir"
    }
    missing = sorted(required - raw.keys())
    if missing:
        raise PackageError(f"missing manifest keys: {', '.join(missing)}")
    if not isinstance(raw["slug"], str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", raw["slug"]):
        raise PackageError("slug must contain lowercase letters, digits, and single hyphens")
    if not isinstance(raw["time_limit_ms"], int) or raw["time_limit_ms"] < 1:
        raise PackageError("time_limit_ms must be a positive integer")
    if not isinstance(raw["memory_limit_mb"], int) or raw["memory_limit_mb"] < 1:
        raise PackageError("memory_limit_mb must be a positive integer")
    if raw["checker"] != "tokens":
        raise PackageError("version 1 supports only the tokens checker")

    return Manifest(
        slug=raw["slug"],
        time_limit_ms=raw["time_limit_ms"],
        memory_limit_mb=raw["memory_limit_mb"],
        reference_solution=_relative_path(raw["reference_solution"], "reference_solution"),
        validator=_relative_path(raw["validator"], "validator"),
        generator=_relative_path(raw["generator"], "generator"),
        checker=raw["checker"],
        tests_dir=_relative_path(raw["tests_dir"], "tests_dir"),
    )


def _compile(source: Path, output: Path) -> None:
    completed = subprocess.run(
        ["g++", "-std=c++17", "-O2", "-pipe", str(source), "-o", str(output)],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    if completed.returncode != 0:
        stderr = completed.stderr.decode("utf-8", errors="replace")
        raise PackageError(f"failed to compile {source}: {stderr}")


def _tokens(data: bytes) -> list[bytes]:
    return data.split()


def _ensure_within_root(path: Path, root: Path, label: str) -> None:
    if not path.resolve().is_relative_to(root):
        raise PackageError(f"{label} escapes problem root: {path}")


def _required_file(path: Path, label: str, root: Path) -> None:
    _ensure_within_root(path, root, label)
    if not path.is_file():
        raise PackageError(f"missing required {label}: {path}")


def _test_pairs(tests_dir: Path, root: Path) -> list[tuple[Path, Path]]:
    inputs = sorted(tests_dir.glob("*.in"))
    if len(inputs) < 20:
        raise PackageError(f"expected at least 20 input files in {tests_dir}")
    outputs = {path.stem: path for path in tests_dir.glob("*.out")}
    input_stems = {path.stem for path in inputs}
    if input_stems != set(outputs):
        raise PackageError("input and output test stems must match exactly")
    pairs = [(input_path, outputs[input_path.stem]) for input_path in inputs]
    for input_path, output_path in pairs:
        _ensure_within_root(input_path, root, "test input")
        _ensure_within_root(output_path, root, "test output")
    return pairs


def verify_problem(root: Path, manifest: Manifest | None = None) -> VerificationReport:
    root = root.resolve()
    if manifest is None:
        manifest = load_manifest(root)
    statement = root / "statement" / "problem.md"
    readme = root / "README.txt"
    solution = root / manifest.reference_solution
    validator = root / manifest.validator
    generator = root / manifest.generator
    generator_script = root / "judging" / "generator-script.txt"
    for path, label in (
        (statement, "statement"),
        (readme, "README"),
        (solution, "reference solution"),
        (validator, "validator"),
        (generator, "generator"),
        (generator_script, "generator script"),
    ):
        _required_file(path, label, root)

    tests_dir = root / manifest.tests_dir
    _ensure_within_root(tests_dir, root, "tests_dir")
    if not tests_dir.is_dir():
        raise PackageError(f"missing tests directory: {tests_dir}")
    pairs = _test_pairs(tests_dir, root)
    timeout_sec = manifest.time_limit_ms / 1000

    with tempfile.TemporaryDirectory() as tmp:
        build_dir = Path(tmp)
        solution_binary = build_dir / "solution"
        validator_binary = build_dir / "validator"
        generator_binary = build_dir / "generator"
        _compile(solution, solution_binary)
        _compile(validator, validator_binary)
        _compile(generator, generator_binary)

        for input_path, output_path in pairs:
            input_data = input_path.read_bytes()
            validation = run_process(
                [str(validator_binary)], input_data, timeout_sec, root, manifest.memory_limit_mb
            )
            if validation.timed_out:
                raise PackageError(f"validator timed out on {input_path.name}")
            if validation.returncode != 0:
                raise PackageError(f"validator rejected {input_path.name}")

            result = run_process(
                [str(solution_binary)], input_data, timeout_sec, root, manifest.memory_limit_mb
            )
            if result.timed_out:
                raise PackageError(f"reference solution timed out on {input_path.name}")
            if result.returncode != 0:
                raise PackageError(f"reference solution failed for {input_path.name}")
            if _tokens(result.stdout) != _tokens(output_path.read_bytes()):
                raise PackageError(f"reference output differs from {output_path.name}")
            output_path.write_bytes(result.stdout)

    return VerificationReport(True, len(pairs), len(pairs), MEMORY_LIMIT_ENFORCED)


def build_outputs(root: Path, output_dir: Path) -> BuildResult:
    root = root.resolve()
    manifest = load_manifest(root)
    report = verify_problem(root, manifest=manifest)
    output_dir.mkdir(parents=True, exist_ok=True)
    statement_path = output_dir / f"{manifest.slug}-problem.md"
    tests_zip_path = output_dir / f"{manifest.slug}-tests.zip"
    statement_path.write_bytes((root / "statement" / "problem.md").read_bytes())
    with zipfile.ZipFile(tests_zip_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for input_path, output_path in _test_pairs(root / manifest.tests_dir, root):
            archive.write(input_path, input_path.name)
            archive.write(output_path, output_path.name)
    return BuildResult(report, statement_path, tests_zip_path)


def main() -> int:
    try:
        parser = _ArgumentParser()
        parser.add_argument("problem_root", type=Path)
        parser.add_argument("--output-dir", type=Path)
        args = parser.parse_args()
        if args.output_dir is None:
            report = verify_problem(args.problem_root)
            statement = tests_zip = None
        else:
            result = build_outputs(args.problem_root, args.output_dir)
            report = result.report
            statement = str(result.statement_path)
            tests_zip = str(result.tests_zip_path)
        print(json.dumps({
            "ok": report.ok,
            "test_count": report.test_count,
            "regenerated_outputs": report.regenerated_outputs,
            "memory_limit_enforced": report.memory_limit_enforced,
            "statement": statement,
            "tests_zip": tests_zip,
        }, ensure_ascii=False))
        return 0
    except (PackageError, OSError, subprocess.SubprocessError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
