---
name: create-sample-project
description: 라이브러리·툴킷 모듈의 사용법을 안내하는 샘플 프로젝트를 `Samples/<이름>/` 하위에 하나 생성한다. 대상 라이브러리를 지정받지 않으면 샘플이 없는 모듈을 후보로 제시해 질문한다. 한 번에 하나만 작업하며, 대상 프로젝트의 기존 Samples 규약(없으면 CppToolkit 실측 규약)대로 디렉터리·소스·CMakeLists를 만들어 상위 CMake에 등록하고, 실제 빌드·실행으로 검증한 뒤 /code-review 로 리뷰해 최종 반영 여부를 사용자에게 제안한다. 라이브러리 본체 코드는 수정하지 않는다.
user-invocable: true
---

# 샘플 프로젝트 생성

라이브러리의 **사용법 안내 산출물**을 만드는 절차입니다. 이 저장소들의 라이브러리는 사용법을 `Samples/` 로 안내하므로, 샘플은 문서가 아니라 **컴파일되고 실행되는 예제**여야 합니다.

원칙 3가지:

1. **한 번에 라이브러리 하나.** 여러 개를 요청받아도 첫 대상만 완료하고 나머지는 "대기 목록"으로 보고합니다. 남은 대상은 사용자가 이 스킬을 다시 호출해 진행합니다.
2. **라이브러리 본체를 고치지 않습니다.** 샘플이 컴파일되지 않으면 그것은 **발견 사항**이며, 라이브러리 수정은 사용자 판단 후 별도 세션에서 진행합니다.
3. **최종 반영 여부는 사용자가 결정합니다.** 이 스킬은 생성 → 검증 → 리뷰까지 하고 유지/수정/폐기를 제안합니다.

실측 규약과 근거(`파일:줄`)는 `references/sample-conventions.md` 에 있습니다. **Phase 2 에서 반드시 읽습니다.**

사용자가 이 스킬을 호출한 것은 서브에이전트 실행에 대한 동의로 간주합니다.

---

## Phase 0 — 사전 확인

```bash
git rev-parse --show-toplevel
ls Samples samples examples 2>/dev/null
grep -nE "add_library|option\(BUILD_|add_subdirectory" CMakeLists.txt
```

판정:

| 상황 | 조치 |
|------|------|
| `add_library` 0건 (샘플 대상 라이브러리가 없음) | 이 스킬의 대상이 아님을 보고하고 **종료** |
| `Samples/`·`samples/`·`examples/` 중 하나가 있음 | 그 디렉터리를 사용. 이름을 바꾸지 않음 |
| 셋 다 없음 | 어느 이름으로 만들지 사용자에게 확인(기본값 `Samples/`). 임의로 새 이름을 만들지 않음 |
| 작업 트리가 더러움(`git status --porcelain` 비어있지 않음) | 리뷰 범위가 섞이므로 사용자에게 알리고 진행 여부를 확인 |

---

## Phase 1 — 대상 라이브러리 확정 (질문)

**사용자가 대상을 명시했으면 이 Phase 를 건너뜁니다.**

명시하지 않았으면 후보를 실측해 제시합니다. 후보 = **CMake 라이브러리 타겟 중 대응 샘플이 없는 것**.

```bash
# 라이브러리 타겟 목록 (디렉터리명이 아니라 실제 타겟명)
for d in */; do grep -HnE "set\(LIBRARY_NAME|add_library" "${d}CMakeLists.txt" 2>/dev/null; done

# 기존 샘플이 링크하는 타겟
grep -rn "target_link_libraries" Samples/*/CMakeLists.txt
```

두 목록의 차집합을 후보로 삼고 `AskUserQuestion` 으로 묻습니다. 옵션은 최대 4개이므로 **후보가 많으면 공개 API 표면이 넓은 순으로 3개 + "다른 모듈"** 로 제시합니다.

질문 예시(실측 결과를 채워 넣습니다):

> 어느 라이브러리의 샘플을 만들까요?
> - `Redis` — 샘플 없음, 공개 헤더 N개
> - `RabbitMQ` — 샘플 없음, 공개 헤더 N개
> - `Utilities/<기능>` — 기존 샘플 2개가 기능별로 분리되어 있어 기능 단위 추가 가능

- 후보가 0개면(모든 타겟에 샘플이 있음) 그 사실을 보고하고, **기존 샘플 보강**이 필요한지 물은 뒤 사용자가 원하지 않으면 종료합니다.
- 사용자가 여러 개를 고르면 **첫 번째만 진행**하고 나머지는 최종 보고의 "대기 목록"에 적습니다.

---

## Phase 2 — 규약 실측 (main session이 직접)

`references/sample-conventions.md` 를 읽고, **대상 프로젝트의 기존 샘플 1~2개를 원문으로 읽습니다.** 프로젝트 패턴이 1순위이고 참조 문서는 그 다음입니다.

```bash
cat Samples/CMakeLists.txt
cat Samples/<기존샘플>/CMakeLists.txt
sed -n '1,60p' Samples/<기존샘플>/<기존샘플>.cpp
cat docs/CODING_CONVENTION.md docs/code_convention.md 2>/dev/null | head -100
cat docs/module_usage_guide.md 2>/dev/null | head -80
```

아래 표를 채워 확정한 뒤 다음 Phase 로 넘어갑니다. 채우지 못한 칸이 있으면 **추측하지 말고** Phase 3 의 `code-researcher` 에 확인 항목으로 넘깁니다.

| 항목 | 확정값 | 확인처 |
|------|--------|--------|
| 샘플 디렉터리명 | | 기존 샘플 명명 규칙(PascalCase `XxxSample` / kebab-case) |
| 소스 파일명 | | 지배 패턴(디렉터리명 + `.cpp`) |
| 링크 타겟명 | | **디렉터리명이 아니라 `set(LIBRARY_NAME ...)` 값** |
| 등록 조건 | | `if(<모듈옵션> AND BUILD_SAMPLES)` / 무조건 |
| `cmake_minimum_required` | | 기존 샘플과 동일 값 |
| `find_package` 필요 여부 | | 툴킷 타겟이 전파하지 않는 의존성을 쓰는가 |
| 실행 파일 출력 경로 | | 루트 `CMAKE_RUNTIME_OUTPUT_DIRECTORY` |
| **샘플 등록 절차 단계 수** | | `docs/module_usage_guide.md` 등의 "새 모듈/샘플 추가 절차" 절. **CMake 등록이 마지막 단계가 아닌 경우가 많습니다** |
| **샘플 검증 문서** | | `docs/sample_test_cases.md` 같은 샘플별 TC 문서가 있는가. 있으면 기존 샘플이 빠짐없이 등재되어 있는가 |

---

## Phase 3 — 시나리오 확정 + API 사실 확인

### 3.1 시나리오

샘플이 **무엇을 보여줄지** 3~6줄로 적습니다. 라이브러리의 대표 사용 흐름 1개로 좁힙니다.

- 좋은 시나리오: "Redis 연결 → set/get → 만료 확인 → 연결 종료. 각 단계의 `std::expected` 실패를 Logger 로 출력."
- 나쁜 시나리오: "Redis 의 모든 API 시연" (샘플이 아니라 테스트가 됨)

### 3.2 API 사실 확인 (`code-researcher`)

**추측 금지 규칙의 실행 수단입니다.** 샘플 코드를 쓰기 전에 호출합니다.

프롬프트에 반드시 포함:

- 대상 모듈 경로와 공개 헤더 목록
- 시나리오에서 호출할 API 이름
- 확인 요청: **정확한 시그니처, 반환 타입(`std::expected<T, std::string>` 인지), 네임스페이스, 종료 API 이름**, 필요한 헤더, 링크 타겟명
- "확인 불가 항목은 '미확인'으로 명시할 것"

> 종료 API 는 모듈마다 다릅니다 — `ThreadPool` 은 `wait_stop()` 이 없고 `stop()` 자체가 블로킹, `Network`/`RabbitMQ`/`Kafka` 는 `wait_stop()` 을 둡니다(`cpp_guideline/CODING_CONVENTION.md:305`). 넘겨짚지 않습니다.

`code-researcher` 가 "미확인"으로 남긴 API 는 **샘플에 넣지 않습니다.** 시나리오를 확인된 범위로 줄입니다.

### 3.3 외부 인프라 판정

샘플이 Redis/RabbitMQ/PostgreSQL/Kafka/AWS 등 외부 인프라를 요구하면:

- 접속 정보를 **CLI 인자 또는 설정 파일**로 받게 합니다(하드코딩 금지 — `security-reviewer` 지적 대상).
- 인프라 없이도 **빌드는 되어야 합니다.** 실행 검증은 Phase 5 에서 "인프라 필요로 미실행"으로 명시합니다.

---

## Phase 4 — 생성

만드는 파일은 **3개(+선택 1개)** 입니다. 그 외 파일을 만들지 않습니다.

| 파일 | 내용 |
|------|------|
| `Samples/<이름>/<이름>.cpp` | 샘플 본문 |
| `Samples/<이름>/CMakeLists.txt` | `references/sample-conventions.md` §1.3 고정 골격 |
| `Samples/CMakeLists.txt` (수정) | 등록 블록 **추가만**. 기존 행 재정렬·수정 금지 |
| `Samples/<이름>/README.md` (선택) | 실행 방법이 자명하지 않을 때만(인프라·설정 파일 필요 등) |

`docs/` 문서는 이 Phase 에서 만들지 않습니다 — Phase 7 에서 `iso-doc-writer` 가 담당합니다.

소스 작성 규칙 — `references/sample-conventions.md` §1.5 관용구를 따릅니다.

- include 순서: 프로젝트 헤더(`""`) → std(`<>`) → 서드파티
- `auto main(int32_t argc, char* argv[]) -> int32_t` (후행 반환 타입), 빈 매개변수는 `(void)`
- 설정값은 파일 스코프 변수 + `_` 접미사, CLI 인자로 덮어쓸 수 있게 함
- **`std::expected` 반환을 하나도 빠짐없이 분기 처리**하고 실패를 로그로 남김 — 샘플의 존재 이유가 "올바른 사용법"이므로 오류 처리를 생략하지 않습니다
- 주석은 WHY 가 비자명할 때만. 단, **샘플은 예외적으로 "단계 구분 주석" 1줄씩을 허용**합니다(독자가 소비자이므로 흐름 안내가 목적)
- 프로젝트 `.clang-format` 적용: `clang-format -i Samples/<이름>/<이름>.cpp`

루트 `CMakeLists.txt` 에 `BUILD_SAMPLES` 옵션과 `add_subdirectory(Samples)` 가 **이미 있으면 건드리지 않습니다.** 없을 때만(= `Samples/` 를 이번에 처음 만드는 경우) 추가합니다.

---

## Phase 5 — 빌드·실행 검증 (`cpp-build-verifier`)

```bash
./build.sh            # 또는 cmake --build build -j
ls build/bin/<이름>   # 출력 경로는 Phase 2 에서 확정한 값
```

`cpp-build-verifier` 에이전트를 호출하고 프롬프트에 포함:

- 새로 만든 샘플 타겟명과 경로
- "이 타겟이 실제로 빌드되는지, 컴파일·링크 **경고 0**인지 확인할 것"
- "실행 가능하면 실행하고, 외부 인프라가 필요하면 실행하지 말고 그 사실을 명시할 것"

**빌드 실패 대응**

| 원인 | 조치 |
|------|------|
| 샘플 코드 오류(시그니처·헤더·네임스페이스) | 샘플을 고쳐 재시도. 2회 실패하면 `code-researcher` 를 다시 호출해 사실부터 확정 |
| 링크 타겟명 오류 | `set(LIBRARY_NAME ...)` 실측값으로 교정 |
| `find_package` 스코프 | 샘플 디렉터리에서 직접 호출(참조 문서 §2) |
| **라이브러리 본체 결함** | **고치지 않습니다.** 증상·근거 `file:line` 을 최종 보고에 올리고 사용자 판단을 받습니다 |

---

## Phase 6 — 리뷰 (`/code-review`)

빌드가 성공한 뒤 `/code-review` 를 호출합니다. 이 스킬이 만든 변경(미커밋)이 그대로 리뷰 범위가 됩니다.

리뷰 프롬프트에 **샘플이라는 성격을 반드시 전달**합니다 — 그렇지 않으면 일반 코드 기준으로 잘못 지적됩니다.

- 샘플 간 **의도적 중복**은 지적 대상이 아닙니다(각 샘플은 독립 실행 가능해야 함)
- 샘플의 판정 기준은 "사용법이 정확하고 복사해 쓸 수 있는가"이지 "재사용 가능한가"가 아닙니다
- 다만 **하드코딩된 접속 정보·시크릿**, **누락된 오류 분기**, **잘못된 종료 API** 는 정상 지적 대상입니다

`code-review-author` 지침에 따라 반영/반박을 판정하고, 코드를 고쳤으면 Phase 5 를 다시 돌려 빌드를 확인합니다.

---

## Phase 7 — 문서 갱신 (`iso-doc-writer`)

**Phase 2 에서 확인한 샘플 등록 절차의 남은 단계를 여기서 이행합니다.** CMake 등록만으로 끝나는 프로젝트는 드뭅니다.

| 대상 문서 | 조건 |
|-----------|------|
| `docs/sample_test_cases.md` (또는 동등한 샘플 TC 문서) | 문서가 존재하고 기존 샘플이 모두 등재되어 있으면 **필수**. 신규 샘플만 빠지면 그 샘플은 회귀 검증 대상에서 누락됩니다 |
| 같은 문서의 "외부 서비스 환경 구성" 절 | 샘플이 Redis/RabbitMQ/PostgreSQL 등 인프라를 요구하는데 기동 절차가 없을 때 |
| `docs/module_usage_guide.md` | 샘플을 만들며 **문서에 없던 API 함정**을 발견했을 때만. 사용법 자체가 바뀐 게 아니면 손대지 않습니다 |
| 모듈 `README.md` | 샘플 목록을 나열하고 있으면 |

`iso-doc-writer` 프롬프트에 반드시 포함합니다.

- 갱신 대상 문서와 **손댈 절**(그 목록 밖의 문서를 만들지 말 것)
- 샘플의 실제 동작 요약과 근거 `file:line`
- Phase 5 에서 **실측한 실행 결과**(exit code, 로그 원문)와 **미검증 항목**(인프라 미가동 등)
- "없는 동작을 지어내지 말 것. 모든 TC 는 샘플 소스에서 확인 가능해야 함"

갱신 대상이 하나도 없으면 "문서 갱신 불필요"로 명시하고 넘어갑니다(불필요한 문서 생성 금지).

---

## Phase 8 — 최종 결정 제안

`AskUserQuestion` 으로 묻습니다. **사용자 결정 없이 이 스킬을 종료하지 않습니다.**

- **유지** — 이대로 둡니다(커밋은 사용자가 직접)
- **수정** — 지적한 부분을 고칩니다(무엇을 고칠지 받아 Phase 4 로 복귀)
- **폐기** — 생성 파일을 삭제하고 `Samples/CMakeLists.txt` 등록을 되돌립니다

폐기 시 되돌릴 대상을 정확히 알아야 하므로, Phase 4 에서 만든 파일 목록과 Phase 4·7 에서 수정한 행을 보고에 남겨둡니다.

---

## 최종 보고 형식

```markdown
## 생성한 샘플
`Samples/RedisSample/` — 대상 라이브러리 `Redis`(디렉터리 `Redis/`, 타겟 `Redis`)

## 시나리오
연결 → set/get → 만료 확인 → 종료. 각 단계의 std::expected 실패를 Logger로 출력.

## 생성/수정 파일
| 파일 | 구분 |
|------|------|
| Samples/RedisSample/RedisSample.cpp | 신규 (142줄) |
| Samples/RedisSample/CMakeLists.txt | 신규 |
| Samples/CMakeLists.txt | 수정 (+3줄, 등록 블록만) |

## API 사실 확인 (code-researcher)
| API | 시그니처 | 출처 |
|-----|----------|------|
| RedisClient::start | auto start(void) -> std::expected<void, std::string> | Redis/RedisClient.h:41 |
| (미확인 항목이 있으면 여기에 — 샘플에서 제외했음을 명시)

## 빌드·실행 (cpp-build-verifier)
- 빌드: 성공, 경고 0
- 실행: 미실행 (Redis 서버 필요) / 또는 실행 성공 + 출력 요약

## 리뷰 (/code-review)
- 지적 N건 → 반영 N건 / 반박 N건(사유)

## 문서 갱신 (iso-doc-writer)
- docs/sample_test_cases.md — §8 RedisSample 신설(TC-8.1~8.5), 외부 서비스 환경 구성에 Redis 추가
- (없으면 "갱신 불필요"와 사유)

## 라이브러리 본체 발견 사항 (수정하지 않음)
- Redis/RedisClient.h:88 — 선언만 있고 정의 없음 → 사용자 판단 필요

## 대기 목록 (이번에 진행하지 않음)
- RabbitMQ, Kafka

## 최종 결정 요청
유지 / 수정 / 폐기
```

---

## 실행 시 주의

- **한 세션에 라이브러리 1개.** 여러 개를 한꺼번에 만들지 않습니다.
- **라이브러리 본체·기존 샘플을 수정하지 않습니다.** `Samples/CMakeLists.txt` 는 등록 블록 추가만 허용합니다.
- 코드 산출물은 Phase 4 의 3개(+선택 1개)로 제한하되, **`docs/` 갱신은 Phase 7 에서 별도로 수행합니다.** 샘플 추가는 CMake 등록으로 끝나지 않습니다.
- **추측 금지.** `code-researcher` 가 확정하지 못한 API 는 샘플에 넣지 않고 시나리오를 줄입니다.
- **커밋·PR 생성 금지**(사용자가 직접 수행).
- 접속 정보·자격증명 하드코딩 금지 — CLI 인자 또는 설정 파일로 받습니다.
- 샘플에 `enable_testing()`·`add_test` 를 넣지 않습니다. 샘플과 테스트는 목적이 다릅니다(참조 문서 §4). 테스트가 필요하면 보고에 남기고 사용자 판단에 맡깁니다.
- 대상 프로젝트가 `examples/` 를 쓰면 그 이름을 유지합니다. `Samples/` 로 바꾸지 않습니다.
- 사용자 결정(Phase 8) 없이 종료하지 않습니다.
