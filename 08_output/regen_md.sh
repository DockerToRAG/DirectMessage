#!/bin/sh
# 전 문서를 Markdown 으로 변환한다. 검토용이고 채점은 04_check 가 한다.
#
# 문서마다 **자기 디렉터리**를 준다. 미디어 이름이 `media/img001.png` 로
# 문서마다 같아서 한곳에 모으면 서로 덮는다 (AGENTS.md §7 의 그 함정이다).
#
# -I 를 쓰지 않는다 — 격리 모드는 PYTHONPATH 를 무시한다.
cd "$(dirname "$0")/.."
rm -rf 08_output/md
for f in 00_test/*.docx 00_test/Chart/*.docx 00_test/sample/*.docx; do
  [ -f "$f" ] || continue
  case "$(basename "$f")" in '~$'*) continue ;; esac
  b=$(basename "$f" .docx)
  mkdir -p "08_output/md/$b"
  PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=03_src python3 -m word2md "$f" \
    -o "08_output/md/$b/$b.md" --media "08_output/md/$b/media" || exit 1
  n=$(ls "08_output/md/$b/media" 2>/dev/null | wc -l | tr -d ' ')
  printf '  %-34s %4s줄  이미지 %s개\n' "$b" \
    "$(wc -l < "08_output/md/$b/$b.md" | tr -d ' ')" "$n"
done
printf '%s개 문서\n' "$(ls -d 08_output/md/*/ | wc -l | tr -d ' ')"
