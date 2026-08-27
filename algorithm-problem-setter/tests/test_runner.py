import sys
import unittest
from unittest.mock import patch
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

import runner
from runner import run_process


class RunnerTests(unittest.TestCase):
    def test_darwin_skips_memory_preexec_hook(self):
        completed = runner.subprocess.CompletedProcess([], 0, b"", b"")
        with patch.object(runner.sys, "platform", "darwin"), patch.object(
            runner.subprocess, "run", return_value=completed
        ) as run:
            runner.run_process([], b"", 1.0, Path.cwd(), 256)

        self.assertIsNone(run.call_args.kwargs["preexec_fn"])

    def test_memory_limit_failure_propagates(self):
        with patch.object(runner.resource, "setrlimit", side_effect=ValueError("limit failed")):
            with self.assertRaises(ValueError):
                runner._limit_memory(256)()

    def test_captures_stdout(self):
        result = run_process(
            [sys.executable, "-c", "print(input()[::-1])"],
            b"abc\n", 1.0, Path.cwd(), 256
        )

        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, b"cba\n")
        self.assertFalse(result.timed_out)

    def test_reports_timeout(self):
        result = run_process(
            [sys.executable, "-c", "import time; time.sleep(2)"],
            b"", 0.05, Path.cwd(), 256
        )

        self.assertTrue(result.timed_out)


if __name__ == "__main__":
    unittest.main()
