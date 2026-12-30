# Samples 규약 (실측)

`/create-sample-project` 가 따르는 샘플 디렉터리 규약입니다. 창작하지 않고 `~/CppToolkit`(메인 포트폴리오)과 `~/yirang-fs-queue`(최신)에서 원문을 추출했으며, 근거를 `파일:줄` 로 남깁니다.

**적용 순서**: 대상 프로젝트에 이미 `Samples/` 가 있으면 **그 프로젝트의 패턴이 1순위**입니다. 이 문서는 샘플이 없거나 판단이 갈릴 때의 기준입니다.

추출 시점: 2026-08-30 · 대상: `~/CppToolkit`(`Samples/` 9개, HEAD `800c954`), `~/yirang-fs-queue`(`Samples/` 3개)

---

## 1. CppToolkit — `library` 아키타입의 기준형

### 1.1 디렉터리 배치

```
CppToolkit/
├── CMakeLists.txt              # option(BUILD_SAMPLES) + add_subdirectory(Samples)
├── Utilities/                  # 라이브러리 모듈 (타겟 Utilities)
├── ThreadPool/                 # 라이브러리 모듈 (타겟 Thread ← 이름이 다름)
└── Samples/
    ├── CMakeLists.txt          # 조건부 add_subdirectory 만
    ├── ThreadSample/
    │   ├── CMakeLists.txt
    │   └── ThreadSample.cpp
    ├── NetworkServerSample/
    ├── NetworkClientSample/
    ├── DatabaseSample/
    ├── KafkaSample/
    ├── RedisSample/
    ├── AWSServiceSample/
    ├── FolderWatcherSample/    # Utilities 모듈의 기능별 샘플
    └── FolderCompressionSample/
```

### 1.2 실측 규약표

| ID | 규약 | 근거 |
|----|------|------|
| S-1 | 샘플 1개 = 디렉터리 1개 = 실행 파일 1개 | `Samples/` 9개 디렉터리 전부 |
| S-2 | 소스 파일명 = **디렉터리명 + `.cpp`** | 9개 중 8개. `KafkaSample/main.cpp` 만 예외 → 지배 패턴을 따름 |
| S-3 | 샘플은 **단일 소스 파일** (헤더 분리 없음) | 9개 전부. 110~431줄 |
| S-4 | 샘플 하위 `CMakeLists.txt` 는 **13줄 고정 골격** | `Samples/ThreadSample/CMakeLists.txt:1-13` (아래 §1.3) |
| S-5 | `Samples/CMakeLists.txt` 는 **`add_subdirectory` 만** 하고 타겟을 만들지 않음 | `Samples/CMakeLists.txt:1-35` |
| S-6 | 등록은 **모듈 옵션 AND `BUILD_SAMPLES`** 조건부 | `Samples/CMakeLists.txt:18` `if(BUILD_THREAD_LIB AND BUILD_SAMPLES)` |
| S-7 | 모듈 옵션이 없는 상시 모듈(`Utilities`)은 `BUILD_SAMPLES` 만 검사 | `Samples/CMakeLists.txt:9,13` |
| S-8 | 샘플 안에서 **`find_package` 를 호출하지 않음** — 툴킷 타겟이 의존성을 전파 | `grep -rn find_package Samples/` → **0건** |
| S-9 | 링크는 `target_link_libraries(${PROGRAM_NAME} PUBLIC <라이브러리 타겟명>)` 1줄 | 9개 전부 |
| S-10 | **폴더명 ≠ 링크 타겟명**. `ThreadPool/` → 타겟 `Thread` | `ThreadPool/CMakeLists.txt` `set(LIBRARY_NAME Thread)`, `Samples/ThreadSample/CMakeLists.txt:13` |
| S-11 | 샘플 실행 파일 출력은 `build/bin/` | `CMakeLists.txt:12` `set(CMAKE_RUNTIME_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}/bin")` |
| S-12 | 루트 등록은 `option(BUILD_SAMPLES "Build samples" ON)` + 조건부 `add_subdirectory(Samples)` | `CMakeLists.txt:22`, `CMakeLists.txt:43-45` |
| S-13 | 샘플 이름은 **모듈명이 아니라 시나리오명**일 수 있음 | `Utilities` 모듈에 `FolderWatcherSample`·`FolderCompressionSample` 2개 |
| S-14 | CMake 들여쓰기는 **탭** | `Samples/CMakeLists.txt:14,19,22` |

### 1.3 샘플 `CMakeLists.txt` 고정 골격

`Samples/ThreadSample/CMakeLists.txt` 원문(13줄). `{{SAMPLE_NAME}}` / `{{LINK_TARGET}}` 만 바뀝니다.

```cmake
cmake_minimum_required(VERSION 3.18)

set(PROGRAM_NAME {{SAMPLE_NAME}})
set(CMAKE_CXX_STANDARD 23)
set(CMAKE_CXX_STANDARD_REQUIRED TRUE)

set(SOURCE_FILES {{SAMPLE_NAME}}.cpp)

project(${PROGRAM_NAME} VERSION 1.0.0.0)

add_executable(${PROGRAM_NAME} ${SOURCE_FILES})

target_link_libraries(${PROGRAM_NAME} PUBLIC {{LINK_TARGET}})
```

### 1.4 `Samples/CMakeLists.txt` 등록 블록

```cmake
if({{MODULE_OPTION}} AND BUILD_SAMPLES)
	add_subdirectory({{SAMPLE_NAME}})
endif()
```

모듈 옵션이 없으면(`Utilities` 처럼 항상 빌드되는 모듈):

```cmake
if (BUILD_SAMPLES)
	add_subdirectory({{SAMPLE_NAME}})
endif()
```

### 1.5 소스 관용구 (`ThreadSample.cpp` 실측)

샘플 본문의 지배 패턴입니다. 이 순서를 따릅니다.

| 단계 | 내용 | 근거 |
|------|------|------|
| 1 | include 블록은 파일 상단에 모은다(프로젝트 헤더 `""` + std `<>` + 서드파티 `"boost/..."`) | `ThreadSample.cpp:5-22` |
| 2 | `using namespace Utilities;` / `using namespace Thread;` | `:24-25` |
| 3 | 설정값은 파일 스코프 변수 + `_` 접미사 | `:29-32` `max_count_`, `write_interval_` |
| 4 | `auto main(int32_t argc, char* argv[]) -> int32_t` (후행 반환 타입) | `:34` |
| 5 | `ArgumentParser` 로 CLI 인자 파싱 → 동작을 바꿔볼 수 있게 함 | `:36-37`, 정의 `:92-110` |
| 6 | `Logger::handle()` 설정 → `start()` … `stop()` → `Logger::destroy()` | `:39-44`, `:86-87` |
| 7 | **모든 `std::expected` 반환을 분기 처리**하고 실패를 `Logger` 로 남김 | `:51-58`, `:60-64`, `:66-75`, `:77-81` |
| 8 | 자원은 `std::unique_ptr` / `std::make_shared` 로 명시 소유 | `:48-50` |

> 1행 주의: 실제 배열은 `<iostream>`(:5) → 프로젝트(:7-12) → std(:14-15) → boost(:17-18) → std(:20-22)로 그룹이 섞여 있습니다. **정렬 순서 규약의 근거는 이 파일이 아니라 `agents/code-review-reviewer.md`**(짝 헤더 → 프로젝트 → 표준 → 서드파티)입니다.

핵심: **샘플은 오류 처리를 생략하지 않습니다.** 사용자가 복사해 갈 코드이므로 `std::expected` 분기를 전부 보여주는 것이 샘플의 목적입니다(`ThreadSample.cpp` 110줄 중 오류 분기가 약 1/3).

---

## 2. yirang-fs-queue — `modular-app` 변형

같은 `Samples/` 이지만 규약이 다른 지점이 있습니다. **대상 프로젝트의 기존 패턴을 먼저 읽어야 하는 이유**입니다.

| 항목 | CppToolkit | yirang-fs-queue | 근거 |
|------|-----------|-----------------|------|
| 샘플 이름 | PascalCase `XxxSample` | **kebab-case** `yirangmq-cli-publisher` | `Samples/` 하위 3개 |
| `cmake_minimum_required` | 3.18 | **3.21** | `Samples/CMakeLists.txt:1` |
| 등록 조건 | `if(<옵션> AND BUILD_SAMPLES)` | **무조건 `add_subdirectory`** (옵션 게이트 없음) | `Samples/CMakeLists.txt:3-5` |
| 소스 구성 | 단일 `.cpp` | **다중 파일 허용** (`Configurations.h/.cpp` + `main.cpp`) | `yirangmq-cli-publisher/` |
| `find_package` | 0건 | **직접 호출** `find_package(nlohmann_json CONFIG REQUIRED)` | `yirangmq-demo/CMakeLists.txt:6` |
| 부속물 | 없음 | 설정 JSON, `README.md`, `run-demo.sh` | `yirangmq-demo/` |
| 다중 실행 파일 | 없음 | `function(add_demo_program ...)` 로 3개 생성 | `yirangmq-demo/CMakeLists.txt:16-45` |

`find_package` 를 샘플 디렉터리에서 다시 호출하는 것은 실수가 아닙니다 — IMPORTED 타겟은 호출한 디렉터리와 하위에서만 보이므로(HARNESS.md §6 제약), 툴킷 타겟이 전파하지 않는 의존성을 직접 쓰면 반드시 필요합니다.

---

## 3. 다른 이름을 쓰는 프로젝트

| 프로젝트 | 디렉터리 | 성격 |
|----------|----------|------|
| `~/CppToolkit`, `~/yirang-fs-queue` | `Samples/` | 실행 파일 예제 |
| `~/yirang-onnx` | **`examples/`** | 실행 가능한 최소 예제(모델 + 잡 JSON + 스크립트 + `README.md`). `README.md:111` "빠른 시작 (examples)", 테스트가 `cli_smoke_*` 로 이 자산을 실제 실행 |
| `~/yirang-taskforge` | 없음 | 사용법을 `README.md:102` "API 사용법" 본문으로만 안내 |

**스킬은 `Samples/` → `samples/` → `examples/` 순으로 탐지하고, 셋 다 없으면 사용자에게 어느 이름으로 만들지 확인합니다.** 임의로 새 이름을 만들지 않습니다.

---

## 4. 샘플 ≠ 테스트

`~/CppToolkit` 에는 `enable_testing()`·`add_test`·`find_package(GTest)` 가 **0건**이며 검증을 `Samples/` 실행 + `docs/sample_test_cases.md` 대조로만 합니다(`skills/create-cpp-project/references/archetypes.md:113`).

그렇더라도 둘은 목적이 다릅니다.

| | Samples | Tests |
|---|---------|-------|
| 독자 | 라이브러리 **소비자** | 라이브러리 **유지보수자** |
| 목적 | 사용법 안내 | 회귀 검출 |
| 실패 시 | 사람이 보고 판단 | CI 가 즉시 실패 |
| 중복 | **의도적 중복 허용**(각 샘플이 독립 실행 가능해야 함) | 중복 제거 대상 |

이 스킬은 샘플만 만듭니다. 테스트가 필요하다고 판단되면 보고에 남기고 사용자 판단에 맡깁니다.
