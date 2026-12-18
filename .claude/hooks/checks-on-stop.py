"""Stop hook: Claude cannot end a turn with broken code under web/.

When Claude is about to finish, this looks at what changed under web/ (tracked
edits, deletions and new files). If no TypeScript changed, it does nothing.
Otherwise it runs the type check, which also catches imports of a deleted
module, and the tests that import the changed files that still exist:

    npx tsc --noEmit
    npx vitest related --run <changed files>

If either fails, the turn is blocked (exit 2) and the failure goes back to
Claude to fix. To stop a loop, a second failure in a row does not block again:
it reaches the founder as a warning instead.

A hash of the passing state is cached in .claude/.checks-passed (gitignored),
so a turn that changed nothing since the last green run costs nothing.

This is the fast gate. The full suite (npm test), lint and CI still run before
merge.
"""

import hashlib
import json
import os
import subprocess
import sys

ROOT = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
WEB = os.path.join(ROOT, "web")
CACHE = os.path.join(ROOT, ".claude", ".checks-passed")
CODE = (".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs")


def git(*args):
    out = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    return out.stdout


def exists(f):
    return os.path.exists(os.path.join(ROOT, f))


def changed_files():
    # Deleted files stay in the list on purpose: deleting a module that still
    # has importers breaks the build, and a turn that only deletes must still
    # be checked. Callers split existing from deleted where it matters.
    tracked = git("diff", "--name-only", "HEAD").splitlines()
    untracked = git("ls-files", "--others", "--exclude-standard").splitlines()
    files = [
        f for f in tracked + untracked
        if f.startswith("web/") and f.endswith(CODE) and "node_modules" not in f
    ]
    return sorted(set(files))


def fingerprint(files):
    h = hashlib.sha256()
    for f in files:
        h.update(f.encode())
        if exists(f):
            with open(os.path.join(ROOT, f), "rb") as fh:
                h.update(fh.read())
        else:
            h.update(b"\0deleted")
    return h.hexdigest()


def run(cmd):
    p = subprocess.run(cmd, cwd=WEB, shell=True, capture_output=True, text=True, timeout=420)
    tail = "\n".join((p.stdout + p.stderr).strip().splitlines()[-30:])
    return p.returncode == 0, tail


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        data = {}
    files = changed_files()
    if not files:
        return 0
    stamp = fingerprint(files)
    if os.path.exists(CACHE) and open(CACHE).read().strip() == stamp:
        return 0

    failures = []
    # The type check is what catches a deleted module's broken importers.
    ok, tail = run("npx tsc --noEmit")
    if not ok:
        failures.append("Type check failed (npx tsc --noEmit):\n" + tail)
    # vitest can only trace importers of files that still exist.
    present = [f[len("web/"):] for f in files if exists(f)]
    if present:
        ok, tail = run("npx vitest related --run --passWithNoTests " + " ".join(present))
        if not ok:
            failures.append("Tests failed (npx vitest related):\n" + tail)

    if not failures:
        with open(CACHE, "w") as fh:
            fh.write(stamp)
        return 0

    report = "\n\n".join(failures)
    if data.get("stop_hook_active"):
        # Already blocked once this turn: warn the founder instead of looping.
        print(json.dumps({"systemMessage": "Checks still failing after a retry. Do not merge.\n" + report[:1500]}))
        return 0
    sys.stderr.write("Checks failed on the changed web/ files. Fix them before finishing.\n\n" + report + "\n")
    return 2


if __name__ == "__main__":
    sys.exit(main())
