# -*- coding: utf-8 -*-
"""텍스트 상자 실태 (X1) — 문서 하나. **측정 전용.**"""
from __future__ import annotations

import collections
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("W2M_ROOT") or os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import ir0, parse                             # noqa: E402
from word2md.__main__ import convert                       # noqa: E402
from word2md.dla import pipeline, walk                     # noqa: E402

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
MC = "{http://schemas.openxmlformats.org/markup-compatibility/2006}"
WP = "{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}"
WPS = "{http://schemas.microsoft.com/office/word/2010/wordprocessingShape}"
WPG = "{http://schemas.microsoft.com/office/word/2010/wordprocessingGroup}"
WPC = "{http://schemas.microsoft.com/office/word/2010/wordprocessingCanvas}"
VML = "{urn:schemas-microsoft-com:vml}"

WRAPS = ("wrapNone", "wrapSquare", "wrapTight", "wrapThrough",
         "wrapTopAndBottom")
PARTS = re.compile(r"^word/(document|header\d*|footer\d*|footnotes|endnotes)"
                   r"\.xml$")


def flat(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "")).strip()


def text_of(node) -> str:
    return flat("".join(t.text or "" for t in node.iter(W + "t")))


def main():
    src = sys.argv[1]
    got = {"src": os.path.basename(src), "parts": {}, "boxes": []}
    with zipfile.ZipFile(src) as zf:
        names = sorted(n for n in zf.namelist() if PARTS.match(n))
        trees = {n: ET.fromstring(zf.read(n)) for n in names}

    # ── X1-1 재고 ────────────────────────────────────────────────
    outside_text = []          # Fallback 을 뺀 원문 글자 (파트별)
    for name, root in trees.items():
        parent = {c: p for p in root.iter() for c in p}

        def chain(node):
            out, cursor = [], parent.get(node)
            while cursor is not None:
                out.append(cursor)
                cursor = parent.get(cursor)
            return out

        def where(node):
            for up in chain(node):
                if up.tag == MC + "Fallback":
                    return "Fallback"
                if up.tag == MC + "Choice":
                    return "Choice"
            return "단독"

        tally = collections.Counter()
        tally["파트"] = 1
        for box in root.iter(W + "txbxContent"):
            tally["txbxContent " + where(box)] += 1
            tally["상자 안 w:tbl"] += sum(1 for _ in box.iter(W + "tbl"))
        for para in root.iter(W + "p"):
            if para.find(W + "pPr/" + W + "framePr") is not None:
                tally["framePr 문단"] += 1
        tally["linkedTxbx"] += sum(1 for _ in root.iter(WPS + "linkedTxbx"))
        for group in list(root.iter(WPG + "wgp")) + list(root.iter(WPC
                                                                   + "wpc")):
            tally["묶음"] += 1
            tally["묶음 안 상자"] += sum(1 for _ in
                                       group.iter(W + "txbxContent"))
            if any(True for _ in group.iter(WPS + "cNvCnPr")):
                tally["연결선 든 묶음"] += 1
        got["parts"][name] = dict(tally)

        # **Fallback 을 제외한 원문 전체의 글자.** 기대 횟수를 출력 횟수와
        # 같은 방식(부분 문자열)으로 세기 위한 분모다
        pool = []
        for node in root.iter(W + "t"):
            if any(up.tag == MC + "Fallback" for up in chain(node)):
                continue
            pool.append(node.text or "")
        outside_text.append(flat(" ".join(pool)))

        # ── X1-2 배치 · X1-3 대상 상자 ──────────────────────────
        body = root.find(W + "body")
        order = {}
        if body is not None:
            for index, child in enumerate(body):
                for node in child.iter():
                    order[node] = index
        for box in root.iter(W + "txbxContent"):
            kind = where(box)
            if kind == "Fallback":
                continue
            place = {"part": name, "scope": kind, "text": text_of(box)[:400]}
            anchor = None
            for up in chain(box):
                if up.tag in (WP + "inline", WP + "anchor"):
                    anchor = up
                    break
            if anchor is None:
                place["frame"] = "VML/없음"
            else:
                place["frame"] = anchor.tag.split("}")[1]
                if anchor.tag == WP + "anchor":
                    place["behindDoc"] = anchor.get("behindDoc", "")
                    place["wrap"] = next(
                        (w for w in WRAPS
                         if anchor.find(WP + w) is not None), "(없음)")
                    for axis, tag in (("H", "positionH"), ("V", "positionV")):
                        node = anchor.find(WP + tag)
                        place["rel" + axis] = (node.get("relativeFrom", "")
                                               if node is not None else "")
            place["anchor_block"] = order.get(box, -1)
            got["boxes"].append(place)

    # ── X1-3 현재 출력 ──────────────────────────────────────────
    text, _ = convert(src)
    flat_out = flat(text)
    doc = parse.parse(src)
    labels = pipeline.run(doc)
    nodes = [(n.path, n.tag, n.provenance, n.text or "")
             for n in labels.refined]
    for place in got["boxes"]:
        key = flat(place["text"])
        place["want"] = (sum(x.count(key) for x in outside_text)
                         if key else 0)
        place["got"] = flat_out.count(key) if key else 0
        hit = [(p, t, v) for p, t, v, x in nodes
               if key and key[:60] in flat(x)]
        place["ir0"] = ["%s|%s|%s" % (p, t, v) for p, t, v in hit[:2]]
    print(json.dumps(got, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except BaseException as exc:                  # noqa: BLE001
        print(json.dumps({"src": os.path.basename(sys.argv[1]),
                          "error": "%s: %s" % (type(exc).__name__, exc)},
                         ensure_ascii=False))
