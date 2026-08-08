---
name: code-review
description: 현재 세션에서 추가·수정한 코드를 리뷰하고 대응한다. 작업 브랜치가 기본 브랜치와 다르면 PR 단위(merge-base..HEAD + 미커밋 변경), 기본 브랜치에서 작업 중이면 커밋 단위로 범위를 잡는다. code-review-reviewer(결함·컨벤션)와 structure-reviewer(중복·구조)를 병렬로 돌리고, 필요 시 code-researcher(사실 확인)·dead-code-hunter(데드 코드)를 추가한 뒤, main session이 code-review-author 지침에 따라 반영/반박을 판정하고 빌드로 검증한다. C++/CMake/vcpkg 프로젝트 기준이며 Go 컴포넌트도 다룬다.
user-invocable: true
---

# 코드 리뷰

이 스킬은 **작성한 코드를 리뷰하고, 리뷰 결과에 대응해 반영/반박까지 마치는** 절차입니다. 사용자가 이 스킬을 호출한 것은 서브에이전트 병렬 실행에 대한 동의로 간주합니다.

원칙:
- 리뷰는 서브에이전트가, **판정과 수정은 main session이** 합니다.
- 지적을 전부 반영하지 않습니다. 과한 수정은 그 자체가 규약 위반입니다.
- 커밋·PR 생성·푸시는 하지 않습니다(사용자가 직접 수행).

---

## Phase 0 — 범위·기준 확정 (main session이 직접)

```bash
git rev-parse --is-inside-work-tree
git rev-parse --abbrev-ref HEAD
git symbolic-ref --quiet refs/remotes/origin/HEAD | sed 's|refs/remotes/origin/||'
git status --porcelain
git log --oneline -5
ls docs/ CLAUDE.md AGENTS.md .clang-format vcpkg.json 2>/dev/null
```

1. **모드 판별**
   - 현재 브랜치 ≠ 기본 브랜치 → **PR 단위**: `merge-base(origin/<default>, HEAD)..HEAD` + 미커밋 변경 + 미추적 신규 파일
   - 현재 브랜치 == 기본 브랜치 → **커밋 단위**: 미커밋 변경이 있으면 그것, 없으면 `HEAD` 커밋
   - PR이 이미 열려 있으면 `gh pr view --json number,title,body,url,baseRefName` 로 의도를 확인합니다.
2. **규약 확인**: 코드 규약 문서는 프로젝트마다 이름이 다르므로 우선순위대로 탐색합니다 — `docs/CODING_CONVENTION.md`(하네스 표준: `/guideline-apply`·`/create-cpp-project` 생성명) → `docs/CODE_CONVENTIONS.md`(yirang-fs-queue) → `docs/code_convention.md`(CppToolkit). 추가로 `docs/module_usage_guide.md`, `CLAUDE.md`/`AGENTS.md`, `.clang-format`, `CMAKE_CXX_STANDARD`.
   - 규약 문서가 없으면 사용자에게 **코드 규약 문서 작성**을 제안하고, 이번 리뷰는 주변 코드의 실제 관례를 기준으로 진행합니다.
3. **변경 규모 확인**: 파일 수·라인 수가 매우 크면(예: 30파일 초과) 리뷰를 모듈 단위로 쪼갤지 사용자에게 확인합니다.
4. 변경이 전혀 없으면 그 사실을 보고하고 종료합니다(빈 리뷰 보고서를 만들지 않습니다).

확정한 범위를 한 줄로 사용자에게 알린 뒤 Phase 1로 넘어갑니다.

---

## Phase 1 — 병렬 리뷰

**한 메시지에서 Agent를 동시에 호출합니다.** 기본 2개, 조건 충족 시 최대 5개.

| 에이전트 | 항상 실행 | 역할 |
|----------|-----------|------|
| `code-review-reviewer` | ✅ | 결함·컨벤션·과한 구현·빌드 영향 |
| `structure-reviewer` | ✅ | 중복·모듈 경계·책임 분리·추상화 과잉 |
| `code-researcher` | 조건부 | 표준/외부 API 동작이 쟁점일 때, 신규 std 기능·라이브러리를 도입했을 때 |
| `dead-code-hunter` | 조건부 | 신규 클래스·모듈을 추가했거나, 빈 구현/TODO가 diff에 있을 때 |
| `security-reviewer` | 조건부 | 인증·인가, 외부 입력 파싱, SQL/명령 실행, 시크릿·설정 로딩, 외부 호출을 변경했을 때 |

각 에이전트에게 전달할 프롬프트에 **반드시 포함**할 정보:

- 리뷰 모드와 정확한 diff 범위(`merge-base` 해시 또는 "미커밋 변경")
- 대상 파일 목록
- 규약 문서 경로와 언어 표준
- 이번 변경의 **의도**(사용자 요청 내용 요약) — 과한 구현 판정의 기준이 됩니다
- "코드를 수정하지 말고 findings만 반환" 명시

---

## Phase 2 — findings 통합

main session이 직접 수행합니다.

1. **중복 제거**: 같은 `file:line`에 대한 서로 다른 에이전트의 지적을 하나로 묶습니다.
2. **정렬**: 확신도 내림차순, 동점이면 심각도 순.
3. **필터**: 25점 이하 제외, 26~50점은 참고 섹션으로 분리.
4. **교차 검증**: 한 에이전트만 지적했고 확신도가 76 미만이면, 해당 파일을 직접 Read해 사실 여부를 확인합니다.
5. **사실 확인이 필요한 항목**이 남았다면 이 시점에 `code-researcher`를 추가로 호출합니다(출처 없는 지적을 그대로 반영하지 않습니다).

---

## Phase 3 — 대응 (반영 / 반박)

**설치된 `code-review-author.md`(전역 `~/.claude/agents/`, 프로젝트 로컬 설치 시 `<PROJECT_ROOT>/.claude/agents/`)를 Read하고 그 지침을 그대로 따릅니다.** main session이 코드 작성 당사자이므로 이 파일은 서브에이전트로 spawn하지 않고 지침서로 사용합니다(대규모 변경을 분담해야 할 때만 서브에이전트로 호출).

요약하면:
- 각 finding을 코드로 검증 → **반영 / 부분 반영 / 반박 / 보류** 판정
- 반영은 지적 지점에 국한된 최소 수정
- 반박은 근거를 명시(발생 경로 없음 / 규약에 없음 / 기존 문제 / 사실 오인 / 과한 구조 유발)
- 보류 항목은 `docs/task_list.md`에 기록
- 수정으로 새 과잉을 만들지 않음

---

## Phase 4 — 검증

1. **포맷**: 언어 포매터를 변경 파일에 적용합니다 — C++는 `.clang-format`이 있으면 `clang-format -i <파일>`, Go는 `gofmt -w <파일>`, Python은 `ruff format <파일>`(설정이 있는 경우).
2. **빌드·검사**: 변경된 언어에 맞는 검증 에이전트를 호출하거나 main session이 직접 실행합니다. 혼합 프로젝트는 변경된 언어별로 각각 실행합니다.

   | 언어 | 에이전트 | 게이트 |
   |------|----------|--------|
   | C++ | `cpp-build-verifier` | `./build.sh` → `ctest --output-on-failure` |
   | Go | `go-build-verifier` | `gofmt` → `go vet` → `golangci-lint`(설정 시) → `go build ./...` → `go test -race ./...` |
   | Python | `python-check-verifier` | `ruff check` → `ruff format --check` → `mypy`(설정 시) → `pytest` |

   - **게이트 실패는 리뷰 미완료입니다.** 에러를 해결하거나, 해결 불가 시 로그와 함께 보고합니다.
   - 전체 빌드가 과도하면 변경 타겟(패키지)만 빌드하고 그 사실을 명시합니다.
3. **회귀 확인**: 변경 모듈에 대응하는 `Samples/`·gtest가 있으면 실행. 외부 인프라(Redis/RabbitMQ/PostgreSQL)가 필요하면 실행하지 않고 명시.

---

## Phase 5 — 문서 갱신 (해당 시)

다음에 해당하면 `iso-doc-writer`를 호출합니다.

- 요구사항·인터페이스·아키텍처 변경 → SRS / SAD / RTM
- 검증 절차 변경 → STP
- 결함 수정 → SPR
- 모듈 사용법 변경 → `module_usage_guide.md`, 해당 모듈 `README.md`

문서 갱신이 필요 없으면 "필요 없음"으로 명시합니다(불필요한 문서 생성 금지).

---

## Phase 6 — 최종 보고

```markdown
## 리뷰 범위
PR 단위 (origin/main..HEAD, merge-base `abc1234`) — 8파일 +212/-45

## 결과
- 반영 5건 / 부분 반영 2건 / 반박 3건 / 보류 1건
- 빌드: 성공 (`./build.sh`) · ctest 12/12
- 포맷: clang-format 적용 3파일
- 문서: docs/SAD.md §4.2 갱신

## 반영한 항목
| # | 위치 | 내용 | 수정 |
|---|------|------|------|

## 반박한 항목 (사용자 판단 요청)
| # | 지적 | 반박 근거 |
|---|------|-----------|

## 보류 → docs/task_list.md
- T-00N ...

## 남은 위험
- Windows/Linux 빌드 미검증
```

마지막에 **커밋은 사용자가 직접 수행**함을 안내합니다. 커밋 메시지 초안이 필요하면 요청 시에만 제시합니다.

---

## 실행 시 주의

- 서브에이전트는 코드를 수정하지 않습니다(리뷰 에이전트에는 Edit/Write 도구가 없습니다).
- 리뷰어의 지적을 그대로 옮겨 적는 보고서를 만들지 않습니다. **판정 결과**를 보고합니다.
- 프로젝트 컨셉 확장이 필요한 지적은 코드를 고치지 말고 사용자에게 논의를 요청합니다.
- 모델·도구 조정이 필요하면 설치된 `agents/*.md`(전역 `~/.claude/agents/` 또는 프로젝트 로컬 `.claude/agents/`)의 frontmatter(`model`, `tools`)를 수정합니다.
