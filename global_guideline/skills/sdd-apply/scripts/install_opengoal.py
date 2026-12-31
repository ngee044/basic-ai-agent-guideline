#!/usr/bin/env python3
"""Install OpenGoal (https://github.com/opellen/opengoal) for Claude Code and Codex; check by default."""

import argparse
from pathlib import Path
import re
import shutil
import subprocess
import sys


PACKAGE = "@opellen/opengoal"
# The SDD templates were written against this version.
VERSION = "1.2.0"
LAYOUT = {
    "claude": {"goal": ".claude/commands/opgl/goal.md",
               "all": (".claude/commands/opgl", ".claude/skills/opengoal-*")},
    "codex": {"goal": ".codex/skills/opgl-goal/SKILL.md",
              "all": (".codex/skills/opgl-*", ".codex/skills/opengoal-*")},
}


def installed_paths(root, tool):
    return sorted(path for pattern in LAYOUT[tool]["all"] for path in root.glob(pattern))


def inspect(root, tool):
    """Return the installed version, "incomplete", or None when nothing is installed."""
    if not installed_paths(root, tool):
        return None
    flow = root / f".{tool}" / "skills" / "opengoal-flow" / "SKILL.md"
    # OpenGoal writes the spec skill last, so an interrupted installation lacks it.
    last = flow.parents[1] / "opengoal-spec" / "SKILL.md"
    if not all(path.is_file() for path in (flow, last, root / LAYOUT[tool]["goal"])):
        return "incomplete"
    match = re.search(r"^\s*generatedBy:\s*[\"']?([^\s\"']+)", flow.read_text(encoding="utf-8"), re.M)
    return match[1] if match else "incomplete"


def find_npx():
    node, npx = shutil.which("node"), shutil.which("npx")
    if not node or not npx:
        raise ValueError("Node.js with npx is required: https://nodejs.org")
    text = subprocess.run([node, "--version"], stdout=subprocess.PIPE, check=True).stdout.decode().strip()
    match = re.match(r"v(\d+)\.(\d+)", text)
    major, minor = (int(match[1]), int(match[2])) if match else (0, 0)
    # Range declared by OpenGoal's @inquirer dependencies.
    if not (major > 23 or minor >= {20: 17, 22: 13, 23: 5}.get(major, sys.maxsize)):
        raise ValueError(f"Node.js 20.17+, 22.13+ or 23.5+ is required; found {text}")
    return npx


def install(root, tools, apply=False, npx=None):
    states = {tool: inspect(root, tool) for tool in tools}
    for tool, state in states.items():
        print(f"{tool}: {state or 'not installed'}")
    missing = [tool for tool, state in states.items() if state is None]
    different = [tool for tool, state in states.items() if state not in (None, VERSION)]
    if missing and not apply:
        print(f"Run again with --apply to install {PACKAGE}@{VERSION} for {', '.join(missing)} in {root}")
    if missing and apply:
        docs = root / "docs"
        had_docs = docs.exists()
        sys.stdout.flush()
        # Closed stdin declines OpenGoal's offer to delete files of an older command prefix.
        result = subprocess.run([npx or find_npx(), "--yes", f"{PACKAGE}@{VERSION}", "init",
                                 "--root", str(root), "--tools", ",".join(missing)],
                                stdin=subprocess.DEVNULL)
        # OpenGoal always creates <root>/docs, which is only clutter in a home directory.
        if not had_docs and docs.is_dir() and not any(docs.iterdir()):
            docs.rmdir()
        failed = [tool for tool in missing if inspect(root, tool) != VERSION]
        if result.returncode or failed:
            print(f"Installation failed (exit {result.returncode}): {', '.join(failed or missing)}", file=sys.stderr)
            return 2
        print(f"Installed {PACKAGE}@{VERSION} for {', '.join(missing)} in {root}. Start a new session to use it.")
    if different:
        print(f"Left unchanged because it is not a complete {VERSION} installation. "
              "To replace it, move these paths away and run again:",
              file=sys.stderr)
        for tool in different:
            for path in installed_paths(root, tool):
                print(f"  {path}", file=sys.stderr)
        return 2
    return 1 if missing and not apply else 0


def main():
    # A path the console cannot display must not turn a finished installation into an error.
    sys.stdout.reconfigure(errors="backslashreplace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.home(),
                        help="Home directory (default) for every project, or one project directory")
    parser.add_argument("--tools", default="claude,codex", help="Comma-separated: claude, codex (default: both)")
    parser.add_argument("--apply", action="store_true", help="Download and run the OpenGoal installer")
    args = parser.parse_args()
    tools = list(dict.fromkeys(name.strip() for name in args.tools.split(",")))
    root = args.root.expanduser().absolute()
    if any(tool not in LAYOUT for tool in tools):
        parser.error(f"--tools accepts {', '.join(LAYOUT)}")
    if not root.is_dir():
        parser.error(f"--root does not exist: {root}")
    try:
        return install(root, tools, args.apply)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
