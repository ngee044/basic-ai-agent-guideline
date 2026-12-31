"""Exercise installation, conflict protection, and product conversion in isolation."""

from contextlib import redirect_stdout, redirect_stderr
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest

from sync_harness import synchronize


class HarnessSyncTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name).resolve()
        self.source = self.root / "source"
        self.home = self.root / "home"
        self.home.mkdir()
        agent = self.source / "agents" / "reviewer.md"
        agent.parent.mkdir(parents=True)
        agent.write_text("---\nname: reviewer\ndescription: Review changes\n"
                         "tools: Read, Bash\nmodel: inherit\n---\nDo not edit files.\n", encoding="utf-8")
        skill = self.source / "skills" / "check" / "SKILL.md"
        skill.parent.mkdir(parents=True)
        skill.write_text("---\nname: check\ndescription: Check changes\n"
                         "user-invocable: true\n---\nUse /check and ~/.claude/agents/reviewer.md.\n"
                         "Local: <PROJECT_ROOT>/.claude/agents/reviewer.md\n", encoding="utf-8")
        (skill.parent / "asset.tmpl").write_bytes(b"CLAUDE.md .claude/ /check\n")
        workflow = self.source / "skills" / "sdd-apply" / "SKILL.md"
        workflow.parent.mkdir(parents=True)
        workflow.write_text("---\nname: sdd-apply\ndescription: 개발 절차 적용\n---\n목표와 설계\n", encoding="utf-8")
        (self.source / "CLAUDE.md").write_text("# ~/.claude/CLAUDE.md\nUse /check. 전역 지침\n", encoding="utf-8")
        (self.source / "HARNESS.md").write_text("Shared catalog\n", encoding="utf-8")

    def sync(self, **kwargs):
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            return synchronize(self.source, self.home, **kwargs)

    def test_conversion_assets_and_idempotence(self):
        untouched = self.home / ".claude" / "settings.json"
        untouched.parent.mkdir()
        untouched.write_text('{"permission": "keep"}', encoding="utf-8")
        self.assertEqual(self.sync(), 1)
        self.assertFalse((self.home / ".codex").exists())
        self.assertEqual(self.sync(apply=True), 0)
        self.assertEqual(self.sync(), 0)
        instructions = (self.home / ".codex/skills/check/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("$check", instructions)
        self.assertIn("~/.codex/agents/reviewer.toml", instructions)
        self.assertIn("<PROJECT_ROOT>/.codex/agents/reviewer.toml", instructions)
        self.assertNotIn("user-invocable", instructions)
        role = tomllib.loads((self.home / ".codex/agents/reviewer.toml").read_text(encoding="utf-8"))
        self.assertNotIn("model", role)
        self.assertIn("Do not edit files.", role["developer_instructions"])
        for product in ("claude", "codex"):
            self.assertEqual((self.home / f".{product}/skills/check/asset.tmpl").read_bytes(),
                             b"CLAUDE.md .claude/ /check\n")
        self.assertEqual(untouched.read_text(encoding="utf-8"), '{"permission": "keep"}')

    def test_local_conflict_prevents_both_installations_then_backs_up(self):
        self.assertEqual(self.sync(apply=True), 0)
        target = self.home / ".codex/AGENTS.md"
        target.write_text("Local customization\n", encoding="utf-8")
        claude = self.home / ".claude/CLAUDE.md"
        original = claude.read_bytes()
        (self.source / "CLAUDE.md").write_text("Changed policy\n", encoding="utf-8")
        self.assertEqual(self.sync(apply=True), 2)
        self.assertEqual(claude.read_bytes(), original)
        self.assertEqual(target.read_text(encoding="utf-8"), "Local customization\n")
        self.assertEqual(self.sync(apply=True, accept_existing=True), 0)
        backups = list((self.home / ".codex/backups").glob("*/.codex/AGENTS.md"))
        self.assertTrue(any(p.read_text(encoding="utf-8") == "Local customization\n" for p in backups))
        self.assertEqual(self.sync(), 0)
        manifest = json.loads((self.home / ".codex/harness-manifest.json").read_text(encoding="utf-8"))
        self.assertIn(".codex/AGENTS.md", manifest["files"])

    def test_source_update_and_unmanaged_files_are_preserved(self):
        self.assertEqual(self.sync(apply=True), 0)
        custom = self.home / ".codex/agents/custom.toml"
        custom.write_text("local role\n", encoding="utf-8")
        (self.source / "CLAUDE.md").write_text("Updated shared policy\n", encoding="utf-8")
        self.assertEqual(self.sync(apply=True), 0)
        self.assertEqual(custom.read_text(encoding="utf-8"), "local role\n")
        self.assertEqual(self.sync(), 0)

    def test_profiles_keep_own_global_instructions_and_are_remembered(self):
        own = self.home / ".claude/CLAUDE.md"
        own.parent.mkdir()
        own.write_text("My rules\n", encoding="utf-8")
        self.assertEqual(self.sync(apply=True), 2)
        self.assertEqual(self.sync(apply=True, profile="sdd"), 0)
        self.assertEqual(own.read_text(encoding="utf-8"), "My rules\n")
        for product in ("claude", "codex"):
            self.assertTrue((self.home / f".{product}/skills/sdd-apply/SKILL.md").exists())
            self.assertFalse((self.home / f".{product}/skills/check").exists())
        self.assertFalse((self.home / ".codex/AGENTS.md").exists())
        self.assertEqual(self.sync(), 0)
        self.assertEqual(self.sync(apply=True, profile="skills"), 0)
        self.assertTrue((self.home / ".claude/skills/check/SKILL.md").exists())
        self.assertEqual(own.read_text(encoding="utf-8"), "My rules\n")

    def test_full_partial_full_has_no_conflict(self):
        self.assertEqual(self.sync(apply=True), 0)
        self.assertEqual(self.sync(apply=True, profile="sdd"), 0)
        (self.source / "CLAUDE.md").write_text("Updated shared policy\n", encoding="utf-8")
        self.assertEqual(self.sync(apply=True, profile="full"), 0)
        self.assertEqual((self.home / ".claude/CLAUDE.md").read_text(encoding="utf-8"), "Updated shared policy\n")

    def test_profile_survives_removal_of_one_product(self):
        self.assertEqual(self.sync(apply=True, profile="sdd"), 0)
        shutil.rmtree(self.home / ".claude")
        self.assertEqual(self.sync(apply=True), 0)
        self.assertFalse((self.home / ".codex/AGENTS.md").exists())

    def test_moved_source_is_recorded(self):
        self.assertEqual(self.sync(apply=True), 0)
        self.source = self.source.rename(self.root / "moved")
        self.assertEqual(self.sync(apply=True), 0)
        for product in ("claude", "codex"):
            manifest = json.loads((self.home / f".{product}/harness-manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["source"], str(self.source))

    def test_text_io_does_not_depend_on_the_locale(self):
        script = Path(__file__).with_name("sync_harness.py")
        command = [sys.executable, "-X", "warn_default_encoding", "-W", "error::EncodingWarning",
                   str(script), "--source", str(self.source), "--home", str(self.home), "--apply"]
        for _ in range(2):
            result = subprocess.run(command, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
