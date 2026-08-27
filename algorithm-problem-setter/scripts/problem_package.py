from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path


class PackageError(RuntimeError):
    pass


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
