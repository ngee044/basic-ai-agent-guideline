# create-cpp-project 규약 근거

이 스킬의 템플릿은 창작물이 아니라 **사용자의 실제 프로젝트에서 추출한 규약**입니다. 이 문서가 그 근거를 기록합니다. 템플릿을 고칠 때는 이 표도 함께 갱신하고, 근거 없는 규약을 "베스트 프랙티스"라며 추가하지 않습니다.

## 0. 추출 원본

| 프로젝트 | 경로 | 최종 커밋(추출 시점) | 성격 |
|----------|------|---------------------|------|
| yirang-fs-queue | `~/yirang-fs-queue` | `72ba077` 2026-08-05 | 가장 최신. CommonLibrary + MainMQ + Samples + Tests + docker |
| CppToolkit | `~/CppToolkit` | `fa32d37` 2026-08-03 | **메인 포트폴리오**. 나머지 3개가 submodule로 소비하는 중심 라이브러리 |
| yirang-taskforge | `~/yirang-taskforge` | `e0caddd` 2026-07-28 | C++ 워커 + 다언어 REST Interface |
| yirang-onnx | `~/yirang-onnx` | `dec08f7` 2026-07-21 | 라이브러리 + CLI + tests + examples |

규약이 갈릴 때 **최신 프로젝트를 우선**합니다. 위 순서가 그 우선순위입니다.

---

## 1. 4개 전부에서 확인된 불변 규약

| # | 규약 | 근거 |
|---|------|------|
| I-1 | C++23 을 `set(CMAKE_CXX_STANDARD 23)` + `set(CMAKE_CXX_STANDARD_REQUIRED TRUE)` 변수 방식으로 지정. `target_compile_features` 미사용 | taskforge `CMakeLists.txt:4-5`, onnx `:3-4`, fs-queue `:4-5`, CppToolkit `:6-7` |
| I-2 | `include/` 디렉터리 없음. 헤더와 소스를 같은 모듈 디렉터리에 동거 | 4개 프로젝트 트리 실측 |
| I-3 | flat include — 경로 접두어 없이 파일명만 (`#include "Logger.h"`) | fs-queue `MainMQ/QueueManager.h:3-4`, CppToolkit `ThreadPool/ThreadPool.cpp:3-5` |
| I-4 | 모든 헤더가 `#pragma once`. include guard 매크로 0건 | CppToolkit 54/54, fs-queue 31/31, onnx 11/11, taskforge 5/5 |
| I-5 | 소스는 `set(HEADER_FILES …)`/`set(SOURCE_FILES …)` 로 **명시 나열**. `file(GLOB)` 0건 | 4개 전 CMakeLists. CppToolkit `docs/module_usage_guide.md:170` 이 명문 금지 |
| I-6 | 헤더 목록도 `add_library`/`add_executable` 인자에 함께 전달(IDE 노출) | fs-queue `CommonLibrary/Utilities/CMakeLists.txt:31`, taskforge `Main/CMakeLists.txt:26` |
| I-7 | 라이브러리·아카이브 출력이 `${CMAKE_BINARY_DIR}/lib` | taskforge `:8-9`, onnx `:9-10`, fs-queue `:12-13`, CppToolkit `:13-14` |
| I-8 | SHARED 라이브러리 0건. 전부 STATIC(명시 또는 타입 미지정 + `BUILD_SHARED_LIBS=OFF`) | `ls build/lib` → `.a` |
| I-9 | vcpkg **manifest 모드**, 루트 `vcpkg.json` 1개. 하위 모듈에 매니페스트 없음 | 4개 `build/CMakeCache.txt` 의 `VCPKG_MANIFEST_MODE=ON` |
| I-10 | 의존성은 vcpkg → `find_package(...)` → **임포트 타겟** 링크. 경로 직접 지정 없음 | fs-queue §3.14 매핑표, taskforge `Main/CMakeLists.txt:28,30` |
| I-11 | 루트 `build.sh` 가 정본 빌드 진입점(실행 권한 有). 툴체인을 `-DCMAKE_TOOLCHAIN_FILE` 로 주입 | taskforge `build.sh:7-16`, onnx `:18,60`, fs-queue `:188,205`, CppToolkit `:21,25` |
| I-12 | `build.sh` 기본 빌드 타입 `Release` | taskforge `:36`, onnx `:61`, fs-queue `:12`, CppToolkit `:27` |
| I-13 | C++ 소스 들여쓰기 100% 탭 (스페이스 시작 줄 0) | 파일별 `grep -cP '^\t'` 실측 |
| I-14 | Allman 중괄호 | fs-queue `MainMQ/QueueManager.h:21-22`, CppToolkit `ThreadPool/ThreadPool.h:13,18` |
| I-15 | 파일명·클래스·구조체·enum = PascalCase / 함수·지역변수 = snake_case | 4개 헤더 실측 |
| I-16 | 멤버 변수는 후행 밑줄 | fs-queue `MainMQ/QueueManager.h:46-54`, CppToolkit `ThreadPool/ThreadPool.h:46-52` |
| I-17 | 후행 반환 타입 `auto f(...) -> T` 전면 사용 | CppToolkit `ThreadPool/ThreadPool.h:23-43`, fs-queue `MainMQ/QueueManager.h:27-28` |
| I-18 | 무인자 함수에 `(void)` 명시(소멸자 포함) | CppToolkit `ThreadPool/ThreadPool.h:21,23`, fs-queue `:25,27` |
| I-19 | 문자열 조립은 `std::format` (`+`·`sprintf` 금지) | CppToolkit 34파일, fs-queue 34파일, onnx 9, taskforge 6 |
| I-20 | `.gitignore` 에 `docs/` — 문서는 로컬 전용 | taskforge `:13`, onnx `:16`, fs-queue `:64`, CppToolkit `:65` |
| I-21 | `.gitignore` 에 `build/` | taskforge `:25`, onnx `:15`, fs-queue `:74`, CppToolkit `:33` |
| I-22 | 문서 ID 체계 `<PREFIX>-<TYPE>-<3자리>` | `YTF-SRS-001`, `YONNX-SRS-001`, `YMQ-SRS-001`, `CPPTK-CONV-001` |
| I-23 | 문서 상단 `\| 항목 \| 내용 \|` 2열 메타 표 + 그 뒤 `>` 인용 블록 | fs-queue `docs/SRS.md:1-16`, CppToolkit `docs/code_convention.md:3-11` |
| I-24 | CMake 명령어 전부 소문자, `endif()`/`endforeach()` 인자 비움 | 4개 전 CMakeLists |
| I-25 | `install()`/`export()`/`*Config.cmake` 0건 (소스 소비 전제) | 4개 grep 0 |
| I-26 | 리소스는 `add_custom_command(TARGET ... POST_BUILD ... copy_if_different)` 로 출력 디렉터리에 동기화 | taskforge `Main/CMakeLists.txt:33-40`, onnx `:36-47`, fs-queue `MainMQ/:48-55` (CppToolkit은 리소스 없음) |
| I-27 | `find_package` 를 **필요한 디렉터리마다 중복 호출** | fs-queue 는 `nlohmann_json` 을 `CommonLibrary`, `MainMQ`, `MainMQ/BackendAdapter`, Samples 3곳에서 각각 호출 |

---

## 2. 갈리는 지점과 이 스킬의 채택

| # | 주제 | 변형 | 채택 | 이유 |
|---|------|------|------|------|
| D-1 | `cmake_minimum_required` | 3.18(3개) / **3.21**(fs-queue) | **3.21** | 최신 프로젝트 값. `ctest --test-dir`(CMake 3.20+)를 쓰는 `build.sh`·`test.sh` 의 하한을 만족. onnx 도 `CMakePresets.json` 에서 이미 3.21 요구 |
| D-2 | 실행 파일 출력 | `build/out`(3개) / `build/bin`(CppToolkit, 샘플 전용) | **`build/out`** | 3/4 |
| D-3 | `project()` 위치 | 출력 경로·PREFIX_PATH 설정 **뒤**(3개) / 표준 설정 직후(onnx) | **뒤** | 3/4. `list(APPEND CMAKE_PREFIX_PATH ...)` 가 `find_package` 보다 먼저 와야 함 |
| D-4 | 프로젝트명 전달 | `set(PROGRAM_NAME …)` → `project(${PROGRAM_NAME})`(3개) / 리터럴(onnx) | **변수 방식** | 3/4 |
| D-5 | `CMAKE_POSITION_INDEPENDENT_CODE` | 전역 ON(fs-queue) / Linux 한정(CppToolkit) / 없음(2개) | **전역 ON** | 최신 프로젝트의 최단 형태. 비용 0 |
| D-6 | `CMAKE_MODULE_PATH` | fs-queue·CppToolkit이 **없는 `cmake/`** 를 가리킴(dangling) | **생성하지 않음** | 두 곳 모두 실측상 결함 |
| D-7 | `CMAKE_EXPORT_COMPILE_COMMANDS` | CMakeLists 0/4. fs-queue `build.sh:206` 만 `-D` 주입 | **`build.sh` 가 주입** | clangd 인덱스(`.cache/clangd` 가 4/4에 존재)에 필요하지만 CMakeLists를 오염시키지 않음 |
| D-8 | 테스트 디렉터리명 | `Tests/`(fs-queue) / `tests/`(onnx) / 없음(2개) | **`Tests/`** | 최신 + 유일한 실전 트리(11스위트). 형제 디렉터리가 PascalCase 라 일관 |
| D-9 | 테스트 타겟 구성 | 파일당 실행 파일 `foreach`(fs-queue) / 단일 실행 파일(onnx) | **`foreach` 파일당 1개** | 최신 + `ctest -R` 로 대상별 실행 가능 |
| D-10 | ctest 등록 | `gtest_discover_tests`(테스트 있는 2/2) | **`include(GoogleTest)` + `gtest_discover_tests`**. `add_test` 수동 등록 안 함, `LABELS` 안 씀 | 테스트를 가진 두 프로젝트가 동일. 라벨은 두 곳 모두 0건 |
| D-11 | 오류 반환 관용구 | `std::expected<T, std::string>`(CppToolkit 69파일, taskforge, onnx) / `std::tuple<bool, std::optional<std::string>>`(fs-queue 14헤더) | **`std::expected<T, std::string>`** | (i) 모든 아키타입이 CppToolkit을 링크할 수 있고 그 API가 `std::expected` — 한 바이너리에 두 오류 모델이 섞이는 것을 막음 (ii) C++23 표준 기능 (iii) 채택 파일 수 최다. fs-queue 형은 규약 문서에 "레거시 허용"으로 병기 |
| D-12 | CMake 옵션 접두사 | 없음(3개) / 있음(onnx `YIRANG_ONNX_BUILD_TESTS`) | **모듈·기능 옵션은 `{{PROJECT_NAME_UPPER}}_` 접두사, `BUILD_TESTS` 만 무접두사** | CppToolkit이 무접두사를 써서 taskforge가 서브모듈 옵션명을 그대로 덮어쓰는 상황이 실제 발생 |
| D-13 | 서브모듈 옵션 선점 | `set(... CACHE BOOL "설명")` **`FORCE` 없음** (taskforge) | **동일** | `FORCE` 를 쓰면 외부 `-D` 지정을 무시하게 됨. taskforge `grep FORCE` 0건 |
| D-14 | `.clang-format` | 39줄 동일 파일 3/4(onnx == CppToolkit 바이트 동일) / 없음(fs-queue) | **생성함.** `Standard: Latest` | 3/4. fs-queue는 파일 없이 문서 규약만으로 유지하다 `MainMQ/Configurations.h:30-60` 들여쓰기 붕괴가 남음 → 도구 강제 채택 근거 |
| D-15 | build.sh 옵션 파싱 | 수동 `case` + usage + 컬러 로그(fs-queue) / 환경변수만(onnx, CppToolkit) / 최소(taskforge) | **fs-queue 형** | 최신 + 조작이 가장 쉬움 |
| D-16 | 셸 들여쓰기 | 스페이스 4(taskforge, fs-queue, docker 헬퍼 4/4) / 탭(onnx, CppToolkit) | **스페이스 4** | 셸 스크립트 전반의 지배 패턴 |
| D-17 | build.sh shebang | `#!/bin/bash`(3개) / `#!/usr/bin/env bash`(taskforge) | **`#!/bin/bash`** | 3/4 |
| D-18 | 생성기 | `-G Ninja` 고정(3개) / 미지정(fs-queue) | **`-G Ninja` + `command -v ninja` 실패 시 기본 생성기 폴백** | 3/4 |
| D-19 | macOS SDK 처리 | SDK 프로브 후 순회(CppToolkit) / Xcode SDK 강제(taskforge) / 컴파일러 폴백(onnx) / 없음(fs-queue) | **CppToolkit 형 프로브 + `custom-triplets/arm64-osx.cmake` SDKROOT 릴레이** | 컴파일러를 바꾸지 않는 방식이며, 이 스킬 검증 과정에서 gtest·nlohmann-json 설치와 빌드가 실제로 통과함 |
| D-20 | vcpkg 탐색 | 6경로 폴백 + `-v`(fs-queue) / 3단(taskforge) / `$HOME/vcpkg`(onnx) / `../vcpkg`(CppToolkit) | **6경로 폴백 + `-v/--vcpkg` + `VCPKG_ROOT`** | 나머지 3개 경로를 모두 포함하는 상위집합 |
| D-21 | `vcpkg.json` 필드 | `builtin-baseline` + `dependencies`(2개) / + `name`/`version`/`overrides`(onnx) / `dependencies` 만(fs-queue) | **`builtin-baseline` + `dependencies`** | baseline 3/4(재현성). `name`/`version` 은 3/4 부재이고 onnx에서 CMake 버전과 드리프트가 실제 발생 |
| D-22 | `vcpkg_installed` 위치 | `build/` 하위(3개) / 소스 루트 재사용(CppToolkit) | **`build/vcpkg_installed`(기본값)** | 3/4. CppToolkit 방식은 `build.sh` 가 매번 `rm -rf build` 하는 전제에서만 필요하고, 채택한 `build.sh` 는 `-c` 만 삭제 |
| D-23 | 네임스페이스 | PascalCase 모듈 네임스페이스(CppToolkit 8/8, onnx) / 전역(fs-queue, taskforge) | **PascalCase 필수** | 전역을 택한 두 곳에서 결함 관측(fs-queue `MainMQ/Configurations.h:13` 헤더 내 `using namespace`, 같은 파일 30-60행 들여쓰기 붕괴). 서브모듈 소비 시 심볼 충돌 방지 근거도 있음 |
| D-24 | 규약 문서 파일명 | 4개가 전부 다름(`CODING_CONVENTION.md` / `CODE_CONVENTIONS.md` / `code_convention.md` / `conventions/CPP_CODING_CONVENTION.md`) | **`docs/CODING_CONVENTION.md`** | 근거가 갈리므로 하네스 내부 일관성으로 판정: `cpp_guideline/CODING_CONVENTION.md` 와 `/guideline-apply` 가 쓰는 이름에 맞춤 |
| D-25 | ISO 문서 초기 생성 | 3/4 가 SRS/SAD/STP/RTM 보유 | **초기 생성하지 않음** | 요구사항 없는 빈 ISO 문서는 추적성을 만들지 못함. 전역 지침 및 `/cpp-project-init` 판단 계승 |
| D-26 | README 다이어그램 | mermaid(taskforge 2블록, fs-queue 6블록) / ASCII·없음(onnx, CppToolkit) | **`app` 아키타입만 mermaid**, 나머지는 트리 | 2/4. 라이브러리형은 실제로 그림을 쓰지 않음 |
| D-27 | `AGENTS.md` | 있음(fs-queue 152줄, CppToolkit 35줄) / 없음(2개) | **옵션(기본 미생성)** | 2/4이며 둘 다 `CLAUDE.md` 와 빌드·스타일 절이 중복. CppToolkit은 수치까지 어긋남(`AGENTS.md:19` "C++20" vs 실제 23) |
| D-28 | CI 워크플로 | `gates.yml`(taskforge, **미커밋**) / 없음(3개) | **옵션(기본 미생성)** | 1/4이며 `git ls-files .github` 0건 |
| D-29 | PR 템플릿 | 3섹션(fs-queue) / 없음(3개) | **생성함** | 1/4로 근거가 얇지만 비용 0이고 `/cpp-project-init` 계승. 검증 체크리스트를 추가함 |
| D-30 | `docker/` | 2스테이지(taskforge) / 4스테이지 + 헬퍼(fs-queue) / 없음·빈 디렉터리(2개) | **옵션.** 3스테이지(builder → test-runner → runtime) | 2/4. 4스테이지의 integration-test는 시나리오가 생긴 뒤 추가 |
| D-31 | AI 무시 파일 3종 | fs-queue만 | **옵션(기본 미생성)** | 1/4 |
| D-32 | `CMakePresets.json` | onnx만(+`build.sh` 가 `CMakeUserPresets.json` 재생성) | **옵션(기본 미생성)** | 1/4이며 가장 오래된 프로젝트. `build.sh` 와 설정이 이중화되어 드리프트 위험(실제로 onnx 문서가 구버전 상태) |
| D-33 | LICENSE | MIT 3/4 바이트 동일 / 비상업 자작(CppToolkit) | **MIT** | 3/4 |
| D-34 | `.cpp`의 `using namespace` 상세 | 상단 디렉티브 + 본문 비수식, 헤더는 수식(fs-queue `5b6aacd` 2026-08-30) / 개별 `using` 선언 혼용(fs-queue 구형 Tests) | **디렉티브 + 본문 비수식, 헤더는 `Utilities::` 수식, 개별 선언 대신 디렉티브 통일** | 추출 시점(`72ba077`) 이후 커밋에서 확립된 최신 규약. D-23(헤더 디렉티브 결함 관측)·교정 항목 7의 상세화 — 헤더 디렉티브는 포함한 모든 TU로 번짐 |
| D-35 | 상주 잡(ThreadPool 상주 Job) 등록 | protected 멤버 함수 + `[this]` 위임 람다 + **Job 제목 = 잡 함수명** + 잡 수만큼 `LongTerm` 전용 워커, 주기 잡은 자기 재등록(fs-queue `7dcead2` 2026-08-30, ADR-14; 콜백 처리 원형은 RealTimeMessageChat `MainServer.cpp:117`) / 익명 람다 + 제목≠함수명(fs-queue 구형) | **전자** | 로그의 Job 제목 → 코드 1:1 추적. 자기 재등록은 `ThreadPool::stop()` join-under-lock 교착 수정을 전제(fs-queue `5b6aacd`의 `ThreadPool.cpp` 수정 + TestThreadPool 회귀). **판정법: `stop()` 이 워커 목록을 스냅샷한 뒤 락을 놓고 join 하면 (B) 사용 가능.** 현행 CppToolkit 은 이미 이 형태이며, `push(Job)` 이 어떤 뮤텍스도 잡지 않으므로 교착하지 않는다(종료 중이면 lock 게이트로 즉시 실패). 반면 구세대 서브모듈(tuple 반환 세대)은 `mutex_` 를 든 채 join 하므로 (B) 금지. 콜백 반환 타입은 D-11 채택에 따라 `std::expected<void, std::string>` 로 표기 |

---

## 3. 원본에 있으나 템플릿에 옮기지 않은 것 (교정 항목)

| # | 원본의 문제 | 근거 | 처리 |
|---|-------------|------|------|
| 1 | `CMAKE_MODULE_PATH` 가 존재하지 않는 `cmake/` 를 가리킴 | fs-queue `CMakeLists.txt:15`, CppToolkit `:11` | 제거 |
| 2 | `.clang-format` 의 `BreakConstructorInitializersBeforeComma`(deprecated 별칭)와 `BreakConstructorInitializers` 가 같은 개념을 반대로 지정 | CppToolkit `.clang-format:30` vs `:37` | deprecated 별칭 제거(적용 결과 동일: `BeforeComma`) |
| 3 | `.gitignore` 에 Go/Node 잔재(`vendor/`, `go.work`, `*.test`, `coverage.*`, `api-service`) | fs-queue `.gitignore:27-41` | 제외 |
| 4 | `.gitignore` 중복 6쌍 + `bin/`·`obj/`·`*.lib` 미앵커 + `AGENTS.md` 가 OS 섹션에 배치 | CppToolkit `.gitignore:1-6,33-50,62` | 정리·재배치 |
| 5 | 문서가 `Standard: c++23` 이라고 기술 (clang-format이 거부하는 값) | taskforge `.clang-format:39`, CppToolkit `docs/code_convention.md:64`, onnx `docs/CODING_CONVENTION.md:67` | `Standard: Latest` 로 고정 + 검사 스크립트에 탐지 추가 |
| 6 | `Tests` 가 `GTest::gtest` 와 `GTest::gtest_main` 을 함께 링크 → 중복 링크 경고 | fs-queue `Tests/CMakeLists.txt:29-30` | `gtest_main` 만 링크 |
| 7 | 헤더에서 `using namespace` 사용 | fs-queue `MainMQ/Configurations.h:13` | 규약 문서에 금지 명시, 템플릿은 `.cpp` 에서만 사용 |
| 8 | `find_package(AWSSDK)` 호출보다 앞에서 `${AWSSDK_INCLUDE_DIRS}` 사용 | CppToolkit `AWSService/CMakeLists.txt:25` vs `:27` | 템플릿은 `find_package` → `target_link_libraries` 순서 고정 |
| 9 | vcpkg 의존성 선언만 있고 어디서도 `find_package` 하지 않는 항목 6개 | CppToolkit `vcpkg.json:6,16,17,22,23,31` | 인프라 응답에 있는 것만 선언 |
| 10 | 빈 자리표시자 디렉터리(`ExampleProject/`, `docker/config/`, `scripts/`, `docker/`) | fs-queue, CppToolkit | 만들지 않음 |
| 11 | `build.sh` 사용 예시가 실존하지 않는 파일을 가리킴(`--toolchain cmake/arm64.cmake`) | fs-queue `build.sh:68` | 예시에서 제외 |

---

## 4. 검증 상태

**검증됨** (macOS arm64 26.x, Apple clang 16.0.0, CMake 4.3.4, Ninja, clang-format 22.1.8, vcpkg `~/vcpkg`)

`modular-app` 아키타입 · 툴킷 미포함 · 의존성 `nlohmann-json` + `gtest` 판본을 템플릿에서 생성해 실행했습니다.

| 항목 | 결과 |
|------|------|
| `verify_project.sh` | 12/12 통과 |
| `clang-format --dry-run --Werror` (생성 소스 6파일) | 통과 (위반 0) |
| `./build.sh --test` | 성공. vcpkg가 `nlohmann-json 3.12.0`, `gtest` 설치 후 8타겟 빌드 |
| 컴파일·링크 경고 | 0 |
| `ctest --no-tests=error` | 3/3 통과 (`QueueCoreTest.*`) |
| 실행 파일 동작 | `build/out/SampleWorker` 실행 성공. `{{CONFIG_FILE}}` 의 값 변경이 출력에 반영됨(`workerCount=17`), 잘못된 값(`workerCount=0`)은 `std::expected` 오류 경로로 `exit 1` |
| macOS SDK 프로브 | 기본 SDK가 통과해 프로브가 분기하지 않음 — **프로브의 폴백 경로는 미검증** |

**미검증**

| 항목 | 사유 |
|------|------|
| `app` · `library` 아키타입 | 생성·빌드를 실행하지 않았습니다. 템플릿 문법만 확인 |
| CppToolkit submodule 포함 판본 | 전체 의존성 빌드가 수십 분이라 실행하지 않았습니다 |
| `test.sh` 의 docker 단계 | Docker 이미지를 만들지 않았습니다 |
| `docker/Dockerfile`, `docker/docker-compose.yml` | 빌드·실행하지 않았습니다 |
| `.github/workflows/gates.yml` | GitHub에서 실행하지 않았습니다. YAML 문법만 확인 |
| `CMakePresets.json` | `cmake --preset` 을 실행하지 않았습니다 |
| Windows / Linux | macOS에서만 검증했습니다. `build.sh` 는 `uname` 분기를 갖지만 Windows용 스크립트는 만들지 않습니다 |
| `build.sh` 의 크로스컴파일 옵션(`--triplet`/`--toolchain`/`--static`) | 셸 문법만 확인. 실제 크로스 빌드 미수행 |
| macOS SDK 프로브 폴백 | 이 머신의 기본 SDK가 Apple clang 16과 호환되어 폴백 경로가 실행되지 않았습니다 |
