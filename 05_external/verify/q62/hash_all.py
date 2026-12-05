# -*- coding: utf-8 -*-
"""325경로 출력 해시. 첫 인자가 제품 경로(sys.path 에 넣을 곳)다."""

import hashlib
import io
import os
import sys

SRC = sys.argv[1]
OUT = sys.argv[2]
ROOT = "/Users/minssu_kim/Desktop/word2md"
sys.path.insert(0, SRC)

from word2md import emit, materialize, parse
from word2md.dla import pipeline, walk

rows = []
paths = [l.strip() for l
         in io.open(ROOT + "/05_external/results/Q22_paths.txt",
                    encoding="utf-8") if l.strip()]
for p in paths:
    try:
        doc = parse.parse(os.path.join(ROOT, p))
        lab = pipeline.run(doc)
        res = materialize.apply(lab.refined, lab.tables, walk.tables(doc),
                                pages=lab.pages1)
        text = emit.render(doc, lab, res).markdown
        digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    except Exception as exc:                      # 측정 도구다
        digest = "ERR:" + type(exc).__name__
    rows.append("%s  %s" % (digest, p))
io.open(OUT, "w", encoding="utf-8").write("\n".join(rows) + "\n")
print("경로 %d · 기록 %s" % (len(rows), OUT))
