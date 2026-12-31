---
name: code-review
description: 변경 범위를 판별해 병렬 리뷰하고 findings를 반영·반박한 뒤 실제 게이트로 검증한다. C++·Go·Python·TypeScript 및 혼합 프로젝트의 코드 변경 리뷰에 사용한다.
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
   - `docs/sdd-workflow.md`가 있는 프로젝트이면 이번 변경의 `GOAL.md`와 같은 폴더의 `DESIGN.md`(있으면)를 읽고, 완료 조건·`## Decisions`·`## Out of scope`를 의도와 범위의 기준으로 삼습니다. 위치는 `docs/` 또는 `docs/parallel/<name>/`이고, 보관한 뒤이면 `docs/archive/goals/<날짜>-<id>/`입니다. 어느 목표의 변경인지 분명하지 않으면 사용자에게 확인하고, 목표 없이 고친 작은 변경이면 생략합니다. 문서와 코드의 대조는 `/opgl:verify`가 맡으므로 반복하지 않습니다.
2. **규약 확인**: 코드 규약 문서는 프로젝트마다 이름이 다르므로 우선순위대로 탐색합니다 — `docs/CODING_CONVENTION.md`(하네스 표준: `/guideline-apply`·`/create-cpp-project` 생성명) → `docs/CODE_CONVENTIONS.md`(yirang-fs-queue) → `docs/code_convention.md`(CppToolkit). 추가로 `docs/module_usage_guide.md`, `CLAUDE.md`/`AGENTS.md`, `.clang-format`, `CMAKE_CXX_STANDARD`.
   - 혼합 프로젝트는 `docs/conventions/`의 언어별 규약과 변경 서비스의 지침도 읽습니다. `package.json`·lockfile·CI에서 TS/JS 서비스의 작업 디렉터리와 실제 검사 명령을 확인합니다. 설치된 버전의 프레임워크 문서와 자동 생성된 프로젝트 지침을 보존합니다.
   - 규약 문서가 없으면 사용자에게 **코드 규약 문서 작성**을 제안하고, 이번 리뷰는 주변 코드의 실제 관례를 기준으로 진행합니다.
   - **프로젝트 규약 문서가 있어도 절 단위로 누락될 수 있습니다.** CppToolkit `ThreadPool`을 쓰는 프로젝트인데(`grep -l "ThreadPool.h"` 히트) 규약 문서에 §11.1(상주 잡)이 없으면, 하네스 표준 `cpp_guideline/CODING_CONVENTION.md` §11·§11.1·§11.2와 부록 B를 기준으로 삼고 **"프로젝트 규약 미전파"를 보고서에 명시**합니다. 이 경우 발견 항목은 "규약 위반"이 아니라 **"하네스 표준 대비 미준수 + 규약 전파 필요"** 로 판정합니다.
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
- 이번 변경의 **의도**(사용자 요청 내용 요약. 목표 문서가 있으면 그 경로와 완료 조건·제외 범위·설계 결정) — 과한 구현 판정의 기준이 됩니다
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
- 보류 항목은 `docs/task_list.md`에 기록. SDD를 적용한 프로젝트는 `docs/CONTEXT.md`의 Resources에 적힌 개선 작업 목록을 쓰고, 목록이 없거나 지난 기록으로만 남아 있으면 `docs/BACKLOG.md`에 OpenGoal 형식(`- [ ] YYYY-MM-DD <한 줄> (found during <goal-id>)`, 세 줄 이내)으로 기록
- 수정으로 새 과잉을 만들지 않음

---

## Phase 4 — 검증

1. **포맷**: main session이 프로젝트에 설정된 포매터를 변경 파일에 적용합니다 — C++는 `.clang-format`이 있으면 `clang-format -i <파일>`, Go는 `gofmt -w <파일>`, Python은 `ruff format <파일>`(설정 시), TS/JS는 프로젝트 포맷 명령이 있을 때만 사용합니다. 검증 에이전트는 자동 수정 옵션을 사용하지 않습니다.
2. **빌드·검사**: 변경된 언어에 맞는 검증 에이전트를 호출하거나 main session이 직접 실행합니다. 혼합 프로젝트는 변경된 언어별로 각각 실행합니다.

   | 언어 | 에이전트 | 게이트 |
   |------|----------|--------|
   | C++ | `cpp-build-verifier` | `./build.sh` → `ctest --output-on-failure` |
   | Go | `go-build-verifier` | `gofmt` → `go vet` → `golangci-lint`(설정 시) → `go build ./...` → `go test -race ./...` |
   | Python | `python-check-verifier` | `ruff check` → `ruff format --check` → `mypy`(설정 시) → `pytest` |
   | TypeScript / JavaScript | `typescript-check-verifier` | package.json·lockfile·CI 기준 typecheck/lint/build/test; 기존 통합/E2E 게이트는 프로젝트 실행 조건 적용 |

   - 표는 기본 예시입니다. `test.sh` 등 프로젝트가 정한 runner·순서·완료 조건을 먼저 확인합니다. 루트와 하위 서비스 manifest를 함께 살피되 의존성·빌드 산출물·서브모듈의 독립 프로젝트를 서비스로 오인하지 않습니다.
   - **게이트 실패는 리뷰 미완료입니다.** 에러를 해결하거나, 해결 불가 시 로그와 함께 보고합니다.
   - 전체 빌드가 과도하면 변경 타겟(패키지)만 빌드하고 그 사실을 명시합니다.
3. **회귀 확인**: 변경 모듈에 대응하는 기존 단위·통합·E2E·Samples를 확인합니다. 프로젝트의 격리 테스트 환경과 사용자 요청의 실행 범위 안에서 실행하며, 준비되지 않은 환경은 미실행 사유로 남깁니다. AI mock·테스트 DB·권한·자원 정리 등 프로젝트 조건을 유지합니다.
4. **증거 보존**: 명령·cwd·환경/플랫폼·원 명령 종료 코드·실행한 테스트 수·실패·SKIP·미실행을 구분합니다. `tail` 등 출력 축약으로 실패 종료 코드가 가려지지 않게 하고, 예정된 테스트가 0개 실행되거나 필수 통합 테스트가 SKIP이면 완료로 판정하지 않습니다. 미지원 플랫폼과 미검증 플랫폼도 구별합니다.

---

## Phase 5 — 문서 갱신 (해당 시)

변경 내용을 다루는 문서가 이미 있으면 main session이 해당 절만 갱신합니다. 서술은 코드에서 확인한 사실로 한정합니다.

- 인터페이스·아키텍처·실행 방법 변경 → `README.md`와 관련 `docs/` 문서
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
- 문서: docs/module_usage_guide.md §4.2 갱신

## 반영한 항목
| # | 위치 | 내용 | 수정 |
|---|------|------|------|

## 반박한 항목 (사용자 판단 요청)
| # | 지적 | 반박 근거 |
|---|------|-----------|

## 보류 → <기록한 문서 경로>
- ...

## 남은 위험
- Windows/Linux 빌드 미검증
```

마지막에 **커밋은 사용자가 직접 수행**함을 안내합니다. 커밋 메시지 초안이 필요하면 요청 시에만 제시합니다.

---

## 실행 시 주의

- 리뷰 역할은 코드를 수정하지 않고 findings만 반환합니다. 수정 금지는 역할 정책이며 실제 권한 격리와는 다릅니다.
- 리뷰어의 지적을 그대로 옮겨 적는 보고서를 만들지 않습니다. **판정 결과**를 보고합니다.
- 프로젝트 컨셉 확장이 필요한 지적은 코드를 고치지 말고 사용자에게 논의를 요청합니다.
- 모델·도구 조정이 필요하면 제품이 지원하는 역할 설정과 상위 세션 권한을 확인합니다. 역할 문서의 수정 금지 정책만으로 별도 샌드박스가 생기지는 않습니다. 제품별 변환과 배포는 `/harness-sync` 절차를 따릅니다.
