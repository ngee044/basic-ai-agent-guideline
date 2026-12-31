#!/usr/bin/env python3
"""Render the shared harness for Claude and Codex; check by default."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import sys
from datetime import datetime


PROFILES = ("full", "skills", "sdd")
GLOBAL_INSTRUCTIONS = {Path(".claude/CLAUDE.md"), Path(".codex/AGENTS.md")}
SDD_SKILLS = {"code-review", "harness-sync", "sdd-apply"}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read_agent(path):
    # Repository agents use single-line scalar frontmatter, not arbitrary YAML.
    match = re.match(r"\A---\n(.*?)\n---\n(.*)\Z", path.read_text(encoding="utf-8"), re.S)
    if not match:
        raise ValueError(f"Invalid agent frontmatter: {path}")
    fields = {}
    for line in match[1].splitlines():
        key, sep, value = line.partition(":")
        if not sep or not value.strip() or value.strip() in {"|", ">"}:
            raise ValueError(f"Expected single-line scalar in {path}: {line}")
        value = value.strip()
        if value.startswith('"'):
            value = json.loads(value)
        elif value.startswith("'") and value.endswith("'"):
            value = value[1:-1].replace("''", "'")
        fields[key] = value
    if fields.get("name") != path.stem or not fields.get("description"):
        raise ValueError(f"Agent filename/name or description mismatch: {path}")
    if fields.get("model", "inherit") != "inherit":
        raise ValueError(f"Explicit product model mapping required: {path}")
    return fields, match[2]


def codex_text(text, skills, agents):
    text = text.replace(".claude/skills/", ".codex/skills/")
    text = text.replace(".claude/agents/", ".codex/agents/")
    for name in skills:
        text = re.sub(r"(?<![\w/])/" + re.escape(name) + r"\b", "$" + name, text)
    for name in agents:
        text = text.replace(name + ".md", name + ".toml")
    for old, new in {
        "AskUserQuestion": "사용자 질문 도구",
        "run_in_background": "백그라운드 셸 실행",
        "`Explore`": "`explorer`",
        "`general-purpose`": "`default`",
        "**한 메시지에서 Agent를 동시에 호출합니다.**":
            "**제공되는 도구로 역할을 병렬 호출하고 동시 실행 한도에 맞게 나눕니다.**",
    }.items():
        text = text.replace(old, new)
    return text


def render(source):
    skills = sorted(p.parent.name for p in (source / "skills").glob("*/SKILL.md"))
    agent_files = sorted((source / "agents").glob("*.md"))
    agents = [p.stem for p in agent_files]
    if not skills or not agents:
        raise ValueError("Source requires skills and agents")
    result = {}
    for product in ("claude", "codex"):
        root = Path("." + product)
        global_text = (source / "CLAUDE.md").read_text(encoding="utf-8")
        if product == "codex":
            global_text = codex_text(global_text, skills, agents)
            global_text = global_text.replace("~/.claude/", "~/.codex/")
            global_text = global_text.replace("# ~/.codex/CLAUDE.md", "# ~/.codex/AGENTS.md")
            global_text = global_text.replace("모든 Claude Code 세션", "모든 Codex 세션")
            global_text += ("\n## Codex 기본 작업 범위\n\n"
                            "1. 한국어 요청은 영어로 처리한 뒤 한국어로 답변합니다.\n"
                            "2. 현재 Workspace를 대상으로 작업합니다.\n"
                            "3. `/init` 실행 시 이 전역 지침을 먼저 확인합니다.\n")
        entry = "AGENTS.md" if product == "codex" else "CLAUDE.md"
        result[root / entry] = global_text.encode()
        result[root / "HARNESS.md"] = (source / "HARNESS.md").read_bytes()
        for name in skills:
            for path in sorted((source / "skills" / name).rglob("*")):
                if not path.is_file() or "__pycache__" in path.parts:
                    continue
                data = path.read_bytes()
                if product == "codex" and path.name == "SKILL.md":
                    text = re.sub(r"^user-invocable:.*\n", "", data.decode(), flags=re.M)
                    data = codex_text(text, skills, agents).encode()
                result[root / path.relative_to(source)] = data
        for path in agent_files:
            fields, body = read_agent(path)
            if product == "claude":
                result[root / "agents" / path.name] = path.read_bytes()
                continue
            permission = (
                "요청된 코드·문서만 수정합니다." if path.stem == "code-review-author" else
                "조사·검사 결과만 반환합니다. 소스·문서·설정·의존성 정의를 수정하지 않습니다. "
                "셸·MCP를 통한 수정도 금지합니다. 빌드 산출물·캐시·요청된 검사 로그 생성은 허용합니다."
            )
            prefix = ("## Codex 역할 실행 규칙\n\n한국어 존댓말로 답변하고 전달받은 범위를 따릅니다.\n"
                      + permission + "\n"
                      "실제 권한은 상위 세션에서 상속하며 수정 금지는 역할 정책입니다.\n"
                      "Read/Grep/Glob/Bash 등은 제공되는 도구에 대응합니다. "
                      "도구와 역할 TOML의 developer_instructions 대응은 ~/.codex/HARNESS.md를 따릅니다.\n"
                      "추가 에이전트·질문이 필요하면 상위 세션에 요청합니다. 임의 커밋·PR·푸시는 하지 않습니다.\n\n")
            values = {"name": fields["name"], "description": fields["description"],
                      "developer_instructions": prefix + codex_text(body, skills, agents)}
            data = "".join(f"{key} = {json.dumps(value, ensure_ascii=False)}\n"
                           for key, value in values.items())
            result[root / "agents" / (path.stem + ".toml")] = data.encode()
    return result


def select(files, profile):
    if profile == "full":
        return files
    return {path: data for path, data in files.items()
            if path not in GLOBAL_INSTRUCTIONS
            and (profile != "sdd" or path.parts[1] != "skills" or path.parts[2] in SDD_SKILLS)}


def synchronize(source, home, apply=False, accept_existing=False, profile=None):
    manifests = {}
    for product in ("claude", "codex"):
        manifest = home / ("." + product) / "harness-manifest.json"
        manifests[product] = json.loads(manifest.read_text(encoding="utf-8")) if manifest.exists() else {"files": {}}
    previous = {path: value for manifest in manifests.values() for path, value in manifest["files"].items()}
    # A plain run repeats the last installation, so a partial one does not grow by accident.
    profile = profile or manifests["claude"].get("profile") or manifests["codex"].get("profile") or "full"
    if profile not in PROFILES:
        raise ValueError(f"Unknown profile: {profile}")
    expected = select(render(source), profile)
    changes, conflicts = [], []
    for relative, data in expected.items():
        target = home / relative
        # A managed symlink can point outside the intended installation tree.
        managed_parents = [p for p in target.parents if p != home and home in p.parents]
        if target.is_symlink() or any(p.is_symlink() for p in managed_parents):
            raise ValueError(f"Managed path contains symlink: {target}")
        actual = target.read_bytes() if target.exists() else None
        if actual == data:
            continue
        changes.append(relative)
        if actual is not None and previous.get(str(relative)) != digest(actual):
            conflicts.append(relative)
    for path in changes:
        print(f"CHANGE {path}" + (" (local/unmanaged)" if path in conflicts else ""))
    print(f"Profile {profile}: managed {len(expected)} files; changes {len(changes)}; conflicts {len(conflicts)}")
    if not apply:
        return 1 if changes else 0
    if conflicts and not accept_existing:
        print("Local changes preserved. Review differences; --accept-existing approves overwrites.", file=sys.stderr)
        if GLOBAL_INSTRUCTIONS.intersection(conflicts):
            print("To keep your own CLAUDE.md and AGENTS.md, use --profile skills or --profile sdd.", file=sys.stderr)
        return 2
    recorded = all(m.get("source") == str(source) and m.get("profile") == profile for m in manifests.values())
    if not changes and recorded and all(previous.get(str(p)) == digest(data) for p, data in expected.items()):
        return 0
    backup = home / ".codex" / "backups" / ("harness-sync-" + datetime.now().strftime("%Y%m%d-%H%M%S-%f"))
    backup.mkdir(parents=True, mode=0o700)
    for relative in changes:
        target = home / relative
        if target.exists():
            saved = backup / relative
            saved.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(target, saved)
    for product in ("claude", "codex"):
        relative = Path("." + product) / "harness-manifest.json"
        if (home / relative).exists():
            saved = backup / relative
            saved.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(home / relative, saved)
    for relative in changes:
        target = home / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(expected[relative])
        if target.suffix == ".sh":
            target.chmod(target.stat().st_mode | 0o100)
    for product in ("claude", "codex"):
        files = {str(p): digest(data) for p, data in expected.items() if p.parts[0] == "." + product}
        manifest = home / ("." + product) / "harness-manifest.json"
        # Keep hashes outside this profile; without them a later full run reports those files as conflicts.
        content = {"source": str(source), "profile": profile, "files": {**manifests[product]["files"], **files}}
        manifest.write_text(json.dumps(content, indent=2) + "\n", encoding="utf-8")
    print(f"Backup: {backup}")
    return 0


def main():
    # A path the console cannot display must not turn a finished installation into an error.
    sys.stdout.reconfigure(errors="backslashreplace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--home", type=Path, default=Path.home(), help="Installation home; use a temporary directory for verification")
    parser.add_argument("--apply", action="store_true", help="Write changed managed files after backup")
    parser.add_argument("--accept-existing", action="store_true", help="Overwrite reviewed local/unmanaged changes, with backup")
    parser.add_argument("--profile", choices=PROFILES,
                        help="full: everything; skills: full without the global CLAUDE.md/AGENTS.md; "
                             "sdd: only what the SDD workflow uses (default: the installed profile, or full)")
    args = parser.parse_args()
    try:
        return synchronize(args.source.resolve(), args.home.absolute(), args.apply, args.accept_existing, args.profile)
    except (OSError, ValueError, KeyError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
