#!/bin/sh
# 디렉터리 하나를 받아 **그 아래 모든 `.docx`** 를 Markdown 으로 바꾼다.
#
#     sh 08_output/convert_dir.sh <입력 디렉터리> [출력 디렉터리]
#
# 출력 디렉터리를 주지 않으면 `<입력>_md` 다.
#
# 문서마다 **자기 디렉터리**를 준다. 미디어 이름이 `media/img001.png` 로
# 문서마다 같아서 한곳에 모으면 서로 덮는다 (AGENTS.md §7 의 함정).
# 입력의 **하위 디렉터리 구조를 그대로** 옮기므로 같은 이름의 문서가 여러
# 폴더에 있어도 섞이지 않는다.
#
# 한 건이 실패해도 **멈추지 않는다.** 실패를 세어 마지막에 찍고, 하나라도
# 있으면 종료 코드 1 이다. 코퍼스에는 정상적으로 실패하는 문서가 있다
# (`alternate_document_path.docx` — `word/document.xml` 이 없다).
#
# `~$…` 는 Word 가 여는 중에 만드는 잠금 파일이라 건너뛴다.
#
# `-I` 를 쓰지 않는다 — 격리 모드는 `PYTHONPATH` 를 무시한다.
set -u

if [ $# -lt 1 ]; then
  echo "사용법: sh 08_output/convert_dir.sh <입력 디렉터리> [출력 디렉터리]" >&2
  exit 2
fi

# 상대 경로를 먼저 절대 경로로 바꾼다 — 아래에서 저장소 뿌리로 `cd` 한다
abspath() {
  case "$1" in
    /*) printf '%s\n' "$1" ;;
    *)  printf '%s\n' "$PWD/$1" ;;
  esac
}

SRC=$(abspath "${1%/}")
OUT=$(abspath "${2:-${1%/}_md}")
ROOT=$(cd "$(dirname "$0")/.." && pwd)

if [ ! -d "$SRC" ]; then
  echo "입력 디렉터리가 없다: $SRC" >&2
  exit 2
fi

cd "$ROOT" || exit 1
mkdir -p "$OUT" || exit 1

TMP=$(mktemp -d) || exit 1
trap 'rm -rf "$TMP"' EXIT

find "$SRC" -type f -name '*.docx' ! -name '~$*' | sort > "$TMP/list"

ok=0
bad=0
# **파이프가 아니라 파일에서 읽는다.** 파이프로 넘기면 `while` 이
# 서브셸에서 돌아 `ok`·`bad` 가 밖으로 나오지 않는다
while IFS= read -r f; do
  rel=${f#"$SRC"/}
  stem=${rel%.docx}
  name=$(basename "$stem")
  dir="$OUT/$stem"
  mkdir -p "$dir" || exit 1
  if PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=03_src \
     python3 -m word2md "$f" -o "$dir/$name.md" \
             --media "$dir/media" 2>"$TMP/err"; then
    lines=$(wc -l < "$dir/$name.md" | tr -d ' ')
    imgs=$(ls "$dir/media" 2>/dev/null | wc -l | tr -d ' ')
    printf '  %-50s %6s줄  이미지 %s개\n' "$stem" "$lines" "$imgs"
    ok=$((ok + 1))
  else
    printf '  %-50s **실패** %s\n' "$stem" "$(tail -n 1 "$TMP/err")"
    bad=$((bad + 1))
  fi
done < "$TMP/list"

printf '\n문서 %d개 — 성공 %d · 실패 %d\n' "$((ok + bad))" "$ok" "$bad"
printf '출력 %s\n' "$OUT"
[ "$bad" -eq 0 ] || exit 1
