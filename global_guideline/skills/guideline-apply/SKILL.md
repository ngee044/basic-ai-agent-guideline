---
name: guideline-apply
description: 대상 프로젝트에 언어별 가이드라인 템플릿(CLAUDE.md, CODING_CONVENTION.md, ISO_DOCUMENTS_CONVENTION.md)을 배치한다. 언어(go.mod/pyproject.toml/CMakeLists.txt)를 자동 판별해 basic-ai-agent-guideline 레포에서 복사하고, 자동 확보 가능한 값과 짧은 인터뷰로 플레이스홀더를 치환하며, .gitignore를 갱신하고 잔존 토큰을 검증한다. MSA 시스템이면 msa_guideline도 함께 배치한다.
user-invocable: true
---

# 가이드라인 배치

`basic-ai-agent-guideline` 레포의 템플릿을 대상 프로젝트로 복사·치환하는 절차입니다. 템플릿 원본(레포)은 수정하지 않고, 커밋·푸시도 하지 않습니다.

---

## Phase 0 — 위치·상태 확인

```bash
# 템플릿 레포 (우선순위: 사용자 지정 경로 → 홈의 기본 위치)
ls ~/basic-ai-agent-guideline/golang_guideline 2>/dev/null
git -C ~/basic-ai-agent-guideline log -1 --format='%h %ad' --date=short 2>/dev/null
# 대상 프로젝트 (기본: 현재 디렉터리)
pwd && git rev-parse --is-inside-work-tree 2>/dev/null
ls CLAUDE.md docs/CODING_CONVENTION.md docs/ISO_DOCUMENTS_CONVENTION.md 2>/dev/null
```

| 상황 | 처리 |
|------|------|
| 템플릿 레포를 못 찾음 | 사용자에게 경로 질문 |
| 대상에 `CLAUDE.md` 또는 `docs/` 규약이 이미 존재 | **덮어쓰지 않음.** 기존 파일 목록을 보여주고 사용자 판단(해당 파일 건너뜀 / 중단) |
| git 저장소가 아님 | 경고 후 진행 가능(파일 배치 자체는 유효, Phase 4의 .gitignore는 생략) |

---

## Phase 1 — 언어·구성 판별

```bash
ls go.mod pyproject.toml requirements.txt CMakeLists.txt vcpkg.json 2>/dev/null
ls -d services/ apps/ 2>/dev/null      # 복수 서비스 여부
```

| 감지 | 사용 템플릿 |
|------|-------------|
| `go.mod` | `golang_guideline/` |
| `pyproject.toml` (또는 `requirements.txt`) | `python_guideline/` |
| `CMakeLists.txt` / `vcpkg.json` | `cpp_guideline/` |

- 복수 언어가 감지되거나 아무것도 감지되지 않으면 `AskUserQuestion`으로 확인합니다.
- 서비스 디렉터리가 여럿이거나 사용자가 MSA를 언급하면 `msa_guideline/` 포함 여부를 함께 묻습니다.

---

## Phase 2 — 복사

```bash
mkdir -p docs
cp "$REPO/<lang>_guideline/CLAUDE.md" ./CLAUDE.md
cp "$REPO/<lang>_guideline/CODING_CONVENTION.md" docs/CODING_CONVENTION.md
cp "$REPO/<lang>_guideline/ISO_DOCUMENTS_CONVENTION.md" docs/ISO_DOCUMENTS_CONVENTION.md
```

MSA 포함 시 추가:

| 원본 | 대상 |
|------|------|
| `msa_guideline/CLAUDE.md` | 시스템 **상위 레포** 루트 (단일 서비스 레포면 언어판 CLAUDE.md가 루트 — 겹치면 어느 쪽을 루트에 둘지 질문) |
| `msa_guideline/MSA_ARCHITECTURE.md`, `msa_guideline/ISO_MSA_CONVENTION.md` | `docs/` |

- 이미 존재하는 파일은 건너뛰고 보고합니다(Phase 0의 판단에 따름).

---

## Phase 3 — 플레이스홀더 치환

1. 토큰 수집:

```bash
grep -ohE '\{\{[A-Z_]+\}\}' CLAUDE.md docs/CODING_CONVENTION.md docs/ISO_DOCUMENTS_CONVENTION.md | sort -u
```

2. **자동 확보 가능한 값**부터 채웁니다 (Edit로 치환):

| 토큰 | 출처 |
|------|------|
| `{{PROJECT_NAME}}` | `basename "$PWD"` |
| `{{MODULE_PATH}}` | `head -1 go.mod` 의 module 경로 |
| `{{GO_VERSION}}` / `{{PYTHON_VERSION}}` | go.mod `go` directive / pyproject `requires-python` |
| `{{TODAY}}` | `date +%F` |

3. 판단이 필요한 값(`{{PROJECT_ABBR}}`, `{{DB}}`, 인프라, 포트 등)은 `AskUserQuestion` **1회로 묶어** 질문합니다.
4. 응답을 받지 못했거나 아직 정해지지 않은 값은 **토큰을 그대로 두고** 보고서에 목록화합니다. 임의 값 창작 금지.

---

## Phase 4 — .gitignore

전역 지침(기본 분석 규칙 5)에 따라 `docs/`, `CLAUDE.md`, `.claude/`, `.codex/`를 `.gitignore`에 추가합니다.

```bash
grep -n "^docs/\|^CLAUDE\.md\|^\.claude/" .gitignore 2>/dev/null   # 이미 있는 항목은 중복 추가하지 않음
```

- 팀이 문서를 커밋해 공유하길 원하면(사용자가 밝힌 경우) 추가하지 않습니다. 어느 쪽이든 결과와 의미(문서가 로컬 전용인지)를 보고에 명시합니다.

---

## Phase 5 — 검증·보고

```bash
grep -rnE '\{\{[A-Z_]+\}\}' CLAUDE.md docs/CODING_CONVENTION.md docs/ISO_DOCUMENTS_CONVENTION.md
```

```markdown
## 배치 완료: <프로젝트명>
- 템플릿: golang_guideline (레포 커밋 `abc1234`)
- 배치: CLAUDE.md, docs/CODING_CONVENTION.md, docs/ISO_DOCUMENTS_CONVENTION.md
- 건너뜀: (기존 파일 존재 시 목록)
- 치환: 8개 토큰 완료 / 잔존 2개 (`{{DB}}`, `{{CACHE}}`) — 인프라 확정 후 채우십시오
- .gitignore: docs/·CLAUDE.md 추가(로컬 전용) | 기존 항목 존재로 생략 | 사용자 요청으로 미추가

## 다음 단계
1. 잔존 토큰 확정
2. 기존 코드가 있으면 `/project-analysis`로 현황 분석
3. 코드 작성 후 `/code-review`
```

---

## 실행 시 주의

- 기존 파일 덮어쓰기 금지. 템플릿 원본(레포) 수정 금지. 커밋·푸시 금지.
- 치환 값을 추측으로 창작하지 않습니다 — 확인 안 된 값은 토큰 유지 + 보고.
- 템플릿의 `[선택]` 절(예: MSA 확장)은 해당 없더라도 삭제하지 않고 두며, 보고에서 안내만 합니다(템플릿 구조 보존 — 삭제 여부는 사용자 판단).
