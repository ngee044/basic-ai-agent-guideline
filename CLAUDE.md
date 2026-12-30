# CLAUDE.md

이 저장소는 언어별 개발 가이드라인 "템플릿 모음"이며, 함께 사용하는 **Codex·Claude 공통 하네스**(`~/.codex/`, `~/.claude/`에 배치하는 에이전트·스킬)도 포함합니다. 특정 프로젝트에 종속되지 않는 범용 가이드라인/코드 규약/ISO 문서 규약과 그것을 수행하는 절차를 담고 있으며, 실제 프로젝트(또는 사용자 홈)에 복사·수정해 사용합니다.

## 이 저장소를 다룰 때의 지침

- 사용자가 새 프로젝트 가이드라인을 요청하면, 대상 언어 디렉터리(`golang_guideline/`, `python_guideline/`, `cpp_guideline/`, `typescript_guideline/`)를 기준으로 복사·수정해 제공합니다.
- 각 언어 디렉터리는 `CLAUDE.md`, `CODING_CONVENTION.md`, `ISO_DOCUMENTS_CONVENTION.md` 세 파일로 구성됩니다. 새 언어 가이드라인을 추가할 때도 이 레이아웃을 그대로 따릅니다.
- 문서 본문은 한국어로 작성하되, 기술 용어·라이브러리명·코드 식별자·CLI 명령어는 원문(영어) 그대로 유지합니다.
- 프로젝트별로 채워야 하는 값은 `{{PLACEHOLDER}}` 형식으로 표기합니다(예: `{{PROJECT_NAME}}`, `{{MODULE_PATH}}`, `{{DB}}`).
- 코드 예시는 해당 언어로 실제 동작하고 관용적(idiomatic)이어야 하며, 확실하지 않은 API/문법은 넣지 않습니다.
- 사용자가 MSA(마이크로서비스) 지침을 요청하면, `msa_guideline/`(언어 독립적인 공용 MSA 템플릿: `CLAUDE.md`, `MSA_ARCHITECTURE.md`, `ISO_MSA_CONVENTION.md`)을 기준으로 각 서비스가 사용하는 언어 guideline(`golang_guideline/`, `python_guideline/`, `cpp_guideline/`, `typescript_guideline/`)과 함께 제공합니다. 언어별 문서는 심층 원칙을 반복하지 않고 `msa_guideline/MSA_ARCHITECTURE.md`를 참조하도록 위임합니다.

## 하네스(`global_guideline/agents/`, `global_guideline/skills/`)를 다룰 때

`global_guideline/`은 문서 템플릿이 아니라 **사용자 홈에 배포하는 공통 원본**이며 `scripts/sync_harness.py`가 Claude Markdown과 Codex TOML·스킬을 생성합니다. 프로젝트 루트로 복사하는 다른 디렉터리와 배포 대상이 다릅니다.

- 하네스는 `{{PLACEHOLDER}}`를 쓰지 않습니다. 복사 즉시 동작해야 하므로 실제 값·실제 명령을 적습니다(프로젝트 생성 스킬의 파일 템플릿만 예외로 `{{PROJECT_NAME}}` 등 치환 토큰을 사용).
- 레이아웃과 frontmatter 규약은 `global_guideline/HARNESS.md` §5를 따릅니다. 에이전트 파일명 = `name`, 스킬 디렉터리명 = `name`.
- **리뷰·조사·검증 계열 에이전트에는 `tools`에서 Edit/Write를 제외합니다.** 수정 판정 권한을 main session에만 두는 것이 이 하네스의 설계 전제입니다.
- 하네스를 수정하면 `HARNESS.md`의 표(스킬·에이전트 목록, 언어별 적용 범위, 검증/제약)를 함께 갱신합니다. 스킬을 추가·삭제했다면 `README.md`의 링크·표도 갱신합니다.
- 하네스 동작 방식이 전역 지침의 절차(분석 → `/project-analysis`, 검증 → `/code-review`)와 어긋나면 `global_guideline/CLAUDE.md`도 함께 맞춥니다.
- 검증되지 않은 항목을 "검증됨"으로 적지 않습니다. `HARNESS.md` §6에 검증 환경과 미검증 항목을 구분해 남깁니다.

## 전역 원칙(global_guideline/CLAUDE.md 준수)

`global_guideline/CLAUDE.md`의 전역 원칙을 따릅니다.

- 한국어·존댓말로 답변/작성하고, 불필요한 서론/요약은 생략합니다.
- 임의로 커밋/PR을 생성하지 않습니다(사용자가 직접 수행). 단, 사용자 요청에 따른 행동은 유효합니다.
- 모든 프로젝트 분석은 ISO 기반 문서로 작성하고, 적합성·추적성을 확보합니다. 문서는 기본적으로 프로젝트 `docs/`에 저장하며 사용자의 지정 산출 경로를 우선합니다.
- 주석은 WHY가 비자명할 때만 작성합니다.
- 추측하지 않습니다. 모르면 검색·확인 후 답변하며, 지시가 불명확하면 되물어봅니다.
- 컴파일/타입체크가 가능한 언어는 반드시 빌드·검사하여 에러 0을 확인합니다.
