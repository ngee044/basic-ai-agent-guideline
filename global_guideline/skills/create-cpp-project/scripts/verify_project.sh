#!/bin/bash

# create-cpp-project 가 생성한 프로젝트의 정적 정합성 검사.
# 빌드 전에 실행해 치환 누락·규약 위반·문법 오류를 잡는다.
#
# Usage:  bash verify_project.sh [프로젝트 루트]   (기본값: 현재 디렉터리)
#
# set -e 를 쓰지 않는다. 모든 검사를 끝까지 돌려 한 번에 보고해야 한다.

set -uo pipefail

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m'

ROOT="${1:-$PWD}"
cd "$ROOT" || { echo "cannot cd into $ROOT" >&2; exit 2; }

PASS=0
FAIL=0
SKIP=0

ok()   { PASS=$((PASS + 1)); echo -e "${GREEN}[PASS]${NC} $1"; }
bad()  { FAIL=$((FAIL + 1)); echo -e "${RED}[FAIL]${NC} $1"; }
skip() { SKIP=$((SKIP + 1)); echo -e "${YELLOW}[SKIP]${NC} $1 — $2"; }

echo -e "${CYAN}verify_project.sh — $ROOT${NC}"
echo ""

# 검사 대상 파일 목록. .CppToolkit 과 build 산출물은 제외한다.
project_files() {
    find . \
        -path ./.git -prune -o \
        -path ./build -prune -o \
        -path './build-*' -prune -o \
        -path ./.CppToolkit -prune -o \
        -path ./vcpkg_installed -prune -o \
        -type f -print
}

# --- 1. 잔존 치환 토큰 --------------------------------------------------------
# GitHub Actions 식 `${{ ... }}` 는 토큰이 아니므로 제외한다.
leftover=$(project_files | while read -r f; do
    case "$f" in (*.png|*.jpg|*.ico|*.pdf) continue ;; esac
    if grep -oE '\{\{[A-Z_]+\}\}' "$f" 2>/dev/null | grep -q .; then
        matches=$(grep -onE '(\$\{\{|\{\{)[A-Za-z_. ]+\}\}' "$f" 2>/dev/null | grep -v '\$\{\{' || true)
        [ -n "$matches" ] && echo "$f: $matches"
    fi
done)
if [ -z "$leftover" ]; then
    ok "치환 토큰 잔존 없음"
else
    bad "치환되지 않은 토큰이 남아 있습니다:"
    echo "$leftover" | sed 's/^/       /'
fi

# --- 2. .clang-format 유효성 --------------------------------------------------
if [ ! -f .clang-format ]; then
    bad ".clang-format 이 없습니다"
elif ! command -v clang-format >/dev/null 2>&1; then
    skip ".clang-format 유효성" "clang-format 미설치"
else
    if printf 'int main(){}\n' | clang-format --style=file:.clang-format >/dev/null 2>&1; then
        ok ".clang-format 유효 (clang-format $(clang-format --version | awk '{print $NF}'))"
    else
        bad ".clang-format 을 clang-format 이 거부합니다 (Standard: c++23 이면 Latest 로 바꾸십시오)"
        printf 'int main(){}\n' | clang-format --style=file:.clang-format 2>&1 | sed 's/^/       /'
    fi
    if grep -q '^Standard:[[:space:]]*c++' .clang-format 2>/dev/null; then
        bad ".clang-format 의 Standard 가 c++NN 입니다. Latest 를 쓰십시오 (설정 전체가 무시됩니다)"
    fi
fi

# --- 3. file(GLOB) 사용 -------------------------------------------------------
globs=$(grep -rn --include=CMakeLists.txt -E 'file[[:space:]]*\([[:space:]]*GLOB' . 2>/dev/null | grep -v '/\.CppToolkit/' || true)
if [ -z "$globs" ]; then
    ok "file(GLOB) 사용 없음"
else
    bad "file(GLOB) 은 금지입니다 (소스는 명시 나열):"
    echo "$globs" | sed 's/^/       /'
fi

# --- 4. CMake 들여쓰기 (탭) ---------------------------------------------------
space_indent=$(find . -name CMakeLists.txt -not -path './.CppToolkit/*' -not -path './build/*' -not -path './build-*/*' -exec grep -l '^ ' {} + 2>/dev/null || true)
if [ -z "$space_indent" ]; then
    ok "CMakeLists.txt 들여쓰기 탭 통일"
else
    bad "CMakeLists.txt 에 스페이스 들여쓰기가 섞여 있습니다 (탭으로 통일):"
    echo "$space_indent" | sed 's/^/       /'
fi

# --- 5. add_subdirectory 대상 실재 --------------------------------------------
missing_subdir=""
while IFS= read -r line; do
    file="${line%%:*}"
    rest="${line#*:}"
    dir=$(printf '%s' "$rest" | sed -nE 's/.*add_subdirectory[[:space:]]*\([[:space:]]*"?([^")[:space:]]+)"?.*/\1/p')
    [ -z "$dir" ] && continue
    base=$(dirname "$file")
    [ -d "$base/$dir" ] || missing_subdir="${missing_subdir}${file}: $dir\n"
done < <(grep -rn --include=CMakeLists.txt -E '^[[:space:]]*add_subdirectory' . 2>/dev/null | grep -v '/\.CppToolkit/' || true)
if [ -z "$missing_subdir" ]; then
    ok "add_subdirectory 대상 디렉터리 전부 실재"
else
    bad "존재하지 않는 디렉터리를 add_subdirectory 합니다:"
    printf '%b' "$missing_subdir" | sed 's/^/       /'
fi

# --- 6. CMake 소스 목록 파일 실재 ---------------------------------------------
missing_src=""
while IFS= read -r cml; do
    dir=$(dirname "$cml")
    # set(HEADER_FILES ...) / set(SOURCE_FILES ...) / set(LIB_SOURCE_FILES ...) / set(TEST_SOURCES ...) 블록의 항목
    entries=$(awk '/^[[:space:]]*set\((HEADER_FILES|SOURCE_FILES|LIB_SOURCE_FILES|TEST_SOURCES)[[:space:]]*$/{f=1;next} f&&/^[[:space:]]*\)/{f=0} f{print}' "$cml" 2>/dev/null \
        | tr -d '\t' | sed 's/^ *//; s/ *$//' | grep -v '^$' || true)
    for src in $entries; do
        case "$src" in \$*|\#*) continue ;; esac
        [ -f "$dir/$src" ] || missing_src="${missing_src}${cml}: ${src}\n"
    done
done < <(find . -name CMakeLists.txt -not -path './.CppToolkit/*' -not -path './build/*' -not -path './build-*/*' 2>/dev/null)
if [ -z "$missing_src" ]; then
    ok "CMake 소스 목록의 파일 전부 실재"
else
    bad "CMakeLists.txt 가 없는 파일을 등록합니다:"
    echo "$missing_src" | sed 's/^/       /'
fi

# --- 7. 셸 스크립트 문법 ------------------------------------------------------
sh_bad=""
for s in ./build.sh ./test.sh $(find . -name '*.sh' -not -path './.CppToolkit/*' -not -path './build/*' 2>/dev/null); do
    [ -f "$s" ] || continue
    bash -n "$s" 2>/dev/null || sh_bad="${sh_bad}${s}\n"
done
if [ -z "$sh_bad" ]; then
    ok "셸 스크립트 문법 정상"
else
    bad "셸 문법 오류:"
    printf '%b' "$sh_bad" | sed 's/^/       /'
fi

# --- 8. 실행 권한 -------------------------------------------------------------
noexec=""
for s in ./build.sh ./test.sh; do
    [ -f "$s" ] || continue
    [ -x "$s" ] || noexec="${noexec}${s}\n"
done
if [ -z "$noexec" ]; then
    ok "루트 스크립트 실행 권한 있음"
else
    bad "실행 권한이 없습니다 (chmod +x):"
    printf '%b' "$noexec" | sed 's/^/       /'
fi

# --- 9. JSON 유효성 -----------------------------------------------------------
json_bad=""
for j in ./vcpkg.json ./CMakePresets.json $(find . -maxdepth 3 -name '*.json' -not -path './.CppToolkit/*' -not -path './build/*' -not -path './.git/*' 2>/dev/null); do
    [ -f "$j" ] || continue
    if command -v python3 >/dev/null 2>&1; then
        python3 -c "import json,sys; json.load(open(sys.argv[1]))" "$j" 2>/dev/null || json_bad="${json_bad}${j}\n"
    fi
done
if ! command -v python3 >/dev/null 2>&1; then
    skip "JSON 유효성" "python3 미설치"
elif [ -z "$json_bad" ]; then
    ok "JSON 파일 유효"
else
    bad "JSON 파싱 실패:"
    printf '%b' "$json_bad" | sed 's/^/       /'
fi

# --- 10. .gitignore 필수 항목 -------------------------------------------------
if [ ! -f .gitignore ]; then
    bad ".gitignore 가 없습니다"
else
    miss=""
    for pat in 'build/' 'vcpkg_installed/' 'docs/' 'CLAUDE.md'; do
        grep -qxF "$pat" .gitignore || miss="${miss}${pat} "
    done
    if [ -z "$miss" ]; then
        ok ".gitignore 필수 항목 포함 (build/ vcpkg_installed/ docs/ CLAUDE.md)"
    else
        bad ".gitignore 누락 항목: $miss"
    fi
fi

# --- 11. Tests 디렉터리와 등록 정합성 -----------------------------------------
if [ ! -d Tests ]; then
    skip "Tests 등록 정합성" "Tests/ 디렉터리 없음"
elif [ ! -f Tests/CMakeLists.txt ]; then
    bad "Tests/ 가 있는데 Tests/CMakeLists.txt 가 없습니다"
else
    unreg=""
    for t in Tests/*.cpp; do
        [ -f "$t" ] || continue
        base=$(basename "$t")
        grep -q "$base" Tests/CMakeLists.txt || unreg="${unreg}${base} "
    done
    if [ -z "$unreg" ]; then
        ok "Tests/*.cpp 전부 CMake 에 등록됨"
    else
        bad "Tests/CMakeLists.txt 에 등록되지 않은 테스트 소스: $unreg"
    fi
fi

# --- 12. macOS overlay triplet ------------------------------------------------
if [ "$(uname -s)" = "Darwin" ]; then
    if [ -f custom-triplets/arm64-osx.cmake ]; then
        if grep -q 'ENV{SDKROOT}' custom-triplets/arm64-osx.cmake; then
            ok "custom-triplets/arm64-osx.cmake 존재 + SDKROOT 릴레이 있음"
        else
            bad "custom-triplets/arm64-osx.cmake 에 SDKROOT 릴레이가 없습니다 (포트 소스 빌드가 다른 SDK를 씁니다)"
        fi
    else
        bad "macOS 인데 custom-triplets/arm64-osx.cmake 가 없습니다"
    fi
else
    skip "overlay triplet" "macOS 아님"
fi

echo ""
echo -e "  통과: ${GREEN}${PASS}${NC}   실패: ${RED}${FAIL}${NC}   건너뜀: ${YELLOW}${SKIP}${NC}"
echo ""

[ "$FAIL" -gt 0 ] && exit 1
exit 0
