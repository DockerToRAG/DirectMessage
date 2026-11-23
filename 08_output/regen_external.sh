#!/bin/sh
# 외부 테스트셋(05_external/data/)을 변환해 **문서마다 한 폴더**에 모은다.
# 원본 `.docx` 와 변환 결과 `.md` 와 `media/` 를 나란히 둔다 — 눈으로 대조
# 하려고 만든 것이다.
#
#     08_output/external/A_pandoc/<케이스>/{<케이스>.docx, .md, media/}
#     08_output/external/B_bizdocbench/<id>/...
#     08_output/external/C_docx-corpus/<유형>_<언어>_<해시12>/...
#
# **검토용뿐이다** (D-23). 어떤 검사도 이것을 입력으로 쓰지 않는다. 받은
# 문서와 그 변환 결과이므로 저장소에 두지 않는다 (`.gitignore`, D-26 과 같은
# 이유). 원본을 받는 명령은 `05_external/REPORT.md` §8 에 있다.
#
# -I 를 쓰지 않는다 — 격리 모드는 PYTHONPATH 를 무시한다.
cd "$(dirname "$0")/.."
OUT=08_output/external
rm -rf "$OUT"
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=03_src python3 08_output/external.py "$@"
