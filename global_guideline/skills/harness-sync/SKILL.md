---
name: harness-sync
description: basic-ai-agent-guideline 레포의 global_guideline/과 설치본 ~/.claude/ 사이의 하네스(CLAUDE.md, agents/, skills/) 차이를 비교해 동기화하고, HARNESS.md·README.md의 목록·개수 표기가 실제 파일과 일치하는지 정합성을 검사한다. 하네스를 수정·추가했거나 설치본이 오래되었을 때 호출한다.
user-invocable: true
---

# 하네스 동기화

레포(`global_guideline/`)가 **버전 관리되는 원본**이고 `~/.claude/`가 설치본입니다. 기본 동기화 방향은 **레포 → 홈**입니다. 반대 방향(홈에서 수정한 것을 레포로 회수)은 사용자 확인 후에만 수행합니다.

커밋·푸시는 하지 않습니다(사용자가 직접 수행).

---

## Phase 0 — 위치 확정

```bash
# 레포: 현재 디렉터리에 global_guideline/이 있으면 그것, 없으면 홈의 기본 위치
ls global_guideline/agents global_guideline/skills 2>/dev/null \
  || ls ~/basic-ai-agent-guideline/global_guideline 2>/dev/null
ls ~/.claude/agents ~/.claude/skills 2>/dev/null
```

- 레포를 못 찾으면 사용자에게 경로를 묻습니다.
- `~/.claude/`에 하네스가 없으면 **최초 설치**로 간주하고 Phase 2로 건너뜁니다.

---

## Phase 1 — 차이 산출

```bash
diff -rq "$REPO/global_guideline/agents"  ~/.claude/agents
diff -rq "$REPO/global_guideline/skills"  ~/.claude/skills
diff -q  "$REPO/global_guideline/CLAUDE.md" ~/.claude/CLAUDE.md
```

차이를 3분류로 표로 제시합니다.

| 분류 | 의미 | 기본 처리 |
|------|------|-----------|
| 레포에만 있음 | 새로 추가된 하네스 | 홈으로 복사 |
| 내용 다름 | 어느 한쪽이 수정됨 | 레포 쪽 최근 커밋(`git log -1 -- <파일>`)과 홈 mtime을 비교해 제시 |
| 홈에만 있음 | 레포에 없는 파일 | **자동 처리하지 않음** — 사용자에게 질문 (레포로 회수 / 홈에서 삭제 / 유지) |

내용이 다른 파일 중 **홈 쪽이 더 최신으로 보이는 것**(홈 mtime > 레포 파일의 마지막 커밋 시각)은 덮어쓰기 전에 diff를 보여주고 사용자 확인을 받습니다. 그 외에는 레포 → 홈으로 진행합니다.

---

## Phase 2 — 복사 실행

```bash
# 백업 위치: 세션 scratchpad가 있으면 사용, 없으면 mktemp로 생성
SCRATCHPAD="${SCRATCHPAD:-$(mktemp -d /tmp/harness-sync.XXXXXX)}"

# 덮어쓰기 전 기존 전역 지침을 백업 (복구용). 백업 경로를 최종 보고에 명시한다.
cp ~/.claude/CLAUDE.md "$SCRATCHPAD/CLAUDE.md.pre-sync" 2>/dev/null

mkdir -p ~/.claude
cp "$REPO/global_guideline/CLAUDE.md" ~/.claude/CLAUDE.md
cp -R "$REPO/global_guideline/agents/." ~/.claude/agents/
cp -R "$REPO/global_guideline/skills/." ~/.claude/skills/
find ~/.claude/skills -name "*.sh" -exec chmod +x {} \;
```

- `~/.claude/`의 하네스 외 파일(`settings.json`, `projects/`, `history.jsonl` 등)은 **절대 건드리지 않습니다.**
- 파일 삭제(레포에서 제거된 하네스를 홈에서도 제거)는 대상 목록을 보여주고 **사용자 확인 후에만** 수행합니다.
- 완료 후 `diff -rq`를 다시 실행해 차이 0을 확인합니다.

---

## Phase 3 — 정합성 검사

동기화 후 레포 문서와 실제 파일이 일치하는지 검사합니다.

```bash
# 1) 에이전트 파일명 = frontmatter name
for f in "$REPO"/global_guideline/agents/*.md; do
  n=$(grep -m1 '^name:' "$f" | awk '{print $2}'); b=$(basename "$f" .md)
  [ "$n" = "$b" ] || echo "불일치: $f (name=$n)"
done
# 2) 스킬 디렉터리명 = frontmatter name
for d in "$REPO"/global_guideline/skills/*/; do
  n=$(grep -m1 '^name:' "$d/SKILL.md" | awk '{print $2}'); b=$(basename "$d")
  [ "$n" = "$b" ] || echo "불일치: $d (name=$n)"
done
# 3) 권한 분리 — 각 에이전트의 tools 선언 확인
grep '^tools:' "$REPO"/global_guideline/agents/*.md
# 4) 실제 개수
ls "$REPO"/global_guideline/agents/*.md | wc -l
ls -d "$REPO"/global_guideline/skills/*/ | wc -l
```

- 3)에서 Edit/Write를 가진 에이전트가 `code-review-author`(코드 수정 담당)와 `iso-doc-writer`(docs/ 전용) 외에 있으면 **권한 분리 위반**으로 보고합니다.
- 4)의 개수를 `HARNESS.md`(§1·§3), `README.md`, `global_guideline/CLAUDE.md` 하네스 절의 표기와 대조합니다. 어긋나면 문서 갱신을 제안합니다(자동 수정하지 않고 사용자 확인 후).
- 에이전트·스킬 본문의 치환되지 않은 `{{...}}` 토큰을 확인합니다(`skills/*/templates/` 제외). 토큰 문법을 **설명하는 서술**(예: guideline-apply의 치환 절차)은 위반이 아니므로, 발견 목록을 문맥과 함께 보고해 판단을 남깁니다.

---

## Phase 4 — 보고

```markdown
## 동기화 결과
- 방향: 레포 → 홈
- 복사: N파일 (신규 M, 갱신 K) / 검증: diff -rq 차이 0
- 사용자 확인 대기: 홈에만 있는 파일 L건 (목록)

## 정합성 검사
- 파일명 = name: 통과
- 권한 분리(tools): 통과 (Edit/Write 보유: code-review-author, iso-doc-writer만)
- 개수 표기: HARNESS.md "에이전트 12개" = 실제 12 ✓
- 잔존 토큰: 없음 | 발견 목록(문맥 판단 필요)

## 안내
- 하네스 변경은 **새 세션에서 반영**됩니다.
```

---

## 실행 시 주의

- `~/.claude/` 하위의 하네스 외 파일(설정·이력·세션 데이터) 접근 금지.
- 홈에만 있는 파일의 자동 삭제·자동 회수 금지 — 항상 사용자 확인.
- 정합성 검사에서 발견한 문서 불일치를 임의로 고치지 않습니다(갱신 제안까지만).
- 커밋·푸시 금지.
