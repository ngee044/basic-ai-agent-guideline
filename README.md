# basic-ai-agent-guideline

언어별 개발 가이드라인, 코드 규약(CODING_CONVENTION), ISO 문서 규약(ISO_DOCUMENTS_CONVENTION)의 "템플릿" 모음입니다.
실제 Go/Python/C++/TypeScript 프로젝트 루트에 복사한 뒤, 프로젝트에 맞게 `{{PLACEHOLDER}}`를 채우고 수정해 사용합니다.

문서 템플릿과 함께 **Codex·Claude 공통 하네스**를 제공합니다. 정책·역할·스킬은 `global_guideline/`에서 관리하고 제품별 파일 형식과 호출 표기만 변환해 양쪽 홈에 배포합니다. 구성과 변환 규칙은 [HARNESS.md](global_guideline/HARNESS.md)를 참조합니다.

## 디렉터리 구조

| 디렉터리 | 설명 |
| --- | --- |
| `global_guideline/` | Codex·Claude 사용자 하네스의 공통 원본. 전역 지침(`CLAUDE.md`) + 하네스(`agents/`, `skills/`) + 하네스 문서(`HARNESS.md`). |
| `cpp_guideline/` | C/C++ 프로젝트 가이드라인(`CLAUDE.md`, `CODING_CONVENTION.md`, `ISO_DOCUMENTS_CONVENTION.md`). |
| `golang_guideline/` | Go(Gin) REST API 프로젝트 가이드라인(`CLAUDE.md`, `CODING_CONVENTION.md`, `ISO_DOCUMENTS_CONVENTION.md`). |
| `python_guideline/` | Python(FastAPI) REST API 프로젝트 가이드라인(`CLAUDE.md`, `CODING_CONVENTION.md`, `ISO_DOCUMENTS_CONVENTION.md`). |
| `typescript_guideline/` | TypeScript 공통 규약 3종과 Next.js/NestJS 조건부 참고자료. |
| `msa_guideline/` | 언어 독립적인 MSA(마이크로서비스) 아키텍처·ISO 문서 규약 템플릿(`CLAUDE.md`, `MSA_ARCHITECTURE.md`, `ISO_MSA_CONVENTION.md`). |

## 사용법

새 프로젝트에 적용할 때는 대상 언어 디렉터리의 파일을 다음 위치로 복사합니다.

- `CLAUDE.md` → 프로젝트 **루트**(`{{PROJECT_ROOT}}/CLAUDE.md`)
- `CODING_CONVENTION.md` → 프로젝트 **docs/** 폴더(`{{PROJECT_ROOT}}/docs/CODING_CONVENTION.md`)
- `ISO_DOCUMENTS_CONVENTION.md` → 프로젝트 **docs/** 폴더(`{{PROJECT_ROOT}}/docs/ISO_DOCUMENTS_CONVENTION.md`)

복사 후 문서 내 `{{PLACEHOLDER}}`(예: `{{PROJECT_NAME}}`, `{{MODULE_PATH}}`, `{{DB}}`)를 프로젝트 값으로 채워 사용합니다.

`global_guideline/`은 사용자 홈에 배포합니다. 기본 실행은 dry run이며 로컬 변경은 내용 해시로 감지합니다.

```bash
python3 global_guideline/scripts/sync_harness.py
python3 global_guideline/scripts/sync_harness.py --apply
```

검토된 기존 설치본의 덮어쓰기가 승인된 경우에만 `--accept-existing`을 추가합니다. 백업 후 Codex TOML 역할·스킬과 Claude Markdown 역할·스킬, 전역 지침·카탈로그를 설치합니다. 현재 공통 구성은 **스킬 9개·에이전트 13개**입니다. 모델·권한·플러그인 설정은 각 제품에서 별도 관리합니다. 배포 후 새 세션에서 인식을 확인합니다.

### TypeScript

- [CLAUDE.md](typescript_guideline/CLAUDE.md)
- [CODING_CONVENTION.md](typescript_guideline/CODING_CONVENTION.md)
- [ISO_DOCUMENTS_CONVENTION.md](typescript_guideline/ISO_DOCUMENTS_CONVENTION.md)
- [프레임워크 참고자료](typescript_guideline/references/typescript-frameworks.md)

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
| `/harness-sync` / `$harness-sync` | 공통 원본 → Codex·Claude 생성·비교·백업·배포 |

| 에이전트 | 용도 |
| --- | --- |
| `code-review-reviewer` | 결함·컨벤션·과한 구현 리뷰 (읽기 전용) |
| `code-review-author` | 리뷰 대응 지침(반영/부분반영/반박/보류 판정) |
| `code-researcher` | std·외부 API 사실 확정 (출처·툴체인 실측) |
| `structure-reviewer` | 중복·구조·추상화 과잉 (읽기 전용) |
| `cpp-build-verifier` | 빌드·테스트 검증 (읽기 전용) |
| `dead-code-hunter` | 데드 코드·미구현 탐지 (읽기 전용) |
| `iso-doc-writer` | ISO 문서·task list 작성 (지정된 문서 경로만 수정) |
| `go-build-verifier` | Go 게이트(gofmt·vet·lint·build·test -race) 실행·분류 (읽기 전용) |
| `python-check-verifier` | Python 게이트(ruff·mypy·pytest) 실행·분류 (읽기 전용) |
| `doc-traceability-auditor` | ISO 문서 추적성 독립 감사 (읽기 전용) |
| `security-reviewer` | 시크릿·인젝션·인가 누락·TLS 보안 리뷰 (읽기 전용) |
| `test-gap-analyzer` | 테스트 갭 분석·TC 후보 제안 (읽기 전용) |
| `typescript-check-verifier` | TS/JS 실제 typecheck·lint·build·test·기존 E2E 검사 |
