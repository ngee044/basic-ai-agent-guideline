# C++ 코딩 규약 (Coding Convention)

| 항목 | 내용 |
|------|------|
| 문서 ID | `{{PROJECT_PREFIX}}-CONV-001` |
| 대상 | {{PROJECT_NAME}} (CppToolkit 기반 C++23 프로젝트: 라이브러리 모듈 + 애플리케이션 서버/클라이언트) |
| 언어 표준 | C++23 (`CMAKE_CXX_STANDARD 23`) |
| 포맷터 | `.clang-format` (GNU 기반, Tab 들여쓰기, 170 컬럼) |
| 상태 | 활성 (Active) |

> 본 문서는 **CppToolkit 및 그 소비 애플리케이션에 실제로 적용된 관례를 추출·일반화한 범용 템플릿**입니다. 새 C++ 프로젝트의 `docs/`로 복사해 `{{PLACEHOLDER}}`(예: `{{PROJECT_NAME}}`, `{{PROJECT_PREFIX}}`, `{{MODULE_NAME}}`, `{{NAMESPACE}}`)를 채워 사용합니다. 규약 자체(C++23, `.clang-format` 설정, 후행 반환 타입, `std::expected` 오류 규약, `#pragma once`, 명명 규칙 등)는 보편 규칙이므로 그대로 유지합니다. 새 코드는 본 문서를 따르고, 기존 코드를 수정할 때는 주변 코드의 스타일에 맞춥니다. 신규 규칙 제안은 PR 논의를 통해 본 문서를 갱신한 뒤 적용합니다.

---

## 1. 적용 범위 (Scope)

- 본 컨벤션은 프로젝트의 모든 C++ 소스(`*.h`, `*.hpp`, `*.cpp`)와 `Samples/`(있는 경우) 예제에 적용됩니다.
- `vcpkg_installed/`, `build/`, 서브모듈(예: `.CppToolkit/`, `.cpp_tool_kit/`) 등 생성물·외부 의존성에는 적용하지 않습니다. 서브모듈은 해당 저장소의 규약을 따릅니다.
- 포맷팅(들여쓰기, 줄바꿈, 중괄호 위치)은 모두 `.clang-format`에 위임합니다. 본 문서는 포맷터가 강제할 수 없는 **명명·구조·관용구**를 규정합니다.
- 짝 문서: 모듈 사용법·CMake 작성·링크 규약(폴더명↔타겟명↔네임스페이스 매핑, vcpkg↔`find_package`↔링크 타겟 매핑, 모듈별 API 반환 타입 표)은 프로젝트별 `module_usage_guide.md`(`{{PROJECT_PREFIX}}-USAGE-001`)에 둡니다. 본 문서(스타일·관용구)와 그 문서(사용법·빌드)는 짝을 이룹니다.

---

## 2. 파일 및 디렉터리 구성 (File / Directory Layout)

- 모듈은 최상위 디렉터리 단위로 분리합니다(예: `{{MODULE_NAME}}/`). 한 모듈이 하나의 CMake 라이브러리 타겟으로 빌드됩니다.
- **한 클래스 = 한 쌍의 파일** (`ClassName.h` + `ClassName.cpp`). 선언과 정의를 분리합니다.
- 파일명은 클래스명과 동일한 **PascalCase**로 합니다: `ThreadPool.h`, `NetworkSession.cpp`, `LogTypes.h`.
- 순수 enum/상수/타입 정의 전용 헤더는 접미사로 의도를 드러냅니다: `LogTypes.h`, `DataModes.h`, `NetworkConstexpr.h`, `Protocol.h`, `JobPriorities.h`.
- 템플릿 전용 정의(선언과 정의를 헤더에서 분리할 수 없는 경우)는 `.hpp` 확장자를 사용합니다(예: `DeliveryResult.hpp`, 애플리케이션의 `ModuleHeader.hpp`).
- 각 모듈 루트에 `CMakeLists.txt`를 두고, 모듈별 사용 설명이 필요하면 `README.md`를 둡니다.

---

## 3. 명명 규칙 (Naming)

| 대상 | 규칙 | 예시 |
|------|------|------|
| 클래스 / 구조체 | PascalCase | `ThreadPool`, `NetworkSession`, `RedisClient` |
| 파일 | PascalCase (클래스명 일치) | `JobPool.cpp` |
| 함수 / 메서드 | snake_case | `push`, `remove_workers`, `thread_title` |
| 지역 변수 / 매개변수 | snake_case | `backup_folder`, `stop_immediately` |
| 멤버 변수 | snake_case + **`_` 접미사** | `thread_title_`, `job_pool_`, `working_` |
| enum class | PascalCase 타입 + PascalCase 값 | `LogTypes::Warning`, `JobPriorities::Top` |
| 네임스페이스 | PascalCase | `{{NAMESPACE}}` (예: `Utilities`, `Thread`, `Network`) |
| 매크로 / 컴파일 플래그 | UPPER_SNAKE_CASE | `USE_ENCRYPT_MODULE`, `WSTRING_IS_U16STRING` |

- 멤버 변수의 `_` 접미사는 **필수**입니다. getter/setter 오버로드(§6)에서 함수명과 멤버명을 구분하는 근거가 됩니다.
- **모듈명(폴더명)과 네임스페이스명이 항상 일치하지는 않습니다.** 대표적으로 `ThreadPool/` 폴더의 네임스페이스는 **`Thread`** 입니다. 신규 파일 작성 시 디렉터리 이름이 아니라 **기존 동일 모듈 파일의 네임스페이스**를 따릅니다. 폴더명↔링크 타겟명↔네임스페이스 매핑 표는 프로젝트별 `module_usage_guide.md`에 둡니다(§15).

---

## 4. 포맷팅 (Formatting) — `.clang-format` 요약

포맷팅은 전적으로 `.clang-format`이 결정합니다. 커밋 전 `clang-format -i <file>`로 정렬합니다. 핵심 설정:

- `BasedOnStyle: GNU`, `IndentWidth: 4`, `TabWidth: 4`, **`UseTab: Always`** (들여쓰기는 탭).
- `ColumnLimit: 170`.
- **Allman 중괄호** (`BreakBeforeBraces: Custom`) — 함수·클래스·구조체·enum·제어문·네임스페이스·람다의 여는 중괄호는 다음 줄에 둡니다.
- `NamespaceIndentation: All` — 네임스페이스 내부 내용도 한 단계 들여씁니다.
- `PointerAlignment: Left` — `int* p` (포인터/참조 기호는 타입에 붙입니다).
- `SortIncludes: false` — include는 **자동 정렬하지 않습니다**(§8 참조, 수동 정렬).
- `BinPackParameters: false` — 인자가 길어지면 한 줄에 하나씩 나눕니다.
- `SpaceBeforeParens: ControlStatements` — `if (`, `for (`처럼 제어문 키워드 뒤에만 공백을 둡니다(함수 호출 `f(`에는 공백 없음).
- `AccessModifierOffset: -4` — `public:`/`private:`는 한 단계 내어씁니다.
- `AlignTrailingComments: Always` — 후행 주석을 정렬합니다.
- `Standard: Latest` — 최신 표준 파싱. **`c++23`은 clang-format이 받지 않는 값**이며, 지정하면 설정 파일 전체가 파싱 실패(`unknown enumerated scalar`)하여 **포맷팅이 아예 동작하지 않습니다.**

`.clang-format`은 프로젝트 루트(또는 서브모듈이 제공하는 것)를 그대로 사용합니다. 임의로 설정을 바꾸지 않습니다.

설정 파일을 복사·수정한 뒤에는 파싱 유효성을 확인합니다(무효 값이 있으면 조용히 무시되므로 포맷이 적용된 것처럼 보이지 않습니다).

```bash
printf 'int main(){}\n' | clang-format --style=file:.clang-format >/dev/null && echo "clang-format OK"
```

---

## 5. 함수 시그니처 (Function Signatures)

### 5.1 후행 반환 타입 (Trailing Return Type) — 필수

모든 함수/메서드는 **`auto name(params) -> ReturnType`** 형식을 사용합니다. 선행 반환 타입은 사용하지 않습니다.

```cpp
auto push(std::shared_ptr<Job> job) -> std::expected<void, std::string>;
auto thread_title(void) const -> const std::string;
static auto split(const std::string& source, const std::string& token) -> std::vector<std::string>;
```

### 5.2 빈 매개변수 목록은 `(void)`

매개변수가 없으면 `()`가 아니라 **`(void)`** 로 명시합니다. 소멸자도 동일합니다.

```cpp
{{MODULE_NAME}}(const std::string& title = "{{MODULE_NAME}}");
virtual ~{{MODULE_NAME}}(void);
auto start(void) -> std::expected<void, std::string>;
```

### 5.3 매개변수 전달

- 읽기 전용 비-trivial 타입은 `const T&`로 받습니다: `const std::string&`, `const std::vector<uint8_t>&`.
- 소유권을 공유하는 `shared_ptr`는 값으로 받습니다: `std::shared_ptr<Job> job`.
- 기본 인자(default argument)는 **헤더 선언부에만** 둡니다(`.cpp` 정의부에는 다시 적지 않습니다).
- 콜백은 `const std::function<...>&`로 받아 멤버에 저장합니다.

---

## 6. getter / setter 오버로드 패턴

하나의 속성에 대해 **같은 이름의 함수 2개**를 오버로드합니다. 인자가 있으면 setter, `(void) const`이면 getter입니다.

```cpp
auto life_cycle(uint16_t cycle) -> void;        // setter
auto life_cycle(void) const -> uint16_t;        // getter

auto thread_title(const std::string& title) -> void;   // setter
auto thread_title(void) const -> const std::string;    // getter
```

- getter는 가능한 한 `const`로 선언합니다.
- 별도의 `get_`/`set_` 접두사는 쓰지 않습니다.

---

## 7. 오류 처리 (Error Handling)

> 대원칙: **예외를 던지지 않고, 반환값으로 실패를 말합니다.** 비동기·네트워크·백그라운드 스레드 경계에서 예외를 던지면 콜백 스택이 끊기고 리소스가 샙니다. 그래서 실패는 던지지 않고 반환합니다.

### 7.1 표준: `std::expected<void, std::string>`

부수효과만 있고 실패할 수 있는 API는 **`std::expected<void, std::string>`** 를 반환합니다(현행 표준, 라이브러리 계층 전반에서 사용). 성공 시 `{}`, 실패 시 `std::unexpected("사유")`.

```cpp
auto {{MODULE_NAME}}::push(std::shared_ptr<Job> job) -> std::expected<void, std::string>
{
	if (job_pool_ == nullptr)
	{
		return std::unexpected("cannot push a job into null JobPool");
	}
	return job_pool_->push(job);
}

auto {{MODULE_NAME}}::start(void) -> std::expected<void, std::string>
{
	// ...
	auto result = worker->start();
	if (!result)
	{
		return std::unexpected(result.error());   // 오류 전파
	}
	return {};   // 성공
}
```

호출 측 관용구:

```cpp
if (auto result = pool->start(); !result)
{
	Logger::handle().write(LogTypes::Error, result.error());
	return;
}
```

### 7.2 데이터 반환 + 오류: `std::expected<T, std::string>`

값을 돌려주면서 실패도 표현해야 할 때는 **`std::expected<T, std::string>`** 를 씁니다. 성공 시 값을 그대로 반환(`return value;`), 실패 시 `std::unexpected("사유")`.

```cpp
auto read_bytes(void) -> std::expected<std::vector<uint8_t>, std::string>;
auto remove_workers(JobPriorities priority) -> std::expected<size_t, std::string>;
```

호출 측 관용구 — 오류를 상위로 전파하는 경우:

```cpp
auto {{MODULE_NAME}}::load_payload(const std::string& path) -> std::expected<std::vector<uint8_t>, std::string>
{
	auto result = File(path).read_bytes();
	if (!result)
	{
		return std::unexpected(result.error());   // 오류 전파
	}
	return result.value();
}
```

값을 소비만 하는 경우:

```cpp
auto result = file.read_bytes();
if (!result)
{
	Logger::handle().write(LogTypes::Error, result.error());
	return;
}
// result.value() 사용
```

> **오류 규약은 `std::expected` 단일 체계입니다.** 성공/실패만이면 §7.1의 `std::expected<void, std::string>`, 데이터를 함께 돌려주면 `std::expected<T, std::string>`. 두 경우 모두 실패 표현은 `std::unexpected("사유")` 하나로 통일되므로 호출부의 소비 관용구(`if (!result) ... result.error()`)도 같습니다.
>
> 과거에는 데이터+오류를 `std::tuple<std::optional<T>, std::optional<std::string>>`(성공 `{ value, std::nullopt }` / 실패 `{ std::nullopt, "사유" }`)로 표현했으나, `std::expected<T, std::string>`로 통일·마이그레이션했습니다. **신규 코드에서 tuple 오류 반환은 쓰지 않습니다.** 기존 tuple 시그니처를 수정할 때는 호출부까지 함께 전환할 수 있는 범위에서만 바꾸고, 그렇지 않으면 별도 작업으로 분리합니다.

### 7.3 비동기 / 네트워크 경로에서 예외 금지

Network·RabbitMQ·Kafka 등 비동기/콜백 경로에서는 예외를 던지지 않습니다. 외부 라이브러리 호출 등 예외가 발생할 수 있는 지점은 `try/catch`로 감싸고 오류를 `std::expected`로 변환해 반환합니다. 콜백 시그니처 자체가 `std::expected<void, std::string>`을 반환하도록 설계합니다(Job 콜백, 네트워크 콜백, 컨슈머 콜백 등).

### 7.4 방어적 null 검사

`shared_ptr` 멤버를 역참조하기 전에 항상 null을 확인합니다. 치명적이지 않으면 경고 로그를 남기고 안전한 기본값으로 빠져나갑니다.

```cpp
if (job_pool_ == nullptr)
{
	Logger::handle().write(LogTypes::Warning, "cannot get uncompleted jobs by null job_pool");
	return {};
}
```

### 7.5 레거시 오류 관례를 만났을 때

`std::expected` 도입 이전 코드에는 다음 관례가 남아 있을 수 있습니다.

| 레거시 형태 | 전환 대상 |
|-------------|-----------|
| `std::tuple<std::optional<T>, std::optional<std::string>>` | `std::expected<T, std::string>` |
| `std::tuple<bool, std::optional<std::string>>` (애플리케이션 계층 콜백) | `std::expected<void, std::string>` |
| `bool` 반환 + 별도 `last_error()` | `std::expected<void, std::string>` |

- **신규 코드는 예외 없이 `std::expected`를 사용합니다.** 주변 코드가 레거시 형태라는 이유로 새 API를 레거시 형태로 맞추지 않습니다.
- 기존 시그니처를 바꿀 때는 **해당 함수의 호출부를 모두 함께 전환할 수 있는 범위**에서만 진행합니다. 콜백 타입처럼 영향 범위가 넓으면(공용 모듈의 콜백 시그니처 등) 별도 작업으로 분리하고 `docs/task_list.md`에 근거·영향 범위와 함께 기록합니다.
- 전환 도중에는 한 파일 안에 두 형태가 섞이지 않게 합니다. 파일 또는 클래스 단위로 끊어서 전환합니다.

---

## 8. 헤더 및 include (Headers / Includes)

- 모든 헤더 최상단은 **`#pragma once`** 로 합니다(include guard 매크로 사용 안 함).
- include는 **수동 정렬**합니다(`SortIncludes: false`). 일반적 순서:
  1. 짝이 되는 헤더 (`.cpp`의 첫 줄은 같은 이름의 `.h`)
  2. 같은 프로젝트의 헤더 — **큰따옴표** `"JobPool.h"`
  3. 표준 라이브러리 — **꺾쇠** `<memory>`, `<expected>`
  4. 서드파티 (Boost 등) — 꺾쇠 `<boost/asio/steady_timer.hpp>`
- **flat include(평평한 포함).** 프로젝트 헤더는 경로 접두어 없이 파일명만 씁니다: `#include "Logger.h"` (O), `#include "Utilities/Logger.h"` (X, 컴파일 에러). 각 모듈이 `target_include_directories(... PUBLIC ${CMAKE_CURRENT_SOURCE_DIR})`로 자기 소스 디렉터리를 공개하기 때문입니다. 이 규약은 CMake 작성 규약(§15)과 짝을 이룹니다.
- 헤더에서는 가능하면 **전방 선언(forward declaration)** 으로 의존성을 줄입니다.

```cpp
namespace {{NAMESPACE}}
{
	class Job;            // 전방 선언
	class JobPool;
	class ThreadWorker;
	class ThreadPool : public std::enable_shared_from_this<ThreadPool>
	{
		/* ... */
	};
} // namespace {{NAMESPACE}}
```

- 관련 멤버를 묶어 가독성을 높일 때 `#pragma region` / `#pragma endregion`을 사용합니다(예: `Logger`의 `#pragma region Handle`).

---

## 9. 네임스페이스 (Namespaces)

- 모든 라이브러리 코드는 모듈 네임스페이스로 감쌉니다: `{{NAMESPACE}}`.
- `NamespaceIndentation: All`에 따라 내부 내용을 한 단계 들여씁니다.
- 네임스페이스 닫는 중괄호 뒤에는 주석으로 이름을 표기합니다: `} // namespace {{NAMESPACE}}`.
- **using 규칙 — `.cpp`는 디렉티브, 헤더는 수식.**
  - `.cpp`는 include 블록(및 `using json = nlohmann::json;` 같은 별칭 선언) 뒤 파일 상단에 `using namespace Utilities;` 디렉티브를 두고, 본문에서는 `Utilities::` 접두사를 붙이지 않습니다.
  - **헤더에서는 `using namespace`를 금지**합니다. 헤더는 이름을 `Utilities::`로 수식합니다(예: `auto configure(Utilities::ArgumentParser&& arguments) -> void;`). 헤더의 디렉티브는 그 헤더를 포함한 **모든 번역 단위로 이름이 번지기** 때문입니다.
  - 특정 이름만 쓰는 파일에서도 `using Utilities::File;` 같은 개별 using 선언보다 **디렉티브 하나로 통일**합니다 — 같은 파일 안에서 수식/비수식 표기가 섞이는 것을 막습니다. 테스트·샘플 코드도 프로덕션 `.cpp`와 같은 규칙을 따릅니다.
  - 디렉티브 대상은 `Utilities`처럼 파일 전반에서 반복 소비하는 유틸리티 네임스페이스 하나로 한정합니다. 그 밖의 모듈 네임스페이스(`Thread` 등)는 `.cpp` 본문에서도 수식을 유지해 어느 모듈의 이름인지 드러나게 합니다.

---

## 10. 메모리 / 수명 관리 (Memory & Lifetime)

- 공유 소유권은 `std::shared_ptr`, 단독 소유권은 `std::unique_ptr`를 씁니다.
- 부모-자식 등 **순환 참조**는 `std::weak_ptr`로 끊습니다.
- 자기 자신을 콜백/하위 객체에 넘겨야 하는 클래스는 `std::enable_shared_from_this<T>`를 상속하고, **`get_ptr()`** 메서드로 `shared_from_this()`를 노출합니다.

```cpp
class {{MODULE_NAME}} : public std::enable_shared_from_this<{{MODULE_NAME}}>
{
public:
	auto get_ptr(void) -> std::shared_ptr<{{MODULE_NAME}}>;   // return shared_from_this();
};
```

- **명시적 수명주기**: 리소스를 쥐는 객체는 **생성 → 설정 → `start()` → 사용 → `stop()` → `reset()`** 순서로 다룹니다. 생성자에서 스레드를 띄우지 않고, 설정을 먼저 다 한 뒤 `start()`로 명시적으로 켭니다. 종료도 명시적으로 `stop()`(필요 시 `wait_stop()`) 후 `reset()`합니다. 소멸자는 안전망일 뿐, 정상 경로에서 종료 순서를 소멸자에 맡기지 않습니다.
- 소멸자에서는 보유 리소스를 정리(`stop()` → `clear()` → `reset()`)하고 디버그 로그를 남깁니다.
- 싱글턴은 **`Logger`만** 허용합니다. `private` 생성자 + `static handle()` + `static destroy()` + `std::unique_ptr` + `std::once_flag` 패턴을 따릅니다. 그 외 컴포넌트는 싱글턴을 만들지 않습니다.

---

## 11. 동시성 (Concurrency)

- 플래그/카운터는 `std::atomic<bool>`, `std::atomic<size_t>` 등을 사용합니다(`working_`, `pause_`, `thread_stop_`).
- 임계 구역은 `std::scoped_lock<std::mutex> lock(mutex_);`로 보호합니다. 잠금 범위는 블록 `{ }`으로 최소화합니다.
- 대기/통지는 `std::condition_variable`을 사용합니다.
- ThreadPool은 우선순위(`Top`/`High`/`Normal`/`Low`/`LongTerm`) 기반 Job 스케줄링을 따릅니다. Job 콜백도 §7의 반환 규약(`std::expected<void, std::string>`)을 동일하게 적용합니다(`return {};` 성공 / `return std::unexpected("...")` 실패).
- 시작/정지는 명시적 `start()` / `stop()`으로 제어합니다. **주의: 종료 API는 모듈마다 다릅니다.** ThreadPool은 **`wait_stop()`가 없고 `stop()` 자체가 워커 조인까지 블로킹**합니다 — `stop(true)`는 대기 잡을 폐기(`clear`)한 뒤 조인하고, `stop(false)`(기본값)는 대기 잡을 모두 소진(드레인)한 뒤 조인하며, **어느 쪽도 진행 중인 잡을 취소하지 않습니다**(§11.2). 반면 Network/RabbitMQ/Kafka 등은 `wait_stop()`으로 대기 지점을 둡니다. 넘겨짚지 말고 모듈별 사용법(`module_usage_guide.md`)에서 종료 API를 확인합니다.

### 11.1 상주 잡 (Resident Jobs) — 이름 있는 멤버 함수 + 위임 람다

스레드를 붙잡고 도는 **상주 잡**(주기 sweep, 소비 루프, watcher 등)은 다음 형태로 등록합니다.

- **잡 본문은 소유 클래스의 protected 멤버 함수**로 두고 snake_case 이름을 붙입니다. 본문을 익명 람다 안에 직접 쓰지 않습니다. 잡을 별도 Job 서브클래스로 빼면 매니저의 상태(중단 플래그·설정·핸들)를 외부에 열어야 하므로, 상태 소유자와 잡 본문을 같은 클래스에 둡니다.
- 잡 본문 함수의 **반환 타입은 Job 콜백 계약과 동일하게** 둡니다 — 이 규약에서는 §7.1의 `std::expected<void, std::string>`입니다(콜백 계약이 레거시 tuple인 ThreadPool 세대를 소비할 때는 그 계약에 맞추되 §7.5의 전환 지침을 함께 확인합니다). 계약과 같으면 감싸는 람다가 `return 잡함수();` **한 줄 위임**이 됩니다.
- `start()`가 `[this]` 캡처 람다로 감싸 push합니다. `ThreadPool::push`는 콜러블을 직접 받지 않으므로 항상 `std::make_shared<Thread::Job>(priority, callback, title)`로 감쌉니다.
- **Job 제목 = 잡 함수명.** 로그의 `completed work <제목>`이 코드 지점을 1:1로 가리키게 합니다. 제목이 함수명과 다르면(예: 제목 `LeaseSweepWorker` vs 함수 `lease_sweep_job`) 로그→코드 추적이 끊어집니다.
- 상주 잡의 우선순위는 `LongTerm`으로 하고, **잡 수만큼 전용 `LongTerm` 워커**를 pool 시작 전에 push합니다. 상주 잡은 주기 대기 중에도 워커를 점유하므로, `Normal`을 쓰면 같은 pool의 다른 `Normal` 잡이 영구히 굶습니다.
- **워커 이름에 잡 함수명을 붙이지 않습니다.** JobPool은 우선순위로만 잡을 배분해 워커↔잡 짝이 고정되지 않습니다. 워커는 번호만 갖고(`sweep_worker_1` 등), 실행 주체 식별은 Job 제목이 담당합니다.
- **push 헬퍼**(`push_<잡>_job()`)를 두어 `start()`와 재등록 꼬리가 같은 함수를 쓰게 합니다 — Job 제목↔본문 대응이 코드에 한 곳만 존재합니다.
- 스레드를 점유하지 않는 일회성 통지 콜백(watcher의 `set_callback` 등)은 그대로 캡처 람다를 씁니다 — 이 규칙은 상주 잡에만 적용됩니다.

반복 방식은 두 가지이며 **둘 다 정상 패턴**입니다. 잡의 성격으로 고릅니다.

| 방식 | 대상 | 형태 |
|------|------|------|
| (A) `LongTerm` + `while` | consume·watcher 류 — 계속 대기·수신이 의도 | `while (running_)` 루프. 루프 안의 대기는 `sleep_for`가 아니라 `condition_variable::wait_for` + `running_` predicate — `stop()`이 즉시 깨울 수 있어야 합니다. **종료 순서는 반드시 `running_` 하강 → `notify_all` → `thread_pool_->stop()`** 입니다. `stop(true)`도 진행 중인 잡을 취소하지 못하므로(§11.2), 플래그를 먼저 내리지 않으면 `stop()`이 루프 종료를 기다리며 영구 블로킹합니다 |
| (B) 자기 재등록 | 주기 sweep 류 — "한 주기 수행 → 대기 → 반복" | 루프문 없이 한 주기를 수행하고 대기한 뒤 **자신을 다시 push** |

(B) 자기 재등록을 쓸 때의 규칙:

- 함수 첫머리에서 `running_`을 검사해, 내려가 있으면 **재등록 없이 성공을 반환**합니다 — 잡이 자연히 소멸합니다.
- **재등록은 반드시 대기 후에** 합니다. 순서를 뒤집으면 유휴 워커가 방금 push된 잡을 곧바로 집어 간격 없이 도는 hot loop가 됩니다.
- 주기 대기는 `sleep_for`가 아니라 `condition_variable::wait_for` + `running_` predicate를 쓰는 전용 헬퍼(`wait_next_sweep` 등)로 묶습니다 — `stop()`의 `notify_all`이 즉시 깨웁니다.
- 재등록도 대기가 잡 안에서 일어나므로 **대기 중에 워커가 해방되지 않습니다** — "잡 수만큼 워커" 규칙은 (A)/(B) 모두에 적용됩니다.
- 재등록 push 실패는 `running_`으로 분기합니다. 종료 중(`stop()`이 JobPool을 잠근 뒤)의 실패는 정상이므로 조용히 넘기고, `running_`이 서 있는데 실패하면 그 잡이 영구 정지된 것이므로 반드시 `Error`로 남깁니다.
- **자기 재등록 push는 `stop()`과 교착하지 않습니다(확정).** 현행 CppToolkit `ThreadPool::stop()`은 워커 목록을 뮤텍스 아래에서 스냅샷한 뒤 **락을 놓고 join**하고, `push(Job)`은 어떤 풀 뮤텍스도 잡지 않은 채 `JobPool`에 위임하며 `JobPool::push`도 통지 콜백 호출 전에 자기 락을 풉니다. 종료 중 재등록은 교착 대신 "잠김" 실패로 즉시 반환되므로 재등록 루프가 자연 종료됩니다(위의 `running_` 분기 규칙이 이 실패를 처리합니다).
- 다만 **잡 본문에서 같은 풀의 `start()`/`stop()`/`remove_workers()`를 호출하면 교착합니다.** 이 세 라이프사이클 API는 `lifecycle_mutex_`를 join 동안 계속 보유하므로, 잡 스레드는 그 뮤텍스를 기다리고 `stop()`은 그 잡 스레드를 join하려 기다립니다. 잡 안에서는 풀의 라이프사이클 API를 호출하지 않습니다.
- 위 두 문장은 현행 API 세대(`std::expected` 반환) 기준입니다. **레거시 세대(`std::tuple<bool, std::optional<std::string>>` 반환)의 `ThreadPool::stop()`은 뮤텍스를 든 채 join하므로 (B)와 실제로 교착합니다** — 툴킷 사본이 구세대이면 (B)를 쓰기 전에 `stop()` 구현을 직접 확인합니다(§7.5).

```cpp
// 잡 본문 — protected 멤버 함수. 루프문 없이 한 주기 → 대기 → 자신을 다시 push
auto {{MODULE_NAME}}::cache_sweep_job(void) -> std::expected<void, std::string>
{
	if (!running_.load())
	{
		return {};	// 종료 중 — 재등록하지 않고 잡이 소멸합니다
	}

	sweep_expired_entries();

	wait_next_sweep(config_.sweep_interval_ms);	// 재등록 전에 대기 (역순이면 hot loop)
	push_cache_sweep_job();

	return {};
}

// push 헬퍼 — start()와 재등록 꼬리가 이 함수를 함께 씁니다. Job 제목 = 잡 함수명
auto {{MODULE_NAME}}::push_cache_sweep_job(void) -> void
{
	auto result = thread_pool_->push(std::make_shared<Thread::Job>(
		Thread::JobPriorities::LongTerm,
		[this]() -> std::expected<void, std::string> { return cache_sweep_job(); },
		"cache_sweep_job"));
	if (!result && running_.load())
	{
		// 종료 중 재등록 실패는 정상입니다(stop()이 JobPool을 잠급니다).
		// running_ 상태의 실패는 이 잡의 영구 정지이므로 반드시 남깁니다.
		Logger::handle().write(LogTypes::Error, std::format("cannot re-arm cache_sweep_job: {}", result.error()));
	}
}
```

### 11.2 ThreadPool API 확정 사실 (CppToolkit)

아래는 CppToolkit `ThreadPool/`에서 **실측으로 확정**한 동작입니다. 넘겨짚지 말고 이 표를 기준으로 사용하며, 프로젝트별 타겟명·반환 타입 매핑은 각 모듈의 `<모듈>/CMakeLists.txt` 첫 줄 `set(LIBRARY_NAME …)`을 직접 확인합니다.

**종료 (`stop`)**

| 호출 | 대기 중인 잡 | 진행 중인 잡 | 반환 시점 |
|------|-------------|-------------|-----------|
| `stop(true)` | `clear()`로 폐기 | **취소되지 않음** | 모든 워커 `join()` 완료 후 |
| `stop(false)`(기본값) | 워커가 전부 소진(드레인) | **취소되지 않음** | 모든 워커 `join()` 완료 후 |

- 두 인자 모두 먼저 JobPool을 잠가 신규 push를 막습니다. 코드상 유일한 차이는 `clear()` 호출 여부입니다. `stop(false)`는 큐 잔량에 비례해 무한정 블로킹될 수 있습니다.
- `stop()` 완료 시 잠금이 해제되므로 **정지된 풀에도 `push`는 성공**합니다(잡은 실행되지 않고 쌓입니다). 종료 후 push를 막으려면 `lock(true)`를 명시적으로 호출합니다.
- `start()` 재호출은 `"already started"`, 미기동 상태의 `stop()`은 `"not started"`, 제거 대상 없는 `remove_workers()`는 실패로 반환됩니다. 소멸자가 `stop(true)`를 호출하므로, 명시적으로 `stop()`한 뒤 파괴하면 소멸자 쪽 실패는 조용히 무시됩니다. `stop()` 후 `start()` 재기동은 가능합니다.

**push / 콜백 / 예외**

- `push(std::shared_ptr<Job>)` → `std::expected<void, std::string>`. 실패 조건은 ① 풀의 JobPool이 null, ② `job`이 null, ③ JobPool이 잠김(=`stop()` 진행 중 또는 `lock(true)`), ④ 우선순위가 `Low`이고 `Low` 큐가 가득 찬 백프레셔(`Low`에만 적용)입니다. **기동 여부는 검사하지 않으므로** `start()` 이전 push도 유실 없이 처리됩니다.
- `push(std::shared_ptr<ThreadWorker>)` → `void`이므로 검사 대상이 아닙니다(§7의 "expected를 버리지 않는다"에 걸리지 않음). null 워커는 경고 로그 후 무시되고, 이미 기동된 풀이면 그 자리에서 워커가 시작됩니다.
- Job 콜백은 4종(`void` / `bool` / `const int&` / `const std::vector<uint8_t>&`)이며 생성자마다 하나만 설정됩니다. 넷 다 없으면 가상 `working()`이 불리는데 **기본 구현은 실패를 반환**하므로, 콜백 없이 만든 `Job`은 파생 클래스에서 `working()`을 재정의해야 합니다.
- 잡 본문의 예외는 `Job::callback_safe_caller`와 `ThreadWorker::do_run`이 이중으로 포착해 `std::unexpected`/로그로 변환합니다. **잡의 예외로 워커 스레드가 죽는 경로는 코드상 없습니다.** 이는 안전망일 뿐이며, 신규 코드는 §7.3대로 예외를 던지지 않고 반환값으로 표현합니다.
- 워커는 생성자에 넘긴 **우선순위 벡터의 나열 순서**대로 큐를 훑어 첫 비어있지 않은 큐에서 꺼냅니다(우선순위 간 = 벡터 순서, 우선순위 내 = FIFO). `LongTerm`은 스케줄러에서 특별 취급되지 않습니다 — §11.1의 "잡 수만큼 전용 `LongTerm` 워커" 규칙이 유일한 보호 장치입니다.

**놓치기 쉬운 API**

| API | 동작 | 주의 |
|-----|------|------|
| `pause(bool)` | 전 워커가 새 잡을 집지 않고 대기하며 잡은 큐에 쌓입니다 | 진행 중인 잡은 멈추지 않습니다 |
| `lock(bool)` / `lock()` | 뮤텍스가 아니라 **push 게이트 플래그**입니다. `true`면 이후 모든 push가 실패합니다 | 이미 큐에 있는 잡·진행 중인 잡에는 영향이 없습니다. `stop()`이 내부적으로 사용합니다 |
| `remove_workers(priority)` | 해당 우선순위 큐를 비우고, 각 워커에서 그 우선순위를 제거하며, 우선순위가 비게 된 워커만 join 후 제거하고 제거 수를 반환합니다 | 제거 대상이 없으면 실패로 반환되지만 **큐 clear와 우선순위 축소는 이미 수행된 뒤**입니다(부분 부작용) |
| `uncompleted_jobs(folder)` | 메모리 큐가 아니라 **백업 폴더**를 스캔해 잡 파일의 원시 바이트를 읽고 원본 파일을 삭제합니다 | `Job` 복원은 호출자 책임입니다. `LongTerm`은 확장자 매핑이 없어 백업 대상이 아닙니다 |

**워커를 만들었으면 그 우선순위로 push되는 잡이 있는지 확인합니다.** 우선순위별 워커 수를 설정으로 노출해 놓고 실제로는 한 우선순위에만 잡을 push하면, 나머지 워커는 영구 유휴 스레드가 됩니다(실사례: `yirang-taskforge/Main/TaskForgeWorker.cpp` — High/Normal/Low 워커 4개 생성, `Job` push는 `LongTerm` 1건뿐).

---

## 12. 문자열 포맷 / 로깅 (Formatting & Logging)

- 문자열 조립은 **`std::format`** 을 사용합니다(`+` 연결, `sprintf` 금지).
- 로그는 프로젝트 공용 전역 싱글턴을 통해 남깁니다: `Logger::handle().write(LogTypes::<레벨>, std::format(...));`. `Logger::handle()`은 **참조**를 반환하며, 설정을 먼저 한 뒤 `start("<파일베이스명>")`을 호출해야 실제로 기록됩니다.
- `LogTypes` 단계(`LogTypes.h`, `enum class : uint8_t`): `None`, `Exception`, `Error`, `Warning`, `Information`, `Debug`, `Sequence`, `Parameter`, `Packet`. 필터는 **`메시지레벨 <= 타겟모드`** — 값이 클수록 더 많이 출력됩니다. 철자 주의: `Warning`/`Information`(WARN/INFO 아님), 최고 심각도는 `Exception`.

| 레벨 | 용도 |
|------|------|
| `Exception` / `Error` | 복구 불가 오류, 예외 |
| `Warning` | 비치명적 이상(예: null 의존성으로 인한 조기 반환) |
| `Information` | 주요 상태 전이 |
| `Debug` | 진단용(예: 객체 소멸) |
| `Sequence` | 호출 흐름 추적 |
| `Parameter` | 설정값/입력 파라미터 기록 |
| `Packet` | 네트워크 패킷 수준 상세 |

---

## 13. 조건부 컴파일 (Conditional Compilation)

- 기능 토글은 CMake 옵션과 매크로로 제어합니다: `USE_*`(예: `USE_ENCRYPT_LIBS`/`USE_ENCRYPT_MODULE`) 및 `BUILD_*`(예: `BUILD_NETWORK_LIB`, `BUILD_REDIS_LIB`, `BUILD_RABBIT_MQ_LIB`, `BUILD_KAFKA_LIB`, `BUILD_SAMPLES`).
- 매크로에 따라 시그니처가 달라지면 `#ifdef`/`#else`/`#endif`로 **양쪽 선언을 모두** 제공합니다(예: 암호화 모듈 사용 시 생성자의 `USE_ENCRYPT_MODULE` 분기).
- 모듈은 `CMakeLists.txt`의 `option()`으로 on/off 가능하게 유지합니다.

---

## 14. 주석 (Comments)

- 주석은 **WHY가 자명하지 않을 때만** 작성합니다. 코드가 스스로 설명하는 내용을 중복 서술하지 않습니다.
- 미완성/보류 작업은 `// TODO:`로 표기하고 무엇이 남았는지 한 줄로 명시합니다.
- 주석 언어는 기존 파일의 관례를 따릅니다(라이브러리 계층은 영어를 기본으로, 프로젝트 문서·설명 주석은 프로젝트 관례).

---

## 15. 빌드 / 모듈 규약 (Build)

- 빌드 시스템은 **CMake + Ninja**, 패키지 관리는 **vcpkg**(`vcpkg.json` 매니페스트)입니다. 툴체인은 `~/vcpkg/scripts/buildsystems/vcpkg.cmake`.
- 새 의존성은 `vcpkg.json`에 추가하고, 새 모듈은 루트 `CMakeLists.txt`에 `option()` + `add_subdirectory()`로 등록합니다.
- 모듈 `CMakeLists.txt`는 **소스를 명시적으로 나열**합니다(`set(HEADER_FILES ...)` / `set(SOURCE_FILES ...)`; `file(GLOB ...)` 금지).
- `target_include_directories(<타겟> PUBLIC ${CMAKE_CURRENT_SOURCE_DIR})`로 flat include(§8)를 성립시킵니다.
- **컴파일 가능한 변경은 반드시 `./build.sh`(또는 `cmake --build`)로 빌드가 에러 0으로 성공**해야 하며, 변경 모듈에 해당하는 `Samples/`를 실행해 검증합니다(`vcpkg.json` 변경 시에는 의존성 재설치 필요, 예: `FRESH_DEPS=1 ./build.sh`).

### 15.1 컴파일이 깨지는 3대 함정 (반드시 인지)

CppToolkit 기반 프로젝트에서 신규/AI 개발자가 거의 항상 처음 막히는 지점입니다. 상세와 매핑 표는 프로젝트별 `module_usage_guide.md`에 둡니다.

1. **include는 평평하다(flat).** 프로젝트 헤더는 파일명만(`#include "Logger.h"`), 경로 접두어(`"Utilities/Logger.h"`)는 금지. 각 모듈이 소스 디렉터리를 `PUBLIC`으로 공개하기 때문입니다.
2. **폴더명 ≠ 링크 타겟명 ≠ 네임스페이스.** `target_link_libraries(...)`에는 폴더명이 아니라 **CMake 타겟명**을 씁니다(대표 함정: `ThreadPool/` 폴더 → 타겟 `Thread` → 네임스페이스 `Thread`). 이미 존재하는 모듈을 소비할 때는 상위 타겟만 링크하면 하위 의존이 `PUBLIC`으로 전파됩니다.
3. **vcpkg 패키지명 ≠ `find_package` 이름 ≠ 링크 타겟.** 새 외부 의존을 붙일 때, `vcpkg.json`에 적는 패키지명으로 `find_package()`를 부르면 실패합니다(예: `librabbitmq` → `find_package(rabbitmq-c)` → `rabbitmq::rabbitmq`). 세 이름의 불일치가 신규 CMake 작성 시 가장 흔한 실패 원인입니다.

> 이 세 매핑 표(폴더↔타겟↔네임스페이스, vcpkg↔`find_package`↔링크 타겟, 모듈별 API 반환 타입)는 프로젝트마다 다르므로 각 프로젝트의 `module_usage_guide.md`(`{{PROJECT_PREFIX}}-USAGE-001`)에 두고, 본 문서는 그 존재와 원칙만 규정합니다. 새 모듈 추가 시 그 문서의 CMake 템플릿과 등록 절차를 그대로 따릅니다.

---

## 16. MSA 확장(마이크로서비스) [선택]

시스템을 여러 서비스로 나누는 프로젝트에만 적용합니다(단일 프로세스면 생략). 아래는 CppToolkit 관용구로 구체화한 규칙이며, 채택 기준·패턴의 상세는 `msa_guideline/MSA_ARCHITECTURE.md`를 참조합니다. 기존 §7(오류)·§10(수명주기)·§11(동시성)·§12(로깅) 규약을 그대로 재사용합니다.

### 16.1 서비스 경계

- **1 실행 파일/프로세스 = 1 서비스**(1 bounded context)입니다. 엔티티/CRUD 단위로 잘게 쪼개지 않습니다(과분해 금지).
- 서비스 간 결합은 **메시지/API 계약으로만** 합니다. 다른 서비스의 내부 헤더를 직접 `#include`하거나 CMake 타겟으로 링크하지 않습니다(공유하는 것은 계약 스키마뿐).
- 각 서비스는 자기 데이터스토어(`{{DB}}`)만 소유합니다. 다른 서비스의 DB에 직접 접근하지 않고 API/이벤트로만 조회합니다(공유 DB 금지).

### 16.2 비동기 통신

- 상태 전파·느슨한 결합에는 `{{BROKER}}`(RabbitMQ/Kafka) 모듈로 발행/구독합니다. 서비스 간 결합을 줄이기 위해 가능하면 async를 선호합니다.
- 메시지는 공통 **envelope**로 감싸 `correlation_id`/`trace_id`를 포함시키고, 이 필드를 서비스 경계를 넘어 전파합니다(§16.5).
- 소비자 콜백은 콜백 반환 규약(`std::expected<void, std::string>`, §7.1)을 그대로 따릅니다. 레거시 형태를 만났을 때의 처리는 §7.5를 참조합니다.
- 소비자는 **idempotent**해야 합니다(at-least-once 전달 → 중복 delivery 가능). dedup 키는 **메시지 단위 고유 ID(`message_id` 또는 idempotency key)** 를 사용해 처리 이력을 확인합니다. `correlation_id`는 여러 메시지에 걸친 요청 흐름 상관/추적용이므로 중복 방어 키로 쓰지 않습니다(동일 `correlation_id`가 서로 다른 메시지에 붙을 수 있음).

envelope 필드(스키마는 프로젝트 계약 문서에 고정):

| 필드 | 용도 |
|------|------|
| `message_id` | 메시지 단위 고유 ID(중복 delivery 방어용 dedup/idempotency 키) |
| `correlation_id` | 요청 흐름 단위 상관관계 ID(요청-응답·saga·로그 상관) |
| `trace_id` | 분산 추적 ID(서비스 경계 전파) |
| `message_type` | 라우팅/디스패치 키 |
| `payload` | 직렬화된 본문(JSON 등) |

### 16.3 동기 통신

- 즉시 응답이 필요하면 Boost.Asio 기반 요청/응답 또는 REST 게이트웨이를 경유합니다.
- **모든 원격 호출에 타임아웃**을 둡니다(예: `boost::asio::steady_timer`로 데드라인 설정). 타임아웃 없는 동기 호출 체인은 금지합니다.
- 비동기/네트워크 경로에서 예외를 던지지 않는 규약(§7.3)을 지킵니다. 원격 호출 실패는 예외가 아니라 반환값(`std::expected`)으로 표현합니다.

### 16.4 회복탄력성

- 일시적 실패는 재시도하되 **exponential backoff + jitter**로 제한하고, 반복 실패에는 **circuit breaker** 개념(연속 실패 임계 초과 시 일정 시간 호출 차단)을 애플리케이션 레벨에서 구현합니다(특정 외부 라이브러리를 강제하지 않습니다).
- 자원 격리가 필요하면 호출 대상별로 ThreadPool/커넥션을 분리(bulkhead)합니다.
- **graceful shutdown**은 수명주기 규약(§10, §11)을 재사용합니다: 진행 중 요청/메시지를 드레인한 뒤 `stop()`(모듈별 `wait_stop()` 유무 차이 유의) → `reset()` 순으로 종료합니다.

### 16.5 관측성

- `Logger`에 `correlation_id`/`trace_id`를 **구조적으로** 남깁니다(`std::format`으로 조립, §12). 요청/메시지 단위로 동일 ID가 로그에 이어지게 합니다.
- 서비스 경계를 넘을 때는 envelope(§16.2) 또는 요청 헤더로 `trace_id`를 전파(context propagation)합니다. 신규 진입점에서 ID가 없으면 생성합니다.

### 16.6 헬스체크/수명주기

- 서비스별로 **헬스/레디니스 신호**를 노출합니다: REST 게이트웨이가 붙은 서비스는 `/healthz`(liveness)·`/readyz`(readiness)를, 순수 컨슈머는 주기적 **heartbeat 메시지**로 대체합니다.
- 종료 시 명시적 종료 순서(§10)를 따릅니다: 새 요청/소비 중단 → 진행 중 작업 드레인 → `stop()`/`reset()`.

### 16.7 설정

- 컴포넌트별 JSON 설정(기존 서술)을 외부화하고, 서비스 주소·브로커 주소·DB 접속 정보를 **하드코딩하지 않습니다**. 12-factor에 따라 환경변수/설정으로 주입하며, 서비스 위치는 service discovery/`{{REGISTRY}}` 또는 오케스트레이터 DNS로 해결합니다.

### 16.8 MSA 리뷰 체크리스트 (부록 B에 더해 확인)

- [ ] 서비스 간 결합이 계약(메시지/API)뿐인가? 다른 서비스 내부 헤더를 직접 `#include`/링크하지 않았는가?
- [ ] 메시지 envelope에 `message_id`/`correlation_id`/`trace_id`가 있고, 소비자가 `message_id`(dedup 키)로 idempotent(중복 delivery 방어)한가?
- [ ] 모든 원격 호출에 타임아웃이 있고, 실패를 예외 대신 반환값으로 표현하는가?
- [ ] 재시도에 backoff+jitter, 반복 실패에 circuit breaker 개념이 적용되는가?
- [ ] 로그에 `trace_id`가 구조적으로 남고 서비스 경계로 전파되는가?
- [ ] 헬스/레디니스 신호와 graceful shutdown(진행 중 작업 드레인)이 있는가?
- [ ] 서비스/브로커/DB 주소가 하드코딩되지 않고 외부화되었는가?
- [ ] `message_type` 라우팅이 핸들러 맵(§17)으로 되어 있고, 미등록 타입을 조용히 ack 하지 않는가?

---

## 17. 메시지 / 명령 디스패치 (Message Dispatch)

수신한 명령 문자열로 처리기를 골라 실행하는 컴포넌트(네트워크 세션 핸들러, 브로커 컨슈머, CLI/REPL, §16.2의 `message_type` 라우팅)는 **핸들러 맵으로 디스패치**합니다. 조건 분기(`if / else if` 체인, `switch`)로 명령을 라우팅하지 않습니다.

> 본 절은 CppToolkit 소비 애플리케이션의 클라이언트 구현(RealTimeMessageChat `UserClient`)에 적용된 관례를 일반화한 것입니다. 아래 예시의 `{{MODULE_NAME}}`·명령 문자열은 프로젝트 값으로 교체해 사용합니다.

### 17.1 자료구조

```cpp
// {{MODULE_NAME}}.h — private 멤버
std::map<std::string, std::function<std::expected<void, std::string>(const std::string&)>> messages_;
```

- 키는 **명령 문자열**, 값은 **`std::expected<void, std::string>`을 반환하는 핸들러**입니다. §7.1의 단일 오류 체계를 그대로 따르므로 디스패처가 실패를 그대로 호출부로 전파할 수 있습니다.
- **기본은 `std::map`** 입니다(등록 목록이 정렬되어 읽기 쉽고, 명령 수가 수십 개를 넘지 않음). 순회 순서가 무의미하고 조회만 하며 명령 수가 많다면 `std::unordered_map`을 씁니다.
- 멤버명은 §3에 따라 `_` 접미사를 붙입니다(`messages_`).

### 17.2 등록 — 생성자에서 `std::bind`

```cpp
{{MODULE_NAME}}::{{MODULE_NAME}}(void)
{
	messages_.insert({ "update_status", std::bind(&{{MODULE_NAME}}::update_status, this, std::placeholders::_1) });
	messages_.insert({ "send_broadcast_message", std::bind(&{{MODULE_NAME}}::send_broadcast_message, this, std::placeholders::_1) });
}
```

- 등록은 **생성자에서 한 번에** 끝냅니다. 지원 명령 목록이 한곳에 모여 한눈에 읽힙니다.
- `std::bind(&클래스::메서드, this, std::placeholders::_1)` 형태를 씁니다. 람다 대신 `std::bind`를 쓰는 이유는 등록부가 "명령 ↔ 메서드" 한 줄 대응으로 읽히기 때문입니다.
- 핸들러 시그니처는 `auto <메서드명>(const std::string& message) -> std::expected<void, std::string>`으로 통일합니다(후행 반환 타입 §5.1, 읽기 전용 비-trivial 인자는 `const T&` §5.3).

### 17.3 디스패치 — 미등록 명령을 삼키지 않습니다

```cpp
auto {{MODULE_NAME}}::dispatch(const std::string& command, const std::string& message) -> std::expected<void, std::string>
{
	if (command.empty())
	{
		return std::unexpected("command is empty");
	}

	if (message.empty())
	{
		return std::unexpected("message is empty");
	}

	auto iter = messages_.find(command);
	if (iter == messages_.end())
	{
		Logger::handle().write(LogTypes::Error, std::format("command is not found: {}", command));
		return std::unexpected("command is not found");
	}

	return iter->second(message);
}
```

- 빈 명령·빈 페이로드를 **먼저** 거릅니다.
- **미등록 명령은 로그(`LogTypes::Error`)를 남기고 `std::unexpected`로 반환**합니다. 조용히 무시하면 송신 측이 처리된 것으로 오인합니다.
- 핸들러의 반환값은 그대로 전파합니다(§7.1의 오류 전파 규약).

### 17.4 장기 실행 핸들러는 ThreadPool로 위임

- 소비 루프(네트워크 수신 루프, 컨슈머 콜백)는 핸들러가 도는 동안 막히므로, 오래 걸리는 핸들러는 디스패처에서 **ThreadPool에 push**하고 즉시 반환합니다(§11).
- 위임한 경우 디스패처의 성공 반환은 "접수 성공"을 뜻합니다. 처리 결과는 잡 콜백의 `std::expected`로 다루며 로그·후속 통지로 남깁니다.

### 17.5 금지

- `if (command == "a") … else if (command == "b") …` 체인 및 명령 문자열 기반 `switch` 흉내. 명령이 늘 때마다 분기가 자라고 등록 목록이 흩어집니다.
- 핸들러에서 예외를 던지는 것. 소비 루프가 끊깁니다. 외부 라이브러리 호출은 `try/catch`로 감싸 `std::expected`로 변환합니다(§7.3).
- 맵을 런타임에 수정하는 것. 등록은 생성자에서 끝냅니다. 소비 스레드와 경쟁하면 정의되지 않은 동작입니다(런타임 등록이 정말 필요하면 §11의 `std::scoped_lock`으로 보호하고 그 근거를 주석으로 남깁니다).

---

## 부록 A. 신규 클래스 골격 예시 (.h / .cpp 한 쌍)

프로젝트에 맞게 `{{NAMESPACE}}` / 클래스명(`Widget`)을 교체하여 사용합니다.

```cpp
// Widget.h
#pragma once

#include "Dependency.h"

#include <atomic>
#include <expected>
#include <memory>
#include <string>

namespace {{NAMESPACE}}
{
	class Widget : public std::enable_shared_from_this<Widget>
	{
	public:
		Widget(const std::string& name);
		virtual ~Widget(void);

		auto get_ptr(void) -> std::shared_ptr<Widget>;

		auto name(const std::string& value) -> void;   // setter
		auto name(void) const -> std::string;           // getter

		auto start(void) -> std::expected<void, std::string>;

	private:
		std::string name_;
		std::atomic_bool running_;
	};
} // namespace {{NAMESPACE}}
```

```cpp
// Widget.cpp
#include "Widget.h"

#include "Logger.h"

#include <format>

using namespace Utilities;

namespace {{NAMESPACE}}
{
	Widget::Widget(const std::string& name) : name_(name), running_(false) {}

	Widget::~Widget(void) { Logger::handle().write(LogTypes::Debug, std::format("destroyed {}", name_)); }

	auto Widget::get_ptr(void) -> std::shared_ptr<Widget> { return shared_from_this(); }

	auto Widget::name(const std::string& value) -> void { name_ = value; }
	auto Widget::name(void) const -> std::string { return name_; }

	auto Widget::start(void) -> std::expected<void, std::string>
	{
		if (running_.load())
		{
			return std::unexpected("already started");
		}
		running_.store(true);
		return {};
	}
} // namespace {{NAMESPACE}}
```

---

## 부록 B. 리뷰 체크리스트 (PR 전 확인)

커밋·PR 전에 아래 항목을 확인합니다.

- [ ] `./build.sh`(또는 `cmake --build`) 성공, 컴파일/링크 에러 0(`vcpkg.json` 변경 시 의존성 재설치).
- [ ] 변경 모듈의 `Samples/` 실행으로 동작 검증.
- [ ] `clang-format -i` 적용됨(GNU/Tab/170, Allman 중괄호).
- [ ] 명명 규칙 준수: 클래스/파일 PascalCase, 함수/변수 snake_case, 멤버 `_` 접미사.
- [ ] 모든 함수/메서드가 후행 반환 타입(`auto ... -> T`), 빈 매개변수는 `(void)`.
- [ ] getter/setter는 오버로드 패턴(`get_`/`set_` 접두사 없음), getter는 `const`.
- [ ] 오류 규약 준수: 성공/실패만은 `std::expected<void, std::string>`, 데이터+실패는 `std::expected<T, std::string>`. 성공은 `return {};`(또는 `return value;`), 실패는 `std::unexpected("사유")`. 반환된 `expected`를 검사 없이 버리지 않았는지 확인.
- [ ] `shared_ptr` 역참조 전 null 검사, 순환 참조는 `weak_ptr`로 차단.
- [ ] 비동기/네트워크 경로에 예외 없음(예외 가능 지점은 `try/catch`로 감싸 반환값 변환).
- [ ] 헤더 `#pragma once`, flat include(경로 접두어 없음), include 수동 정렬, 헤더에서 `using namespace` 없음(§9: `.cpp`는 상단 디렉티브 + 본문 비수식, 헤더는 `Utilities::` 수식).
- [ ] 리소스 객체는 설정 → `start` → 사용 → `stop` → `reset` 순서(모듈별 종료 API 확인: ThreadPool은 `wait_stop` 없이 `stop()`이 워커 조인까지 블로킹 — `stop(true)`=대기 잡 폐기, `stop(false)`=대기 잡 드레인, 어느 쪽도 진행 중 잡을 취소하지 않음. §11.2).
- [ ] 상주 잡은 §11.1 준수: 본문이 protected 멤버 함수, `[this]` 한 줄 위임 람다, **Job 제목 = 잡 함수명**, 잡 수만큼 `LongTerm` 전용 워커(워커 이름에 잡 함수명 금지). (A) `while` 루프면 `stop()`보다 `running_`을 먼저 내렸는지, (B) 자기 재등록이면 대기 → push 순서인지 확인. 잡 본문에서 같은 풀의 `start()`/`stop()`/`remove_workers()`를 호출하지 않았는지도 함께 확인(§11.2 — 이 경우만 교착).
- [ ] 로깅은 `Logger` 싱글턴 + `std::format`, 적절한 `LogTypes` 레벨 사용.
- [ ] 명령/메시지 라우팅은 핸들러 맵(§17)인가? `if / else if` 체인이 아닌지, 등록이 생성자에 모여 있는지 확인.
- [ ] 미등록 명령·빈 명령/페이로드를 조용히 무시하지 않고 로그 + `std::unexpected`로 반환하는가? 오래 걸리는 핸들러는 ThreadPool로 위임했는가.
- [ ] CMake: 소스 명시 나열(GLOB 금지), 링크는 타겟명(§15.1), 새 외부 의존은 `find_package`/링크 타겟 매핑 일치.
- [ ] 관련 ISO 문서(요구사항·설계·추적성 등) 갱신 필요 시 함께 갱신.
