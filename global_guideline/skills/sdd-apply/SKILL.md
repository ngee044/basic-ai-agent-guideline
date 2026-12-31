---
name: sdd-apply
description: 프로젝트에 OpenGoal 기반 SDD(Spec Driven Development) 개발 절차를 적용한다. 문서 Git 정책을 판별해 docs/CONTEXT.md와 docs/sdd-workflow.md를 실제 프로젝트 값으로 배치하고 진입 지침을 연결한다. 목표→설계→검토→구현→검증→보관 방식을 새 프로젝트나 기존 프로젝트에 도입할 때, 또는 적용 상태를 점검할 때 사용한다.
user-invocable: true
---

# SDD 개발 절차 적용

코드를 쓰기 전에 목표와 설계를 문서로 확정하고, 끝난 목표의 기록을 다음 목표의 입력으로 쓰는 개발 방식을 대상 프로젝트에 배치합니다. 목표 문서를 만들고 옮기는 일은 OpenGoal 명령이 맡고, 이 스킬은 **그 명령이 프로젝트의 규칙 안에서 동작하도록 문서와 연결만** 만듭니다.

| 구성 | 담당 | 이 스킬이 하는 일 |
|------|------|-------------------|
| 목표·설계·계획 문서의 생성과 이동 | OpenGoal(`/opgl:*`) | 설치 여부를 확인하고, 없으면 승인받아 설치 |
| 프로젝트 맥락 | `docs/CONTEXT.md` | 생성 또는 보완 제안 |
| 작업 순서·검토·검증·보관·지식 규칙 | `docs/sdd-workflow.md` | 생성 |
| 세션 시작 시 읽게 하는 연결 | `CLAUDE.md`·`AGENTS.md` | 안내 절 추가 |
| 작업 문서의 Git 제외 | `.gitignore` | 공유 방식은 개인 문서만, 로컬 방식은 제외 규칙이 없을 때 `docs/`를 추가 |

- `/opgl:goal` 같은 표기는 Codex에서 `opengoal:goal` 스킬(폴더 `opgl-goal`, 화면 이름 `OpenGoal: Goal`)에 해당합니다.
- 코드 수정, 목표 작성, 커밋·PR은 하지 않습니다. 첫 목표는 적용이 끝난 뒤 사용자가 시작합니다.
- 이미 적용된 프로젝트에서 다시 실행하면 빠진 것과 달라진 것만 보고하고, 승인된 항목만 고칩니다.

---

## Phase 0 — 사전 확인

프로젝트 루트에서 실행합니다. 여러 저장소로 나뉜 시스템은 저장소마다 따로 적용합니다.

```bash
pwd; git rev-parse --show-toplevel 2>/dev/null
git status --short -uall | tee "${TMPDIR:-/tmp}/sdd_status_before.txt"   # Phase 4에서 비교할 기준
# OpenGoal: 홈 또는 프로젝트 설치
ls ~/.claude/commands/opgl/goal.md .claude/commands/opgl/goal.md \
   ~/.codex/skills/opgl-goal/SKILL.md .codex/skills/opgl-goal/SKILL.md 2>/dev/null
for d in ~/.claude .claude ~/.codex .codex; do
  grep -H generatedBy "$d/skills/opengoal-flow/SKILL.md" 2>/dev/null      # 설치 버전
done
# OpenGoal이 쓰는 이름과 겹치는 기존 문서 (macOS는 대소문자를 구분하지 않음)
ls docs 2>/dev/null | grep -iE '^(context|goal|design|plan|checkpoint|roadmap|backlog|overview|sdd-workflow)\.md$'
ls CLAUDE.md AGENTS.md 2>/dev/null
```

| 상황 | 처리 |
|------|------|
| 현재 사용 중인 제품에 OpenGoal이 없음 | 아래 스크립트로 설치. 외부 패키지를 내려받아 실행하므로 설치 위치를 알리고 사용자가 승인한 뒤에만 `--apply`를 붙임. 승인하지 않으면 중단 |
| OpenGoal이 1.2.0이 아님 | 바꾸지 않고 보고. `context` 명령의 Skeleton 제목과 템플릿을 대조한 뒤 계속 진행 |
| `docs/CONTEXT.md`나 `docs/sdd-workflow.md`가 이미 있음 | 덮어쓰지 않음. Phase 3이 출력하는 diff에서 빠진 절과 달라진 규칙만 제안 |
| `GOAL.md`·`DESIGN.md`·`CHECKPOINT.md`에 front matter `id`·`goal-id`가 없거나, `PLAN.md`가 목표와 무관한 기존 문서임 | OpenGoal이 현재 목표의 문서로 오인해 덮어쓰거나 보관 폴더로 옮김. 이름 변경과 링크 수정을 사용자에게 확인하기 전에는 진행하지 않음 |
| `ROADMAP.md`에 front matter `id`가 없음 | OpenGoal 문서가 아닐 수 있음. 보관할 때 마일스톤 상태가 바뀔 수 있으므로 내용을 확인하고, 다른 용도이면 이름 변경을 제안 |
| `BACKLOG.md`·`OVERVIEW.md`가 있음 | 원래 front matter가 없는 문서임. 내용이 OpenGoal과 다른 용도일 때만 보고하고 계속 진행 |
| 진행 중인 `docs/GOAL.md`가 있음 | 목표 문서는 건드리지 않고 나머지만 적용 |
| 문서 폴더가 `docs/`가 아님 | 지원하지 않음. 홈에 설치된 명령과 이 템플릿이 `docs/`로 고정되어 있으므로 보고하고 중단 |

```bash
INSTALL=~/.claude/skills/sdd-apply/scripts/install_opengoal.py
python3 $INSTALL                      # 홈의 설치 상태만 확인
python3 $INSTALL --apply              # 홈에 설치. 모든 프로젝트에서 사용
python3 $INSTALL --root . --apply     # 현재 프로젝트에 설치. 커밋하면 팀원도 명령을 받음
# 한 제품에만 설치하려면 --tools claude 또는 --tools codex
```

프로젝트에 설치하는 것은 사용자가 원할 때만 합니다. `.gitignore`가 `.claude/`나 `.codex/`를 제외하면 팀원에게 전달되지 않으므로 함께 보고합니다.

---

## Phase 1 — 문서 Git 정책 판별

보관한 목표를 공유하는지에 따라 규칙이 달라지므로 가장 먼저 정합니다. 프로젝트 지침(`CLAUDE.md`·`AGENTS.md`)에 문서의 Git 정책이 적혀 있으면 그것을 따르고, 없으면 아래 결과로 판별합니다. 지침과 아래 결과가 다르면 질문합니다. 기존 추적 상태는 바꾸지 않습니다.

```bash
for f in docs/CONTEXT.md docs/archive/goals/x/GOAL.md; do
  git check-ignore --no-index -q "$f" && echo "제외  $f" || echo "추적  $f"
done
# 적용된 규칙의 위치. 규칙이 !로 시작하면 제외가 아님
git check-ignore --no-index -v docs/CONTEXT.md docs/archive/goals/x/GOAL.md
git ls-files docs | wc -l                          # 추적 중인 문서 수
git log --format='%an' | sort -u | wc -l           # 참여 인원 참고
```

| 판별 | 방식 | 적용 내용 |
|------|------|-----------|
| 두 경로 모두 추적되고, `docs/`에 추적 중인 문서가 있음 | **공유(shared)** | 보관 기록·CONTEXT·절차를 커밋 대상으로 두고, 진행 중인 개인 문서만 `.gitignore`에 추가 |
| 두 경로 모두 제외됨 | **로컬(local)** | `.gitignore`를 바꾸지 않음. 코드에서 목표 ID를 인용하는 규칙과 보관 기록을 PR에 넣는 규칙을 뺌 |
| 두 경로의 결과가 다름 | 질문 | 일부 문서만 제외하는 규칙이 있음. 어느 방식으로 할지와 `.gitignore`에서 고칠 줄을 함께 제시 |
| 두 경로 모두 추적되지만, 추적 중인 문서가 없음 | 질문 | 전역 지침에 기본값이 있으면 먼저 제시(공통 하네스의 전역 지침은 로컬, `docs/` 제외 추가). 여러 사람이 개발하는 저장소이면 공유를 권장 |
| Git 저장소가 아님 | **로컬(local)** | `.gitignore` 작업 생략. `sdd-workflow.md` 8절의 로컬 안내를 "이 프로젝트는 Git을 쓰지 않으므로 기록은 이 폴더에만 남습니다." 한 문장으로 바꾸고, 같은 절의 '확정 시점' 항목 전체는 "보관할 때 확정되며, 그 뒤에는 고치지 않고 새 목표에서 다룹니다."로, '이슈'는 이슈 관리 도구를 쓰지 않으면 삭제 |

`docs/`가 제외되어 있는데 일부 문서만 강제로 추적 중인 저장소는 로컬로 봅니다. 새로 만드는 문서가 제외되기 때문입니다.

---

## Phase 2 — 프로젝트 사실 수집

`CONTEXT.md`에는 **언제 무엇을 읽는지와 그 위치만** 적습니다. 매 세션 전체를 읽는 문서이므로 다른 문서의 내용을 옮겨 적지 않습니다.

| 항목 | 확인할 곳 | 기록 방식 |
|------|-----------|-----------|
| 목적·구성 | `README.md`, `CLAUDE.md`·`AGENTS.md`, 진입점, manifest | 1~2줄씩 |
| 완료 게이트 | `build.sh`·`test.sh`, CI, `go.mod`·`pyproject.toml`·`package.json`·`CMakeLists.txt` | 기존 문서가 명령을 설명하면 그 절을 가리킴. 문서끼리 다르면 CI가 실행하는 명령과 일치하는 쪽을 가리키고 차이를 보고. 문서가 없으면 실제 존재를 확인한 명령만 기록 |
| 코드 규약 | `docs/CODING_CONVENTION.md` 등 | 경로와 읽을 시점 |
| 작업 목록 | `docs/task_list.md`, `docs/TODO.md`, 이슈 관리 도구 | `{{RESOURCES}}`에 경로와 용도를 기록. 목록이 없으면 없다고 기록 |
| 프로젝트 고유 원칙 | 기존 지침 문서 | 해당 절을 가리킴. 새 원칙을 만들지 않음 |

기존 지침이 템플릿의 절차와 다르면(예: 정해진 리뷰 순서, 커밋 규칙) **기존 지침을 따르도록** 새로 만드는 `docs/` 문서를 고치고 보고합니다. 스킬의 템플릿 원본은 고치지 않습니다.

수집이 끝나면 아래를 한 번에 보여 주고 확인받습니다(`AskUserQuestion` 1회).

- 적용 방식(공유/로컬)과 판별 근거
- 새로 만들 파일, 기존 파일에 추가할 내용
- 확인하지 못한 값

---

## Phase 3 — 배치

```bash
SKILL_DIR=~/.claude/skills/sdd-apply
MODE=local; OTHER=shared      # 공유 방식이면 두 값을 서로 바꿈
mkdir -p docs; OUT=$(mktemp -d)
for name in CONTEXT sdd-workflow; do
  MODE=$MODE OTHER=$OTHER perl -0pe \
    's/\{\{#$ENV{OTHER}\}\}\n.*?\{\{\/$ENV{OTHER}\}\}\n//gs; s/\{\{[#\/]$ENV{MODE}\}\}\n//g' \
    "$SKILL_DIR/templates/$name.md.tmpl" > "$OUT/$name.md"
  if [ -e "docs/$name.md" ]; then
    echo "기존 유지: docs/$name.md"; diff "docs/$name.md" "$OUT/$name.md"   # < 현재 문서, > 템플릿
  else
    cp "$OUT/$name.md" "docs/$name.md"
  fi
done
```

1. **토큰 치환**: Phase 2에서 확인한 값으로 채웁니다. 확인하지 못한 값은 지어내지 않고, 문서에 `미확인`과 확인 방법을 적고 보고에도 포함합니다.

   | 토큰 | 값 |
   |------|----|
   | `{{PROJECT_NAME}}` | `README.md`의 제목. 없으면 저장소 이름 |
   | `{{PROJECT_BRIEF}}` / `{{STACK}}` | 목적 / 언어·구조 |
   | `{{PRINCIPLES}}` | 기존 지침 문서의 위치와 읽을 시점 |
   | `{{GATES}}` | 완료 게이트 표 또는 그 내용을 담은 문서의 절 |
   | `{{RESOURCES}}` | 규약·아키텍처·작업 목록 문서의 경로와 읽을 시점 |

2. **`.gitignore`**: 공유 방식이면 `templates/gitignore.shared.tmpl`에서 아직 없는 줄만 끝에 추가합니다. 이미 추적 중인 파일과 겹치면 추가하지 않고 보고합니다. Git 저장소이고 로컬 방식인데 `docs/`를 제외하는 규칙이 없으면 `docs/` 한 줄을 추가합니다. 파일 끝에 줄바꿈이 없으면 먼저 넣습니다.
3. **진입 지침**: `CLAUDE.md`·`AGENTS.md` 중 존재하는 문서에 아래 절을 추가합니다. 한쪽이 다른 쪽을 정본으로 지정하면 정본에만 추가합니다. 공유 방식인데 진입 문서가 Git에서 제외되어 있으면, 연결이 다른 사람에게 전달되지 않는다고 보고합니다. 반대로 로컬 방식인데 진입 문서가 Git에 추적되거나 새로 만드는 문서가 Git에서 제외되지 않으면, 다른 사람에게는 `docs/`가 없으므로 본문을 "`docs/CONTEXT.md`가 있으면 작업을 시작하기 전에 읽고, 목표 작성, 설계, 구현, 보관은 `docs/sdd-workflow.md`의 절차를 따릅니다."로 바꾸고 보고합니다. 자동 생성 블록(`<!-- BEGIN … -->`)이 있으면 그 바깥에 추가합니다. Claude Code와 Codex가 자동으로 읽는 진입 문서는 각각 `CLAUDE.md`와 `AGENTS.md`입니다. 사용하는 제품의 문서가 없으면 정본을 가리키는 짧은 문서를 추가하자고 제안합니다. 둘 다 없으면 사용자에게 확인하고, 사용하는 제품의 진입 문서를 아래 절만 담아 새로 만듭니다. `/guideline-apply`가 설치되어 있으면 언어별 지침까지 배치하는 방법도 함께 제안합니다. 만들지 않기로 하면 `/opgl:scout`로 세션을 시작하도록 안내합니다.

   ```markdown
   ## 목표 기반 개발(SDD)

   작업을 시작하기 전에 `docs/CONTEXT.md`를 읽습니다. 목표 작성, 설계, 구현, 보관은 `docs/sdd-workflow.md`의 절차를 따릅니다.
   ```

기존 문서에 반영할 항목은 위에서 출력한 diff를 보여 주고 따로 승인받습니다.

`docs/GOAL.md`, `docs/knowledge/`, `docs/archive/`는 미리 만들지 않습니다. 첫 목표, 첫 노트, 첫 보관 때 생깁니다.

---

## Phase 4 — 검증

```bash
grep -nE '\{\{' docs/CONTEXT.md docs/sdd-workflow.md            # 출력이 없어야 함
for h in 'Project Brief' 'Goal Hierarchy' 'Current Objective' 'Principles' 'Verification' 'Resources' 'Workflow'; do
  grep -qx "# $h" docs/CONTEXT.md || echo "제목 없음: $h"        # 출력이 없어야 함
done
grep -l 'docs/CONTEXT.md' CLAUDE.md AGENTS.md 2>/dev/null       # 진입 지침 연결
for f in docs/GOAL.md docs/DESIGN.md docs/PLAN.md docs/BACKLOG.md docs/suspended/x docs/parallel/x \
         docs/archive/goals/x/CHECKPOINT.md docs/CONTEXT.md docs/sdd-workflow.md docs/archive/goals/x/GOAL.md; do
  git check-ignore --no-index -q "$f" && echo "제외  $f" || echo "추적  $f"
done
git status --short -uall | diff "${TMPDIR:-/tmp}/sdd_status_before.txt" -   # 새로 나타난 상태 줄만 출력
```

- 공유 방식: 마지막 세 경로(`CONTEXT.md`, `sdd-workflow.md`, 보관된 `GOAL.md`)만 **추적**이고 나머지는 **제외**여야 합니다. `ROADMAP.md`, `OVERVIEW.md`, `specs/`도 공유 대상입니다.
- 로컬 방식: 모두 **제외**여야 합니다(Git 저장소가 아니면 생략).
- `CONTEXT.md`에 직접 채운 경로와 명령이 실제로 존재하는지 하나씩 확인합니다. 템플릿에 원래 있던 `docs/GOAL.md`, `docs/knowledge/` 등은 아직 없어도 됩니다. 게이트 명령을 실행하지 않았으면 미실행으로 보고합니다.
- 마지막 `diff`에 이번에 만들거나 고친 파일 외의 변경이 없는지 확인합니다. Git에서 제외된 파일과, 시작 전에 이미 수정 중이거나 추적되지 않던 파일의 내용 변경은 나타나지 않으므로 직접 확인합니다.

---

## Phase 5 — 보고

```markdown
## SDD 적용 완료: <프로젝트명>
- 방식: 로컬 (`docs/` 제외 — `.gitignore:12`)
- 생성: docs/CONTEXT.md, docs/sdd-workflow.md
- 추가: CLAUDE.md '목표 기반 개발(SDD)' 절
- 건너뜀·충돌: (있으면 목록과 이유)
- 미확인: (있으면 항목과 확인 방법)
- 게이트 명령: 존재 확인 / 실행은 하지 않음

## 다음 단계
1. 새 세션에서 `/opgl:scout`
2. 첫 목표: `/opgl:goal init "<무엇을, 왜>"`
3. 목표 검토 → `/opgl:design init` → 설계 검토 → 사용자 확정 → `/opgl:go`
4. (공유 방식) 팀원은 `docs/sdd-workflow.md`의 '준비' 절대로 도구를 설치
```

---

## 실행 시 주의

- 기존 파일을 덮어쓰지 않고, 문서의 추적 상태(`git rm --cached` 등)를 바꾸지 않습니다. 커밋·푸시도 하지 않습니다.
- OpenGoal이 설치한 파일은 수정하지 않습니다. 업데이트하면 사라지므로 프로젝트 규칙은 `CONTEXT.md`와 `sdd-workflow.md`에 둡니다.
- `CONTEXT.md`의 영어 제목과 목표 문서의 `id`, `goal-id`, `parent`, `## Tasks`, `→ subgoal:`은 OpenGoal 명령이 사용하는 이름이므로 번역하지 않습니다.
- OpenGoal 1.2.0을 기준으로 작성했습니다. 이 버전은 이미 설치된 곳에 `init --force`를 실행하면 Codex용 `opengoal-*/agents/openai.yaml` 3개를 지웁니다. 다시 설치할 때는 스크립트가 출력하는 기존 경로를 다른 곳으로 옮기고 새로 설치합니다.
- 코드 규약 배치는 `/guideline-apply`, 현황 분석은 `/project-analysis`의 일입니다. 규약 문서가 없으면 제안만 합니다. 설치 범위가 `sdd`이면 두 스킬이 없으므로 이름을 권하지 않습니다.
