---
name: msa-contract-check
description: API·메시지·암묵 계약의 호환성과 다중 언어 구현의 동등성을 검사한다. provider·consumer와 비교 기준을 확보해 자동 도구 또는 코드·스키마 수동 대조로 파괴적 변경과 소비자 영향을 보고한다. 계약 변경 리뷰와 배포 전 확인에 사용하며 코드·스키마는 수정하지 않는다.
user-invocable: true
---

# MSA 계약 호환성 검사

`msa_guideline/ISO_MSA_CONVENTION.md`의 계약 검사 절차를 실행하는 스킬입니다. **검사와 보고만** 하며 코드·스키마를 수정하지 않습니다.

한쪽 저장소만 보면 계약 파기를 탐지할 수 없습니다. provider와 consumer **양쪽 경로**를 확보하는 것이 전제입니다.

---

## Phase 0 — 입력·기준 확정

프롬프트와 프로젝트 지침·계약 문서에서 먼저 확보하고, 판단에 필요한 정보가 없을 때만 질문합니다.

- provider 경로, consumer 경로(복수 가능)
- 계약 파일 위치 — 명시가 없으면 탐색 후 확인:

```bash
rg --files --hidden <provider> -g '*.proto' -g 'openapi*.yaml' -g 'openapi*.yml' -g 'openapi*.json' -g 'asyncapi*.yaml' -g 'asyncapi*.yml' -g '*schema*.json' -g '!node_modules/**' -g '!vendor/**' -g '!.git/**' -g '!build/**'
ls docs/contracts/ 2>/dev/null
```

- 비교 기준(base): 기본은 기본 브랜치와의 merge-base. 배포 태그 기준이면 사용자 지정 값을 사용합니다.

```bash
CONTRACT_BASE=$(git merge-base origin/<default> HEAD)
git diff --stat "$CONTRACT_BASE" -- <계약 파일 경로>
git status --short -- <계약 파일 경로>
```

- 비교 대상은 base부터 **현재 작업 트리**까지이며 staged·unstaged 변경과 `git status`의 미추적 계약 파일을 포함합니다. 새 파일은 diff만으로 빠질 수 있으므로 직접 읽습니다. 사용자 지정 배포본 간 비교라면 그 범위를 명시합니다.
- 계약 파일에 변경이 없더라도 요청 검증·직렬화·라우트·consumer 모델이 바뀌었으면 Phase 3의 암묵 계약 검사를 수행합니다. 계약 영향 변경이 전혀 없을 때만 종료합니다.

---

## Phase 1 — 도구 확인

```bash
command -v buf && buf --version
command -v oasdiff && oasdiff --version
```

- 없는 도구는 **설치하지 않고** 설치 명령(`brew install bufbuild/buf/buf`, `brew install oasdiff`)을 안내한 뒤, 해당 계약 유형은 Phase 3 수동 대조로 폴백합니다. 어떤 방식으로 검사했는지 보고에 명시합니다.

---

## Phase 2 — 자동 검사 (도구가 있는 경우)

**proto (buf)**

```bash
cd <provider>
buf breaking <proto 디렉터리> --against ".git#ref=$CONTRACT_BASE"
```

**OpenAPI (oasdiff)** — base 판본을 git에서 추출해 비교:

```bash
# 임시 위치: 세션 scratchpad가 있으면 사용, 없으면 mktemp로 생성
SCRATCHPAD="${SCRATCHPAD:-$(mktemp -d /tmp/msa-contract.XXXXXX)}"

git show "$CONTRACT_BASE:<path/openapi.yaml>" > "$SCRATCHPAD/base-openapi.yaml"
oasdiff breaking "$SCRATCHPAD/base-openapi.yaml" <path/openapi.yaml>
```

**비동기 이벤트(AsyncAPI/JSON Schema)** — 표준화된 breaking 도구가 없으므로 Phase 3 판정표로 diff를 직접 판정합니다.

---

## Phase 3 — 수동 대조 (도구 부재·암묵 계약)

`git diff "$CONTRACT_BASE" -- <스키마와 관련 구현 경로>`와 미추적 파일을 읽고 아래 기준으로 판정합니다. 자동 도구의 통과는 스키마에 표현되지 않은 검증·직렬화 의미까지 보장하지 않습니다.

| 변경 | 판정 |
|------|------|
| 필드 삭제, 필드명 변경, 타입 변경, enum 값 삭제 | **파괴적** |
| required(필수) 필드 추가, 기존 필드의 의미 변경 | **파괴적** |
| proto 필드 번호 재사용·변경 | **파괴적** |
| optional 필드 추가, 새 엔드포인트/이벤트 추가, enum 값 추가 | 호환 — 단 consumer의 unknown-field 허용 여부 확인 |

- 스키마 파일이 없는 **암묵 계약**(provider 응답 구조체 ↔ consumer 역직렬화 모델)은 양쪽을 Read로 대조합니다(필드명·타입·필수 여부).
- 같은 계약을 Go/Python/TypeScript 등으로 여러 번 구현하면 각 구현의 라우트·DTO/validator·serializer·consumer를 비교합니다. **누락/null/0/빈 값**, 범위·기본값, HTTP 상태·오류 envelope, enum/unknown-field 처리와 실제 직렬화된 큐 메시지 의미가 같은지 확인합니다. 타입 선언뿐 아니라 실행되는 요청 검증·직렬화 경로와 기존 회귀 테스트가 근거입니다.
- 동일 입력 사례와 각 구현의 결과를 표로 남깁니다. 한 구현만 읽었거나 테스트를 실행하지 않았다면 코드 대조와 실행 검증 범위를 분리합니다.
- 대조하지 못한 조합은 **미검증**으로 보고합니다. 판정 불가 항목을 호환으로 기재하지 않습니다.

---

## Phase 4 — consumer 영향 실측

파괴적 변경 각각에 대해 consumer 코드에서 사용처를 확인합니다.

```bash
rg -n '<필드명|메서드명|이벤트명>' <consumer 경로> -g '*.go' -g '*.py' -g '*.cpp' -g '*.h' -g '*.ts' -g '*.tsx' -g '*.js' -g '*.jsx' -g '!node_modules/**' -g '!vendor/**' -g '!.next/**' -g '!build/**'
```

- 사용처 0건인 필드 삭제는 심각도를 낮추되, **확인하지 못한 다른 consumer 가능성**을 명시합니다.
- 사용처가 있으면 file:line과 함께 보고합니다.
- TS의 Zod/DTO·Nest controller·Next.js Route Handler/Server Action과 생성된 클라이언트 등 간접 사용도 호출 경로로 확인합니다. 심볼 검색 0건만으로 영향 없음이라고 단정하지 않습니다.

---

## Phase 5 — 보고

```markdown
## 검사 범위
- provider: services/order (`abc1234`..HEAD)
- consumer: services/payment, services/notification
- 계약: proto 2건, OpenAPI 1건 / 도구: buf 1.x | 미설치(수동 대조)
- 현재 작업 트리 포함 여부·비교한 언어/서비스·실행한 테스트·원 종료 코드: (실측)

## 파괴적 변경
| # | 계약 | 변경 | consumer 영향 (실측) |
|---|------|------|----------------------|
| 1 | order.proto `OrderStatus` enum 값 삭제 | 파괴적 | payment/consumer.go:88 사용 중 |

## 호환 변경
- ...

## 다중 구현 비교 (해당 시)
| 입력/계약 의미 | Go | Python | TypeScript | 근거/검증 방식 |
|---|---|---|---|---|
| 누락/null/0 및 오류 응답 | 관찰 결과 | 관찰 결과 | 관찰 결과 | 코드 대조 또는 실행한 테스트 |

## 미검증
- notification: 이벤트 스키마 파일 부재 — 코드 대조 필요 (경로 미제공)

## 권고
- expand-contract 순서: 새 필드 추가 배포 → consumer 전환 → 구 필드 제거 (`msa_guideline/MSA_ARCHITECTURE.md` 통신·배포 절 참조)
- 계약 문서(docs/contracts/) 갱신 필요 시 `/doc-sync` 또는 `iso-doc-writer`
```

---

## 실행 시 주의

- 코드·스키마 수정 금지. 도구 설치 금지(안내만). 커밋·푸시 금지.
- consumer 경로를 받지 못했으면 결론에 "consumer 영향 미검증"을 명시합니다 — 통과로 표기하지 않습니다.
- 검사한 방식(자동/수동)과 커버하지 못한 계약을 보고에 반드시 남깁니다.
