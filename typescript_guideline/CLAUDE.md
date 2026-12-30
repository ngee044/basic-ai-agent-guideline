# {{PROJECT_NAME}} — 프로젝트 지침

프로젝트의 공통 지침입니다. Codex·Claude는 같은 코드 규약과 검증 기준을 사용합니다.

## 먼저 확인할 자료

- 코드 규약: `docs/CODING_CONVENTION.md`
- ISO 문서·추적성: `docs/ISO_DOCUMENTS_CONVENTION.md`
- 프레임워크별 참고: `docs/references/typescript-frameworks.md`
- 실제 명령·버전: 루트/대상 서비스 `package.json`, lockfile, CI, 설치된 프레임워크 문서

문서 위치가 프로젝트에서 달라졌으면 실제 경로를 사용합니다. 기존 진입 지침·자동 생성 블록·문서 Git 추적 정책을 보존합니다. 하위 서비스 규약이 있으면 작업 서비스의 규약을 함께 읽습니다.

## 작성·검증

- 기존 모듈 경계와 명명·포맷·오류 규약을 따릅니다. 현재 코드의 런타임 계약을 추측으로 바꾸지 않습니다.
- 외부 입력·인증·데이터 소유권·직렬화는 경계에서 확인합니다. 관련 항목만 코드 규약과 프레임워크 참고 절을 적용합니다.
- 변경 서비스의 실제 typecheck/lint/build/test 명령을 실행합니다. 기존 통합/E2E는 프로젝트가 정한 격리 환경과 mock을 사용합니다.
- 실행한 명령·종료 코드·실패·SKIP·미실행 사유를 구분합니다. 환경이 없는 검사를 통과로 쓰지 않습니다.
- 코드 리뷰는 Codex `$code-review` / Claude `/code-review`, 검사 역할은 `typescript-check-verifier`를 사용합니다.
- 요구사항·인터페이스·검증 절차가 바뀌면 연결된 문서를 함께 갱신합니다. 임의 커밋·PR은 생성하지 않습니다.
