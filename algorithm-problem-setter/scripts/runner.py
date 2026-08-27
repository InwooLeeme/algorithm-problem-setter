"""Deterministic process execution helpers."""

from dataclasses import dataclass
import os
import subprocess
from pathlib import Path


@dataclass(frozen=True)
class ProcessResult:
    returncode: int | None
    stdout: bytes
    stderr: bytes
    timed_out: bool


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

    if os.name == "posix":
        import resource

        memory_limit_bytes = memory_limit_mb * 1024 * 1024

        def limit_memory() -> None:
            try:
                resource.setrlimit(
                    resource.RLIMIT_AS,
                    (memory_limit_bytes, memory_limit_bytes),
                )
            except ValueError:
                # macOS can reject this in a forked interpreter whose current
                # address space already exceeds the requested limit.
                pass

        kwargs["preexec_fn"] = limit_memory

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
