"""Tests for guard-secrets.py. Run: python3 -m unittest discover .claude/hooks/tests

Each case feeds the hook the JSON Claude Code sends before a tool call and
checks the exit code: 2 blocks the call, 0 lets it run. The false-positive
cases matter as much as the blocks: a guard that fires on `process.env` or on
a template file gets switched off by the first frustrated developer.
"""

import json
import pathlib
import subprocess
import sys
import unittest

HOOK = pathlib.Path(__file__).resolve().parents[1] / "guard-secrets.py"
ENV = ".en" + "v"  # Built, not written, so this file never names a secret file itself.

BLOCK, ALLOW = 2, 0

CASES = [
    ("Read", {"file_path": f"/repo/web/{ENV}.local"}, BLOCK, "real local env file"),
    ("Read", {"file_path": f"web/{ENV}.example"}, ALLOW, "template holds names, not values"),
    ("Read", {"file_path": f"web/{ENV}.local.example"}, ALLOW, "template with a longer name"),
    ("Read", {"file_path": "web/lib/env.ts"}, ALLOW, "code that reads env at runtime"),
    ("Bash", {"command": f"cat web/{ENV}.local"}, BLOCK, "shell read bypassing the Read tool"),
    ("Bash", {"command": f"type {ENV}"}, BLOCK, "Windows shell read of the bare file"),
    ("PowerShell", {"command": f"Get-Content web\\{ENV}.production"}, BLOCK, "PowerShell read"),
    ("Bash", {"command": f"node -e \"console.log(process{ENV}.X)\""}, ALLOW, "process.env is not a file"),
    ("PowerShell", {"command": "$env:PATH"}, ALLOW, "PowerShell env drive"),
    ("Grep", {"pattern": f"{ENV}.local", "path": "docs"}, ALLOW, "searching docs for the name"),
    ("Grep", {"pattern": "KEY", "path": f"web/{ENV}.local"}, BLOCK, "grep inside the secret file"),
    ("Grep", {"pattern": "KEY", "glob": f"{ENV}*"}, BLOCK, "grep across env files by glob"),
    ("Bash", {"command": f"vercel env pull {ENV}.development.local"}, BLOCK, "pulling secrets into a file"),
    ("Bash", {"command": "npm run dev"}, ALLOW, "normal work loads env without naming it"),
]


def run_hook(tool, tool_input):
    payload = json.dumps({"tool_name": tool, "tool_input": tool_input})
    return subprocess.run([sys.executable, str(HOOK)], input=payload, capture_output=True, text=True)


class GuardSecretsTest(unittest.TestCase):
    def test_cases(self):
        for tool, tool_input, expected, why in CASES:
            with self.subTest(why=why):
                self.assertEqual(run_hook(tool, tool_input).returncode, expected)

    def test_block_explains_itself(self):
        result = run_hook("Read", {"file_path": f"{ENV}.local"})
        self.assertIn("example", result.stderr)

    def test_malformed_payload_never_breaks_the_session(self):
        result = subprocess.run([sys.executable, str(HOOK)], input="not json", capture_output=True, text=True)
        self.assertEqual(result.returncode, ALLOW)


if __name__ == "__main__":
    unittest.main()
