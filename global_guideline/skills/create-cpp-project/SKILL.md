---
name: create-cpp-project
description: 실제 포트폴리오 프로젝트(yirang-taskforge, yirang-onnx, yirang-fs-queue, CppToolkit)에서 실측 추출한 규약대로 C++23 프로젝트를 생성한다. 아키타입(app / modular-app / library)을 골라 모듈 디렉터리 = CMake 타겟 = 기능 컴포넌트 구조를 만들고, vcpkg manifest + CMake + Ninja + build.sh/test.sh + Tests(gtest) + docs 규약 문서를 배치한 뒤 실제 빌드로 검증한다. 이미 clone된 빈 저장소에서 실행한다.
user-invocable: true
---

# C++ 프로젝트 생성 (실측 규약 기반)

이미 GitHub에서 저장소를 만들고 clone한 상태에서 시작합니다. **저장소를 새로 만들거나 clone하지 않습니다.**

이 스킬의 모든 템플릿은 사용자의 실제 프로젝트에서 **원문을 추출**한 것입니다. 근거는 `references/conventions.md`에 `파일:줄` 로 남아 있습니다. 파일을 창작하지 말고 **`templates/`를 Read → 토큰 치환 → Write** 하십시오.

| 추출 원본 | 최종 커밋 | 이 스킬이 가져온 것 |
|-----------|-----------|---------------------|
| `~/yirang-fs-queue` | 2026-08-05 | 루트/하위 CMake 골격, `build.sh`·`test.sh` 체계, `Tests/` foreach 등록, POST_BUILD 리소스 복사, Docker 4스테이지, ISO 문서 ID 체계 |
| `~/CppToolkit` (메인 포트폴리오) | 2026-08-03 | 모듈 CMakeLists 고정 템플릿, `.clang-format` 전문, `custom-triplets` + SDKROOT 릴레이, vcpkg opt-in feature, C++ 관용구 |
| `~/yirang-taskforge` | 2026-07-28 | submodule 캐시 변수 선점 패턴, vcpkg 3단 탐색, `$<TARGET_FILE_DIR:>` 자산 복사, CI 게이트 |
| `~/yirang-onnx` | 2026-07-21 | `CMakePresets.json` / `CMakeUserPresets.json` 역할 분리, 라이브러리+CLI 분리 |

커밋·푸시·PR은 하지 않습니다(사용자가 직접 수행).

---

## 아키텍처 명명 — 이 구조를 무엇이라 부르는가

생성되는 구조는 **최상위 디렉터리 1개 = CMake 타겟 1개 = 기능 컴포넌트 1개**입니다. 이것을 문서·README·주석에서 부를 때 다음 두 용어만 사용합니다.

| 용어 | 정의 |
|------|------|
| **Modular Architecture** | 모듈 단위로 분리된 구조 |
| **Component-Based Architecture** | 기능 컴포넌트 중심 구조 |

**"오케스트레이션 패턴(Orchestration Pattern)"이라고 부르지 않습니다.** 그 용어는 마이크로서비스 간 조정이나 워크플로우 제어를 가리키며, 폴더·모듈 구조를 설명하는 정식 디자인 패턴 이름으로 쓰면 과장입니다. 폴더 구조를 GoF 디자인 패턴 이름으로 부르는 표현도 쓰지 않습니다.

예외: **런타임 동작**으로서의 작업 조정(예: 워커에게 작업을 분배·추적하는 동작)을 설명할 때는 `orchestration`을 그대로 씁니다. 폴더 구조가 아니라 실제 동작을 가리키므로 정확한 용어입니다.

이 정의는 `templates/docs/ARCHITECTURE_STYLE.md.tmpl`로 프로젝트 `docs/`에 문서화되고, `README.md`·`CLAUDE.md`에도 같은 용어로 반영됩니다.

---

## 아키타입

3개 중 하나를 고릅니다. 각 트리는 실제 프로젝트에서 그대로 가져온 것입니다(상세: `references/archetypes.md`).

### A. `app` — 단일 서비스/워커 실행 파일 (원본: yirang-taskforge)

```
{{PROJECT_NAME}}/
├── CMakeLists.txt            # .CppToolkit → {{MAIN_DIR}} 순서로 add_subdirectory
├── {{MAIN_DIR}}/             # 실행 파일 1개. 헤더·소스 동거
│   ├── CMakeLists.txt
│   ├── main.cpp
│   ├── Configurations.h/.cpp
│   └── {{CONFIG_FILE}}       # POST_BUILD 로 build/out 에 복사
├── Tests/                    # BUILD_TESTS=ON 일 때만
├── build.sh · vcpkg.json · .clang-format · .gitignore
└── docs/
```

언제: 실행 파일 하나로 끝나는 워커·데몬. 로직 재사용 요구가 없을 때.

### B. `modular-app` — 코어 라이브러리 + 실행 파일 + 샘플 + 테스트 (원본: yirang-fs-queue)

```
{{PROJECT_NAME}}/
├── CMakeLists.txt
├── {{CORE_LIB_DIR}}/         # 집계 디렉터리: 타겟을 만들지 않고 find_package + add_subdirectory
│   ├── CMakeLists.txt
│   └── <Module>/             # 모듈 1개 = 라이브러리 타겟 1개
│       ├── CMakeLists.txt
│       └── <Module>.h/.cpp
├── {{MAIN_DIR}}/             # {{MAIN_TARGET}}Lib(STATIC) + {{MAIN_TARGET}}(실행 파일)
├── Samples/                  # 사용 예제 실행 파일
├── Tests/                    # gtest. {{MAIN_TARGET}}Lib 를 링크
├── build.sh · test.sh · vcpkg.json
└── docs/
```

언제: 로직을 테스트·샘플에서 재사용해야 할 때. **기본 권장값**입니다.

### C. `library` — 재사용 라이브러리 모듈 묶음 (원본: CppToolkit)

```
{{PROJECT_NAME}}/
├── CMakeLists.txt            # 모듈별 option() 으로 on/off
├── <Module>/                 # 최상위가 곧 모듈. 여러 개
│   ├── CMakeLists.txt
│   └── <Module>.h/.cpp
├── Samples/                  # 모듈별 사용 예제 = 사실상의 검증 수단
├── custom-triplets/
├── build.sh · vcpkg.json
└── docs/                     # code_convention.md + module_usage_guide.md
```

언제: 다른 프로젝트가 git submodule로 소비할 라이브러리.

---

## 치환 토큰

치환은 `{{TOKEN}}` 형태만 대상입니다. `github.gates.yml.tmpl`의 `${{ runner.os }}` 처럼 **`$` 가 앞에 붙은 것은 GitHub Actions 식이므로 건드리지 않습니다.**

### 이름 · 식별자

| 토큰 | 값 | 산출 방법 | 예 |
|------|-----|-----------|-----|
| `{{PROJECT_NAME}}` | 저장소 디렉터리명 = CMake 루트 프로젝트명 | `basename "$PWD"` | `yirang-taskforge` |
| `{{PROJECT_NAME_UPPER}}` | 모듈·기능 옵션 접두사 | `basename "$PWD" \| tr 'a-z-' 'A-Z_'` | `YIRANG_TASKFORGE` |
| `{{PROJECT_TITLE}}` | 사람이 읽는 제목 | 인터뷰(없으면 `{{PROJECT_NAME}}`) | `Yi-Rang TaskForge` |
| `{{PROJECT_SUMMARY}}` | 한 줄 설명 | 인터뷰(없으면 `TBD`) | `요청을 큐에 넣고 워커에서 실행합니다.` |
| `{{PROJECT_ABBR}}` | 문서 ID 접두(대문자 3~5자) | 하이픈/CamelCase 분절 이니셜. 3자 미만이면 첫 단어 전체 대문자. **사용자 확인** | `YTF` |
| `{{ARCHETYPE}}` | `app` / `modular-app` / `library` | Phase 1 질문 | `modular-app` |
| `{{MAIN_DIR}}` | 실행 파일 디렉터리명 | 기본 `Main` | `MainMQ` |
| `{{MAIN_TARGET}}` | 실행 파일 타겟명(PascalCase) | 인터뷰. 디렉터리명과 달라도 됨 | `TaskForgeWorker` |
| `{{CORE_LIB_DIR}}` | 코어 라이브러리 집계 디렉터리 | 기본 `CommonLibrary` | `CommonLibrary` |
| `{{MODULE_NAME}}` | 라이브러리 모듈 디렉터리 = 타겟명 = 클래스명(PascalCase) | 인터뷰 | `QueueCore` |
| `{{MODULE_NAMESPACE}}` | C++ 네임스페이스(PascalCase). 모듈명과 달라도 됨 | 프로젝트명 분절을 PascalCase로 결합 | `YirangTaskforge` |
| `{{SAMPLE_NAME}}` | 샘플 실행 파일 타겟명 | 인터뷰 | `queue-cli-publisher` |
| `{{CONFIG_FILE}}` | 런타임 설정 JSON 파일명 | `<snake_case(MAIN_TARGET)>_configurations.json` | `task_forge_worker_configurations.json` |
| `{{CMAKE_MIN}}` | `cmake_minimum_required` 값 | 고정 `3.21` | `3.21` |
| `{{TODAY}}` / `{{YEAR}}` | 날짜 | `date +%F` / `date +%Y` | `2026-08-06` / `2026` |
| `{{OWNER}}` | LICENSE 저작권자 | `git config user.name`. 비면 질문 | `ngee044` |

### CMake 조립 블록 (Phase 2·3에서 문자열로 만듦)

| 토큰 | 들어갈 내용 | 쓰이는 템플릿 |
|------|-------------|----------------|
| `{{OPTION_BLOCK}}` | 루트 `option()` 추가분. `library` 아키타입의 모듈 on/off 옵션. 이름은 **`{{PROJECT_NAME_UPPER}}_BUILD_<MODULE>_LIB`** 로 접두사를 붙입니다(서브모듈로 소비될 때 상위 프로젝트 옵션과 충돌하는 것을 막음 — CppToolkit이 무접두사를 써서 실제로 충돌한 사례가 있음). `BUILD_TESTS` 만 예외로 무접두사(`build.sh -t` 와 이름을 맞춤) | `CMakeLists.root.tmpl` |
| `{{TOOLKIT_CACHE_BLOCK}}` | CppToolkit 옵션 캐시 선점 블록(§2.1). 미포함 시 빈 문자열 | `CMakeLists.root.tmpl` |
| `{{SUBDIRECTORY_BLOCK}}` | 루트 `add_subdirectory()` 목록. 의존 라이브러리 → 실행 파일 순서 | `CMakeLists.root.tmpl` |
| `{{AGGREGATE_FIND_PACKAGE_BLOCK}}` | 집계 디렉터리가 모아 선언하는 `find_package()` | `CMakeLists.aggregate.tmpl` |
| `{{AGGREGATE_SUBDIRECTORY_BLOCK}}` | 집계 디렉터리 하위 모듈 `add_subdirectory()` | `CMakeLists.aggregate.tmpl` |
| `{{MODULE_FIND_PACKAGE_BLOCK}}` | 이 모듈이 링크하는 외부 패키지의 `find_package()` | `CMakeLists.module.tmpl` |
| `{{MODULE_LINK_TARGETS}}` | 모듈이 링크할 타겟 | `CMakeLists.module.tmpl` |
| `{{MAIN_FIND_PACKAGE_BLOCK}}` | 실행 파일 디렉터리의 `find_package()` | `CMakeLists.executable.tmpl` |
| `{{MAIN_LINK_TARGETS}}` | `{{MAIN_TARGET}}Lib` 가 링크할 타겟 | `CMakeLists.executable.tmpl` |
| `{{SAMPLES_SUBDIRECTORY_BLOCK}}` | `Samples/` 하위 `add_subdirectory()` | `CMakeLists.samples.tmpl` |
| `{{SAMPLE_FIND_PACKAGE_BLOCK}}` / `{{SAMPLE_LINK_TARGETS}}` | 샘플의 `find_package()` / 링크 타겟 | `CMakeLists.sample.tmpl` |
| `{{TEST_FIND_PACKAGE_BLOCK}}` | GTest 외에 테스트가 직접 링크하는 패키지. 없으면 빈 문자열 | `CMakeLists.tests.tmpl` |
| `{{TEST_SOURCES}}` | 테스트 소스 파일명 목록(탭 들여쓰기, 줄바꿈 구분) | `CMakeLists.tests.tmpl` |
| `{{TEST_LINK_TARGETS}}` | 테스트가 링크할 프로젝트 타겟 | `CMakeLists.tests.tmpl` |

> **`find_package` 블록이 템플릿마다 따로 있는 이유**: `find_package`가 만드는 IMPORTED 타겟은 **호출한 디렉터리와 그 하위에서만** 보입니다. 형제 디렉터리에서 한 호출은 보이지 않습니다. 실제로 이 스킬을 검증하는 과정에서 `CommonLibrary/`에만 `find_package(nlohmann_json)`을 두고 `Main/`에서 링크했더니 `Target "…Lib" links to: nlohmann_json::nlohmann_json but the target was not found` 로 configure가 실패했습니다. **링크하는 디렉터리마다 `find_package`를 호출하십시오** — 실측 프로젝트가 같은 패키지를 5~6곳에서 중복 호출하는 것이 이 때문입니다.

### vcpkg · 문서 · Docker

| 토큰 | 값 | 산출 방법 |
|------|-----|-----------|
| `{{VCPKG_BASELINE}}` | manifest baseline | 툴킷 포함 시 `.CppToolkit/vcpkg.json` 값, 미포함 시 `git -C ~/vcpkg rev-parse HEAD` |
| `{{VCPKG_DEPS}}` | `dependencies` 배열 본문(스페이스 8칸 들여쓰기, 쉼표 구분) | Phase 1 인프라 응답 + 툴킷 사용 모듈의 전이 의존 |
| `{{TOOLKIT_NOTE}}` | 문서용 한 줄 | `submodule 포함 (.CppToolkit, 사용 모듈: Utilities/Thread)` 또는 `사용하지 않음` |
| `{{TOOLKIT_CONVENTION_NOTE}}` | 규약 문서 상단 인용 | 툴킷 포함 시 `> 본 규약은 CppToolkit 규약(.CppToolkit/docs/code_convention.md, CPPTK-CONV-001)을 상위 근거로 하며, 서브모듈 코드와 스타일을 일치시킨다.` / 미포함 시 빈 문자열 |
| `{{INFRA_NOTE}}` | 사용 인프라 | `없음` 또는 `Redis, PostgreSQL` |
| `{{TREE_BLOCK}}` | 디렉터리 트리 코드블록 본문 | 실제 생성한 트리 |
| `{{MERMAID_COMPONENTS}}` | README mermaid `flowchart LR` 본문(스페이스 4칸 들여쓰기) | 컴포넌트 의존 관계. **`app` 아키타입만** 넣고 `library`·`modular-app`은 트리만 둡니다(실측: 서비스형만 mermaid를 실제로 씀) |
| `{{COMPONENT_TABLE}}` | `ARCHITECTURE_STYLE.md` §4 표의 행들 | `디렉터리 \| 타겟 \| 종류 \| 책임` |
| `{{DOCKER_SERVICE}}` | compose 서비스명·이미지명(소문자) | 기본 `{{PROJECT_NAME}}` |
| `{{DOCKER_USER}}` | 컨테이너 비루트 사용자명 | 기본 `{{PROJECT_NAME}}` 의 소문자 영숫자 부분 |
| `{{DOCKER_RUNTIME_DEPS}}` | runtime 스테이지 apt 패키지(4칸 들여쓰기 + `\` 이어쓰기) | 인프라 응답에서 결정. 없으면 `    ca-certificates` |

---

## Phase 0 — 사전 점검

```bash
pwd && basename "$PWD"
git rev-parse --is-inside-work-tree && git remote -v && git rev-parse --abbrev-ref HEAD
git config user.name
ls -a
git status --porcelain
ls -d ~/vcpkg && git -C ~/vcpkg rev-parse HEAD
cmake --version; ninja --version; c++ --version; clang-format --version
date +%F; date +%Y; uname -s
```

중단·경고 조건:

| 상황 | 처리 |
|------|------|
| git 저장소가 아님 | **중단.** clone 후 재실행 안내 |
| `CMakeLists.txt` 또는 소스 디렉터리가 이미 존재 | **덮어쓰지 않고 중단.** 기존 파일 목록을 보여주고 사용자 판단을 받음 |
| `~/vcpkg` 없음 | 경고 + 설치 안내. 파일 생성은 진행, 빌드 검증은 건너뜀 |
| `cmake`/`ninja` 없음 | 경고 후 파일 생성까지만 진행 |
| `clang-format` 없음 | 경고. `.clang-format` 유효성 검사(Phase 4)를 "미실행"으로 보고 |

- `{{PROJECT_NAME}}` = 저장소 디렉터리명. 하이픈은 그대로 둡니다(`yirang-taskforge`가 실제 관례이며 CMake 타겟명으로 유효합니다). 공백이 포함되면 사용자에게 확인합니다.
- `{{MAIN_TARGET}}`은 디렉터리명과 **다를 수 있습니다**(실측: `Main/` → `TaskForgeWorker`, `MainMQ/` → `MainMQ`). 타겟명은 PascalCase입니다.

---

## Phase 1 — 아키타입·구성 결정 (질문 1회)

`AskUserQuestion`으로 **한 번에** 묻습니다. 각 질문의 첫 옵션이 기본값입니다.

1. **아키타입** — `modular-app`(권장/기본) / `app` / `library`
2. **CppToolkit submodule** — 포함(권장/기본) / 미포함
3. **인프라** (multiSelect) — 없음 / Redis / RabbitMQ / PostgreSQL / Kafka / AWS(S3·SQS) / SQLite
4. **부가 산출물** (multiSelect) — `test.sh` / `docker/` / `.github/workflows/gates.yml` / `CMakePresets.json` / `AGENTS.md` / AI 무시 파일(`.claudeignore` 등)

   기본 선택은 `test.sh` 하나입니다. 나머지는 **근거가 4개 프로젝트 중 1~2곳뿐**이므로 요청이 있을 때만 만듭니다.

   | 산출물 | 실측 근거 | 기본 |
   |--------|-----------|------|
   | `test.sh` | fs-queue(최신) 1/4 — 검증 단일 진입점 | 생성 |
   | `docker/` | taskforge, fs-queue 2/4 | 미생성 |
   | `.github/workflows/gates.yml` | taskforge 1/4, 그마저 **미커밋 상태** | 미생성 |
   | `CMakePresets.json` | onnx 1/4(가장 오래된 프로젝트). `build.sh` 와 설정이 이중화되어 드리프트 위험 | 미생성 |
   | `AGENTS.md` | fs-queue, CppToolkit 2/4. 둘 다 `CLAUDE.md` 와 빌드·스타일 절이 중복 | 미생성 |
   | AI 무시 파일 3종 | fs-queue 1/4 | 미생성 |

> 응답을 못 받으면 `modular-app` + 툴킷 포함 + 인프라 없음 + `test.sh`만으로 진행하고, 그 사실을 최종 보고에 적습니다. 엄격한 60초 타임아웃이 필요하면 `~/.claude/skills/cpp-project-init/scripts/ask_submodule.sh`(macOS `osascript`, 무응답 시 `yes`)를 서브모듈 질문에만 대신 쓸 수 있습니다.

이어서 컨셉을 짧게 확인합니다(사용자가 이미 설명했다면 생략). `{{PROJECT_SUMMARY}}`, `{{MAIN_TARGET}}`, 모듈 이름 1~3개. 답을 못 받으면 `TBD` 표기로 생성하고 보고에 명시합니다.

**과한 골격 금지**: 인프라 응답에 없는 vcpkg 의존성, 쓰지 않을 모듈 디렉터리, 빈 인터페이스, 참조되지 않는 CMake 옵션을 만들지 않습니다. 부가 산출물도 선택된 것만 생성합니다.

---

## Phase 2 — submodule · vcpkg baseline · 의존성 확정

### 2.1 툴킷 포함하는 경우

```bash
git submodule add https://github.com/ngee044/CppToolkit.git .CppToolkit
git submodule update --init --recursive
grep -n "builtin-baseline" .CppToolkit/vcpkg.json
```

- `{{VCPKG_BASELINE}}` = **`.CppToolkit/vcpkg.json`의 `builtin-baseline` 값 그대로**. 툴킷과 의존성 버전을 일치시키기 위함이며, 실측상 `yirang-taskforge/vcpkg.json:2`와 `.CppToolkit/vcpkg.json:2`의 baseline이 동일합니다. 값이 없으면 `git -C ~/vcpkg rev-parse HEAD`를 쓰고 그 사실을 보고합니다.
- **의존성 병합**: 툴킷을 `add_subdirectory`로 함께 빌드하므로, 켠 모듈이 요구하는 패키지를 `vcpkg.json`에 넣습니다. 툴킷의 opt-in feature(`aws`)는 가져오지 않고, AWS가 필요하면 `aws-sdk-cpp`를 `default-features: false` + `["s3","sqs"]`로 직접 선언합니다(실측: `yirang-taskforge/vcpkg.json:22-29`).
- `{{TOOLKIT_CACHE_BLOCK}}` — **`add_subdirectory(.CppToolkit)`보다 먼저** 캐시를 선점해 서브모듈의 `option()`이 덮어쓰지 못하게 합니다. `FORCE`는 쓰지 않습니다(실측: `yirang-taskforge/CMakeLists.txt:21-27`, `grep FORCE` 0건 — 외부 `-D` 지정이 항상 우선해야 하므로).

  ```cmake
  # CppToolkit 서브모듈: 사용하는 모듈만 켠다.
  # 주의: Utilities 와 ThreadPool(타겟 Thread) 은 툴킷 루트가 옵션 없이 add_subdirectory 하므로
  #       아래 값과 무관하게 항상 빌드된다. BUILD_THREAD_LIB 는 ThreadSample 등록만 좌우한다.
  set(USE_ENCRYPT_LIBS ON CACHE BOOL "Use encrypt library")
  set(BUILD_NETWORK_LIB OFF CACHE BOOL "Build network library")
  set(BUILD_DATABASE_LIB OFF CACHE BOOL "Build database library")
  set(BUILD_REDIS_LIB OFF CACHE BOOL "Build redis library")
  set(BUILD_RABBIT_MQ_LIB OFF CACHE BOOL "Build rabbitmq library")
  set(BUILD_KAFKA_LIB OFF CACHE BOOL "Build kafka library")
  set(BUILD_AWS_LIB OFF CACHE BOOL "Build aws library")
  set(BUILD_SAMPLES OFF CACHE BOOL "Build samples")
  ```

  Phase 1의 인프라 응답에 따라 `ON`으로 바꿉니다. **명시하지 않은 옵션은 서브모듈 기본값(`BUILD_AWS_LIB`만 `OFF`, 나머지 8개는 `ON` — 실측 `.CppToolkit/CMakeLists.txt:18-26`)을 따르므로, 쓰지 않는 모듈은 반드시 `OFF`로 적어야 빌드 시간이 줄어듭니다.**

  **옵션 OFF = 미빌드가 성립하는 모듈은 Network/Database/Redis/RabbitMQ/Kafka/AWS 뿐입니다.** `Utilities` 와 `ThreadPool`(타겟 `Thread`)은 툴킷 루트 `CMakeLists.txt:28-29` 에서 무조건 `add_subdirectory` 되므로 **항상 빌드됩니다**. 따라서 `{{VCPKG_DEPS}}` 를 산정할 때 두 모듈의 전이 의존은 **모든 옵션이 OFF 여도 반드시 포함**해야 합니다. 빠지면 configure 단계에서 실패합니다.

  `USE_ENCRYPT_LIBS` 는 기본 `ON` 이지만 목록에 없어서 "안 쓰는 건 OFF" 지침을 그대로 따르면 OFF 로 내려질 위험이 있습니다. OFF 로 내리면 항상 빌드되는 `ThreadPool/Job.cpp` 의 `Converter::to_base64` 가 `#ifdef USE_ENCRYPT_MODULE` 안에 갇혀 **컴파일 실패**합니다(`yirang-onnx/CMakeLists.txt:16-18` 이 실제로 밟은 함정).
- **툴킷 타겟명 ≠ 디렉터리명**: `ThreadPool/` → 타겟 `Thread`. 링크 시 이 매핑을 지켜야 합니다(실측: `.CppToolkit/ThreadPool/CMakeLists.txt:3`). **`.CppToolkit/docs/` 는 툴킷 `.gitignore:65` 로 무시되어 서브모듈에는 `sample_test_cases.md` 만 존재합니다 — `module_usage_guide.md` 가 있다고 가정하지 마십시오.** 전체 매핑은 각 모듈의 `<모듈>/CMakeLists.txt` 첫 줄 `set(LIBRARY_NAME …)` 을 직접 grep 해 확인합니다: `grep -n "set(LIBRARY_NAME" .CppToolkit/*/CMakeLists.txt`.
- `.clang-format`은 툴킷에서 복사하고 **반드시 유효성을 확인**합니다.
  ```bash
  cp .CppToolkit/.clang-format .clang-format
  printf 'int main(){}\n' | clang-format --style=file:.clang-format >/dev/null && echo "clang-format OK"
  ```
- 최종 보고에 참고 위치를 안내합니다: `.CppToolkit/Samples/`, `.CppToolkit/docs/sample_test_cases.md`, `.CppToolkit/CLAUDE.md`. **`.CppToolkit/docs/code_convention.md` · `module_usage_guide.md` 는 툴킷 `.gitignore` 대상이라 서브모듈에 없습니다** — 존재를 확인(`ls .CppToolkit/docs/`)한 뒤에만 안내합니다.

브랜치: CppToolkit은 프로젝트별 브랜치를 쓰는 관례가 있습니다. 지정이 없으면 기본 브랜치로 추가하고, 보고에서 `git submodule set-branch` 안내를 남깁니다.

### 2.2 툴킷 미포함하는 경우

```bash
git -C ~/vcpkg rev-parse HEAD
```

`{{VCPKG_BASELINE}}` = 위 결과, `{{TOOLKIT_CACHE_BLOCK}}` = 빈 문자열, `.clang-format` = `templates/clang-format.tmpl`.

### 2.3 vcpkg 패키지 ↔ `find_package` ↔ 링크 타겟

이름이 3중으로 다릅니다. **추측하지 말고 아래 실측표를 쓰거나 `vcpkg_installed/<triplet>/share/<pkg>/*Config.cmake`를 확인**하십시오.

| vcpkg 패키지 | `find_package` | 링크 타겟 | 근거 |
|--------------|----------------|-----------|------|
| `nlohmann-json` | `nlohmann_json CONFIG` | `nlohmann_json::nlohmann_json` | `yirang-fs-queue/CommonLibrary/CMakeLists.txt:5` |
| `sqlite3` | `unofficial-sqlite3 CONFIG` | `unofficial::sqlite3::sqlite3` | `yirang-fs-queue/CommonLibrary/DataBase/CMakeLists.txt:16` |
| `lz4` | `lz4 CONFIG` | `lz4::lz4` | `yirang-fs-queue/CommonLibrary/Utilities/CMakeLists.txt:36` |
| `efsw` | `efsw CONFIG` | `efsw::efsw` | 같은 파일 `:35` |
| `gtest` | `GTest CONFIG` | `GTest::gtest_main` **만** | `yirang-fs-queue/Tests/CMakeLists.txt:3,29-30`. 원본은 `GTest::gtest` 도 함께 지정하지만 `gtest_main` 이 이를 전이적으로 링크하므로 `ld: ignoring duplicate libraries: libgtest.a` 경고가 납니다(이 스킬 검증 중 실측). 템플릿은 경고 0을 위해 `gtest_main` 만 씁니다 |
| `boost-*` | `Boost REQUIRED COMPONENTS …`(CONFIG 없이) | `Boost::json` 등 | `yirang-taskforge/Main/CMakeLists.txt:28,30` |
| `redis-plus-plus` | `redis++ CONFIG` | `redis++::redis++_static`(비 Windows) | `.CppToolkit/Redis/CMakeLists.txt:24-29` |
| `aws-sdk-cpp` | `AWSSDK CONFIG COMPONENTS core s3 sqs` | `${AWSSDK_LIBRARIES}` | `.CppToolkit/AWSService/CMakeLists.txt:27,29` |
| (시스템) | `Threads REQUIRED` | `Threads::Threads` | `yirang-fs-queue/CMakeLists.txt:27` |

표에 없는 패키지는 `ls ~/vcpkg/ports/ | grep <name>`로 포트 존재를 확인하고, config 이름은 포트의 `usage` 파일 또는 설치 트리에서 확인합니다.

---

## Phase 3 — 파일 생성

`templates/`를 Read → 치환 → Write. **이미 존재하는 파일은 덮어쓰지 않고 건너뛴 뒤 보고합니다.**

| 생성 위치 | 템플릿 | 아키타입 | 비고 |
|-----------|--------|----------|------|
| `CMakeLists.txt` | `CMakeLists.root.tmpl` | 전부 | 블록 3개 치환 |
| `{{CORE_LIB_DIR}}/CMakeLists.txt` | `CMakeLists.aggregate.tmpl` | modular-app | 타겟 없음. `find_package` + `add_subdirectory`만 |
| `<Module>/CMakeLists.txt` | `CMakeLists.module.tmpl` | modular-app, library | 모듈당 1개 |
| `{{MAIN_DIR}}/CMakeLists.txt` | `CMakeLists.executable.tmpl` | app, modular-app | `…Lib`(STATIC) + 실행 파일 분리 |
| `Samples/CMakeLists.txt` | `CMakeLists.samples.tmpl` | modular-app, library | `add_subdirectory`만 |
| `Samples/<name>/CMakeLists.txt` | `CMakeLists.sample.tmpl` | modular-app, library | |
| `Tests/CMakeLists.txt` | `CMakeLists.tests.tmpl` | 전부(`BUILD_TESTS`) | foreach + `gtest_discover_tests` |
| `{{MAIN_DIR}}/main.cpp` | 툴킷 포함 시 `main.toolkit.cpp.tmpl`, 아니면 `main.cpp.tmpl` | app, modular-app | 툴킷 판본은 `Logger` 사용 |
| `{{MAIN_DIR}}/Configurations.h` / `.cpp` | `Configurations.h.tmpl` / `Configurations.cpp.tmpl` | app, modular-app | 설정 로딩. `nlohmann-json` 의존 |
| `{{MAIN_DIR}}/{{CONFIG_FILE}}` | `configuration.json.tmpl` | app, modular-app | camelCase 키, 스페이스 2칸 |
| `<Module>/<Module>.h` / `.cpp` | `Module.h.tmpl` / `Module.cpp.tmpl` | modular-app, library | 규약 관용구 포함 |
| `Tests/Test<Module>.cpp` | `ModuleTest.cpp.tmpl` | 전부 | 스켈레톤 3케이스 |
| `vcpkg.json` | `vcpkg.json.tmpl` | 전부 | baseline + 인프라 응답 의존성만 |
| `build.sh` | `build.sh.tmpl` | 전부 | **루트에 두는 스크립트**, `chmod +x` |
| `test.sh` | `test.sh.tmpl` | 선택 | 루트. 검증 단일 진입점 |
| `custom-triplets/arm64-osx.cmake` | `arm64-osx.cmake.tmpl` | 전부(macOS) | **필수.** SDKROOT 릴레이 |
| `CMakePresets.json` | `CMakePresets.json.tmpl` | 선택 | 커밋 대상. `CMakeUserPresets.json`은 `build.sh`가 생성(gitignore) |
| `.clang-format` | 툴킷 복사 또는 `clang-format.tmpl` | 전부 | `Standard: Latest` |
| `.gitignore` | `gitignore.tmpl` | 전부 | `docs/`·`CLAUDE.md`·`AGENTS.md` 포함 |
| `.claudeignore` / `.codexignore` / `.cursorignore` | `aiignore.tmpl` | 선택 | 3개 동일 내용 |
| `.dockerignore` | `dockerignore.tmpl` | 선택(docker) | |
| `docker/Dockerfile` | `docker/Dockerfile.tmpl` | 선택 | builder → test-runner → runtime |
| `docker/docker-compose.yml` | `docker/docker-compose.yml.tmpl` | 선택 | `test` 프로필 |
| `.github/workflows/gates.yml` | `github.gates.yml.tmpl` | 선택 | `${{ }}` 는 치환 대상 아님 |
| `.github/PULL_REQUEST_TEMPLATE.md` | `PULL_REQUEST_TEMPLATE.md` | 전부 | 치환 없음 |
| `README.md` | `README.md.tmpl` | 전부 | mermaid는 `app` 아키타입만 |
| `CLAUDE.md` | `CLAUDE.md.tmpl` | 전부 | 로컬 전용(gitignore) |
| `AGENTS.md` | `AGENTS.md.tmpl` | 선택 | 저장소 지도 + 커밋 규약. 로컬 전용 |
| `LICENSE` | `LICENSE.tmpl` | 전부 | MIT, `{{YEAR}} {{OWNER}}` |
| `docs/ARCHITECTURE_STYLE.md` | `docs/ARCHITECTURE_STYLE.md.tmpl` | 전부 | **Modular / Component-Based 정의** |
| `docs/CODING_CONVENTION.md` | `docs/CODING_CONVENTION.md.tmpl` | 전부 | 규약 SSOT |
| `docs/project_concept.md` | `docs/project_concept.md.tmpl` | 전부 | 컨셉·경계 |

```bash
mkdir -p Tests custom-triplets docs .github
chmod +x build.sh
[ -f test.sh ] && chmod +x test.sh
# AI 무시 파일을 선택했을 때만
[ -f .claudeignore ] && for f in .codexignore .cursorignore; do cp .claudeignore "$f"; done
```

주의:

- `.gitignore`가 `docs/`·`CLAUDE.md`·`AGENTS.md`를 무시하므로 이 문서들은 **로컬 전용**입니다. `docs/`는 4개 프로젝트 전부, `CLAUDE.md`는 3/4가 이 방식입니다(CppToolkit만 추적). 의도된 동작이므로 보고에 명시합니다. AI 도구용 `.*ignore`에는 이 항목들을 **넣지 않습니다** — 에이전트는 문서를 읽어야 하기 때문입니다(실측: `yirang-fs-queue/.claudeignore`).
- **ISO 문서(SRS/SAD/STP/RTM)는 이 시점에 만들지 않습니다.** 요구사항 없는 빈 문서는 과한 산출물입니다. `docs/project_concept.md`에 컨셉만 적고, 요구사항이 정해지면 `iso-doc-writer`로 작성하도록 안내합니다.
- CMake 파일 들여쓰기는 **탭**입니다(4개 프로젝트의 지배 패턴이자 `.CppToolkit/docs/module_usage_guide.md:145-152` 템플릿 원문). 셸 스크립트는 스페이스 4칸, YAML은 스페이스 2칸입니다. 템플릿에 이미 반영되어 있으니 다시 정렬하지 마십시오.

---

## Phase 4 — 검증 (빌드 성공까지가 완료 조건)

```bash
bash ~/.claude/skills/create-cpp-project/scripts/verify_project.sh
```

이 스크립트가 정적 검사를 합니다: 잔존 `{{TOKEN}}`, `.clang-format` 유효성, `file(GLOB)` 사용, 셸 문법(`bash -n`), CMake 파일의 스페이스 들여쓰기 혼입, `add_subdirectory` 대상 디렉터리 실재, `vcpkg.json` JSON 유효성, `Tests/`의 소스 등록 누락.

그 다음 실제 빌드:

```bash
./build.sh 2>&1 | tail -60
cd build && ctest --output-on-failure --no-tests=error
```

- `cpp-build-verifier` 에이전트를 쓰거나 직접 실행합니다.
- CppToolkit을 포함한 첫 빌드는 vcpkg 의존성 설치로 **수십 분** 걸립니다. 시작 전에 사용자에게 알리고 `run_in_background`로 실행합니다.
- `--no-tests=error`를 붙입니다. ctest는 매칭이 0건이어도 0을 반환해 "빈 통과"가 생깁니다(실측 근거: `yirang-fs-queue/docker/Dockerfile:53` 주석의 D-56).
- 생성 소스가 `.clang-format`과 일치하는지 확인합니다.
  ```bash
  clang-format --dry-run --Werror $(git ls-files '*.h' '*.cpp' 2>/dev/null || find . -name '*.h' -o -name '*.cpp' | grep -v '\.CppToolkit')
  ```
- 빌드 실패 시 원인을 분석해 생성 파일을 고칩니다(CMake 등록 누락, 의존성 누락, 타겟명 오류, 플랫폼 플래그). **빌드 성공까지가 완료 조건**입니다. 성공하지 못하면 실패 로그와 원인을 명확히 보고합니다.
- `~/vcpkg`가 없거나 사용자가 빌드를 원하지 않으면 건너뛰고 그 사실을 명시합니다. **"검증됨"으로 적지 않습니다.**

---

## Phase 5 — 보고

```markdown
## 생성 완료: {{PROJECT_NAME}}
- 아키타입: modular-app (원본 규약: yirang-fs-queue)
- CppToolkit submodule: 포함(.CppToolkit @ abc1234, 브랜치 main) | 미포함
- 툴킷 모듈: 항상 빌드 Utilities·Thread / 명시 ON Redis / 나머지 OFF
- vcpkg baseline: `40f3c709…` (출처: .CppToolkit/vcpkg.json | ~/vcpkg HEAD)
- 질문 방식: AskUserQuestion | ask_submodule.sh | 무응답 → 기본값
- 정적 검사: verify_project.sh 전 항목 통과 | 실패 N건
- 빌드: 성공 (`./build.sh`, N분) · ctest N/N | 실패(로그) | 미실행(사유)
- 포맷: clang-format --dry-run --Werror 통과 | 미실행(clang-format 없음)

## 생성한 파일
(트리)

## 확인 필요
- vcpkg.json 의존성: 인프라 응답에 따라 <목록>. 불필요한 항목은 제거하십시오(빌드 시간에 직접 영향).
- CppToolkit 브랜치가 기본 브랜치입니다. 프로젝트 전용 브랜치가 있으면:
  `git submodule set-branch --branch <브랜치> -- .CppToolkit && git submodule update --remote .CppToolkit`
- docs/ · CLAUDE.md · AGENTS.md 는 .gitignore 대상(로컬 전용)입니다.
- 구조 명칭은 Modular Architecture / Component-Based Architecture 입니다(docs/ARCHITECTURE_STYLE.md).

## 다음 단계
1. 요구사항이 정해지면 `iso-doc-writer` 또는 `/project-analysis`로 docs/ ISO 문서(SRS·SAD·STP·RTM) 작성
2. 코드 작성 후 `/code-review`
3. 커밋·PR은 직접 수행 (`.github/PULL_REQUEST_TEMPLATE.md` 적용됨)
```

---

## 실행 시 주의

- 커밋·푸시·PR 생성 금지. `git submodule add`는 워킹트리를 바꾸지만 커밋하지 않습니다.
- 기존 파일 덮어쓰기 금지.
- **과한 골격 금지**: 쓰지 않을 모듈 디렉터리, 빈 인터페이스, 참조되지 않는 CMake 옵션, 인프라 응답에 없는 vcpkg 의존성, 선택하지 않은 부가 산출물(docker/CI/presets)을 만들지 않습니다.
- `Standard: c++23`은 clang-format이 거부하는 값입니다(clang-format 22.1.8에서 `unknown enumerated scalar`로 실측 확인). 지정하면 **설정 파일 전체가 무시되어 포맷팅이 무동작**합니다. `Standard: Latest`를 씁니다.
- 템플릿을 고칠 때는 `references/conventions.md`의 근거 표도 함께 갱신합니다. 근거 없는 규약을 "베스트 프랙티스"라며 추가하지 않습니다.
- `/cpp-project-init`과의 차이: 그 스킬은 `src/` 단일 실행 파일 최소 골격을 만들고 툴킷 미포함 판본이 실제 빌드로 검증되어 있습니다. 이 스킬은 아키타입 선택·모듈 분리·`…Lib` 테스트 분리·`test.sh`/docker/CI까지 실측 규약으로 다룹니다. **최소 골격만 필요하면 `/cpp-project-init`, 실제 포트폴리오 구조를 그대로 따르려면 이 스킬**을 씁니다.
