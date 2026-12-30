---
name: guideline-apply
description: 프로젝트와 하위 서비스의 C++·Go·Python·TypeScript 구성을 판별해 언어별 지침·규약·ISO 문서 템플릿을 배치한다. 기존 지침과 문서 Git 정책을 보존하고 플레이스홀더를 실제 값으로 치환한다.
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

이미 기존 파일 보존·확장 범위를 사용자가 정했다면 그 지시에 따라 진행합니다. 문서 목적지 기본값은 `docs/`이며 사용자 지정 경로가 있으면 그 경로를 사용하고 실제 링크도 맞춥니다.

---

## Phase 1 — 언어·구성 판별

```bash
rg --files --hidden -g 'go.mod' -g 'pyproject.toml' -g 'requirements.txt' \
  -g 'CMakeLists.txt' -g 'vcpkg.json' -g 'package.json' \
  -g '!**/node_modules/**' -g '!**/.next/**' -g '!**/build*/**' \
  -g '!**/.venv/**' -g '!**/vendor/**' -g '!**/vcpkg_installed/**'
git submodule status 2>/dev/null
```

| 감지 | 사용 템플릿 |
|------|-------------|
| `go.mod` | `golang_guideline/` |
| `pyproject.toml` (또는 `requirements.txt`) | `python_guideline/` |
| `CMakeLists.txt` / `vcpkg.json` | `cpp_guideline/` |
| `package.json` (TS/JS 소스·tsconfig·프레임워크 의존성 확인) | `typescript_guideline/` |

- 서브모듈과 의존성의 manifest를 적용 대상에서 제외합니다. `Interface/{golang,python,js}` 등 하위 서비스와 `package.json`의 workspaces를 확인해 실제 언어별 적용 위치를 표로 정합니다. JS만 사용하는 서비스에 TS 컴파일 옵션을 강제하지 않습니다.
- 복수 언어이면 기존 시스템 지침과 `docs/conventions/` 같은 언어별 규약 배치를 우선합니다. 상위 지침과 언어 지침을 같은 파일에 덮어쓰지 않습니다. 대상이 불분명할 때만 질문합니다.
- 서비스가 여럿이라는 이유만으로 MSA 템플릿을 적용하지 않습니다. 기존 아키텍처나 사용자 요청에 MSA가 있을 때 `msa_guideline/`을 함께 사용합니다.

---

## Phase 2 — 복사

아래 명령은 기본 `docs/` 배치 예시입니다. 사용자 지정 목적지·서비스별 규약 위치가 있으면 복사·치환·검증 명령의 모든 경로와 생성 문서의 참조 경로를 실제 위치로 맞춥니다.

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
- TypeScript 판은 `typescript_guideline/references/typescript-frameworks.md`도 규약 문서 옆 `references/typescript-frameworks.md`에 복사합니다. Next.js/NestJS 참고 절은 실제 프레임워크에 해당할 때만 적용합니다.
- 두 제품을 함께 쓰는 프로젝트에서는 공통 지침의 정본을 한 곳에 둡니다. 기존 `CLAUDE.md` → `@AGENTS.md` 연결은 유지합니다. 새 CLAUDE 정본을 배치했다면 Codex의 `AGENTS.md`에는 같은 `CLAUDE.md`와 규약을 읽도록 안내하는 짧은 진입 지침을 둡니다. Codex fallback 설정이 두 문서의 자동 병합을 뜻하지는 않습니다. 두 진입 문서에 전체 규약을 중복 복사하지 않습니다.
- 하네스 자체 배포는 원본의 `/harness-sync` 절차에서 양쪽 제품 형식으로 변환합니다. 프로젝트 산출물 `CLAUDE.md`·`AGENTS.md`의 이름이나 내용을 제품 경로 치환으로 일괄 변경하지 않습니다.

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

먼저 프로젝트 지침·기존 추적 상태·사용자 요청에서 문서 Git 정책을 확인합니다. 문서를 추적하는 프로젝트에는 제외 규칙을 추가하지 않습니다. 별도 정책이 없으면 전역 기본에 따라 `docs/`, `CLAUDE.md`, `AGENTS.md`, `.claude/`, `.codex/`의 로컬 보관 여부를 확인하고 필요한 제외 규칙만 추가합니다. 사용자가 저장소 밖 목적지를 지정했다면 그 경로를 프로젝트 `.gitignore`에 넣지 않습니다.

```bash
grep -n "^docs/\|^CLAUDE\.md\|^\.claude/" .gitignore 2>/dev/null   # 이미 있는 항목은 중복 추가하지 않음
```

- 문서를 이미 추적 중이면 `.gitignore`를 추가해도 추적이 해제되지 않습니다. `git rm --cached` 등 기존 추적 상태 변경은 수행하지 않습니다. 적용한 정책과 근거를 결과에 명시합니다.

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
