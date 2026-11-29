# -*- coding: utf-8 -*-
"""텍스트 상자의 **XML 순서와 화면 위치 순서가 어긋나는** 경우를 센다 (F-32).

D-53 이 상자를 **앵커 문단 바로 뒤**에 XML 순서대로 펼치고 "화면 위치로
순서를 바꾸지 않는다" 를 선택했다. 그 선택의 비용이 얼마인지 재는 도구다.

**단위는 앵커 문단**이다 — D-53 이 펼치는 단위와 같다. 같은 문단에 매달린
상자가 둘 이상일 때, XML 순서와 `(y, x)` 정렬 순서를 견준다.

    python3 05_external/tools/txbx_order.py <목록> <결과.jsonl>

**제품 코드를 부르지 않는다.** `zipfile` 로 열고 XML 을 직접 읽는다 —
`wp:anchor/wp:positionH|V/wp:posOffset` 이 **선언된 값**이므로 추론이
필요 없다. `mc:Fallback` 안은 세지 않는다 (D-53).

두 수를 따로 낸다.

    flipped          상자 전부로 본 역전 — 글자 없는 도형(화살표 등)을 포함
    flipped_worded   **글자 있는 상자만** 본 역전 — 출력에 보이는 것

출력에 나가는 것은 글자 있는 상자뿐이므로 **`flipped_worded` 가 실제
영향**이다. 2026-11-29 측정: 묶음 71개 중 `flipped` 30 · `flipped_worded`
**13 (5문서)**.
"""
import collections
import json
import os
import sys
import xml.etree.ElementTree as ET
import zipfile

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
WP = ("{http://schemas.openxmlformats.org/drawingml/2006/"
      "wordprocessingDrawing}")
MC = "{http://schemas.openxmlformats.org/markup-compatibility/2006}"


def offset(anchor, which):
  node = anchor.find(WP + which)
  px = node.find(WP + "posOffset") if node is not None else None
  try:
    return int(px.text) if px is not None and px.text else None
  except ValueError:
    return None


def scan(path):
  out = {"src": os.path.basename(path), "groups": []}
  try:
    with zipfile.ZipFile(path) as zf:
      blob = zf.read("word/document.xml")
  except (zipfile.BadZipFile, KeyError, OSError) as exc:
    out["error"] = "%s" % type(exc).__name__
    return out
  try:
    root = ET.fromstring(blob)
  except ET.ParseError:
    out["error"] = "ParseError"
    return out
  body = root.find(W + "body")
  if body is None:
    out["error"] = "body 없다"
    return out
  # Fallback 안은 센 적이 없다 (D-53)
  blocked = {id(n) for fb in body.iter(MC + "Fallback") for n in fb.iter()}
  for idx, blk in enumerate(body):
    ancs = [a for a in blk.iter(WP + "anchor") if id(a) not in blocked]
    if len(ancs) < 2:
      continue
    rows = []
    for order, anc in enumerate(ancs):
      y, x = offset(anc, "positionV"), offset(anc, "positionH")
      words = "".join(t.text or "" for t in anc.iter(W + "t"))
      rows.append({"y": y, "x": x, "xml": order, "chars": len(words)})
    known = [r for r in rows if r["y"] is not None and r["x"] is not None]
    worded = [r for r in rows if r["chars"] > 0]
    by_pos = sorted(known, key=lambda r: (r["y"], r["x"], r["xml"]))
    out["groups"].append({
        "block": idx,
        "boxes": len(rows),
        "with_pos": len(known),
        "worded": len(worded),
        # 글자 있는 상자만으로 본 순서 역전
        "flipped": [r["xml"] for r in by_pos] != sorted(r["xml"] for r in known),
        "flipped_worded": ([r["xml"] for r in by_pos if r["chars"] > 0]
                           != sorted(r["xml"] for r in known
                                     if r["chars"] > 0)),
    })
  return out


def main(argv):
  paths = [l.strip() for l in open(argv[0], encoding="utf-8") if l.strip()]
  rows = [scan(p) for p in paths]
  with open(argv[1], "w", encoding="utf-8") as fp:
    for row in rows:
      fp.write(json.dumps(row, ensure_ascii=False) + "\n")
  docs = [r for r in rows if r.get("groups")]
  groups = [g for r in docs for g in r["groups"]]
  flip = [g for g in groups if g["flipped"]]
  flip_w = [g for g in groups if g["flipped_worded"]]
  print("문서 %d · 상자가 2개 이상인 문단 **%d개** (%d문서)"
        % (len(rows), len(groups), len(docs)))
  print("  그중 XML 순서 != 위치 순서        **%d개**" % len(flip))
  print("  **글자 있는 상자만** 봐도 역전    **%d개**" % len(flip_w))
  hit = sorted({r["src"] for r in docs
                for g in r["groups"] if g["flipped_worded"]})
  print("  역전이 있는 문서 **%d개**" % len(hit))
  for src in hit[:14]:
    rec = [g for r in rows if r["src"] == src for g in r["groups"]
           if g["flipped_worded"]]
    print("     %-30s 문단 %d개 · 상자 %s"
          % (src[:28], len(rec), [g["worded"] for g in rec]))
  size = collections.Counter(g["boxes"] for g in groups)
  print("  묶음 크기 분포: %s" % dict(sorted(size.items())))
  return 0


if __name__ == "__main__":
  sys.exit(main(sys.argv[1:]))
