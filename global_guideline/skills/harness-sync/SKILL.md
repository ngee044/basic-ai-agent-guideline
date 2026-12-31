---
name: harness-sync
description: 공통 하네스 원본에서 Codex와 Claude의 전역 지침·역할·스킬을 생성하고 비교·백업·배포·검증한다. 하네스 수정 또는 양쪽 설치본 정합성 확인 시 사용한다.
user-invocable: true
---

# Codex·Claude 공통 하네스 동기화

관리 원본은 사용자 지정 저장소, 현재 Workspace의 `global_guideline/`, 설치할 때 기록된 위치(`~/.claude/harness-manifest.json`의 `source`) 순으로 찾습니다. 전역 정책·에이전트·스킬은 한 원본에서 관리하고 `scripts/sync_harness.py`로 양쪽 설치본을 생성합니다. 원본이 없으면 위치를 확인하며 설치본을 임의의 새 원본으로 삼지 않습니다.

## 1. 비교와 범위 확인

원본의 `CLAUDE.md`, `HARNESS.md`, `agents/`, `skills/`와 기존 미커밋 변경을 확인합니다. 설치본의 목록과 아래 기본 비교 결과를 검토합니다.

```bash
# 설치할 때 기록된 원본. 앞 순위의 원본이 있으면 SOURCE에 그 global_guideline 경로를 넣음
SOURCE=$(python3 -c 'import json, pathlib; print(json.loads((pathlib.Path.home() / ".claude/harness-manifest.json").read_text(encoding="utf-8"))["source"])')
python3 "$SOURCE/scripts/sync_harness.py"
```

기본 실행은 파일을 쓰지 않으며 차이가 있으면 종료 코드 1, 없으면 0입니다. 격리 검증 대상은 `--home /임시/홈`으로 지정합니다.

- Claude는 원본 Markdown을 사용합니다. Codex는 호출·실행 경로·도구 표현을 변환하고 역할을 TOML로 생성합니다. 스킬의 템플릿·참고자료·스크립트 바이트는 보존합니다.
- 기존 배포 manifest의 SHA-256과 설치 파일을 대조합니다. mtime으로 수정 주체를 추정하지 않습니다. 로컬 변경·관리 이력이 없는 기존 파일은 충돌로 보고합니다.
- 설치 범위는 `--profile`로 정하고 manifest에 기록합니다. 지정하지 않으면 지난번 범위를 그대로 씁니다. `full`은 전체, `skills`는 전역 지침(`CLAUDE.md`·`AGENTS.md`)을 뺀 전체, `sdd`는 SDD에 필요한 스킬 3개·역할 11개·`HARNESS.md`입니다. 범위를 바꾸는 것은 사용자가 요청할 때만 하며, 좁히면 범위 밖에 이미 설치된 파일은 남지만 더 이상 갱신하지 않습니다.
- 설치본에만 있는 추가 파일은 유지합니다. 파일 삭제·원본으로 회수는 별도 요청 범위에서 판단합니다. 설정·인증·세션 이력·제품 기본/플러그인 스킬은 대상이 아닙니다.
- 프로젝트 지침 갱신 시 해당 `AGENTS.md`/`CLAUDE.md`의 공통 정본·규약·완료 게이트를 함께 확인합니다. fallback이 두 파일을 자동 병합한다고 가정하지 않습니다.

## 2. 백업과 반영

```bash
python3 "$SOURCE/scripts/sync_harness.py" --apply      # SOURCE는 1절에서 확인한 경로
```

충돌은 전체 쓰기 전에 확인합니다. 검토된 로컬 변경의 덮어쓰기가 현재 사용자 요청에 포함되면 `--accept-existing`을 추가할 수 있습니다. 미검토 변경에는 사용하지 않습니다. 사용자가 직접 쓴 전역 지침이 충돌하면 덮어쓰지 말고 `--profile skills`를 제안합니다. 기존 사용자 승인이 유효하면 다시 승인받지 않습니다.

변경 파일과 기존 manifest는 대상 홈의 `.codex/backups/harness-sync-<timestamp>/`에 백업됩니다. 백업 경로를 최종 보고합니다. 양쪽 `harness-manifest.json`에는 다음 배포 비교용 내용 해시를 기록합니다. 실행 실패 시 부분 반영 가능성을 확인하고 백업을 기준으로 조치합니다.

## 3. 검증

1. 기본 비교를 다시 실행하여 변경 0을 확인합니다. 역할 TOML 파싱, 이름/description/본문, 스킬 frontmatter, 참고파일·실행 권한·셸 문법을 확인합니다.
2. `HARNESS.md`·전역 지침·원본 `README.md`의 실제 스킬/역할 개수와 지원 언어를 대조합니다. Codex는 `user-invocable`를 제외하고 Claude 모델명을 임의 변환하지 않습니다.
3. 원본에서 테스트할 때 Python 3.11 이상으로 `python3 -m unittest discover -s global_guideline/scripts -p 'test_*.py'`를 실행합니다. 설치·재실행·로컬 충돌 보존·백업·부속 파일 보존을 격리 홈에서 검증합니다.
4. 새 Codex/Claude 세션에서 전역 지침과 스킬·역할 인식을 확인합니다. 현재 환경이 `~/.codex/skills/`를 인식하면 유지합니다. 다른 탐색 경로가 필요한 환경은 실제 목록 확인 후 연결하며 기존 파일을 덮어쓰지 않습니다.
5. 실제 도구·파일 권한과 모델·플러그인은 제품별 설정입니다. 역할의 수정 금지를 별도의 읽기 전용 샌드박스로 설명하지 않습니다.

## 보고

원본·배포 대상, 변경 파일/스킬/역할 수, 백업, 충돌 처리, 정적 검사와 새 세션 확인 결과를 구분해 보고합니다. 실행하지 못한 검사는 미검증으로 남깁니다. 커밋·PR·푸시는 사용자 요청 없이 수행하지 않습니다.
