# -*- coding: utf-8 -*-
"""docx-corpus 에서 **층화 표본**을 뽑는다. 유형 10종 × 언어 3종.

## 표준 라이브러리 제약을 벗어나는 **유일한** 자리

`AGENTS.md` §2 는 표준 라이브러리만 쓰라고 한다. 이 파일은 `fastparquet`
를 쓴다. 메타데이터가 SNAPPY 압축 parquet 이고 그 코덱은 표준 라이브러리에
없기 때문이다 (`compression.zstd` 는 3.14, `snappy` 는 아예 없다).

**범위를 못으로 박아 둔다** — 이 파일은 *어떤 문서를 받을지* 만 정한다.
변환기도, 검사기도, 채점기도 `fastparquet` 를 import 하지 않는다. 측정
경로는 전부 표준 라이브러리다.

## 결정성

씨앗을 고정하고(`SEED`), 칸마다 `id` 로 정렬한 뒤 `random.Random(SEED)`
로 뽑는다. 같은 메타데이터 파일이면 같은 표본이 나온다.

    python3 05_external/tools/sample_corpus.py
"""

from __future__ import annotations

import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
DATA = os.path.join(ROOT, "05_external", "data", "docx-corpus")

SEED = 20261118
LANGS = ("ko", "en", "ru")      # ru = en 다음으로 문서가 많은 언어.
                                # 키릴은 `Lu`/`Ll` 이라 `_mathy()` 를
                                # 한국어(`Lo`)와 다른 가지로 때린다
PER_CELL = 7                    # 10 유형 × 3 언어 × 7 = 210 ≈ 약 200


def main() -> int:
    import fastparquet                                   # noqa: PLC0415
    frame = fastparquet.ParquetFile(
        os.path.join(DATA, "metadata.parquet")).to_pandas(
            columns=["id", "type", "language", "word_count", "url",
                     "filename"])
    kinds = sorted(set(frame["type"]))
    rng = random.Random(SEED)
    picked = []
    print("%-16s %s" % ("유형", "  ".join("%-10s" % l for l in LANGS)))
    for kind in kinds:
        marks = []
        for lang in LANGS:
            cell = frame[(frame["type"] == kind) &
                         (frame["language"] == lang)]
            rows = sorted(cell.itertuples(index=False), key=lambda r: r.id)
            take = rows if len(rows) <= PER_CELL else rng.sample(rows,
                                                                 PER_CELL)
            take = sorted(take, key=lambda r: r.id)
            picked.extend(take)
            marks.append("%d/%d" % (len(take), len(rows)))
        print("%-16s %s" % (kind, "  ".join("%-10s" % m for m in marks)))

    picked.sort(key=lambda r: r.id)
    dest = os.path.join(DATA, "sample.txt")
    with open(dest, "w", encoding="utf-8") as out:
        out.write("# docx-corpus 층화 표본 · 씨앗 %d · 유형 10 × 언어 %s"
                  " × 칸당 %d\n" % (SEED, "/".join(LANGS), PER_CELL))
        out.write("# id\ttype\tlanguage\tword_count\turl\n")
        for row in picked:
            out.write("%s\t%s\t%s\t%d\t%s\n"
                      % (row.id, row.type, row.language, row.word_count,
                         row.url))
    print()
    print("표본 %d건 → %s" % (len(picked), os.path.relpath(dest, ROOT)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
