# 아키타입 상세

`create-cpp-project` 가 생성할 수 있는 3개 아키타입입니다. 각 트리는 실제 프로젝트에서 그대로 가져왔습니다.

## 구조를 부르는 이름

세 아키타입 전부 동일한 구조 원칙을 씁니다.

| 용어 | 정의 |
|------|------|
| **Modular Architecture** | 모듈 단위로 분리된 구조 |
| **Component-Based Architecture** | 기능 컴포넌트 중심 구조 |

**"오케스트레이션 패턴(Orchestration Pattern)"이라고 부르지 않습니다.** 그 용어는 마이크로서비스 간 조정·워크플로우 제어를 가리키며, 폴더·모듈 구조를 설명하는 정식 디자인 패턴 이름으로 쓰면 과장입니다. 폴더 구조를 GoF 디자인 패턴 이름으로 부르는 표현도 쓰지 않습니다. 예외는 **런타임 동작**으로서의 작업 조정 — 그때는 `orchestration` 이 정확한 용어입니다.

공통 구조 규칙:

- 최상위(또는 집계 디렉터리 하위) 디렉터리 1개 = CMake 타겟 1개 = 기능 컴포넌트 1개
- 헤더와 소스 동거. `include/` 분리 없음
- `target_include_directories(<타겟> PUBLIC ${CMAKE_CURRENT_SOURCE_DIR})` → flat include
- 소스는 `HEADER_FILES`/`SOURCE_FILES` 명시 나열. `file(GLOB)` 금지
- 출력: 실행 파일 `build/out`, 라이브러리 `build/lib`

---

## A. `app` — 단일 서비스/워커 실행 파일

원본: **yirang-taskforge** (`Main/` 하나 + `.CppToolkit` submodule)

```
{{PROJECT_NAME}}/
├── CMakeLists.txt              # add_subdirectory(.CppToolkit) → add_subdirectory({{MAIN_DIR}})
├── .CppToolkit/                # submodule (선택)
├── {{MAIN_DIR}}/               # 기본값 Main
│   ├── CMakeLists.txt          # {{MAIN_TARGET}}Lib(STATIC) + {{MAIN_TARGET}}(실행 파일)
│   ├── main.cpp
│   ├── Configurations.h/.cpp
│   └── {{CONFIG_FILE}}         # POST_BUILD 로 build/out 에 복사
├── Tests/                      # BUILD_TESTS=ON 일 때
│   ├── CMakeLists.txt
│   └── Test<대상>.cpp
├── custom-triplets/arm64-osx.cmake
├── build.sh
├── vcpkg.json
├── .clang-format · .gitignore · LICENSE · README.md · CLAUDE.md
└── docs/                       # ARCHITECTURE_STYLE · CODING_CONVENTION · project_concept
```

**선택 기준**: 실행 파일 하나로 끝나는 워커·데몬. 로직을 다른 실행 파일이나 샘플에서 재사용할 계획이 없을 때.

**주의**: taskforge 원본에는 C++ 테스트 타겟이 **없습니다**(검증은 docker e2e 스크립트로 함). 이 스킬은 `Tests/` 를 항상 만듭니다 — 회귀 검증이 없는 상태를 기본값으로 두지 않기 위함입니다.

---

## B. `modular-app` — 코어 라이브러리 + 실행 파일 + 샘플 + 테스트 (기본 권장)

원본: **yirang-fs-queue** (`CommonLibrary/` 4모듈 + `MainMQ/` + `Samples/` 3개 + `Tests/` 11스위트)

```
{{PROJECT_NAME}}/
├── CMakeLists.txt              # {{CORE_LIB_DIR}} → {{MAIN_DIR}} → Samples → (Tests)
├── {{CORE_LIB_DIR}}/           # 기본값 CommonLibrary. 집계 디렉터리 — 타겟을 만들지 않는다
│   ├── CMakeLists.txt          # 공통 find_package + add_subdirectory 만
│   └── <Module>/               # 모듈 1개 = 라이브러리 타겟 1개
│       ├── CMakeLists.txt
│       └── <Module>.h/.cpp
├── {{MAIN_DIR}}/
│   ├── CMakeLists.txt          # {{MAIN_TARGET}}Lib(STATIC) + {{MAIN_TARGET}}
│   ├── main.cpp
│   ├── Configurations.h/.cpp
│   └── {{CONFIG_FILE}}
├── Samples/                    # 사용 예제 실행 파일
│   ├── CMakeLists.txt
│   └── <sample>/CMakeLists.txt, main.cpp
├── Tests/                      # {{MAIN_TARGET}}Lib 를 링크
├── custom-triplets/ · build.sh · test.sh · vcpkg.json
└── docs/
```

**선택 기준**: 로직을 테스트·샘플에서 재사용해야 할 때. 대부분의 서비스가 여기 해당합니다.

**핵심 패턴**: 실행 파일 타겟은 `main.cpp` **하나만** 컴파일하고 나머지 전부를 `{{MAIN_TARGET}}Lib`(STATIC)에 둡니다. `Tests/` 가 이 라이브러리를 링크하므로 실행 파일을 다시 컴파일하지 않고 내부 로직을 검증할 수 있습니다(원본: `yirang-fs-queue/MainMQ/CMakeLists.txt:25-26,40-41` → `Tests/CMakeLists.txt:28`).

집계 디렉터리(`{{CORE_LIB_DIR}}/CMakeLists.txt`)는 **자체 타겟을 만들지 않고** 하위 모듈이 공통으로 쓰는 `find_package` 만 선언한 뒤 `add_subdirectory` 합니다(원본: `yirang-fs-queue/CommonLibrary/CMakeLists.txt:1-10`). 모듈이 1개뿐이면 이 층을 생략하고 모듈을 최상위에 둡니다.

---

## C. `library` — 재사용 라이브러리 모듈 묶음

원본: **CppToolkit** (`Utilities/`, `ThreadPool/`, `Network/`, `Database/`, `Redis/`, `RabbitMQ/`, `Kafka/`, `AWSService/` + `Samples/`)

```
{{PROJECT_NAME}}/
├── CMakeLists.txt              # 모듈별 option() 으로 on/off → 조건부 add_subdirectory
├── <Module>/                   # 최상위가 곧 모듈. 여러 개
│   ├── CMakeLists.txt
│   ├── <Module>.h/.cpp
│   └── README.md               # # Class Diagram + mermaid classDiagram (선택)
├── Samples/                    # 모듈별 사용 예제
│   ├── CMakeLists.txt          # 모듈 옵션으로 가드
│   └── <Module>Sample/CMakeLists.txt, main.cpp
├── Tests/
├── custom-triplets/ · build.sh · vcpkg.json
└── docs/                       # + module_usage_guide.md
```

**선택 기준**: 다른 프로젝트가 git submodule로 소비할 라이브러리.

**모듈 옵션 이름에 프로젝트 접두사를 붙입니다**: `{{PROJECT_NAME_UPPER}}_BUILD_<MODULE>_LIB`. CppToolkit이 무접두사(`BUILD_NETWORK_LIB` 등)를 쓴 결과, 이를 소비하는 `yirang-taskforge` 가 상위 프로젝트 캐시에서 같은 이름을 선점해야 하는 상황이 실제로 발생했습니다(`yirang-taskforge/CMakeLists.txt:21-27`). 접두사를 붙이면 이 충돌이 사라집니다.

**`vcpkg.json` 의 opt-in feature**: 무거운 의존성(예: `aws-sdk-cpp`)은 최상위 `dependencies` 가 아니라 `features` 로 내려 기본 비활성으로 둡니다(원본: `CppToolkit/vcpkg.json:33-46`, description에 `Heavy build; opt-in.`). `build.sh` 는 `-DVCPKG_MANIFEST_FEATURES=<feature>` 로 켭니다.

**주의**: CppToolkit 원본에는 `enable_testing()`·`add_test`·`find_package(GTest)` 가 **0건**이며 검증을 `Samples/` 실행 + `docs/sample_test_cases.md` 대조로만 합니다. 이 스킬은 `library` 아키타입에도 `Tests/` 를 만듭니다 — 샘플(소비자용 예제)과 테스트(회귀 검증)는 목적이 달라 대체 관계가 아닙니다.

---

## 아키타입 선택 요약

| 질문 | app | modular-app | library |
|------|-----|-------------|---------|
| 실행 파일이 있는가 | 1개 | 1개 + 샘플 | 없음(샘플만) |
| 로직을 재사용하는가 | 아니오 | 예(Tests·Samples) | 예(외부 프로젝트) |
| 다른 프로젝트가 submodule로 쓰는가 | 아니오 | 아니오 | 예 |
| 집계 라이브러리 디렉터리 | 없음 | `{{CORE_LIB_DIR}}/` | 최상위가 모듈 |
| 모듈 on/off 옵션 | 없음 | 없음 | 모듈별 `option()` |
| `test.sh` | 선택 | 기본 | 선택 |
