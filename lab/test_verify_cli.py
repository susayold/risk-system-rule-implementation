"""Black-box CLI contract checks; verification must not write any artifacts."""
from pathlib import Path
import os
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]


class VerifyCLI(unittest.TestCase):
    def invoke(self, *args, optimized=False):
        flags = ["-O"] if optimized else []
        env = {k: v for k, v in os.environ.items() if k != "PYTHONOPTIMIZE"}
        return subprocess.run([sys.executable, "-B", *flags, "lab/verify.py", *args],
                              cwd=ROOT, env=env, text=True, capture_output=True)

    def test_distributed_snapshot(self):
        result = self.invoke()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("141 checks", result.stdout)

    def test_optimized_interpreter_fails_closed(self):
        result = self.invoke("--replay", optimized=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("requires assertions", result.stderr)
        self.assertNotIn("Verified", result.stdout)

    def test_unrecognized_mode_is_not_silently_accepted(self):
        result = self.invoke("--repaly")
        self.assertEqual(result.returncode, 2)
        self.assertIn("unrecognized arguments", result.stderr)
        self.assertNotIn("Verified", result.stdout)


if __name__ == "__main__":
    unittest.main()
