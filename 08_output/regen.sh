#!/bin/sh
# 08_output/ 을 비우고 전부 다시 변환한다. 저장소 뿌리에서 실행한다.
set -eu
cd "$(dirname "$0")/.."

CASES="L1_naive_spec L1_spec02 L2_complex_spec L2_math_spec"

for case in $CASES; do
    rm -rf "08_output/$case"
    mkdir -p "08_output/$case"
    PYTHONPATH=03_src PYTHONDONTWRITEBYTECODE=1 python3 -m word2md \
        "00_test/$case.docx" \
        -o "08_output/$case/$case.md" \
        --media "08_output/$case/media"
    printf '  %-20s %4s 줄\n' "$case" "$(wc -l < "08_output/$case/$case.md" | tr -d ' ')"
done

rm -rf 08_output/sample
mkdir -p 08_output/sample
PYTHONPATH=03_src PYTHONDONTWRITEBYTECODE=1 python3 -m word2md \
    00_test/sample/sample.docx \
    -o 08_output/sample/sample.md \
    --media 08_output/sample/media
printf '  %-20s %4s 줄\n' sample "$(wc -l < 08_output/sample/sample.md | tr -d ' ')"
