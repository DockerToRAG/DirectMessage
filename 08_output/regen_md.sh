#!/bin/sh
# 전 문서를 Markdown 으로 변환한다. **검토용뿐이다** (D-23) — 어떤 검사도
# 이 산출물을 입력으로 쓰지 않는다. 검사기는 변환을 그 자리에서 돌린다.
# `04_check/output.py` 가 이 산출물이 지금 코드의 출력과 같은지 본다.
#
# 문서마다 **자기 디렉터리**를 준다. 미디어 이름이 `media/img001.png` 로
# 문서마다 같아서 한곳에 모으면 서로 덮는다 (AGENTS.md §7 의 그 함정이다).
#
# -I 를 쓰지 않는다 — 격리 모드는 PYTHONPATH 를 무시한다.
cd "$(dirname "$0")/.."
rm -rf 08_output/md
# **증인 디렉터리를 뺄 수 없다** — `04_check/output.py` 가 `00_test/**` 를
# 자동으로 찾으므로(D-25), 여기 빠진 문서는 그 검사에서 "없음" 이 된다.
# 실측으로 겪었다: 증인 8문서가 들어온 뒤 `output` 이 빨간불이 됐고
# `regen.sh`(20문서)와 이 스크립트(12문서)의 분모가 갈려 있었다
for f in 00_test/*.docx 00_test/Chart/*.docx 00_test/sample/*.docx \
         00_test/witness/*.docx; do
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
