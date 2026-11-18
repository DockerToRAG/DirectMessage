# -*- coding: utf-8 -*-
"""전사에서 빠진 글자가 **어느 OOXML 원소 안**에 있었는지 센다.

`04_check/roundtrip.py` 는 개수만 알려 준다. 원인을 묶으려면 자리가 필요하다.
원문의 `w:t` 를 하나씩 보고, 그 글자가 IR₀ 텍스트에 없으면 그 `w:t` 의
**조상 사슬**에서 표준 흐름이 아닌 원소를 범인으로 적는다.
"""

from __future__ import annotations

import collections
import os
import sys
import zipfile
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import parse                                   # noqa: E402
from word2md.dla import walk                                # noqa: E402

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
ORDINARY = {"document", "body", "p", "r", "t", "tbl", "tr", "tc", "hyperlink",
            "sdt", "sdtContent", "txbxContent", "footnotes", "endnotes",
            "comments", "footnote", "endnote", "comment", "hdr", "ftr"}


def ir0_text(doc) -> str:
    """IR₀ 의 글자. `04_check/invariants.py:_ir0_text` 와 **같은 함수**를 쓴다."""
    return "".join(site.text for site in
                   (walk.paragraphs(doc) + walk.parts(doc)))


def blame(src: str):
    doc = parse.parse(src)
    have = ir0_text(doc)
    counts = collections.Counter()
    with zipfile.ZipFile(src) as z:
        names = [n for n in z.namelist()
                 if n.startswith("word/") and n.endswith(".xml")]
        for name in sorted(names):
            try:
                root = ET.fromstring(z.read(name))
            except ET.ParseError:
                continue
            parents = {c: p for p in root.iter() for c in p}
            for node in root.iter(W + "t"):
                text = node.text or ""
                if not text.strip() or text in have:
                    continue
                chain, cur = [], node
                while cur in parents:
                    cur = parents[cur]
                    tag = cur.tag.rsplit("}", 1)[-1]
                    if tag not in ORDINARY:
                        chain.append(tag)
                counts[" < ".join(chain[:3]) or "(평범한 사슬)"] += len(text)
    return counts


def main(argv) -> int:
    for src in argv:
        counts = blame(src)
        print("%-44s %s" % (os.path.basename(src)[:44],
                            dict(counts.most_common(4)) or "빠진 글자 없음"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
