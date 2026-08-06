# CLAUDE.md ({{PROJECT_NAME}})

Python REST API 프로젝트(FastAPI + Pydantic v2) 루트에 놓이는 Claude Code 작업 지침 템플릿입니다. 짧게 스캔 가능하도록 유지하며, 상세 규약은 `docs/` 하위 문서로 위임합니다.

## 전역 지침 상속

- 본 문서는 사용자 전역 지침(`~/.claude/CLAUDE.md`)을 상속하며, 상충 시 프로젝트 루트의 본 문서가 우선합니다.
- 응답·문서는 한국어, 격식(존댓말)으로 작성하고 불필요한 서론/요약은 생략합니다.
- 임의 커밋/PR 생성 금지: 사용자가 직접 수행합니다(단, 사용자 요청에 따른 커밋/PR은 유효).
- 모든 프로젝트 분석은 ISO 기반 문서로 작성하고 적합성·추적성을 확보합니다(추적성은 0 티어).
- 문서는 프로젝트 하위 `docs/` 폴더에 저장하며, `docs/` 경로는 `.gitignore`에 추가합니다.
- 주석은 WHY가 비자명할 때만 답니다.
- 추측 금지: 모르면 검색·확인 후 진행합니다. 지시가 불명확하면 되물어봅니다.
- 타입체크 가능한 언어이므로 완료 전 `mypy .`가 에러 0이어야 합니다.
- 프로젝트 규약(`docs/CODING_CONVENTION.md`)과 외부 라이브러리 문서를 확인하고 준수합니다.

## 이 템플릿 사용법

1. `CODING_CONVENTION.md`와 `ISO_DOCUMENTS_CONVENTION.md`를 프로젝트의 `docs/`로 복사합니다.
2. 본 `CLAUDE.md`를 프로젝트 루트로 복사합니다.
3. 각 문서의 `{{PLACEHOLDER}}`(예: `{{PROJECT_NAME}}`, `{{DESCRIPTION}}`, `{{DB}}`)를 프로젝트 값으로 채웁니다.
4. 채운 뒤 실제 레이아웃·명령·기술 스택과 일치하는지 검증합니다(문서-코드 정합성).

## 프로젝트 개요

- 이름: `{{PROJECT_NAME}}`
- 설명: `{{DESCRIPTION}}`
- 성격: 계층형(router → service → repository) REST API 서버, 인터페이스 기반 의존성 주입.

## 기술 스택

- Python 3.11+ (버전은 `pyproject.toml`의 `requires-python`에 고정).
- FastAPI: 웹 프레임워크(라우팅·`Depends` DI·OpenAPI).
- Pydantic v2: 요청/응답 스키마 검증·직렬화, `pydantic-settings`로 설정 로드.
- uvicorn: ASGI 서버.
- SQLAlchemy 2.0 (async, `AsyncSession`) + `{{DB}}` (async 드라이버), 마이그레이션은 `alembic`.
- uv: 패키지 관리·가상환경·실행(대안 `poetry`). 린트·포맷 `ruff`, 타입체크 `mypy --strict`, 테스트 `pytest`.

## 빌드·실행·테스트

uv 기준이며 각 줄에 poetry 대안을 병기합니다.

```bash
uv sync                                   # 의존성 설치 (poetry: poetry install)
uv run uvicorn app.main:app --reload      # 개발 서버 (poetry: poetry run uvicorn app.main:app --reload)
uv run pytest -q --cov                     # 테스트 + 커버리지 (poetry: poetry run pytest -q --cov)
uv run ruff check .                        # 린트 (poetry: poetry run ruff check .)
uv run ruff format .                       # 포맷 (poetry: poetry run ruff format .)
uv run mypy .                              # 타입 검사 (poetry: poetry run mypy .)
```

## 디렉터리 레이아웃

```text
{{PROJECT_NAME}}/
├── src/
│   └── app/
│       ├── main.py        # FastAPI 앱 생성, lifespan, 라우터 등록
│       ├── api/           # 라우터(엔드포인트) + deps.py(Depends 조립)
│       ├── core/          # 설정·로깅·예외 등 횡단 관심사
│       ├── models/        # SQLAlchemy ORM / 도메인 모델
│       ├── schemas/       # Pydantic 요청/응답 스키마 (DTO)
│       ├── services/      # 비즈니스 로직
│       ├── repositories/  # 데이터 접근 (Protocol + 구현)
│       └── db/            # 세션·엔진·마이그레이션 연동
├── tests/             # unit / integration
└── docs/              # ISO 문서 + 규약 (.gitignore 대상)
```

- 상세 레이아웃(`src` 레이아웃 채택 사유 포함)은 `docs/CODING_CONVENTION.md`를 참조합니다.

## 핵심 규약 요약

상세는 `docs/CODING_CONVENTION.md`를 참조합니다.

- 모든 공개 함수/메서드에 타입 힌트 필수, `mypy --strict` 통과(누락·`Any` 남용 금지).
- 인터페이스는 소비자(service) 측에서 `typing.Protocol`로 좁게 정의하고 구현에 의존하지 않습니다.
- 계층 의존은 단방향(router → service → repository)이며, 결합은 `Depends` 기반 DI로 주입합니다.
- Pydantic 스키마는 요청/응답/도메인(ORM)을 분리하고, ORM 모델을 API 응답으로 직접 노출하지 않습니다.
- `async` 엔드포인트에서 동기 블로킹 I/O(동기 DB 드라이버, `requests`, `time.sleep`) 호출 금지.
- 도메인 예외 → HTTP 변환(`HTTPException`)은 API 계층에서만 수행합니다.

## MSA 구성 [선택]

본 템플릿은 단일 FastAPI 서비스를 전제로 하되, 마이크로서비스(MSA)로 확장할 수 있습니다. 채택 기준·경계(bounded context) 설계·통신·데이터 소유권·운영 등 심층 원칙은 `msa_guideline/MSA_ARCHITECTURE.md`에 위임하고, 여기서는 Python(FastAPI) 요점만 둡니다.

- 계층형(router → service → repository)은 **각 서비스 내부**의 구조로 그대로 유지합니다. MSA는 그 위에 서비스 분리·통신·데이터 소유권·운영 관심사를 더합니다.
- 서비스마다 독립 FastAPI 앱/패키지/레포로 구성하고, 서비스 간에는 구현을 import하지 않고 계약(API/이벤트 스키마)으로만 결합합니다.
- 서비스 간 동기 호출은 `httpx.AsyncClient`에 **timeout을 필수**로 설정합니다(async 규약 준수, `requests` 금지). 느슨한 결합·상태 전파가 중요하면 비동기 메시지(`{{BROKER}}`)를 선호합니다.
- 관측성은 OpenTelemetry로 trace/correlation ID를 서비스 경계 너머로 전파하고, 로그에 `trace_id`를 포함합니다.
- 각 서비스는 `/health`(liveness)·`/ready`(readiness)를 노출하고, `lifespan`으로 graceful startup/shutdown(진행 중 요청·메시지 처리 후 종료)을 구현합니다.
- 라이브러리·코드 규약은 `docs/CODING_CONVENTION.md`의 "MSA 확장" 섹션, 문서화는 `docs/ISO_DOCUMENTS_CONVENTION.md`의 "MSA(다중 서비스) 문서화" 섹션을 참조합니다.

## ISO 문서

- ISO 문서 규약은 `docs/ISO_DOCUMENTS_CONVENTION.md`를 참조합니다.
- feature/bugfix 등 변경 시 관련 요구사항·설계·API·추적성 문서를 갱신합니다.

## 하네스 활용

전역 하네스(`~/.claude/agents/`, `~/.claude/skills/` — 상세는 `global_guideline/HARNESS.md`)에서 언어 무관 항목을 사용합니다.

| 상황 | 사용 | 비고 |
|------|------|------|
| 코드 추가·수정 후 검증 | `/code-review` | 규약 판단 기준은 `docs/CODING_CONVENTION.md`. C++ 특화 체크리스트는 적용되지 않음 |
| 프로젝트 현황·개선 계획 | `/project-analysis` | 구조·중복·데드 코드·문서 정합성은 언어 무관 |
| 중복·구조 리뷰 | `structure-reviewer` | |
| 데드 코드·미구현 탐지 | `dead-code-hunter` | 동적 임포트·엔트리포인트(`pyproject.toml`)·DI(`Depends`) 경유 참조를 반드시 확인 후 판정 |
| 표준·외부 API 확인 | `code-researcher` | |
| ISO 문서 작성·갱신 | `iso-doc-writer` | |
| 검사 게이트 실행 | `python-check-verifier` | 러너(uv/poetry/.venv) 감지 → `ruff check` → `ruff format --check` → `mypy`(설정 시) → `pytest` 실행·에러 분류 |
| 보안 관점 리뷰 | `security-reviewer` | 규약 §보안 기본 근거. 시크릿·SQL 조립·`shell=True`·인가 누락·timeout 부재를 도달 경로 실측으로 지적 |
| 문서-코드 정합성 | `/doc-sync` | 갱신 판정 → `iso-doc-writer` → `doc-traceability-auditor` 독립 감사 |

- `/cpp-project-init`, `cpp-build-verifier`는 **C++ 전용**입니다. Python 게이트는 `python-check-verifier`가 실행하며, `/code-review` Phase 4에서 언어에 따라 자동 선택됩니다.

## 가드레일

- 완료 전 `uv run ruff check .`, `uv run mypy .`, `uv run pytest`가 모두 통과해야 합니다.
- 검증은 `/code-review`로 수행하고, 지침서 반영 후 다시 실행해 더블체크합니다.
- 임의 커밋/PR 생성 금지(사용자가 직접 수행).
- 추측 금지: 불확실하면 검색·확인 후 진행하고, 불명확한 지시는 되물어봅니다.
