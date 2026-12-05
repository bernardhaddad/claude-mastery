"""Exercise the PostToolUse lint hook with an isolated PATH."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOK = Path(__file__).resolve().with_name("lint_after_edit.py")
RUFF_ERROR = "F401 imported but unused"


class LintAfterEditTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.bin_dir = self.root / "bin"
        self.bin_dir.mkdir()
        self.calls = self.root / "ruff-calls"

    def install_ruff(self, *, report_error=False):
        # Invoke the stub through an absolute interpreter with no host tools on PATH.
        ruff = self.bin_dir / "ruff"
        script = '#!/bin/sh\nprintf "%s\\n" "$1" >> ruff-calls\n'
        if report_error:
            script += (
                'if [ "$1" = check ]; then\n'
                f"    printf '%s\\n' '{RUFF_ERROR}'\n"
                "    exit 1\n"
                "fi\n"
            )
        ruff.write_text(script + "exit 0\n", encoding="utf-8")
        ruff.chmod(0o755)

    def run_hook(self, payload):
        return subprocess.run(
            [sys.executable, str(HOOK)],
            input=payload,
            cwd=self.root,
            env={**os.environ, "PATH": str(self.bin_dir)},
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )

    def run_for_file(self, name, content):
        path = self.root / name
        path.write_text(content, encoding="utf-8")
        return self.run_hook(json.dumps({"tool_input": {"file_path": str(path)}}))

    def assert_silent_success(self, result):
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "")
        self.assertEqual(result.stderr, "")

    def test_clean_python_runs_both_ruff_checks_and_exits_silently(self):
        self.install_ruff()
        self.assert_silent_success(self.run_for_file("clean.py", "print('hello')\n"))
        self.assertEqual(
            self.calls.read_text(encoding="utf-8").splitlines(), ["check", "format"]
        )

    def test_ruff_error_is_reported_to_claude(self):
        self.install_ruff(report_error=True)
        result = self.run_for_file("bad.py", "import os\n")
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertEqual(result.stdout, "")
        self.assertIn(RUFF_ERROR, result.stderr)

    def test_unsupported_file_type_does_not_call_ruff(self):
        self.install_ruff()
        self.assert_silent_success(self.run_for_file("notes.txt", "hello\n"))
        self.assertFalse(self.calls.exists())

    def test_malformed_payload_exits_silently(self):
        self.assert_silent_success(self.run_hook("{"))

    def test_missing_ruff_exits_silently(self):
        self.assert_silent_success(self.run_for_file("bad.py", "import os\n"))


if __name__ == "__main__":
    unittest.main()
