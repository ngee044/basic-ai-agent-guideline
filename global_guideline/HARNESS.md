# Claude Code 하네스 (Agents / Skills)

사용자 전역(`~/.claude/`)에 배치하는 **실행 가능한 하네스**입니다. `CLAUDE.md`가 "무엇을 지켜야 하는가"(지침)라면, 하네스는 "그 지침을 어떤 절차로 수행하는가"(스킬)와 "누가 수행하는가"(에이전트)를 담습니다.

`global_guideline/CLAUDE.md`의 **기본 분석 규칙**은 `/project-analysis`로, **검증 과정**은 `/code-review`로 수행합니다. 두 스킬이 그 절차의 구현체입니다.

---

## 1. 설치

`global_guideline/` 하위를 사용자 홈의 `~/.claude/`로 복사합니다.

```bash
mkdir -p ~/.claude
cp global_guideline/CLAUDE.md ~/.claude/CLAUDE.md      # 전역 지침
cp -R global_guideline/agents ~/.claude/agents          # 에이전트 7개
cp -R global_guideline/skills ~/.claude/skills          # 스킬 3개
chmod +x ~/.claude/skills/cpp-project-init/scripts/ask_submodule.sh
```

| 항목 | 배치 경로 | 비고 |
|------|-----------|------|
| 전역 지침 | `~/.claude/CLAUDE.md` | 모든 세션에 자동 로딩 |
| 에이전트 | `~/.claude/agents/<name>.md` | 파일명 = frontmatter `name` |
| 스킬 | `~/.claude/skills/<name>/SKILL.md` | 디렉터리명 = frontmatter `name`, `/<name>` 으로 호출 |

- 새 에이전트·스킬은 **새 세션에서 로딩**됩니다. 복사 후 세션을 다시 시작해야 인식됩니다.
- 특정 프로젝트에만 적용하려면 `~/.claude/` 대신 `{{PROJECT_ROOT}}/.claude/` 하위에 같은 구조로 둡니다. 이때 `.claude/`는 `.gitignore` 대상입니다.

---

## 2. 스킬 (사용자 호출: `/<name>`)

| 스킬 | 호출 | 목적 | 코드 수정 |
|------|------|------|-----------|
| `code-review` | `/code-review` | 추가·수정한 코드를 리뷰하고 반영/반박까지 완료 | 함 (main session이 판정 후) |
| `project-analysis` | `/project-analysis` | 컨셉 확정 → 리팩토링·데드 코드 점검 → 개선 task list 작성 | **안 함** (`docs/`만 작성) |
| `cpp-project-init` | `/cpp-project-init` | clone된 빈 저장소에 C++ 프로젝트 골격 생성 | 신규 파일 생성 |

### 2.1 `/code-review`

```mermaid
sequenceDiagram
    participant M as main session
    participant R as code-review-reviewer
    participant S as structure-reviewer
    participant B as cpp-build-verifier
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
- 조건부 추가 에이전트: 표준/외부 API가 쟁점이면 `code-researcher`, 신규 클래스·빈 구현이 있으면 `dead-code-hunter`.
- 리뷰 후 **지침서(`code-review-author`) 적용 → 재실행 더블체크**가 전역 지침의 검증 절차입니다.

### 2.2 `/project-analysis`

1. **컨셉 파악** — README·docs·CMake·진입점·커밋 흐름을 읽고 3~6줄로 요약해 **사용자 확인을 먼저 받습니다**(컨셉 오인 시 이후 판정 전부 무효).
2. **병렬 점검** — `structure-reviewer`, `dead-code-hunter`, `code-review-reviewer`(최근 커밋), `cpp-build-verifier`.
3. **판정** — 실제 시나리오 여부·컨셉 정합성·비용/위험을 확인해 P0(동작하지 않는 기능) ~ P3(정리)로 분류.
4. **산출** — `docs/project_analysis.md`, `docs/task_list.md`. 컨셉 확장이 필요한 항목은 task가 아니라 **"사용자 논의 필요"** 로 분리.

### 2.3 `/cpp-project-init`

CppToolkit submodule 포함 여부를 물은 뒤(기본값 포함), CMake + vcpkg(`~/vcpkg`) 기반 win/mac/ubuntu 프로젝트를 생성하고 **실제 빌드로 검증**합니다.

생성물: `CMakeLists.txt`, `src/`, `tests/`(gtest), `build.sh`(루트), `scripts/build.bat`, `custom-triplets/arm64-osx.cmake`, `vcpkg.json`, `.clang-format`, `.gitignore`, `README.md`, `CLAUDE.md`, `.github/PULL_REQUEST_TEMPLATE.md`, `docs/project_concept.md`, `docs/code_convention.md`.

- 규칙: 루트에는 `build.sh`만 두고, 나머지 실행 스크립트는 `scripts/` 하위.
- `.gitignore`에 `docs/`, `CLAUDE.md`, `.claude/`, `.codex/` 포함 → 문서·지침은 로컬 전용.
- ISO 문서(SRS/SAD/STP/RTM/SPR)는 **생성 시점에 만들지 않습니다.** 요구사항 없는 빈 문서는 과한 산출물이므로, 요구사항 확정 후 `iso-doc-writer`로 작성합니다.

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
| `iso-doc-writer` | SRS/SAD/STP/RTM/SPR·task list 작성. 문서 주장을 코드에서 검증 | `docs/`만 |

설계 원칙:

- **리뷰 에이전트는 Edit/Write 도구를 갖지 않습니다.** 구조적으로 코드를 고칠 수 없으므로, 수정 판정 권한은 main session에만 있습니다.
- 모든 지적에는 근거(`file:line` 또는 문서 §절)와 확신도가 따릅니다. 근거 없는 항목은 "확인 필요"로 분리합니다.
- 공통 금지: 임의 커밋·PR·푸시, 근거 없는 단정, 실제 발생하지 않는 시나리오에 대한 코드 추가.

---

## 4. 언어별 적용 범위

하네스는 C++(CMake + vcpkg + CppToolkit) 중심으로 설계되었습니다. 다른 언어에서는 아래 범위로 사용합니다.

| 에이전트/스킬 | C++ | Go | Python | 비고 |
|---------------|-----|----|--------|------|
| `/code-review` | ✅ | ✅ | ✅ | 규약 판단은 프로젝트 `docs/CODING_CONVENTION.md` 기준. C++ 특화 체크리스트는 C++ 파일에만 적용 |
| `/project-analysis` | ✅ | ✅ | ✅ | 언어 무관 (구조·중복·데드 코드·문서 정합성) |
| `/cpp-project-init` | ✅ | ❌ | ❌ | C++ 전용 |
| `code-review-reviewer` | ✅ | ✅ | ✅ | 수명/동시성/Asio 체크리스트는 C++ 전용 항목 |
| `structure-reviewer`, `dead-code-hunter`, `code-researcher`, `code-review-author`, `iso-doc-writer` | ✅ | ✅ | ✅ | 언어 무관 |
| `cpp-build-verifier` | ✅ | ❌ | ❌ | Go/Python은 각 언어 게이트(`go vet`·`go test -race` / `ruff`·`mypy`·`pytest`)를 main session이 직접 실행 |

Go/Python 전용 빌드 검증 에이전트가 필요해지면 `cpp-build-verifier`를 원본으로 삼아 명령·에러 분류만 교체합니다.

---

## 5. 확장 규칙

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
- macOS SDK 프로브 필요성: 기본 SDK(`MacOSX26.x`)는 Apple clang 16과 비호환(`__builtin_ctzg` 미정의)이라 `gtest` 포트 소스 빌드가 실패합니다. `build.sh`의 SDK 프로브 + `custom-triplets/arm64-osx.cmake`(`SDKROOT` 전달)가 이를 해결합니다.

**제약**

| 항목 | 내용 |
|------|------|
| `Standard: c++23` | clang-format이 받지 않는 값입니다. 지정하면 **`.clang-format` 전체가 무시되어 포맷팅이 무동작**합니다. `Standard: Latest`를 사용합니다 |
| 1분 타임아웃 질문 | `AskUserQuestion`은 응답 대기형이라 자동 진행을 강제할 수 없습니다. 기본값을 첫 옵션으로 두고, 엄격한 60초가 필요하면 `skills/cpp-project-init/scripts/ask_submodule.sh`(macOS `osascript`, 무응답 시 `yes`)를 사용합니다 |
| 툴킷 포함 빌드 | CppToolkit 전체 의존성 빌드는 수십 분이 걸려 미검증입니다(Logger API는 헤더로 확인) |
| Windows | `scripts/build.bat`는 문법 확인만 했고 실제 실행은 미검증입니다 |
| 세션 로딩 | 하네스 파일 추가·수정은 새 세션에서 반영됩니다 |
