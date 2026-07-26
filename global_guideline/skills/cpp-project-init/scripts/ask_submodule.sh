#!/bin/bash
#
# 60초 타임아웃 예/아니오 질문 (macOS 전용, osascript).
# 무응답·타임아웃·취소·비GUI 환경에서는 모두 기본값 "yes" 를 반환한다.
#
# Usage:
#   ask_submodule.sh ["질문 문구"] [타임아웃초]
#
# Output: yes | no   (표준 출력 한 줄)
#
set -uo pipefail

PROMPT="${1:-CppToolkit을 git submodule로 포함하시겠습니까? (무응답 시 포함)}"
TIMEOUT="${2:-60}"

if [ "$(uname -s)" != "Darwin" ] || ! command -v osascript >/dev/null 2>&1; then
	echo yes
	exit 0
fi

answer="$(osascript <<EOF 2>/dev/null
try
	set d to display dialog "${PROMPT}" buttons {"미포함", "포함"} default button "포함" giving up after ${TIMEOUT}
	if gave up of d then
		return "timeout"
	else
		return button returned of d
	end if
on error
	return "timeout"
end try
EOF
)"

case "$answer" in
	"미포함") echo no ;;
	*) echo yes ;;
esac
