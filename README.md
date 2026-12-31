# basic-ai-agent-guideline

언어별 개발 가이드라인과 코드 규약(CODING_CONVENTION)의 "템플릿" 모음입니다.
실제 Go/Python/C++/TypeScript 프로젝트 루트에 복사한 뒤, 프로젝트에 맞게 `{{PLACEHOLDER}}`를 채우고 수정해 사용합니다.

문서 템플릿과 함께 **Codex·Claude 공통 하네스**를 제공합니다. 정책·역할·스킬은 `global_guideline/`에서 관리하고 제품별 파일 형식과 호출 표기만 변환해 양쪽 홈에 배포합니다. 구성과 변환 규칙은 [HARNESS.md](global_guideline/HARNESS.md)를 참조합니다.

## SDD 빠른 시작

코드를 쓰기 전에 목표와 설계를 문서로 확정하는 개발 방식(SDD, Spec Driven Development)을 자기 PC에 설치하고 프로젝트에 적용하는 순서입니다.

**준비물:** Git, Python 3.9 이상, Node.js(20.17+, 22.13+, 23.5+ 중 하나), Claude Code 또는 Codex. macOS에서 확인했으며 Linux와 Windows는 확인하지 않았습니다.

### 1. 내 PC에 설치 (PC마다 한 번)

```bash
git clone https://github.com/ngee044/basic-ai-agent-guideline.git
cd basic-ai-agent-guideline

# 하네스: --apply 없이 실행하면 설치될 파일만 보여 줍니다
python3 global_guideline/scripts/sync_harness.py --profile sdd
python3 global_guideline/scripts/sync_harness.py --profile sdd --apply

# OpenGoal(/opgl:* 명령): 외부 npm 패키지 @opellen/opengoal 1.2.0을 내려받아 실행합니다
python3 global_guideline/skills/sdd-apply/scripts/install_opengoal.py --apply
```

`--profile sdd`는 SDD에 필요한 스킬 3개와 에이전트 11개만 설치하고, 이미 쓰고 있는 `~/.claude/CLAUDE.md`와 `~/.codex/AGENTS.md`는 건드리지 않습니다. 다른 범위는 아래 [하네스 설치 범위](#하네스-설치-범위)에 있습니다. OpenGoal을 한 제품에만 설치하려면 `--tools claude`나 `--tools codex`를 붙입니다.

### 2. 프로젝트에 적용 (프로젝트마다 한 번)

프로젝트 폴더에서 **새 세션**을 열고 `/sdd-apply`(Codex는 `$sdd-apply`)를 실행합니다. `docs/CONTEXT.md`와 `docs/sdd-workflow.md`가 생기고, 이미 있는 `CLAUDE.md`·`AGENTS.md`에 안내가 추가됩니다. 두 문서가 없으면 새로 만들지 물어봅니다.

### 3. 첫 목표 시작

새 세션에서 아래 순서로 진행합니다. 전체 순서는 프로젝트의 `docs/sdd-workflow.md`에 있습니다.

```text
/opgl:scout                          현재 맥락 확인
/opgl:goal init "<무엇을, 왜>"        목표 작성 → 검토
/opgl:design init                    설계 작성 → 검토 → 사용자 확정
/opgl:go                             구현
```

### 팀원과 함께 쓰기

- `docs/`를 Git으로 공유하는 프로젝트이면 팀원은 1번만 하면 됩니다. 설치 방법은 `docs/sdd-workflow.md`의 '준비' 절에도 있습니다.
- OpenGoal 명령까지 저장소에 넣으려면 프로젝트에 설치한 뒤 새로 생긴 `.claude/`와 `.codex/` 파일을 커밋합니다. 그러면 팀원은 OpenGoal을 따로 설치하지 않아도 됩니다. `.gitignore`가 두 폴더를 제외하는지 먼저 확인합니다.

```bash
python3 global_guideline/skills/sdd-apply/scripts/install_opengoal.py --root /프로젝트/경로 --apply
```

## 디렉터리 구조

| 디렉터리 | 설명 |
| --- | --- |
| `global_guideline/` | Codex·Claude 사용자 하네스의 공통 원본. 전역 지침(`CLAUDE.md`) + 하네스(`agents/`, `skills/`) + 하네스 문서(`HARNESS.md`). |
| `cpp_guideline/` | C/C++ 프로젝트 가이드라인(`CLAUDE.md`, `CODING_CONVENTION.md`). |
| `golang_guideline/` | Go(Gin) REST API 프로젝트 가이드라인(`CLAUDE.md`, `CODING_CONVENTION.md`). |
| `python_guideline/` | Python(FastAPI) REST API 프로젝트 가이드라인(`CLAUDE.md`, `CODING_CONVENTION.md`). |
| `typescript_guideline/` | TypeScript 공통 규약 2종과 Next.js/NestJS 조건부 참고자료. |
| `msa_guideline/` | 언어 독립적인 MSA(마이크로서비스) 아키텍처 템플릿(`CLAUDE.md`, `MSA_ARCHITECTURE.md`). |

## 사용법

새 프로젝트에 적용할 때는 대상 언어 디렉터리의 파일을 다음 위치로 복사합니다.

- `CLAUDE.md` → 프로젝트 **루트**(`{{PROJECT_ROOT}}/CLAUDE.md`)
- `CODING_CONVENTION.md` → 프로젝트 **docs/** 폴더(`{{PROJECT_ROOT}}/docs/CODING_CONVENTION.md`)

복사 후 문서 내 `{{PLACEHOLDER}}`(예: `{{PROJECT_NAME}}`, `{{MODULE_PATH}}`, `{{DB}}`)를 프로젝트 값으로 채워 사용합니다.

### 하네스 설치 범위

`global_guideline/`은 사용자 홈에 배포합니다. 기본 실행은 dry run이며 로컬 변경은 내용 해시로 감지합니다.

```bash
python3 global_guideline/scripts/sync_harness.py
python3 global_guideline/scripts/sync_harness.py --apply
```

| `--profile` | 설치하는 것 |
| --- | --- |
| `full` (기본) | 전역 지침, 스킬 9개, 에이전트 11개 |
| `skills` | 전역 지침(`CLAUDE.md`·`AGENTS.md`)을 뺀 전체 |
| `sdd` | `sdd-apply`·`code-review`·`harness-sync`와 에이전트 11개 |

고른 범위는 기록되므로 다음부터는 `--profile` 없이 실행해도 같은 범위로 갱신합니다. 범위를 좁히면 그 밖의 설치된 파일은 남지만 더 이상 갱신되지 않습니다. 최신 내용으로 갱신하려면 `git pull` 후 `--apply`를 실행합니다. `HARNESS.md`는 어느 범위에서나 설치합니다.

검토된 기존 설치본의 덮어쓰기가 승인된 경우에만 `--accept-existing`을 추가합니다. 백업 후 Codex TOML 역할·스킬과 Claude Markdown 역할·스킬, 전역 지침·카탈로그를 설치합니다. 현재 공통 구성은 **스킬 9개·에이전트 11개**입니다. 모델·권한·플러그인 설정은 각 제품에서 별도 관리합니다. 배포 후 새 세션에서 인식을 확인합니다.

### TypeScript

- [CLAUDE.md](typescript_guideline/CLAUDE.md)
- [CODING_CONVENTION.md](typescript_guideline/CODING_CONVENTION.md)
- [프레임워크 참고자료](typescript_guideline/references/typescript-frameworks.md)

MSA(마이크로서비스) 시스템에 적용할 때는 `msa_guideline/`(공용 MSA 템플릿)과 각 서비스가 사용하는 언어 guideline(`golang_guideline/`, `python_guideline/`, `cpp_guideline/`)을 함께 사용합니다.

## 언어별 파일 링크

### Go(Gin)

- [golang_guideline/CLAUDE.md](golang_guideline/CLAUDE.md)
- [golang_guideline/CODING_CONVENTION.md](golang_guideline/CODING_CONVENTION.md)

### Python(FastAPI)

- [python_guideline/CLAUDE.md](python_guideline/CLAUDE.md)
- [python_guideline/CODING_CONVENTION.md](python_guideline/CODING_CONVENTION.md)

### C/C++

- [cpp_guideline/CLAUDE.md](cpp_guideline/CLAUDE.md)
- [cpp_guideline/CODING_CONVENTION.md](cpp_guideline/CODING_CONVENTION.md)

### MSA(공용)

- [msa_guideline/CLAUDE.md](msa_guideline/CLAUDE.md)
- [msa_guideline/MSA_ARCHITECTURE.md](msa_guideline/MSA_ARCHITECTURE.md)

### 전역 지침 · 하네스

- [global_guideline/CLAUDE.md](global_guideline/CLAUDE.md) — 전역 지침(`~/.claude/CLAUDE.md`)
- [global_guideline/HARNESS.md](global_guideline/HARNESS.md) — 하네스 카탈로그(설치·스킬·에이전트·확장 규칙·검증 결과)

| 스킬 | 용도 |
| --- | --- |
| `/code-review` | 변경 코드 리뷰 → 반영/반박 판정 → 빌드 검증 (PR 단위/커밋 단위 자동 판별) |
| `/project-analysis` | 컨셉 확정 → 리팩토링·데드 코드 점검 → `docs/task_list.md` 작성 (코드 수정 없음) |
| `/cpp-project-init` | clone된 빈 저장소에 C++(CMake + vcpkg) **최소 골격** 생성 |
| `/create-cpp-project` | 실측 규약 기반 C++ 프로젝트 생성 — 아키타입(app/modular-app/library) 선택, 모듈 분리, `…Lib` 테스트 분리, 빌드 검증 |
| `/create-sample-project` | 라이브러리 사용법 안내용 샘플을 `Samples/`에 하나 생성 → 빌드·실행 검증 → `/code-review` → 사용자 최종 결정 |
| `/guideline-apply` | 대상 프로젝트에 언어별 가이드라인 배치 → 플레이스홀더 치환 → 잔존 토큰 검증 |
| `/sdd-apply` / `$sdd-apply` | 대상 프로젝트에 OpenGoal 기반 SDD 절차 적용 → 문서 Git 정책 판별(공유/로컬) → `docs/CONTEXT.md`·`docs/sdd-workflow.md` 배치 → 진입 지침 연결 |
| `/msa-contract-check` | 서비스 간 계약(proto/OpenAPI/이벤트) 하위호환 파괴 검사 + consumer 영향 실측 |
| `/harness-sync` / `$harness-sync` | 공통 원본 → Codex·Claude 생성·비교·백업·배포 |

| 에이전트 | 용도 |
| --- | --- |
| `code-review-reviewer` | 결함·컨벤션·과한 구현 리뷰 (읽기 전용) |
| `code-review-author` | 리뷰 대응 지침(반영/부분반영/반박/보류 판정) |
| `code-researcher` | std·외부 API 사실 확정 (출처·툴체인 실측) |
| `structure-reviewer` | 중복·구조·추상화 과잉 (읽기 전용) |
| `cpp-build-verifier` | 빌드·테스트 검증 (읽기 전용) |
| `dead-code-hunter` | 데드 코드·미구현 탐지 (읽기 전용) |
| `go-build-verifier` | Go 게이트(gofmt·vet·lint·build·test -race) 실행·분류 (읽기 전용) |
| `python-check-verifier` | Python 게이트(ruff·mypy·pytest) 실행·분류 (읽기 전용) |
| `security-reviewer` | 시크릿·인젝션·인가 누락·TLS 보안 리뷰 (읽기 전용) |
| `test-gap-analyzer` | 테스트 갭 분석·TC 후보 제안 (읽기 전용) |
| `typescript-check-verifier` | TS/JS 실제 typecheck·lint·build·test·기존 E2E 검사 |
