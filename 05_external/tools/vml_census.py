# -*- coding: utf-8 -*-
"""VML 그림(`w:pict`)의 실태. **F-4 의 분모를 센다.**

F-4 는 "VML 그림이 출력에 전혀 나오지 않는다" 다 — `parse.py` 가
`w:pict` 를 `ir0.Math` 에 담고, `emit` 이 그것을 `omml.to_latex` 로 보내
빈 문자열을 받기 때문이다. 기록에는 문서 수만 있고 **표 안인지 밖인지,
이미지 바이트가 딸린 그림인지**가 없었다. 그 둘이 처분을 가른다.

    python3 05_external/tools/vml_census.py --list <목록> [--dest <결과>]

**이 도구는 제품 코드를 부르지 않는다.** `zipfile` 로 열고 XML 을 직접
읽는다 — IR₀ 가 이미 `Math` 로 뭉갠 것을 다시 세면 분류를 확인할 수
없다. 원문이 분모다.

세는 것:

    w:pict 전수            문단 안의 것만. 표 안 / 표 밖을 가른다
    v:imagedata/@r:id      **이미지 바이트가 딸린 그림**이다
    r:id 없는 w:pict       선·화살표 같은 도형. 꺼낼 바이트가 없다
    style 의 width·height  장식 크기인지 (두 변 모두 40px 미만)

**담는 꼴이 둘이다.** 처음 쓴 판은 `w:pict` 만 세어
`image_vml_as_object.docx` 를 **0건으로 놓쳤다.** 그 문서는 `w:pict` 가
없고 `w:object`(OLE) 안에 `v:shape` 가 **직접** 들어 있다.

    pict    w:r > w:pict   > v:shape > v:imagedata/@r:id
    object  w:r > w:object > v:shape > v:imagedata/@r:id      ← OLE

둘의 처분이 다르다. `parse.py` 는 `w:pict` 를 `ir0.Math` 로 담지만
**`w:object` 는 아예 읽지 않는다** — `Math` 집계에도 나타나지 않고 조용히
사라진다. 그래서 꼴을 갈라 센다.
"""

from __future__ import annotations

import collections
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
V = "{urn:schemas-microsoft-com:vml}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
SIZE = re.compile(r"(width|height)\s*:\s*([0-9.]+)\s*(px|pt|in|cm|mm|em)?")
TO_PX = {"px": 1.0, "pt": 96.0 / 72, "in": 96.0, "cm": 96.0 / 2.54,
         "mm": 96.0 / 25.4, "em": 16.0, None: 1.0, "": 1.0}
DECOR_PX = 40.0          # F-4 와 무관한 참고선. `emit.py` 머리말의 그 값이다


def pixels(shape) -> tuple:
  """VML 도형의 폭·높이를 px 로. 모르면 (-1, -1)."""
  found = dict()
  for name, value, unit in SIZE.findall(shape.get("style") or ""):
    try:
      found[name] = float(value) * TO_PX.get(unit, 1.0)
    except ValueError:
      pass
  return (found.get("width", -1.0), found.get("height", -1.0))


def scan(path: str) -> dict:
  """문서 하나. `w:pict` 를 표 안/밖으로 갈라 센다."""
  out = {"src": os.path.basename(path), "picts": []}
  try:
    with zipfile.ZipFile(path) as zf:
      names = [n for n in zf.namelist()
               if n == "word/document.xml"
               or n.startswith("word/document") and n.endswith(".xml")]
      if "word/document.xml" in names:
        names = ["word/document.xml"]
      if not names:
        out["error"] = "document.xml 이 없다"
        return out
      blob = zf.read(names[0])
  except (zipfile.BadZipFile, KeyError, OSError) as exc:
    out["error"] = "%s: %s" % (type(exc).__name__, exc)
    return out

  try:
    root = ET.fromstring(blob)
  except ET.ParseError as exc:
    out["error"] = "ParseError: %s" % exc
    return out

  def visit(node, in_table: int, in_object: bool):
    for child in node:
      tag = child.tag
      nest = in_table + (1 if tag == W + "tbl" else 0)
      obj = in_object or tag == W + "object"
      if tag in (W + "pict", W + "object"):
        shapes = [s for s in child.iter()
                  if s.tag in (V + "shape", V + "rect", V + "oval",
                               V + "line", V + "group")]
        data = [d for d in child.iter(V + "imagedata")]
        rids = [d.get(R + "id") for d in data if d.get(R + "id")]
        width, height = pixels(shapes[0]) if shapes else (-1.0, -1.0)
        if tag == W + "object" and not shapes and not rids:
          # VML 이 없는 `w:object` 는 이 조사의 대상이 아니다
          visit(child, nest, obj)
          continue
        out["picts"].append({
            "kind": "pict" if tag == W + "pict" else "object",
            "in_table": nest,
            "in_object": obj,
            "rids": rids,
            "shape": shapes[0].tag.rsplit("}", 1)[-1] if shapes else "",
            "type": (shapes[0].get("type") or "") if shapes else "",
            "w": round(width, 1), "h": round(height, 1),
        })
      visit(child, nest, obj)

  visit(root, 0, False)
  return out


def main(argv) -> int:
  if "--list" not in argv:
    print(__doc__)
    return 2
  with open(argv[argv.index("--list") + 1], encoding="utf-8") as handle:
    paths = [line.strip() for line in handle if line.strip()]
  dest = argv[argv.index("--dest") + 1] if "--dest" in argv else None

  rows = [scan(path) for path in paths]
  if dest:
    with open(dest, "w", encoding="utf-8") as handle:
      for row in rows:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")

  broken = [r["src"] for r in rows if r.get("error")]
  hit = [r for r in rows if r["picts"]]
  total = sum(len(r["picts"]) for r in hit)
  print("문서 %d개 · 읽지 못한 것 %d개" % (len(rows), len(broken)))
  for src in broken:
    print("   읽지 못함 %s" % src[:40])
  print("VML 을 담은 문서 **%d개** · 전수 **%d건**" % (len(hit), total))

  kinds = collections.Counter()
  decor = collections.Counter()
  shells = collections.Counter()
  for row in hit:
    for one in row["picts"]:
      where = "표 안" if one["in_table"] else "표 밖"
      byte = "바이트 있다" if one["rids"] else "바이트 없다"
      shell = one.get("kind", "pict")
      kinds[(shell, where, byte)] += 1
      shells[shell] += 1
      if one["rids"]:
        small = (0 <= one["w"] < DECOR_PX and 0 <= one["h"] < DECOR_PX)
        decor["작다 (두 변 %dpx 미만)" % DECOR_PX if small
              else "크다"] += 1
  print("담는 꼴: %s" % " · ".join("%s %d건" % (k, v)
                                  for k, v in sorted(shells.items())))
  print("\n== 꼴 × 자리 × 바이트")
  for (shell, where, byte), count in sorted(kinds.items()):
    print("   %-7s %-6s %-12s %5d건" % (shell, where, byte, count))
  print("== 바이트가 있는 그림의 크기")
  for key, count in sorted(decor.items()):
    print("   %-28s %5d건" % (key, count))

  print("\n== 문서별 (바이트가 있는 것만)")
  for row in sorted(hit, key=lambda r: -len(r["picts"])):
    with_byte = [p for p in row["picts"] if p["rids"]]
    if not with_byte:
      continue
    inside = sum(1 for p in with_byte if p["in_table"])
    shell = collections.Counter(p.get("kind", "pict") for p in with_byte)
    print("   %-28s %3d건 (표 안 %d · 표 밖 %d) %s"
          % (row["src"][:26], len(with_byte), inside,
             len(with_byte) - inside,
             " · ".join("%s %d" % kv for kv in sorted(shell.items()))))
  return 0


if __name__ == "__main__":
  sys.exit(main(sys.argv[1:]))
