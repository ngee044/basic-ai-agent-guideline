"""Exercise the OpenGoal installer with a stand-in for npx."""

from contextlib import redirect_stdout, redirect_stderr
import io
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/sdd-apply/scripts"))
import install_opengoal


class InstallOpenGoalTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.calls = []

    def write(self, tool, version):
        for relative in (install_opengoal.LAYOUT[tool]["goal"], f".{tool}/skills/opengoal-flow/SKILL.md",
                         f".{tool}/skills/opengoal-spec/SKILL.md"):
            path = self.root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(f"---\nmetadata:\n  generatedBy: {version}\n---\n", encoding="utf-8")

    def fake_npx(self, command, **kwargs):
        self.calls.append(command)
        self.assertEqual(kwargs["stdin"], install_opengoal.subprocess.DEVNULL)
        self.assertNotIn("--force", command)
        (self.root / "docs").mkdir(exist_ok=True)
        if self.writes:
            for tool in command[-1].split(","):
                self.write(tool, "1.2.0")
        return mock.Mock(returncode=self.exit_code)

    def install(self, tools=("claude", "codex"), exit_code=0, writes=True, **kwargs):
        self.exit_code, self.writes = exit_code, writes
        with mock.patch.object(install_opengoal.subprocess, "run", self.fake_npx), \
                redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            return install_opengoal.install(self.root, list(tools), npx="npx", **kwargs)

    def test_check_writes_nothing_then_apply_installs_once(self):
        self.assertEqual(self.install(), 1)
        self.assertEqual(list(self.root.iterdir()), [])
        self.assertEqual(self.install(apply=True), 0)
        self.assertFalse((self.root / "docs").exists())
        self.assertEqual(self.install(apply=True), 0)
        self.assertEqual(len(self.calls), 1)

    def test_existing_docs_directory_is_kept(self):
        (self.root / "docs").mkdir()
        self.assertEqual(self.install(apply=True), 0)
        self.assertTrue((self.root / "docs").is_dir())

    def test_other_version_is_left_alone_while_the_missing_tool_is_installed(self):
        self.write("claude", "1.1.0")
        self.assertEqual(self.install(apply=True), 2)
        self.assertEqual(self.calls[0][-1], "codex")
        self.assertEqual(install_opengoal.inspect(self.root, "claude"), "1.1.0")
        self.assertEqual(install_opengoal.inspect(self.root, "codex"), "1.2.0")

    def test_incomplete_or_failed_installation_is_an_error(self):
        self.assertEqual(self.install(apply=True, writes=False), 2)
        self.assertEqual(self.install(apply=True, exit_code=1), 2)
        for relative in (install_opengoal.LAYOUT["claude"]["goal"], ".claude/skills/opengoal-spec/SKILL.md"):
            self.write("claude", "1.2.0")
            (self.root / relative).unlink()
            self.assertEqual(self.install(tools=["claude"], apply=True), 2)


if __name__ == "__main__":
    unittest.main()
