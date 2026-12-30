---
name: cpp-project-init
description: 이미 clone된 빈 git 저장소에 C++ 프로젝트 골격을 생성한다. CppToolkit submodule 포함 여부를 물어(기본값 포함) CMake + vcpkg(~/vcpkg) 기반, win/mac/ubuntu 멀티플랫폼 프로젝트를 만든다. build.sh(루트), scripts/(부가 스크립트), docs/(ISO 문서·task list), README.md(mermaid), .clang-format, .gitignore(docs/·CLAUDE.md·.claude/·.codex/ 포함), .github/PULL_REQUEST_TEMPLATE.md를 생성하고 실제 빌드로 검증한다.
user-invocable: true
---

# C++ 프로젝트 생성

이미 GitHub에서 저장소를 만들고 clone한 상태에서 시작합니다. **저장소를 새로 만들거나 clone하지 않습니다.**

템플릿은 `templates/` 하위에 있습니다. 파일을 직접 창작하지 말고 **템플릿을 읽어 치환한 뒤 Write** 합니다.

치환 토큰:

| 토큰 | 값 | 예 |
|------|-----|-----|
| `{{PROJECT_NAME}}` | 저장소 디렉터리명 | `MyGameServer` |
| `{{PROJECT_NAME_UPPER}}` | UPPER_SNAKE_CASE 변환 | `MY_GAME_SERVER` |
| `{{PROJECT_ABBR}}` | 프로젝트 약어(대문자 이니셜 또는 3~5자) — 문서 ID용 | `MGS` |
| `{{VCPKG_BASELINE}}` | vcpkg builtin-baseline 커밋 해시 | `7066011e...` |
| `{{USE_TOOLKIT}}` | CMake option 기본값 | `ON` / `OFF` |
| `{{TOOLKIT_BLOCK}}` | CMakeLists 서브모듈 블록 | Phase 2 참조 |
| `{{TOOLKIT_NOTE}}` | README·컨셉 문서용 한 줄 | `submodule 포함 (.CppToolkit)` / `사용하지 않음` |
| `{{TOOLKIT_CONVENTION_NOTE}}` | 규약 문서 상단 인용 문구 | 아래 |
| `{{TODAY}}` | `date +%F` 결과 | `2026-07-27` |

`{{TOOLKIT_CONVENTION_NOTE}}` 값:
- 툴킷 포함 시: `> 본 규약은 CppToolkit 규약(`.CppToolkit/docs/code_convention.md`, CPPTK-CONV-001)을 상위 근거로 하며, 서브모듈 코드와 스타일을 일치시킨다.`
- 미포함 시: 빈 문자열

커밋·푸시는 하지 않습니다(사용자가 직접 수행).

---

## Phase 0 — 사전 점검

```bash
pwd && basename "$PWD"
git rev-parse --is-inside-work-tree && git remote -v && git rev-parse --abbrev-ref HEAD
ls -a
git status --porcelain
ls -d ~/vcpkg && git -C ~/vcpkg rev-parse --short HEAD
cmake --version; ninja --version; c++ --version
date +%F
```

확인·중단 조건:

| 상황 | 처리 |
|------|------|
| git 저장소가 아님 | 중단하고 사용자에게 알림(clone 후 재실행) |
| `CMakeLists.txt`·`src/`가 이미 존재 | **덮어쓰지 않고 중단.** 기존 파일 목록을 보여주고 사용자 판단을 받음 |
| `~/vcpkg` 없음 | 경고하고 설치 안내. 파일 생성은 진행, 빌드 검증은 건너뜀 |
| cmake/ninja 없음 | 경고 후 파일 생성까지만 진행 |

- **프로젝트명** = 저장소 디렉터리명(예: `MyGameServer`). 이름이 CMake 타겟명으로 부적합하면(공백·하이픈 시작 등) 사용자에게 확인합니다. 하이픈은 그대로 두되 타겟명에는 그대로 사용 가능합니다.
- `{{PROJECT_NAME_UPPER}}` = 프로젝트명을 UPPER_SNAKE_CASE로 변환(예: `MY_GAME_SERVER`) — 컴파일 정의·매크로 접두사로 사용.
- `{{TODAY}}` = `date +%F` 결과.

---

## Phase 1 — CppToolkit submodule 포함 여부 질문

`AskUserQuestion`으로 묻습니다. **첫 번째 옵션이 기본값(포함)** 입니다.

- 질문: "CppToolkit을 git submodule로 포함하시겠습니까? (1분 내 응답이 없으면 포함으로 진행합니다)"
- 옵션 1: **포함 (권장/기본값)** — `.CppToolkit/` 으로 추가, vcpkg baseline은 CppToolkit의 것을 사용
- 옵션 2: 미포함 — 독립 프로젝트로 생성, baseline은 로컬 `~/vcpkg` HEAD 사용

> **제약**: `AskUserQuestion`은 응답을 기다리는 도구여서 60초 자동 진행을 도구 차원에서 강제할 수 없습니다. 엄격한 타임아웃이 필요하면 대신 아래 헬퍼를 실행합니다(macOS 전용, 무응답 60초 시 `yes` 반환).
> ```bash
> bash ~/.claude/skills/cpp-project-init/scripts/ask_submodule.sh
> ```
> 이 헬퍼를 쓰는 경우 `AskUserQuestion`은 호출하지 않습니다. 둘 중 어느 방식을 썼는지 최종 보고에 적습니다.

브랜치도 확인이 필요합니다. CppToolkit은 프로젝트별 브랜치를 쓰는 관례가 있습니다(예: `game-server-kit`). 사용자가 브랜치를 지정하지 않으면 **기본 브랜치**로 추가하고, 최종 보고에서 "필요 시 `git submodule set-branch`로 변경" 을 안내합니다.

---

## Phase 2 — submodule 추가 및 vcpkg baseline 확정

### 2.1 포함하는 경우

```bash
git submodule add https://github.com/ngee044/CppToolkit.git .CppToolkit
git submodule update --init --recursive
grep -n "builtin-baseline" .CppToolkit/vcpkg.json
```

- baseline은 **`.CppToolkit/vcpkg.json`의 `builtin-baseline` 값을 그대로** `{{VCPKG_BASELINE}}`에 사용합니다(툴킷과 의존성 버전을 일치시키기 위함).
- CppToolkit에 `builtin-baseline`이 없으면 `git -C ~/vcpkg rev-parse HEAD` 값을 쓰고 그 사실을 보고합니다.
- **의존성 병합**: `.CppToolkit/vcpkg.json`의 `dependencies`를 새 프로젝트 `vcpkg.json`에 병합합니다. CppToolkit을 `add_subdirectory`로 빌드하므로 툴킷이 요구하는 패키지가 필요합니다. 다만 **툴킷의 opt-in feature(예: `aws`)는 가져오지 않습니다.**
- `.clang-format`은 `.CppToolkit/.clang-format`을 복사해 스타일을 일치시킵니다. 복사 후 **반드시 유효성을 확인**합니다.
  ```bash
  cp .CppToolkit/.clang-format .clang-format
  printf 'int main(){}\n' | clang-format --style=file:.clang-format >/dev/null && echo "clang-format OK"
  ```
  실패하면 원인을 고칩니다. 알려진 사례: `Standard: c++23` 은 clang-format 이 받지 않는 값이어서(clang-format 22 기준 `unknown enumerated scalar`) **설정 파일 전체가 무시되고 포맷팅이 동작하지 않습니다.** `Standard: Latest` 로 바꿉니다. 이 경우 툴킷 원본도 같은 문제를 갖고 있다는 사실을 최종 보고에 적습니다(툴킷 파일 자체는 수정하지 않음).
- 참고용으로 `.CppToolkit/CLAUDE.md`, `.CppToolkit/Samples/`, `.CppToolkit/docs/sample_test_cases.md` 위치를 최종 보고에 안내합니다. **`.CppToolkit/docs/` 는 툴킷 `.gitignore:65` 로 무시되어 `code_convention.md`·`module_usage_guide.md` 는 서브모듈에 존재하지 않습니다** — `ls .CppToolkit/docs/` 로 확인한 파일만 안내합니다.

`{{USE_TOOLKIT}}` = `ON`, `{{TOOLKIT_BLOCK}}` = 아래 블록:

```cmake
# CppToolkit (git submodule). 샘플은 빌드하지 않는다.
set(BUILD_SAMPLES OFF CACHE BOOL "" FORCE)
add_subdirectory(.CppToolkit)
```

### 2.2 미포함하는 경우

```bash
git -C ~/vcpkg rev-parse HEAD
```

- `{{VCPKG_BASELINE}}` = 위 결과, `{{USE_TOOLKIT}}` = `OFF`, `{{TOOLKIT_BLOCK}}` = 빈 문자열(또는 주석 한 줄)
- `.clang-format`은 `templates/clang-format.tmpl`을 사용합니다.

---

## Phase 3 — 파일 생성

`templates/`의 각 템플릿을 Read → 토큰 치환 → Write 합니다.

| 생성 위치 | 템플릿 | 비고 |
|-----------|--------|------|
| `CMakeLists.txt` | `CMakeLists.txt.tmpl` | 멀티플랫폼 설정, 툴킷 블록 삽입 |
| `src/CMakeLists.txt` | `src.CMakeLists.txt.tmpl` | 소스는 **명시적 나열**(GLOB 사용 안 함) |
| `src/main.cpp` | 툴킷 포함 시 `main.toolkit.cpp.tmpl`, 미포함 시 `main.cpp.tmpl` | 최소 진입점. 툴킷 판본은 Logger로 링크까지 검증됨 |
| `tests/CMakeLists.txt` | `tests.CMakeLists.txt.tmpl` | gtest + ctest 등록 |
| `tests/SampleTest.cpp` | `SampleTest.cpp.tmpl` | 스켈레톤 테스트 1개 |
| `vcpkg.json` | `vcpkg.json.tmpl` | baseline 치환 + (툴킷 포함 시) 의존성 병합 |
| `build.sh` | `build.sh.tmpl` | **루트에 두는 유일한 스크립트**, `chmod +x` |
| `scripts/build.bat` | `build.bat.tmpl` | Windows용. 규칙상 부가 스크립트는 `scripts/` 하위 |
| `custom-triplets/arm64-osx.cmake` | `arm64-osx.cmake.tmpl` | **macOS 필수.** vcpkg 포트 소스 빌드에 `SDKROOT`를 전달. 이것이 없으면 최신 CommandLineTools SDK 환경에서 gtest·boost 포트 빌드가 실패함(실측 확인) |
| `.gitignore` | `gitignore.tmpl` | `docs/`, `CLAUDE.md`, `.claude/`, `.codex/` 포함 |
| `.clang-format` | 툴킷 복사 또는 `clang-format.tmpl` | |
| `README.md` | `README.md.tmpl` | mermaid 시퀀스 포함 |
| `CLAUDE.md` | `CLAUDE.md.tmpl` | 로컬 전용(gitignore 대상) |
| `.github/PULL_REQUEST_TEMPLATE.md` | `PULL_REQUEST_TEMPLATE.md` | 치환 없음, 그대로 복사 |
| `docs/project_concept.md` | `docs/project_concept.md.tmpl` | 컨셉·범위 기록 |
| `docs/code_convention.md` | `docs/code_convention.md.tmpl` | 규약. 툴킷 포함 시 툴킷 규약을 상위 근거로 참조 |

```bash
mkdir -p src tests scripts docs .github
chmod +x build.sh
```

주의:
- `.gitignore`가 `docs/`를 무시하므로 `docs/` 문서는 **로컬 전용**입니다. 의도된 동작이며 보고에 명시합니다.
- **ISO 문서(SRS/SAD/STP/RTM/SPR)는 이 시점에 만들지 않습니다.** 요구사항이 없는 상태의 빈 문서는 과한 산출물입니다. `docs/project_concept.md`에 컨셉만 기록하고, 요구사항이 정해지면 `iso-doc-writer`로 작성하도록 안내합니다.
- 이미 존재하는 파일은 덮어쓰지 않고 건너뛴 뒤 보고합니다.

### 3.1 컨셉 기록 (짧은 인터뷰)

`docs/project_concept.md`와 `README.md`를 채우기 위해 사용자에게 한 번만 묻습니다(`AskUserQuestion` 1회, 또는 사용자가 이미 설명했다면 생략).

- 이 프로젝트가 하는 일(한두 줄)
- 실행 형태: 단일 실행 파일 / 멀티 프로세스 서비스 / 라이브러리
- 사용할 인프라: 없음 / Redis / RabbitMQ / PostgreSQL / Kafka / AWS

답을 못 받으면 스켈레톤(TBD 표기)으로 생성하고 보고에 명시합니다. 이 정보는 `vcpkg.json` 의존성과 README mermaid 다이어그램에 반영합니다.

---

## Phase 4 — 빌드 검증

```bash
./build.sh 2>&1 | tail -60
```

- `cpp-build-verifier` 에이전트를 사용하거나 직접 실행합니다.
- CppToolkit을 포함한 첫 빌드는 vcpkg 의존성 설치로 **수십 분** 걸릴 수 있습니다. 시작 전에 사용자에게 알리고, 오래 걸리는 빌드는 `run_in_background`로 실행합니다.
- 빌드 실패 시 원인을 분석해 생성 파일을 수정합니다(CMake 등록 누락, 의존성 누락, 플랫폼 플래그). **빌드 성공까지가 이 스킬의 완료 조건**입니다. 성공하지 못하면 실패 로그와 원인을 명확히 보고합니다.
- 테스트: `cd build && ctest --output-on-failure`
- 사용자가 빌드를 원하지 않거나 `~/vcpkg`가 없으면 건너뛰고 그 사실을 명시합니다.

---

## Phase 5 — 보고

```markdown
## 생성 완료: {{PROJECT_NAME}}
- CppToolkit submodule: 포함(.CppToolkit @ abc1234, 브랜치 main) | 미포함
- 질문 방식: AskUserQuestion | ask_submodule.sh (60초 타임아웃)
- vcpkg baseline: `7066011...` (출처: .CppToolkit/vcpkg.json | ~/vcpkg HEAD)
- 빌드: 성공 (`./build.sh`, N분) · ctest 1/1 | 실패(로그) | 미실행(사유)

## 생성한 파일
(트리)

## 확인 필요
- vcpkg.json 의존성: 인프라 응답에 따라 <목록> 포함. 불필요한 항목은 제거하십시오(빌드 시간에 직접 영향).
- CppToolkit 브랜치가 기본 브랜치입니다. 프로젝트 전용 브랜치가 있으면:
  `git submodule set-branch --branch <브랜치> -- .CppToolkit && git submodule update --remote .CppToolkit`
- docs/ 와 CLAUDE.md 는 .gitignore 대상(로컬 전용)입니다.
- Windows 빌드 스크립트는 `scripts/build.bat` 입니다(루트에는 build.sh만 둔다는 규칙에 따름).

## 다음 단계
1. 요구사항이 정해지면 `/project-analysis` 또는 `iso-doc-writer`로 docs/ ISO 문서(SRS·SAD·STP·RTM) 작성
2. 코드 작성 후 `/code-review`
3. 커밋·PR은 직접 수행 (`.github/PULL_REQUEST_TEMPLATE.md` 적용됨)
```

---

## 실행 시 주의

- 커밋·푸시·PR 생성 금지. `git submodule add`는 워킹트리를 변경하지만 커밋하지 않습니다.
- 기존 파일 덮어쓰기 금지.
- 과한 골격 금지: 사용하지 않을 모듈 디렉터리, 빈 인터페이스, 미사용 CMake 옵션, 인프라 응답에 없는 vcpkg 의존성을 넣지 않습니다.
- `~/vcpkg` 경로 고정입니다. `build.sh`는 `VCPKG_ROOT` 환경변수로 재정의할 수 있게 되어 있습니다.
