# basic-ai-agent-guideline

언어별 개발 가이드라인, 코드 규약(CODING_CONVENTION), ISO 문서 규약(ISO_DOCUMENTS_CONVENTION)의 "템플릿" 모음입니다.
실제 Go/Python/C++ 프로젝트 루트에 복사한 뒤, 프로젝트에 맞게 `{{PLACEHOLDER}}`를 채우고 수정해 사용합니다.

문서 템플릿과 함께 **Claude Code 하네스**(`~/.claude/`에 배치하는 에이전트·스킬)도 포함합니다. 하네스는 **Claude Code 전용**입니다(스킬·에이전트는 Claude Code의 로딩 메커니즘에 의존). 다른 AI 도구(Codex CLI 등)와 병용하는 프로젝트에는 도구 중립적인 `AGENTS.md`를 별도로 두며, `/create-cpp-project`가 이를 옵션 산출물로 지원합니다. 문서가 "무엇을 지켜야 하는가"를 규정한다면, 하네스는 그 지침을 실제로 수행하는 절차(`/code-review`, `/project-analysis`, `/cpp-project-init`)와 담당 에이전트를 제공합니다. 상세는 [global_guideline/HARNESS.md](global_guideline/HARNESS.md)를 참조합니다.

## 디렉터리 구조

| 디렉터리 | 설명 |
| --- | --- |
| `global_guideline/` | 사용자 전역 설정(`~/.claude/`) 사본. 전역 지침(`CLAUDE.md`) + 하네스(`agents/`, `skills/`) + 하네스 문서(`HARNESS.md`). |
| `cpp_guideline/` | C/C++ 프로젝트 가이드라인(`CLAUDE.md`, `CODING_CONVENTION.md`, `ISO_DOCUMENTS_CONVENTION.md`). |
| `golang_guideline/` | Go(Gin) REST API 프로젝트 가이드라인(`CLAUDE.md`, `CODING_CONVENTION.md`, `ISO_DOCUMENTS_CONVENTION.md`). |
| `python_guideline/` | Python(FastAPI) REST API 프로젝트 가이드라인(`CLAUDE.md`, `CODING_CONVENTION.md`, `ISO_DOCUMENTS_CONVENTION.md`). |
| `msa_guideline/` | 언어 독립적인 MSA(마이크로서비스) 아키텍처·ISO 문서 규약 템플릿(`CLAUDE.md`, `MSA_ARCHITECTURE.md`, `ISO_MSA_CONVENTION.md`). |

## 사용법

새 프로젝트에 적용할 때는 대상 언어 디렉터리의 파일을 다음 위치로 복사합니다.

- `CLAUDE.md` → 프로젝트 **루트**(`{{PROJECT_ROOT}}/CLAUDE.md`)
- `CODING_CONVENTION.md` → 프로젝트 **docs/** 폴더(`{{PROJECT_ROOT}}/docs/CODING_CONVENTION.md`)
- `ISO_DOCUMENTS_CONVENTION.md` → 프로젝트 **docs/** 폴더(`{{PROJECT_ROOT}}/docs/ISO_DOCUMENTS_CONVENTION.md`)

복사 후 문서 내 `{{PLACEHOLDER}}`(예: `{{PROJECT_NAME}}`, `{{MODULE_PATH}}`, `{{DB}}`)를 프로젝트 값으로 채워 사용합니다.

`global_guideline/`은 프로젝트가 아닌 **사용자 홈(`~/.claude/`)** 에 배치합니다.

```bash
mkdir -p ~/.claude
cp global_guideline/CLAUDE.md ~/.claude/CLAUDE.md      # 전역 지침
cp -R global_guideline/agents ~/.claude/agents          # 하네스 에이전트 12개
cp -R global_guideline/skills ~/.claude/skills          # 하네스 스킬 9개
chmod +x ~/.claude/skills/cpp-project-init/scripts/ask_submodule.sh
chmod +x ~/.claude/skills/create-cpp-project/scripts/verify_project.sh
```

하네스는 **새 세션에서 로딩**됩니다. 복사 후 세션을 다시 시작하면 `/code-review`, `/project-analysis`, `/cpp-project-init` 등 아래 표의 스킬을 호출할 수 있습니다. 이후 하네스를 수정했을 때의 재동기화는 `/harness-sync`로 수행합니다. 특정 프로젝트에만 적용하려면 같은 구조를 `{{PROJECT_ROOT}}/.claude/` 하위에 둡니다(이때 `.claude/`는 `.gitignore` 대상).

MSA(마이크로서비스) 시스템에 적용할 때는 `msa_guideline/`(공용 MSA 템플릿)과 각 서비스가 사용하는 언어 guideline(`golang_guideline/`, `python_guideline/`, `cpp_guideline/`)을 함께 사용합니다.

## 언어별 파일 링크

### Go(Gin)

- [golang_guideline/CLAUDE.md](golang_guideline/CLAUDE.md)
- [golang_guideline/CODING_CONVENTION.md](golang_guideline/CODING_CONVENTION.md)
- [golang_guideline/ISO_DOCUMENTS_CONVENTION.md](golang_guideline/ISO_DOCUMENTS_CONVENTION.md)

### Python(FastAPI)

- [python_guideline/CLAUDE.md](python_guideline/CLAUDE.md)
- [python_guideline/CODING_CONVENTION.md](python_guideline/CODING_CONVENTION.md)
- [python_guideline/ISO_DOCUMENTS_CONVENTION.md](python_guideline/ISO_DOCUMENTS_CONVENTION.md)

### C/C++

- [cpp_guideline/CLAUDE.md](cpp_guideline/CLAUDE.md)
- [cpp_guideline/CODING_CONVENTION.md](cpp_guideline/CODING_CONVENTION.md)
- [cpp_guideline/ISO_DOCUMENTS_CONVENTION.md](cpp_guideline/ISO_DOCUMENTS_CONVENTION.md)

### MSA(공용)

- [msa_guideline/CLAUDE.md](msa_guideline/CLAUDE.md)
- [msa_guideline/MSA_ARCHITECTURE.md](msa_guideline/MSA_ARCHITECTURE.md)
- [msa_guideline/ISO_MSA_CONVENTION.md](msa_guideline/ISO_MSA_CONVENTION.md)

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
| `/doc-sync` | 코드 변경 → 갱신 필요 문서 판정 → `iso-doc-writer` 갱신 → `doc-traceability-auditor` 독립 감사 |
| `/msa-contract-check` | 서비스 간 계약(proto/OpenAPI/이벤트) 하위호환 파괴 검사 + consumer 영향 실측 |
| `/harness-sync` | 레포 `global_guideline/` ↔ 설치본 `~/.claude/` 비교·동기화 + 문서 정합성 검사 |

| 에이전트 | 용도 |
| --- | --- |
| `code-review-reviewer` | 결함·컨벤션·과한 구현 리뷰 (읽기 전용) |
| `code-review-author` | 리뷰 대응 지침(반영/부분반영/반박/보류 판정) |
| `code-researcher` | std·외부 API 사실 확정 (출처·툴체인 실측) |
| `structure-reviewer` | 중복·구조·추상화 과잉 (읽기 전용) |
| `cpp-build-verifier` | 빌드·테스트 검증 (읽기 전용) |
| `dead-code-hunter` | 데드 코드·미구현 탐지 (읽기 전용) |
| `iso-doc-writer` | ISO 문서·task list 작성 (`docs/`만 수정) |
| `go-build-verifier` | Go 게이트(gofmt·vet·lint·build·test -race) 실행·분류 (읽기 전용) |
| `python-check-verifier` | Python 게이트(ruff·mypy·pytest) 실행·분류 (읽기 전용) |
| `doc-traceability-auditor` | ISO 문서 추적성 독립 감사 (읽기 전용) |
| `security-reviewer` | 시크릿·인젝션·인가 누락·TLS 보안 리뷰 (읽기 전용) |
| `test-gap-analyzer` | 테스트 갭 분석·TC 후보 제안 (읽기 전용) |
