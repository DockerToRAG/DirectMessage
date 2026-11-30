#!/bin/sh
# 디렉터리 하나를 받아 그 아래 모든 `.docx` 를 Markdown 으로 바꾼다.
#
#     sh convert_dir.sh <입력 디렉터리> [출력 디렉터리]
#
# 출력 디렉터리를 주지 않으면 `<입력>_md` 다.
#
# 문서마다 자기 디렉터리를 준다 — 미디어 이름이 `media/img001.png` 로
# 문서마다 같아서 한곳에 모으면 서로 덮는다. 입력의 하위 디렉터리 구조를
# 그대로 옮기므로 같은 이름의 문서가 여러 폴더에 있어도 섞이지 않는다.
#
# 한 건이 실패해도 멈추지 않는다. 종료 코드 — 전부 성공 0 · 실패 있음 1 ·
# 입력 디렉터리 없음 2.
set -u

if [ $# -lt 1 ]; then
  echo "사용법: sh convert_dir.sh <입력 디렉터리> [출력 디렉터리]" >&2
  exit 2
fi

abspath() {
  case "$1" in
    /*) printf '%s\n' "$1" ;;
    *)  printf '%s\n' "$PWD/$1" ;;
  esac
}

SRC=$(abspath "${1%/}")
OUT=$(abspath "${2:-${1%/}_md}")
HERE=$(cd "$(dirname "$0")" && pwd)

if [ ! -d "$SRC" ]; then
  echo "입력 디렉터리가 없다: $SRC" >&2
  exit 2
fi

cd "$HERE" || exit 1
mkdir -p "$OUT" || exit 1

TMP=$(mktemp -d) || exit 1
trap 'rm -rf "$TMP"' EXIT

find "$SRC" -type f -name '*.docx' ! -name '~$*' | sort > "$TMP/list"

ok=0
bad=0
while IFS= read -r f; do
  rel=${f#"$SRC"/}
  stem=${rel%.docx}
  name=$(basename "$stem")
  dir="$OUT/$stem"
  mkdir -p "$dir" || exit 1
  if PYTHONDONTWRITEBYTECODE=1 python3 -m word2md "$f" \
       -o "$dir/$name.md" --media "$dir/media" 2>"$TMP/err"; then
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
