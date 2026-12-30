---
name: doc-sync
description: 코드 변경 범위를 분석해 갱신이 필요한 ISO 문서(SRS/SAD/STP/RTM/SPR, module_usage_guide, README)를 판정하고, iso-doc-writer로 갱신한 뒤 doc-traceability-auditor로 독립 감사해 더블체크한다. 기능 추가·인터페이스 변경·결함 수정 후 문서-코드 정합성을 맞출 때 호출한다. 소스 코드는 수정하지 않는다.
user-invocable: true
---

# 문서-코드 정합성 동기화

작성자(`iso-doc-writer`)와 감사자(`doc-traceability-auditor`)를 분리해 문서 갱신을 더블체크하는 절차입니다. **소스 코드를 수정하지 않으며**, 갱신할 문서가 없으면 없다고 보고하고 종료합니다(불필요한 문서 생성 금지).

사용자가 이 스킬을 호출한 것은 서브에이전트 실행에 대한 동의로 간주합니다.

---

## Phase 0 — 범위·문서 체계 확인

`/code-review`와 같은 규칙으로 변경 범위를 판별합니다(작업 브랜치 ≠ 기본 브랜치 → PR 단위 `merge-base..HEAD` + 미커밋 변경, 기본 브랜치 → 커밋 단위).

문서 루트는 사용자 지정 경로 → 프로젝트가 명시한 경로 → 프로젝트 `docs/` 순으로 확정합니다. 아래 `DOC_ROOT`는 확정한 실제 경로이며 모든 인벤토리·부재 판정·작성/감사에 같은 경로를 전달합니다.

```bash
DOC_ROOT=docs  # 지정 경로가 있으면 그 실제 경로로 설정
git rev-parse --abbrev-ref HEAD
git symbolic-ref --quiet refs/remotes/origin/HEAD | sed 's|refs/remotes/origin/||'
git diff --stat <범위>
ls "$DOC_ROOT" 2>/dev/null
```

- 변경이 없으면 그 사실을 보고하고 종료합니다.
- 확정한 문서 루트에 ISO 문서가 하나도 없으면: 문서 체계 부재를 보고하고 종료합니다. 요구사항이 확정된 상태라면 `iso-doc-writer`로 최초 작성을 **제안**만 합니다(빈 문서 5종 일괄 생성 금지).

---

## Phase 1 — 갱신 필요 판정 (main session이 직접)

diff를 읽고 변경 유형별로 대상 문서를 판정합니다.

| 변경 유형 | 갱신 대상 |
|-----------|-----------|
| 공개 인터페이스·API·프로토콜 변경 | SAD, RTM (+ 요구사항 자체가 바뀌면 SRS) |
| 새 컴포넌트·프로세스·외부 의존성 | SAD, RTM |
| 요구사항 추가·변경·폐기 | SRS, RTM |
| 테스트 추가·변경 | STP, RTM |
| 결함 수정 | SPR (+ RTM 상태 열) |
| 모듈 사용법·CMake 등록 변경 | module_usage_guide.md, 해당 모듈 README.md |
| 내부 구현만 (인터페이스 불변) | **갱신 불필요** |

- 판정 결과가 전부 "갱신 불필요"면 그 사실과 근거를 보고하고 종료합니다.
- 판정 근거(diff의 어느 부분이 어느 문서·절에 해당하는지)를 표로 정리합니다 — Phase 2 프롬프트에 그대로 전달합니다.

---

## Phase 2 — 갱신 (iso-doc-writer)

`iso-doc-writer` 에이전트를 호출합니다. 프롬프트에 **반드시 포함**:

- 확정한 문서 루트, 갱신 대상 문서 목록과 각 문서에서 손댈 절
- 변경 의도(사용자 요청 요약), diff 요약, 근거 file:line
- "대상 목록 외의 문서를 만들지 말 것"

---

## Phase 3 — 독립 감사 (doc-traceability-auditor)

갱신이 끝나면 `doc-traceability-auditor`를 호출해 같은 문서 루트의 **갱신된 문서와 RTM 전체**를 감사합니다.

작성자와 감사자를 분리하는 것이 이 스킬의 존재 이유입니다 — `iso-doc-writer`의 자체 확인만으로 끝내지 않습니다.

---

## Phase 4 — 감사 대응

- 감사가 발견한 **문서 결함**은 `iso-doc-writer`를 **1회** 재호출해 수정합니다(무한 반복 금지).
- **코드 쪽 문제**(문서가 규범인데 코드가 위반)는 문서를 코드에 맞추지 말고 사용자에게 보고합니다 — 코드 수정은 이 스킬의 범위 밖입니다.
- 재수정 후에도 남는 항목은 잔존 이슈로 보고서에 남깁니다.

---

## Phase 5 — 보고

```markdown
## 변경 범위
커밋 단위 (HEAD `abc1234`) — 3파일 +82/-10

## 판정
| 변경 | 문서 | 판정 |
|------|------|------|
| Network/Server.cpp 인터페이스 변경 | SAD §4.1, RTM | 갱신 |
| Utilities/ 내부 리팩토링 | — | 불필요 |

## 갱신 결과 (iso-doc-writer)
- docs/SAD.md 1.1.0 → 1.2.0 (§4.1)
- docs/RTM.md 1.0.2 → 1.0.3 (FR-004 구현 열)

## 감사 결과 (doc-traceability-auditor)
- 발견 2건 → 1건 재수정 완료, 1건 잔존(사유)

## 잔존 이슈 / 사용자 판단 필요
- (코드가 규범 위반인 항목 등)
```

---

## 실행 시 주의

- 소스 코드 수정 금지. 커밋·푸시 금지.
- 갱신 근거가 없는 문서를 만들지 않습니다. "문서가 오래돼 보인다"는 이 스킬의 트리거가 아닙니다 — 그 경우 `doc-traceability-auditor` 단독 감사를 먼저 수행해 실측부터 확보합니다.
- 감사 → 재수정 루프는 1회로 제한합니다.
