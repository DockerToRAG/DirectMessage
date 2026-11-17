# -*- coding: utf-8 -*-
"""IR0 이 원문을 잃지 않는지 확인한다.

단위 테스트가 아니라 **왕복 검사**다. 파서는 전사만 하므로, 원문에 있는
글자·그림·수식·속성이 IR0 에도 그대로 있어야 한다. 하나라도 줄면 전사가
아니라 해석을 한 것이다.
"""

from __future__ import annotations

import collections
import glob
import os
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import ir0, parse          # noqa: E402

W = parse.W
M = parse.M
A = parse.A
C = parse.C

def _docs():
    """`00_test/` 전체에서 **자동으로** 찾는다. 다른 검사기와 같은 규칙이다.

    **손으로 적는 목록이었다.** 그 목록은 사람이 기억해야만 자라고, 기억하지
    못하면 **새 문서의 전사 손실을 아무도 보지 않는다.**

    그 위험이 실측으로 드러난 적이 있다 — 차트 픽스처를 목록에 넣지 않았을
    때 **27 개 차트가 빈 `Drawing` 이 돼도 `Drawing` 개수는 맞아서** 이 검사가
    통과했다. 그때는 목록에 더해 막았지만, 막은 것은 그 문서 하나였고 다음
    문서는 다시 기억에 달려 있었다.

    **자동 발견이 그 기억을 대신한다.** 투입 절차에서 사람이 할 일이 하나
    줄고, 줄어든 그 자리가 빠질 수 있는 자리였다.
    """
    found = glob.glob(os.path.join(ROOT, "00_test", "**", "*.docx"),
                      recursive=True)
    return sorted(p for p in found
                  if not os.path.basename(p).startswith("~$"))


def walk(blocks):
    for block in blocks:
        yield block
        if isinstance(block, ir0.Table):
            for row in block.rows:
                for cell in row.cells:
                    yield from walk(cell.blocks)
        elif isinstance(block, ir0.Sdt):
            yield from walk(block.blocks)


def inlines(para):
    """인라인을 평평하게. **`Sdt` 와 `Hyperlink` 안쪽도 센다.**

    둘 다 인라인을 품는 컨테이너다. 안쪽을 세지 않으면 손실이 없는데도
    손실로 보인다 — 실제로 한 번 그렇게 읽었다.
    """
    for item in para.inlines:
        yield item
        if isinstance(item, ir0.Hyperlink):
            yield from item.children
        elif isinstance(item, ir0.Sdt):
            for block in walk(item.blocks):
                if isinstance(block, ir0.Paragraph):
                    yield from inlines(block)


def tally_blocks(blocks):
    return collections.Counter()


def tally(doc):
    out = collections.Counter()
    for part in (doc.body,) + tuple(p.blocks for p in doc.parts):
        for block in walk(part):
            if isinstance(block, ir0.Paragraph):
                out["문단"] += 1
                for item in inlines(block):
                    out[type(item).__name__] += 1
                    if isinstance(item, ir0.Sdt):
                        out["Sdt"] += 0   # 위 줄이 이미 셌다
                    if isinstance(item, ir0.Run):
                        out["글자"] += len(item.text.replace("\t", ""))
                    if isinstance(item, ir0.Chart):
                        # 차트 개수만 세면 **빈 차트가 통과한다.** 계열과 점을
                        # 함께 세야 캐시를 흘렸는지 보인다.
                        out["계열"] += len(item.series)
                        for ser in item.series:
                            for cache in (ser.cat, ser.val, ser.x, ser.y,
                                          ser.size):
                                for level in cache.levels:
                                    out["차트점"] += len(level)
                out["속성"] += len(block.props)
            elif isinstance(block, ir0.Table):
                out["표"] += 1
                out["속성"] += len(block.props)
                for row in block.rows:
                    out["속성"] += len(row.props)
                    out["Sdt"] += len(row.binding)
                    for cell in row.cells:
                        out["셀"] += 1
                        out["Sdt"] += len(cell.binding)
                        out["속성"] += len(cell.props)
            elif isinstance(block, ir0.Sdt):
                out["Sdt"] += 1
                out.update(tally_blocks(block.blocks))
    return out


def source(path):
    out = collections.Counter()
    with zipfile.ZipFile(path) as z:
        # 파트를 관계로 찾는다 — 이름 정규식은 없앴다 (RQ 1-1).
        wanted = {p.name for p in parse.parse(path).parts}
        names = [n for n in z.namelist()
                 if n == "word/document.xml" or n in wanted]
        for name in names:
            root = ET.fromstring(z.read(name))
            body = root.find(W + "body") if name.endswith("document.xml") else root
            if body is None:
                continue
            out["문단"] += len(list(body.iter(W + "p")))
            out["표"] += len(list(body.iter(W + "tbl")))
            out["셀"] += len(list(body.iter(W + "tc")))
            # 차트도 `w:drawing` 안에 있다. 가르지 않으면 `Chart` 가 늘고
            # `Drawing` 이 줄어 **양쪽이 동시에 틀린다.**
            for node in body.iter(W + "drawing"):
                out["Chart" if node.find(".//" + C + "chart") is not None
                    else "Drawing"] += 1
            # `oMath` 가 `oMathPara` 안에 중첩된다. 둘 다 세면 두 번 센다.
            para = list(body.iter(M + "oMathPara"))
            nested = sum(len(list(x.iter(M + "oMath"))) for x in para)
            out["Math"] += (len(para) + len(list(body.iter(M + "oMath")))
                            - nested)
            out["Hyperlink"] += len(list(body.iter(W + "hyperlink")))
            out["Sdt"] += len(list(body.iter(W + "sdt")))
            for t in body.iter(W + "t"):
                out["글자"] += len(t.text or "")

        for name in sorted(z.namelist()):
            if not (name.startswith("word/charts/chart")
                    and name.endswith(".xml")):
                continue
            root = ET.fromstring(z.read(name))
            out["계열"] += len(list(root.iter(C + "ser")))
            # `c:pt` 는 캐시 안에만 있다. 계열 이름(`c:tx`)의 점은 빼야
            # IR0 쪽과 분모가 같다 — IR0 는 이름을 문자열로 꺼내 담는다.
            for ser in root.iter(C + "ser"):
                name_pts = 0
                tx = ser.find(C + "tx")
                if tx is not None:
                    name_pts = len(list(tx.iter(C + "pt")))
                out["차트점"] += len(list(ser.iter(C + "pt"))) - name_pts
    return out


def main():
    bad = 0
    print("%-22s %-8s %8s %8s  %s" % ("문서", "항목", "원문", "IR0", ""))
    print("-" * 62)
    found = _docs()
    for path in found:
        got, want = tally(parse.parse(path)), source(path)
        stem = unicodedata.normalize("NFC", os.path.basename(path))[:-5]
        for key in ("문단", "표", "셀", "글자", "Drawing", "Chart", "계열",
                    "차트점", "Math", "Sdt"):
            # oMath 가 oMathPara 안에 중첩되면 원문 집계가 두 번 센다
            ok = got[key] == want[key]
            if not ok:
                bad += 1
            print("%-22s %-8s %8d %8d  %s"
                  % (stem, key, want[key], got[key], "" if ok else "<<< 손실"))
        print("%-22s %-8s %8s %8d" % ("", "속성", "-", got["속성"]))
        print()
    print("문서 %d개 · 손실 %d건" % (len(found), bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
