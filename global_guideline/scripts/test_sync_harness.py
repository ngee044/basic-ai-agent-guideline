"""Exercise installation, conflict protection, and product conversion in isolation."""

from contextlib import redirect_stdout, redirect_stderr
import io
import json
from pathlib import Path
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
                         "tools: Read, Bash\nmodel: inherit\n---\nDo not edit files.\n")
        skill = self.source / "skills" / "check" / "SKILL.md"
        skill.parent.mkdir(parents=True)
        skill.write_text("---\nname: check\ndescription: Check changes\n"
                         "user-invocable: true\n---\nUse /check and ~/.claude/agents/reviewer.md.\n"
                         "Local: <PROJECT_ROOT>/.claude/agents/reviewer.md\n")
        (skill.parent / "asset.tmpl").write_bytes(b"CLAUDE.md .claude/ /check\n")
        (self.source / "CLAUDE.md").write_text("# ~/.claude/CLAUDE.md\nUse /check.\n")
        (self.source / "HARNESS.md").write_text("Shared catalog\n")

    def sync(self, **kwargs):
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            return synchronize(self.source, self.home, **kwargs)

    def test_conversion_assets_and_idempotence(self):
        untouched = self.home / ".claude" / "settings.json"
        untouched.parent.mkdir()
        untouched.write_text('{"permission": "keep"}')
        self.assertEqual(self.sync(), 1)
        self.assertFalse((self.home / ".codex").exists())
        self.assertEqual(self.sync(apply=True), 0)
        self.assertEqual(self.sync(), 0)
        instructions = (self.home / ".codex/skills/check/SKILL.md").read_text()
        self.assertIn("$check", instructions)
        self.assertIn("~/.codex/agents/reviewer.toml", instructions)
        self.assertIn("<PROJECT_ROOT>/.codex/agents/reviewer.toml", instructions)
        self.assertNotIn("user-invocable", instructions)
        role = tomllib.loads((self.home / ".codex/agents/reviewer.toml").read_text())
        self.assertNotIn("model", role)
        self.assertIn("Do not edit files.", role["developer_instructions"])
        for product in ("claude", "codex"):
            self.assertEqual((self.home / f".{product}/skills/check/asset.tmpl").read_bytes(),
                             b"CLAUDE.md .claude/ /check\n")
        self.assertEqual(untouched.read_text(), '{"permission": "keep"}')

    def test_local_conflict_prevents_both_installations_then_backs_up(self):
        self.assertEqual(self.sync(apply=True), 0)
        target = self.home / ".codex/AGENTS.md"
        target.write_text("Local customization\n")
        claude = self.home / ".claude/CLAUDE.md"
        original = claude.read_bytes()
        (self.source / "CLAUDE.md").write_text("Changed policy\n")
        self.assertEqual(self.sync(apply=True), 2)
        self.assertEqual(claude.read_bytes(), original)
        self.assertEqual(target.read_text(), "Local customization\n")
        self.assertEqual(self.sync(apply=True, accept_existing=True), 0)
        backups = list((self.home / ".codex/backups").glob("*/.codex/AGENTS.md"))
        self.assertTrue(any(p.read_text() == "Local customization\n" for p in backups))
        self.assertEqual(self.sync(), 0)
        manifest = json.loads((self.home / ".codex/harness-manifest.json").read_text())
        self.assertIn(".codex/AGENTS.md", manifest["files"])

    def test_source_update_and_unmanaged_files_are_preserved(self):
        self.assertEqual(self.sync(apply=True), 0)
        custom = self.home / ".codex/agents/custom.toml"
        custom.write_text("local role\n")
        (self.source / "CLAUDE.md").write_text("Updated shared policy\n")
        self.assertEqual(self.sync(apply=True), 0)
        self.assertEqual(custom.read_text(), "local role\n")
        self.assertEqual(self.sync(), 0)


if __name__ == "__main__":
    unittest.main()
