"""Deterministic process execution helpers."""

from dataclasses import dataclass
import os
import subprocess
import sys
from pathlib import Path

if os.name == "posix":
    import resource

MEMORY_LIMIT_ENFORCED = os.name == "posix" and sys.platform != "darwin"


@dataclass(frozen=True)
class ProcessResult:
    returncode: int | None
    stdout: bytes
    stderr: bytes
    timed_out: bool


def _limit_memory(memory_limit_mb: int):
    limit = memory_limit_mb * 1024 * 1024

    def limit_memory() -> None:
        resource.setrlimit(resource.RLIMIT_AS, (limit, limit))

    return limit_memory


def run_process(
    command: list[str],
    input_bytes: bytes,
    timeout_sec: float,
    cwd: Path,
    memory_limit_mb: int,
) -> ProcessResult:
    kwargs = {
        "input": input_bytes,
        "stdout": subprocess.PIPE,
        "stderr": subprocess.PIPE,
        "cwd": cwd,
        "timeout": timeout_sec,
        "check": False,
    }

    kwargs["preexec_fn"] = (
        _limit_memory(memory_limit_mb) if MEMORY_LIMIT_ENFORCED else None
    )

    try:
        completed = subprocess.run(command, **kwargs)
    except subprocess.TimeoutExpired as error:
        return ProcessResult(
            returncode=None,
            stdout=error.stdout or b"",
            stderr=error.stderr or b"",
            timed_out=True,
        )

    return ProcessResult(
        returncode=completed.returncode,
        stdout=completed.stdout,
        stderr=completed.stderr,
        timed_out=False,
    )
