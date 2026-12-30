# Codex·Claude 공통 하네스 (Agents / Skills)

사용자 전역(`~/.codex/`, `~/.claude/`)에 배포하는 **실행 가능한 하네스**입니다. `CLAUDE.md`가 "무엇을 지켜야 하는가"(지침)라면, 하네스는 "그 지침을 어떤 절차로 수행하는가"(스킬)와 "누가 수행하는가"(에이전트)를 담습니다.

`global_guideline/CLAUDE.md`의 **기본 분석 규칙**은 `/project-analysis`로, **검증 과정**은 `/code-review`로 수행합니다. 두 스킬이 그 절차의 구현체입니다.

---

## 1. 설치

`global_guideline/`을 공통 원본으로 관리하며 아래 도구로 두 제품에 배포합니다. 기본 실행은 비교만 수행합니다.

```bash
python3 global_guideline/scripts/sync_harness.py
python3 global_guideline/scripts/sync_harness.py --apply
```

기존 로컬 변경은 내용 해시로 감지하고 쓰기 전에 충돌로 보고합니다. 검토된 덮어쓰기가 사용자 요청에 포함될 때만 `--accept-existing`을 추가합니다. 덮어쓰기 전 `.codex/backups/harness-sync-<timestamp>/`에 백업합니다. 설정·인증·이력·플러그인과 설치본에만 있는 파일은 보존합니다.

| 구성 | Codex | Claude Code |
|---|---|---|
| 전역 지침 | `~/.codex/AGENTS.md` | `~/.claude/CLAUDE.md` |
| 에이전트 13개 | `~/.codex/agents/<name>.toml` | `~/.claude/agents/<name>.md` |
| 스킬 9개 | `~/.codex/skills/<name>/SKILL.md`, `$<name>` | `~/.claude/skills/<name>/SKILL.md`, `/<name>` |
| 공통 카탈로그 | `~/.codex/HARNESS.md` | `~/.claude/HARNESS.md` |
| 배포 기준 해시 | `~/.codex/harness-manifest.json` | `~/.claude/harness-manifest.json` |

하네스 파일을 수정한 뒤 새 세션에서 전역 지침·스킬·역할 인식을 확인합니다. Codex fallback `CLAUDE.md`는 같은 디렉터리의 `AGENTS.md`와 자동 병합되지 않습니다. 프로젝트에서 공통 정본을 명시하고 양쪽 진입 지침이 이를 따르게 합니다.

---

## 2. 스킬 (사용자 호출: `/<name>`)

| 스킬 | 호출 | 목적 | 코드 수정 |
|------|------|------|-----------|
| `code-review` | `/code-review` | 추가·수정한 코드를 리뷰하고 반영/반박까지 완료 | 함 (main session이 판정 후) |
| `project-analysis` | `/project-analysis` | 컨셉 확정 → 리팩토링·데드 코드 점검 → 개선 task list 작성 | **안 함** (지정된 문서 경로만 작성) |
| `cpp-project-init` | `/cpp-project-init` | clone된 빈 저장소에 C++ **최소 골격**(`src/` 단일 실행 파일) 생성 | 신규 파일 생성 |
| `create-cpp-project` | `/create-cpp-project` | 실측 규약 기반 C++ 프로젝트 생성. 아키타입(app/modular-app/library) 선택 + 모듈 분리 + `…Lib` 테스트 분리 + `test.sh`/docker/CI 선택 | 신규 파일 생성 |
| `create-sample-project` | `/create-sample-project` | 라이브러리 사용법 안내용 샘플을 `Samples/<이름>/`에 **하나** 생성 → 빌드·실행 검증 → `/code-review` → 사용자 최종 결정 | 신규 파일 생성 (`Samples/CMakeLists.txt`는 등록 블록 추가만) |
| `guideline-apply` | `/guideline-apply` | 대상 프로젝트에 언어별 가이드라인 배치 + 플레이스홀더 치환·검증 | 신규 파일 생성 (기존 파일 덮어쓰기 금지) |
| `doc-sync` | `/doc-sync` | 변경 범위 → 갱신 필요 문서 판정 → `iso-doc-writer` 갱신 → `doc-traceability-auditor` 독립 감사 | **안 함** (지정된 문서 경로만 갱신) |
| `msa-contract-check` | `/msa-contract-check` | 서비스 간 계약(proto/OpenAPI/이벤트)의 하위호환 파괴 검사 + consumer 영향 실측 | **안 함** |
| `harness-sync` | `/harness-sync` / `$harness-sync` | 공통 원본 → Codex·Claude 생성·비교·백업·배포·정합성 검사 | 하네스 파일 갱신 |

### 2.1 `/code-review`

```mermaid
sequenceDiagram
    participant M as main session
    participant R as code-review-reviewer
    participant S as structure-reviewer
    participant B as 언어별 verifier
    M->>M: 범위 판별 (PR 단위 / 커밋 단위) + 규약 로드
    par 병렬 리뷰
        M->>R: diff 범위 + 규약 + 변경 의도
        M->>S: 중복·구조 점검
    end
    R-->>M: findings (확신도 0~100)
    S-->>M: 중복·구조 권고 (비용·영향 포함)
    M->>M: 통합·중복 제거·교차 검증
    M->>M: code-review-author 지침으로 반영/반박 판정
    M->>B: 빌드·테스트 검증 요청
    B-->>M: 빌드 결과 · 에러 원인
    M-->>M: 최종 보고 (커밋은 사용자가 직접)
```

- **범위 판별**: 작업 브랜치 ≠ 기본 브랜치 → PR 단위(`merge-base..HEAD` + 미커밋 변경). 기본 브랜치에서 작업 → 커밋 단위(미커밋 변경, 없으면 `HEAD` 커밋).
- 조건부 추가 에이전트: 표준/외부 API가 쟁점이면 `code-researcher`, 신규 클래스·빈 구현이 있으면 `dead-code-hunter`, 인증·입력 처리·시크릿·외부 호출 변경이면 `security-reviewer`.
- 빌드 게이트(Phase 4)는 언어로 분기합니다: C++ → `cpp-build-verifier`, Go → `go-build-verifier`, Python → `python-check-verifier`, TypeScript/JavaScript → `typescript-check-verifier`. 혼합 프로젝트는 언어별로 각각 실행합니다.
- 리뷰 후 **지침서(`code-review-author`) 적용 → 재실행 더블체크**가 전역 지침의 검증 절차입니다.

### 2.2 `/project-analysis`

1. **컨셉 파악** — README·docs·CMake·진입점·커밋 흐름을 읽고 3~6줄로 요약해 **사용자 확인을 먼저 받습니다**(컨셉 오인 시 이후 판정 전부 무효).
2. **병렬 점검** — `structure-reviewer`, `dead-code-hunter`, `code-review-reviewer`(최근 커밋), 언어별 verifier(`cpp-build-verifier`/`go-build-verifier`/`python-check-verifier`/`typescript-check-verifier`).
3. **판정** — 실제 시나리오 여부·컨셉 정합성·비용/위험을 확인해 P0(동작하지 않는 기능) ~ P3(정리)로 분류.
4. **산출** — `docs/project_analysis.md`, `docs/task_list.md`. 컨셉 확장이 필요한 항목은 task가 아니라 **"사용자 논의 필요"** 로 분리.

### 2.3 `/cpp-project-init`

CppToolkit submodule 포함 여부를 물은 뒤(기본값 포함), CMake + vcpkg(`~/vcpkg`) 기반 win/mac/ubuntu 프로젝트를 생성하고 **실제 빌드로 검증**합니다.

생성물: `CMakeLists.txt`, `src/`, `tests/`(gtest), `build.sh`(루트), `scripts/build.bat`, `custom-triplets/arm64-osx.cmake`, `vcpkg.json`, `.clang-format`, `.gitignore`, `README.md`, `CLAUDE.md`, `.github/PULL_REQUEST_TEMPLATE.md`, `docs/project_concept.md`, `docs/code_convention.md`.

- 규칙: 루트에는 `build.sh`만 두고, 나머지 실행 스크립트는 `scripts/` 하위.
- `.gitignore`에 `docs/`, `CLAUDE.md`, `.claude/`, `.codex/` 포함 → 문서·지침은 로컬 전용.
- ISO 문서(SRS/SAD/STP/RTM/SPR)는 **생성 시점에 만들지 않습니다.** 요구사항 없는 빈 문서는 과한 산출물이므로, 요구사항 확정 후 `iso-doc-writer`로 작성합니다.

### 2.4 `/create-cpp-project`

`/cpp-project-init` 이 "최소 골격"이라면 이 스킬은 **사용자의 실제 포트폴리오 프로젝트 규약을 그대로 재현**합니다. 템플릿을 창작하지 않고 `~/yirang-fs-queue`(2026-08-05) · `~/CppToolkit`(2026-08-03, 메인 포트폴리오) · `~/yirang-taskforge`(2026-07-28) · `~/yirang-onnx`(2026-07-21)에서 원문을 추출했으며, 근거는 `references/conventions.md`에 `파일:줄` 로 남습니다. 규약이 갈리면 최신 프로젝트를 우선합니다. 추출 시점 이후 원본 프로젝트에서 확립된 규약은 근거 커밋을 행에 명시해 `references/conventions.md` §2에 증분 추가합니다(D-34~D-35: yirang-fs-queue `5b6aacd`·`7dcead2`, 2026-08-30 — using 디렉티브 상세, 상주 잡 등록).

아키타입 3종(원본 프로젝트):

| 아키타입 | 원본 | 구성 |
|----------|------|------|
| `app` | yirang-taskforge | 실행 파일 1개 (`Main/`) |
| `modular-app` (기본) | yirang-fs-queue | 집계 라이브러리 + 실행 파일 + `Samples/` + `Tests/` |
| `library` | CppToolkit | 모듈별 `option()` 로 on/off 하는 라이브러리 묶음 + `Samples/` |

구조 명칭을 **Modular Architecture**(모듈 단위로 분리된 구조) / **Component-Based Architecture**(기능 컴포넌트 중심 구조)로 고정하고, 이를 `docs/ARCHITECTURE_STYLE.md`로 문서화합니다. 폴더 구조를 "오케스트레이션 패턴"이라고 부르지 않습니다(그 용어는 서비스 간 조정·워크플로우 제어를 가리키므로 구조 이름으로는 과장). 런타임 작업 조정을 설명할 때만 `orchestration`을 씁니다.

핵심 규약(전부 실측):

- 최상위(또는 집계 디렉터리 하위) 디렉터리 1개 = CMake 타겟 1개 = 기능 컴포넌트 1개. 헤더·소스 동거, `include/` 없음, `target_include_directories(... PUBLIC ${CMAKE_CURRENT_SOURCE_DIR})` → flat include.
- 실행 파일은 `main.cpp` 만 컴파일하고 나머지는 `<Target>Lib`(STATIC)으로 분리 → `Tests/` 가 이를 링크.
- 소스 명시 나열(`file(GLOB)` 금지), 출력 `build/out`·`build/lib`, 리소스는 POST_BUILD `copy_if_different`.
- vcpkg manifest(`builtin-baseline` + `dependencies`), 툴체인은 `build.sh` 가 6경로 탐색해 주입, macOS는 SDK 프로브 + `custom-triplets/arm64-osx.cmake` 의 `SDKROOT` 릴레이.
- 오류는 `std::expected<T, std::string>`(CppToolkit API와 일치), 후행 반환 타입, `(void)` 명시, 멤버 `member_`, 탭 + Allman + 170컬럼.
- `find_package` 는 **링크하는 디렉터리마다** 호출합니다. IMPORTED 타겟은 디렉터리 스코프이며, 형제 디렉터리에서 한 호출은 보이지 않습니다(이 스킬 검증 중 실제로 configure 실패로 재현).

`scripts/verify_project.sh` 가 빌드 전에 12개 정적 검사(잔존 토큰, `.clang-format` 유효성, GLOB, CMake 탭 들여쓰기, `add_subdirectory` 대상 실재, 소스 목록 실재, 셸 문법, 실행 권한, JSON 유효성, `.gitignore` 필수 항목, `Tests` 등록 정합성, overlay triplet)를 돌립니다. 이후 `./build.sh` + `ctest --no-tests=error` + `clang-format --dry-run --Werror` 가 완료 조건입니다.

### 2.5 `/create-sample-project`

라이브러리의 **사용법 안내 산출물**을 만듭니다. 대상 라이브러리를 지정받지 않으면 "샘플이 없는 CMake 라이브러리 타겟"을 실측해 후보로 제시하고 질문합니다. **한 번에 하나만** 작업하며, 여러 개를 고르면 첫 대상만 완료하고 나머지는 대기 목록으로 보고합니다.

절차: 대상 확정(질문) → 규약 실측 → `code-researcher`로 API 사실 확정 → 생성 → `cpp-build-verifier`로 빌드·실행 검증 → `/code-review` → `iso-doc-writer`로 문서 갱신 → **사용자 최종 결정(유지/수정/폐기)**.

코드 산출물은 `Samples/<이름>/<이름>.cpp`, `Samples/<이름>/CMakeLists.txt`, `Samples/CMakeLists.txt` 등록 블록 3개(+선택 `README.md`)뿐입니다. 다만 **샘플 추가는 CMake 등록으로 끝나지 않습니다** — 대상 프로젝트의 샘플 등록 절차(예: CppToolkit `docs/module_usage_guide.md` §5.3 절차 6 → `docs/sample_test_cases.md` TC 추가)를 Phase 2에서 확인해 Phase 7에서 이행합니다. **라이브러리 본체와 기존 샘플은 수정하지 않으며**, 본체 결함을 발견하면 고치지 않고 보고해 사용자 판단을 받습니다.

규약은 `skills/create-sample-project/references/sample-conventions.md`에 실측(`파일:줄`)으로 있습니다 — CppToolkit `Samples/` 9개(13줄 고정 CMake 골격, 모듈 옵션 AND `BUILD_SAMPLES` 조건부 등록, 샘플 내 `find_package` 0건, 폴더명 ≠ 링크 타겟명)와 yirang-fs-queue 변형(kebab-case 이름, 다중 파일, 직접 `find_package`)의 차이를 표로 대조합니다. 대상 프로젝트에 기존 샘플이 있으면 **그 패턴이 1순위**이고 참조 문서는 그 다음입니다. `examples/`를 쓰는 프로젝트(`~/yirang-onnx`)는 그 이름을 유지합니다.

리뷰 단계에서는 **샘플이라는 성격을 `/code-review`에 명시**합니다 — 샘플 간 의도적 중복은 지적 대상이 아니고(각 샘플은 독립 실행 가능해야 함), 판정 기준은 "재사용 가능한가"가 아니라 "사용법이 정확하고 복사해 쓸 수 있는가"입니다. 반면 하드코딩된 접속 정보, 누락된 `std::expected` 분기, 잘못된 종료 API는 정상 지적 대상입니다.

### 2.6 `/guideline-apply`

루트·하위 서비스의 언어를 판별(`go.mod`/`pyproject.toml`/`CMakeLists.txt`/`package.json`)해 해당 guideline 3종을 배치하고(`CLAUDE.md` 루트, 규약 2종 `docs/`), 자동 확보 값 + 인터뷰 1회로 플레이스홀더를 치환합니다. 잔존 토큰은 임의로 채우지 않고 보고합니다. 문서 Git 정책은 프로젝트 지침과 기존 추적 상태를 따르며, MSA 시스템이면 `msa_guideline/`도 함께 배치합니다. **기존 파일은 덮어쓰지 않습니다.**

### 2.7 `/doc-sync`

변경 diff를 유형별로 판정(인터페이스 → SAD·RTM, 결함 수정 → SPR 등)해 갱신 대상 문서를 정한 뒤 `iso-doc-writer`로 갱신하고, **`doc-traceability-auditor`로 독립 감사**해 더블체크합니다(작성자·감사자 분리). 감사 → 재수정 루프는 1회로 제한합니다. 갱신 대상이 없으면 없다고 보고하고 종료합니다 — 불필요한 문서를 만들지 않습니다.

### 2.8 `/msa-contract-check`

provider·consumer 경로와 계약 파일을 받아 `buf breaking`(proto)·`oasdiff`(OpenAPI)로 하위호환 파괴를 검사하고, 도구 부재·암묵 계약은 판정표 기반 수동 대조로 폴백합니다. 파괴적 변경마다 consumer 사용처를 grep으로 실측합니다. consumer 경로가 없으면 "영향 미검증"으로 보고합니다(통과 표기 금지). `msa_guideline/ISO_MSA_CONVENTION.md` 계약 검사 절의 실행 수단입니다.

### 2.9 `/harness-sync`

공통 원본에서 Codex·Claude 파일을 생성하여 비교·백업·배포합니다. 이전 배포 해시와 실제 내용을 비교하고 로컬 변경은 검토된 범위에서만 반영합니다. 설치본에만 있는 파일은 유지합니다. 동기화 후 파일명 = frontmatter `name`, 리뷰 계열 Edit/Write 부재, 문서의 개수 표기를 정합성 검사합니다. `~/.claude/`의 하네스 외 파일은 건드리지 않습니다.

---

## 3. 에이전트

| 에이전트 | 역할 | 파일 수정 권한 |
|----------|------|----------------|
| `code-review-reviewer` | 결함·컨벤션 위반·과한 구현·빌드 영향. 확신도 0~100 부여, 25 이하 미보고 | **없음** |
| `code-review-author` | 작성자 측 지침. finding을 검증해 반영/부분반영/반박/보류 판정. main session이 지침서로 Read | 있음 |
| `code-researcher` | std/외부 API 사실 확정. 표준 버전·툴체인 지원을 컴파일 프로브로 실측, 출처 필수 | **없음** |
| `structure-reviewer` | 중복·모듈 경계·책임 분리 + **추상화 과잉**(구현체 하나뿐인 인터페이스 등) | **없음** |
| `cpp-build-verifier` | 빌드 실행·에러 분류(표준 버전 부족/툴체인 미지원/링크/vcpkg/플랫폼)·ctest | **없음** |
| `dead-code-hunter` | 데드 코드·빈 구현·미정의 심볼·미등록 소스·죽은 분기·미사용 의존성 | **없음** |
| `iso-doc-writer` | SRS/SAD/STP/RTM/SPR·task list 작성. 문서 주장을 코드에서 검증 | 지정된 문서 경로만 |
| `go-build-verifier` | Go 게이트(gofmt → vet → golangci-lint(설정 시) → build → test -race) 실행·에러 분류. 모듈 상태 변경 명령(`go mod tidy` 등)은 필요성만 보고 | **없음** |
| `python-check-verifier` | Python 게이트(ruff check → format --check → mypy(설정 시) → pytest) 실행·에러 분류. 러너(uv/poetry/.venv) 자동 감지 | **없음** |
| `typescript-check-verifier` | package.json·lockfile·CI의 실제 typecheck/lint/build/test·E2E 확인, Next/Nest 분기 | **없음** |
| `doc-traceability-auditor` | RTM 정·역방향 링크, 유령/누락 컴포넌트, 문서 신선도 감사. `iso-doc-writer`(작성자)와 분리된 독립 감사자 | **없음** |
| `security-reviewer` | 시크릿·인젝션·인가 누락·민감정보 로깅·timeout·TLS. 규약 보안 절 근거 + 도달 경로 실측, 이론상 취약점 미보고 | **없음** |
| `test-gap-analyzer` | 변경 코드 ↔ 테스트 부재 지점 실측, STP/RTM 테스트 칸 대조, TC 후보 제안. 트리비얼 테스트 요구 금지 | **없음** |

설계 원칙:

- **리뷰 에이전트는 역할 정책상 소스·문서를 수정하지 않습니다.** Claude의 Edit/Write 제외도 Bash 등 다른 도구의 파일 수정을 물리적으로 차단하지 않습니다. 실제 권한과 역할 정책을 구별하고, 수정 판정은 main session이 수행합니다.
- 모든 지적에는 근거(`file:line` 또는 문서 §절)와 확신도가 따릅니다. 근거 없는 항목은 "확인 필요"로 분리합니다.
- 공통 금지: 임의 커밋·PR·푸시, 근거 없는 단정, 실제 발생하지 않는 시나리오에 대한 코드 추가.

---

## 4. 언어별 적용 범위

C++·Go·Python·TypeScript 혼합 프로젝트를 지원합니다. 프로젝트 규약과 실제 manifest/runner를 먼저 확인합니다.

| 구성 | 지원 범위 |
|---|---|
| code-review / project-analysis / doc-sync / guideline-apply / harness-sync | 네 언어와 혼합 서비스; 언어별 실제 게이트 선택 |
| msa-contract-check | 언어 독립 계약, TS 소비처·다중 구현·JSON 의미 비교 |
| cpp-project-init / create-cpp-project / create-sample-project | C++ 전용 |
| cpp-build-verifier / go-build-verifier / python-check-verifier / typescript-check-verifier | 각 언어별 검증 |
| 조사·구조·보안·테스트·문서 역할 | 변경 언어와 실제 도달 경로에 맞게 선택 |

TypeScript 규약은 `typescript_guideline/`에서 공통 규칙을 제공하고 Next.js/NestJS별 참고자료를 분리합니다. 영속 상태·프로세스 변경에만 복구·lease/PID·경로안전 점검을 적용합니다. 검증 결과는 등록/실행/PASS/FAIL/SKIP/미실행과 지원·미지원·미검증 플랫폼을 구분합니다.

---

## 5. 확장 규칙

### 5.0 스킬로 만들 것인가, 에이전트로 만들 것인가

먼저 이 표로 판정합니다. **하나라도 "필요"면 스킬입니다.**

| 필요한 능력 | 에이전트 | 사유 |
|-------------|----------|------|
| 사용자에게 되묻기(`AskUserQuestion`) | ❌ | 서브에이전트는 대화 턴이 없어 응답을 받을 수 없습니다 |
| 다른 스킬 호출(`/code-review` 등) | ❌ | 하네스 에이전트 13개 중 `tools:`에 `Skill`·`Agent`를 가진 것은 **0개**입니다 |
| 여러 에이전트 오케스트레이션 | ❌ | 위와 같은 이유 |
| 단계별 사용자 승인 | ❌ | 위와 같은 이유 |
| 단일 관심사의 조사·검증·리뷰를 격리된 컨텍스트에서 수행 | ✅ | 에이전트의 본래 용도 |

즉 **에이전트는 "한 가지 일을 하고 결과를 반환하는 일꾼", 스킬은 "main session이 따르는 절차서"** 입니다. 사용자 개입·스킬 호출·다중 에이전트 조합이 절차에 포함되면 새 에이전트를 만들 것이 아니라, **스킬을 만들고 기존 에이전트를 재사용**합니다(`/create-sample-project`가 `code-researcher`·`cpp-build-verifier`·`/code-review`를 그대로 쓰는 방식).

새 에이전트·스킬을 추가할 때 지킵니다.

**에이전트 (`agents/<name>.md`)**

```markdown
---
name: <파일명과 동일한 kebab-case>
description: 언제 이 에이전트를 쓰는지 + 무엇을 반환하는지. 호출 판단의 근거가 되므로 구체적으로 씁니다.
tools: Read, Grep, Glob, Bash          # 생략하면 전체 도구. 리뷰·조사 계열은 Edit/Write 제외
model: inherit                          # 생략하면 상위 세션 모델 상속
color: yellow
---

(본문: 절차 → 판단 기준 → 출력 형식 → 금지 사항 순서)
```

- 리뷰·조사·검증 계열은 **Edit/Write를 주지 않습니다**(권한 분리).
- 본문에는 실제 실행할 명령(git/grep/build)을 구체적으로 적어 판별이 결정적으로 이뤄지게 합니다.
- 확신도 기준과 **금지 사항**을 반드시 명시합니다.

**스킬 (`skills/<name>/SKILL.md`)**

```markdown
---
name: <디렉터리명과 동일>
description: 무엇을 하는 절차인지 + 언제 호출하는지
user-invocable: true
---

(본문: Phase 0 사전 확인 → Phase N 실행 → 최종 보고 형식 → 실행 시 주의)
```

- 파일 템플릿이 필요하면 `skills/<name>/templates/`에 두고 SKILL.md에서 치환 토큰을 정의합니다(본문에 긴 템플릿을 인라인하지 않습니다).
- 헬퍼 스크립트는 `skills/<name>/scripts/`에 둡니다.

---

## 6. 검증된 사항과 알려진 제약

**검증됨 (macOS arm64, Apple clang 16, cmake 4.3.4, clang-format 22.1.8)**

- `/cpp-project-init` 툴킷 미포함 판본: `./build.sh` 성공 → 실행 성공 → `ctest 1/1 통과` → 링크 경고 0 → 생성 소스가 `.clang-format`과 일치.
- `/create-cpp-project` `modular-app` 아키타입 · 툴킷 미포함 · 의존성 `nlohmann-json`+`gtest` 판본: `scripts/verify_project.sh` 12/12 통과 → `clang-format --dry-run --Werror` 위반 0 → `./build.sh --test` 성공(vcpkg가 두 포트 설치, 8타겟 빌드) → 컴파일·링크 경고 0 → `ctest --no-tests=error` 3/3 통과 → 실행 파일이 설정 JSON 값 변경을 반영하고 잘못된 값은 `std::expected` 오류 경로로 `exit 1`. 나머지 아키타입·툴킷 포함 판본·docker·CI는 **미검증**이며 `skills/create-cpp-project/references/conventions.md` §4에 구분해 기록했습니다.
- macOS SDK 프로브 필요성: 기본 SDK(`MacOSX26.x`)는 Apple clang 16과 비호환(`__builtin_ctzg` 미정의)이라 `gtest` 포트 소스 빌드가 실패합니다. `build.sh`의 SDK 프로브 + `custom-triplets/arm64-osx.cmake`(`SDKROOT` 전달)가 이를 해결합니다.

**제약**

| 항목 | 내용 |
|------|------|
| `Standard: c++23` | clang-format이 받지 않는 값입니다(clang-format 22.1.8에서 `unknown enumerated scalar`로 실측). 지정하면 **`.clang-format` 전체가 무시되어 포맷팅이 무동작**합니다. `Standard: Latest`를 사용합니다. `~/yirang-taskforge/.clang-format:39`와 3개 프로젝트의 규약 문서가 이 값을 쓰고 있어, 복사할 때 반드시 교정해야 합니다 |
| `find_package` 스코프 | `find_package`가 만드는 IMPORTED 타겟은 **호출한 디렉터리와 그 하위에서만** 보입니다. 형제 디렉터리에서 한 호출은 보이지 않아 `target was not found`로 configure가 실패합니다. 링크하는 디렉터리마다 호출해야 합니다(`/create-cpp-project` 검증 중 실제로 재현) |
| `GTest::gtest` + `gtest_main` | 함께 링크하면 `gtest_main`이 `gtest`를 전이적으로 링크하므로 `ld: ignoring duplicate libraries: libgtest.a` 경고가 납니다. `GTest::gtest_main`만 지정합니다 |
| 1분 타임아웃 질문 | `AskUserQuestion`은 응답 대기형이라 자동 진행을 강제할 수 없습니다. 기본값을 첫 옵션으로 두고, 엄격한 60초가 필요하면 `skills/cpp-project-init/scripts/ask_submodule.sh`(macOS `osascript`, 무응답 시 `yes`)를 사용합니다 |
| 툴킷 포함 빌드 | CppToolkit 전체 의존성 빌드는 수십 분이 걸려 미검증입니다(Logger API는 헤더로 확인) |
| Windows | `scripts/build.bat`는 문법 확인만 했고 실제 실행은 미검증입니다 |
| 세션 로딩 | 하네스 파일 추가·수정은 새 세션에서 반영됩니다 |

**미검증 (2026-08-06 추가분)**

- 신규 에이전트 5종(`go-build-verifier`, `python-check-verifier`, `doc-traceability-auditor`, `security-reviewer`, `test-gap-analyzer`)과 신규 스킬 4종(`guideline-apply`, `doc-sync`, `msa-contract-check`, `harness-sync`)은 파일 규약(파일/디렉터리명 = frontmatter `name`, 리뷰·감사·검증 계열 Edit/Write 제외)만 확인했고, **실제 프로젝트에서의 실행은 미검증**입니다.
- `/msa-contract-check`가 사용하는 `buf`·`oasdiff`는 이 머신(macOS arm64)에 **미설치 상태로 확인**했습니다(`command -v` 0건). 도구 부재 시 스킬은 수동 대조로 폴백합니다.
- `golangci-lint`도 이 머신에 미설치 — `go-build-verifier`는 설정 파일이 없으면 해당 게이트를 "미실행"으로 보고하도록 되어 있습니다.

**미검증 (2026-08-30 추가분)**

- `/create-sample-project`는 파일 규약(디렉터리명 = frontmatter `name`)만 확인했고 **실제 실행은 미검증**입니다.
- `references/sample-conventions.md`의 규약은 `~/CppToolkit/Samples/`(9개, `800c954` 기준)·`~/yirang-fs-queue/Samples/`(3개) 원문에서 **실측**했습니다(2026-08-30, `RedisSample` 반영 2026-08-31 재확인). 반면 이 규약대로 생성한 샘플이 실제로 빌드되는지는 확인하지 않았습니다 — CppToolkit 전체 의존성 빌드가 수십 분 소요되어 위 "툴킷 포함 빌드" 제약과 동일한 사유입니다.
- 샘플이 없는 CppToolkit 모듈은 실측 기준 `RabbitMQ` 1개입니다(`Samples/CMakeLists.txt`에 등록 블록 없음). `Redis`는 `800c954`(2026-08-30)에서 `RedisSample` 이 추가·등록되었습니다(`Samples/CMakeLists.txt:28-29`). 이 목록은 후보 제시의 캐시일 뿐이며, 스킬은 매 실행 시 `Samples/CMakeLists.txt` 를 재실측합니다.

## 7. 제품별 변환 규칙

`scripts/sync_harness.py`가 공통 정책을 재현합니다. Claude는 원본 Markdown을 설치하고, Codex는 스킬 호출 `/name`을 `$name`, 실행 경로 `~/.claude/skills/`를 `~/.codex/skills/`로 바꿉니다. 생성 프로젝트의 CLAUDE.md·.claudeignore·템플릿 바이트는 유지합니다. Codex 스킬 frontmatter에서는 Claude 전용 user-invocable만 제거합니다.

역할은 원본 본문을 Codex TOML의 `developer_instructions`에 보존하고 name/description을 동일하게 생성합니다. `model: inherit` 또는 생략은 모델·추론 설정을 생략하여 상속하며, 다른 모델은 명시적 제품 매핑 없이는 배포하지 않습니다. `.toml` 역할을 읽을 때는 frontmatter 대신 `developer_instructions`를 지침으로 사용합니다.

| 원본 표현 | Codex 대응 |
|---|---|
| Read / Grep / Glob / Bash | 제공되는 읽기·rg·셸 도구 |
| Edit / Write | 요청된 범위의 apply_patch 등 수정 도구 |
| WebSearch / WebFetch | 공식 문서 검색·페이지 조회 도구 |
| AskUserQuestion | 현재 제공되는 질문 도구; 없으면 대화에서 확인 |
| Agent / Explore / general-purpose | 역할별 subagent / explorer / default; 실제 동시 실행 한도 준수 |
| run_in_background | 셸 session_id와 write_stdin 등 실제 실행 도구 |

`code-review-author`는 main session이 읽는 작성자 지침이며, 대규모 변경 분담 시에만 별도 역할로 실행합니다. 두 제품의 모델·권한·MCP·플러그인은 별도로 관리합니다. 수정 금지는 역할 정책으로, 독립 읽기 전용 샌드박스라는 의미가 아닙니다.

## 8. 2026-11-07 개선 검증

공통 원본에서 두 제품의 스킬 9개·역할 13개를 배포했습니다. 배포 비교 162파일 일치, Codex 13역할 TOML 파싱, YAML frontmatter 검사, 셸 6파일 문법·실행권한 검사, 동기화 회귀 테스트 3건을 확인했습니다. macOS 기본 Bash 3.2에서 기존 verify_project.sh의 case 파싱 오류를 의미가 같은 괄호 1개 추가로 교정했습니다.

새 Codex CLI 세션에서 project-analysis/code-review/harness-sync 및 TypeScript 역할 노출을, 새 Claude CLI 세션에서 TypeScript 역할 선택을 확인했습니다. 실제 TS 검증은 JobFit의 lint/typecheck/build·단위 26건, TaskForge JS의 build/lint/format check·단위 9건이 통과했습니다. 실행 환경은 Node 26.7·npm 11.19이며 CI Node 22와 다릅니다. 이번 변경에서 전체 C++/Go/Python 빌드·Docker/E2E·타 플랫폼 실행은 수행하지 않았습니다. 이전 절의 과거 검증 기록은 해당 시점의 기록입니다.
