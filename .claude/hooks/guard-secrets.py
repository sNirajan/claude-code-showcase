"""PreToolUse hook: keep real secret files out of Claude's context.

web/.env.local holds live Supabase, Sanity and Google keys, and a local dev
server talks to the production database. Claude never needs those values to do
its job: code reads them at runtime through process.env.

Blocks any tool call that names a real env file (.env, .env.local,
.env.production, .env.development.local, ...) in a Read, Grep, Edit, Write,
Bash or PowerShell call. Templates (.env.example, .env.local.example) stay
readable, because they hold variable names, not values.

Limits, stated honestly: this stops direct reads. It cannot stop a program
that loads the env itself and then prints a value, so scripts must never log
secrets (npm run social:check reports set/unset without printing values).

Exit 2 blocks the call; stderr is shown to Claude as the reason.
"""

import json
import re
import sys

SECRET_FILE = re.compile(
    r"(?<![\w.-])\.env(\.(local|development|production|test|staging|preview)(\.local)?)?(?![\w.-])",
    re.IGNORECASE,
)


def fields(tool_input):
    # Every string that names what the tool would open or run. Grep's
    # `pattern` is left out: it is text to search for, not a file to read.
    for key in ("file_path", "path", "glob", "command", "notebook_path"):
        value = tool_input.get(key)
        if isinstance(value, str):
            yield value


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        return 0  # Never break the session on a malformed payload.
    tool_input = data.get("tool_input") or {}
    for value in fields(tool_input):
        match = SECRET_FILE.search(value)
        if match:
            sys.stderr.write(
                f"Blocked: '{match.group(0)}' is a real secrets file, kept out of "
                "Claude's context on purpose (see .claude/hooks/guard-secrets.py). "
                "Use the matching .env.example for variable names, or ask the "
                "founder to check a value themselves.\n"
            )
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
