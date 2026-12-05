# -*- coding: utf-8 -*-
"""Word 평문 정답과 번호 글자를 대조한다 — `q58_oracle.py` 를 쓰지 않는 독립 구현.

    python3 -I v62_oracle.py <제품경로> <문서.docx> <정답.txt>

꼬리는 IR₀ 문단 글자에서 가져오고, 정답 줄 가운데 그 꼬리로 끝나는 줄의
앞부분을 Word 의 번호 글자로 읽는다. 세 갈래(0번·1번·2번 이상)를 함께 찍는다.
"""

import collections
import io
import re
import sys

SRC, DOCX, TRUTH = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, SRC)

from word2md import parse
from word2md.dla import pipeline, walk

_SPACE = re.compile(r"[\s​ ]+")


def flat(text):
    return _SPACE.sub(" ", text or "").strip()


raw = io.open(TRUTH, "rb").read()
for enc in ("utf-8-sig", "utf-8", "mac_roman", "cp1252"):
    try:
        data = raw.decode(enc)
        break
    except UnicodeDecodeError:
        continue
lines = [flat(one) for one in re.split(r"[\r\n]+", data)]
lines = [one for one in lines if one]

doc = parse.parse(DOCX)
labels = pipeline.run(doc)
body = {}
for site in walk.paragraphs(doc) + walk.parts(doc):
    body[site.path] = site.para.text or ""

seat = collections.Counter()
hit = miss = none = 0
bad = []
for one in labels.numbers:
    if not one.text or one.fmt == "bullet":
        continue
    tail = flat(body.get(one.path, ""))
    if not tail:
        seat[0] += 1
        none += 1
        continue
    heads = [line[:-len(tail)].strip() for line in lines
             if line.endswith(tail) and line != tail]
    exact = [line for line in lines if line == tail]
    count = len(heads) + len(exact)
    seat[0 if count == 0 else (1 if count == 1 else 2)] += 1
    if count == 0:
        none += 1
    elif any(head == one.text for head in heads):
        hit += 1
    else:
        miss += 1
        bad.append((one.path, one.text, heads[:2], tail[:40]))

print("정답 인코딩 %s · 정답 줄 %d" % (enc, len(lines)))
print("라벨(글자 있고 글머리표 아님) %d" % (hit + miss + none))
print("세 갈래 — 0번 %d · 1번 %d · 2번 이상 %d" % (seat[0], seat[1], seat[2]))
print("대조한 문단 %d · 일치 %d · 다름 %d · 대조 못 함 %d"
      % (hit + miss, hit, miss, none))
for row in bad:
    print("  다름 %s 우리=%r Word=%r 꼬리=%r" % row)
