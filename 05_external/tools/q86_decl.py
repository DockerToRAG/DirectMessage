# -*- coding: utf-8 -*-
"""글상자의 **순서를 말할 수 있는 선언**을 원문에서 전부 꺼낸다 (Q-86 · F-32).

**제품을 import 하지 않는다.** `zipfile` + `xml.etree` 로 원문만 읽는다
(`startover.py` · `fullrow.py` · `q85_boxsrc.py` 선례). 제품에서 끌어오면
제품과 자명하게 같아져 아무것도 확인하지 않는다.

## 무엇을 세는가 · 무엇을 세지 않는가 (AGENTS §6.6)

이 도구는 **선언만** 꺼낸다 — 상자마다 어떤 선언이 있고 값이 무엇인가.
순서를 채점하지 않고 규칙을 고르지도 않는다 (`q86_rules.py` 의 일이다).
그러므로 **이 도구 하나로는 어느 규칙이 맞는지 결론할 수 없다.**

세지 않는 것을 적는다.

- **본문 파트만** 읽는다 (`_rels/.rels` 의 `officeDocument` 관계로 찾는다).
  머리말·꼬리말·각주의 상자는 출력에 나가지 않으므로(정책 · `emit.py` 가
  `part` 묶음을 건너뛴다) 순서를 물을 자리가 아니다
- 상자의 **단위는 `w:txbxContent`** 다. 글자 없는 도형(화살표 등)은 상자가
  아니므로 세지 않는다 — 옛 도구 `txbx_order.py` 는 앵커된 **도형**을 세어
  수가 더 크다 (F-32 의 71 과 Q-85 의 28 이 그 차이다)
- `mc:Fallback` 안의 상자도 **꺼내고 표시**한다. 묶음에서 빼는 것은
  `q86_rules.py` 가 한다 — 여기서 빼면 사본이 몇인지 볼 수 없다

## 두 단위를 **둘 다** 적는다 (Q-86 U1)

| 이름 | 묶는 자리 |
|---|---|
| 앵커 문단 | 상자를 품은 가장 가까운 `w:p` (D-53 이 펼치는 자리) |
| 최상위 블록 | 그 문단을 품은 `w:body` 의 직계 자식 (표 전체 · 문단) |

표의 여러 칸에 각각 앵커된 상자들은 **앵커 문단 단위로는 묶음이 아니고**
최상위 블록 단위로는 한 묶음이다. 그래서 두 단위를 나란히 적는다.

## 자리 선언의 **기준점**을 함께 적는다

`wp:positionV/@relativeFrom` 이 `paragraph`·`line` 이면 값의 원점이 **앵커
문단**이다. 그러면 앵커가 다른 상자끼리 `y` 를 견줄 수 없다 — 최상위 블록
단위에서만 생기는 함정이고, 기준점이 섞인 묶음을 `q86_rules.py` 가
**"답할 수 없다"** 로 센다.

## 꺼내는 선언

| 자리 | 꺼내는 것 |
|---|---|
| `wp:anchor` | `@relativeHeight` · `@behindDoc` · `@layoutInCell` · `@allowOverlap` · `@simplePos` · 감싸기 꼴 |
| 위치 | `wp:positionV|H` 의 `posOffset`(pt) · `align` 낱말 · `@relativeFrom` |
| 크기 | `wp:extent/@cx,@cy` (pt) — 띠 폭을 **유도**하는 데 쓴다 |
| 이름 | `wp:docPr/@id,@name,@descr` · 도형 쪽 `wps:cNvPr/@id,@name` |
| 도형 안 | `wps:spPr/a:xfrm/a:off,a:ext` — 그림 묶음(`wpg:wgp`) 자식의 자리 |
| 묶음 | `wpg:wgp` 안인가 · 그 안 몇 번째인가 · 같은 `w:drawing` 인가 |
| 편집 | 앵커 문단과 그림을 담은 `w:r` 의 `w:rsid*` · 변경 추적 `w:ins/@w:date` |
| 표시 | 상자 안의 `w:bookmarkStart/@w:name` |
| VML | `style` 의 `margin-top`·`margin-left`·`z-index` · `@id` |
| 글자 | 문단마다 `w:t` + `w:tab` · 앞머리 수 |

사용법:

    python3 -I 05_external/tools/q86_decl.py --json <나올 JSON> --txt <나올 TXT>

끝값은 늘 0 이다 — 선언을 적는 도구이고 판정하지 않는다.
"""

from __future__ import annotations

import argparse
import collections
import glob
import json
import os
import re
import unicodedata
import xml.etree.ElementTree as ET
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
MC = "{http://schemas.openxmlformats.org/markup-compatibility/2006}"
WPS = "{http://schemas.microsoft.com/office/word/2010/wordprocessingShape}"
WPG = "{http://schemas.microsoft.com/office/word/2010/wordprocessingGroup}"
WPD = "{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
VML = "{urn:schemas-microsoft-com:vml}"
REL = "{http://schemas.openxmlformats.org/package/2006/relationships}"
EMU_PER_PT = 12700.0
STYLE_NUM = re.compile(r"^(-?[0-9.]+)([a-z%]*)$")
LEAD = re.compile(r"^[(\[]?([0-9]{1,3})\s*[).\]:．、.]?(\s|$)")
NAME_NUM = re.compile(r"([0-9]+)")


def _target(base: str, target: str) -> str:
  """관계의 Target 을 zip 이름으로."""
  if target.startswith("/"):
    return target.lstrip("/")
  joined = os.path.join(base, target) if base else target
  return os.path.normpath(joined).replace("\\", "/")


def main_part(zf: zipfile.ZipFile) -> str:
  """본문 파트 이름. 이름 규칙이 아니라 관계로 찾는다."""
  try:
    root = ET.fromstring(zf.read("_rels/.rels"))
  except (KeyError, ET.ParseError):
    return ""
  for rel in root.findall(REL + "Relationship"):
    if (rel.get("Type") or "").endswith("/officeDocument"):
      return _target("", rel.get("Target") or "")
  return ""


def part_rels(zf: zipfile.ZipFile, name: str) -> dict:
  """그 파트의 rId → Target (그림 파일 이름을 읽는 데 쓴다)."""
  base, leaf = os.path.dirname(name), os.path.basename(name)
  spot = "%s/_rels/%s.rels" % (base, leaf) if base else "_rels/%s.rels" % leaf
  try:
    root = ET.fromstring(zf.read(spot))
  except (KeyError, ET.ParseError):
    return {}
  return {rel.get("Id"): _target(base, rel.get("Target") or "")
          for rel in root.findall(REL + "Relationship")}


def _ancestors(node, parent):
  cursor = parent.get(node)
  while cursor is not None:
    yield cursor
    cursor = parent.get(cursor)


def _nearest(node, parent, tags):
  for cursor in _ancestors(node, parent):
    if cursor.tag in tags:
      return cursor
  return None


def _copy_axis(box, parent) -> str:
  found = _nearest(box, parent, (MC + "Choice", MC + "Fallback"))
  if found is None:
    return "단독"
  return "Choice" if found.tag == MC + "Choice" else "Fallback"


def _int(text):
  try:
    return int((text or "").strip())
  except (AttributeError, ValueError):
    return None


def _style_pt(style: str, key: str):
  """VML `style` 의 길이 선언을 pt 로. 못 읽으면 (None, 사유)."""
  for piece in style.split(";"):
    if ":" not in piece:
      continue
    head, tail = piece.split(":", 1)
    if head.strip() != key:
      continue
    found = STYLE_NUM.match(tail.strip())
    if not found:
      return None, "단위 못읽음"
    unit = found.group(2) or "px"
    if unit != "pt":
      return None, "단위 %s" % unit
    return float(found.group(1)), ""
  return None, "선언 없음"


def _style_raw(style: str, key: str):
  for piece in style.split(";"):
    if ":" not in piece:
      continue
    head, tail = piece.split(":", 1)
    if head.strip() == key:
      return tail.strip()
  return None


def _position(anchor, which: str) -> dict:
  """`wp:positionV|H` 하나 — 값(pt) · 사유 · 기준점."""
  node = anchor.find(WPD + which)
  if node is None:
    return {"pt": None, "why": "선언 없음", "rel": ""}
  rel = node.get("relativeFrom") or ""
  off = node.find(WPD + "posOffset")
  if off is not None and (off.text or "").strip():
    got = _int(off.text)
    if got is None:
      return {"pt": None, "why": "값 못읽음", "rel": rel}
    return {"pt": got / EMU_PER_PT, "why": "", "rel": rel}
  align = node.find(WPD + "align")
  if align is not None:
    return {"pt": None, "why": "align", "rel": rel,
            "word": (align.text or "").strip()}
  return {"pt": None, "why": "선언 없음", "rel": rel}


def _anchor_decl(anchor) -> dict:
  """`wp:anchor` 의 선언 — 순서를 말할 수 있는 것을 전부."""
  out = {"from": "anchor",
         "relh": _int(anchor.get("relativeHeight")),
         "behind": anchor.get("behindDoc"),
         "layout_in_cell": anchor.get("layoutInCell"),
         "allow_overlap": anchor.get("allowOverlap"),
         "simple_pos": anchor.get("simplePos"),
         "locked": anchor.get("locked"),
         "y": _position(anchor, "positionV"),
         "x": _position(anchor, "positionH")}
  simple = anchor.find(WPD + "simplePos")
  if simple is not None:
    out["simple_xy"] = [_int(simple.get("x")), _int(simple.get("y"))]
  extent = anchor.find(WPD + "extent")
  out["cx"] = (_int(extent.get("cx")) if extent is not None else None)
  out["cy"] = (_int(extent.get("cy")) if extent is not None else None)
  wrap = [kid.tag.split("}")[-1] for kid in anchor
          if kid.tag.split("}")[-1].startswith("wrap")]
  out["wrap"] = wrap[0] if wrap else ""
  prop = anchor.find(WPD + "docPr")
  out["doc_id"] = (prop.get("id") if prop is not None else None)
  out["doc_name"] = (prop.get("name") if prop is not None else None)
  out["doc_descr"] = (prop.get("descr") if prop is not None else None)
  return out


def _vml_decl(shape) -> dict:
  """VML 도형의 선언 — `style` 과 `@id`. `z-index` 가 z-순이다."""
  style = shape.get("style") or ""
  top, why_y = _style_pt(style, "margin-top")
  left, why_x = _style_pt(style, "margin-left")
  zed = _style_raw(style, "z-index")
  return {"from": "vml",
          "relh": _int(zed) if zed else None,
          "behind": None, "layout_in_cell": None, "allow_overlap": None,
          "simple_pos": None, "locked": None,
          "y": {"pt": top, "why": why_y, "rel": "vml"},
          "x": {"pt": left, "why": why_x, "rel": "vml"},
          "cx": None, "cy": None, "wrap": "",
          "doc_id": shape.get("id"), "doc_name": shape.get("alt"),
          "doc_descr": shape.get("title")}


def _empty_decl(why: str) -> dict:
  return {"from": why, "relh": None, "behind": None, "layout_in_cell": None,
          "allow_overlap": None, "simple_pos": None, "locked": None,
          "y": {"pt": None, "why": why, "rel": ""},
          "x": {"pt": None, "why": why, "rel": ""},
          "cx": None, "cy": None, "wrap": "",
          "doc_id": None, "doc_name": None, "doc_descr": None}


def _shape_decl(box, parent) -> dict:
  """도형 쪽 선언 — `wps:cNvPr` 과 `wps:spPr/a:xfrm`."""
  out = {"id": None, "name": None, "off_x": None, "off_y": None,
         "ext_cx": None, "ext_cy": None, "in_wgp": False, "wgp_child": None}
  wsp = _nearest(box, parent, (WPS + "wsp",))
  if wsp is None:
    return out
  prop = wsp.find(WPS + "cNvPr")
  if prop is not None:
    out["id"] = prop.get("id")
    out["name"] = prop.get("name")
  xfrm = wsp.find(WPS + "spPr/" + A + "xfrm")
  if xfrm is not None:
    off = xfrm.find(A + "off")
    ext = xfrm.find(A + "ext")
    if off is not None:
      out["off_x"], out["off_y"] = _int(off.get("x")), _int(off.get("y"))
    if ext is not None:
      out["ext_cx"], out["ext_cy"] = _int(ext.get("cx")), _int(ext.get("cy"))
  wgp = _nearest(wsp, parent, (WPG + "wgp",))
  if wgp is not None:
    out["in_wgp"] = True
    kids = [kid for kid in wgp if kid.tag in (WPG + "wgp", WPS + "wsp")]
    out["wgp_child"] = kids.index(wsp) if wsp in kids else None
  return out


def _para_text(para, parent) -> str:
  """그 문단이 **자기 몫으로** 가진 글자. 안긴 문단의 것은 넣지 않는다."""
  out = []
  for node in para.iter():
    if node.tag not in (W + "t", W + "tab"):
      continue
    if _nearest(node, parent, (W + "p",)) is not para:
      continue
    out.append("\t" if node.tag == W + "tab" else (node.text or ""))
  return "".join(out)


def lead_number(text: str):
  """글자 **앞머리의 수**. 없으면 None. 낱말 목록을 쓰지 않는다 —
  `unicodedata.digit` 이 동그라미 숫자(①)에도 값을 준다."""
  piece = text.strip()
  if not piece:
    return None
  found = LEAD.match(piece)
  if found:
    return int(found.group(1))
  try:
    return unicodedata.digit(piece[0])
  except (TypeError, ValueError):
    return None


def name_number(name):
  """도형 이름 속 **마지막 수**. `AutoShape 537` → 537. 없으면 None."""
  if not name:
    return None
  got = NAME_NUM.findall(name)
  return int(got[-1]) if got else None


def scan_doc(path: str) -> dict:
  """문서 하나의 **본문 파트** 상자 선언. 열지 못하면 사유를 적는다."""
  try:
    zf = zipfile.ZipFile(path)
  except Exception as err:                       # noqa: BLE001 — 사유를 적는다
    return {"path": path, "ok": False,
            "error": "%s: %s" % (type(err).__name__, err), "boxes": []}
  with zf:
    name = main_part(zf)
    if not name:
      return {"path": path, "ok": False, "error": "officeDocument 관계 없음",
              "boxes": []}
    try:
      blob = zf.read(name)
    except KeyError:
      return {"path": path, "ok": False, "error": "본문 파트를 읽지 못했다",
              "boxes": []}
    rels = part_rels(zf, name)
  if b"txbxContent" not in blob:
    return {"path": path, "ok": True, "part": name, "boxes": []}
  try:
    root = ET.fromstring(blob)
  except ET.ParseError as err:
    return {"path": path, "ok": False, "error": "파싱 실패: %s" % err,
            "boxes": []}

  parent = {kid: node for node in root.iter() for kid in node}
  body = root.find(W + "body")
  blocks = list(body) if body is not None else []
  block_at = {}
  for num, block in enumerate(blocks):
    for node in block.iter():
      block_at[id(node)] = num
  paras = list(root.iter(W + "p"))
  pindex = {id(para): num for num, para in enumerate(paras)}
  cindex = {id(node): num for num, node in enumerate(root.iter(W + "tc"))}
  rindex = {id(node): num for num, node in enumerate(root.iter(W + "tr"))}
  dindex = {}
  for num, drawing in enumerate(root.iter(W + "drawing")):
    for node in drawing.iter():
      dindex[id(node)] = num
  owner = collections.defaultdict(list)
  for para in paras:
    box = _nearest(para, parent, (W + "txbxContent",))
    if box is not None:
      owner[id(box)].append(para)

  boxes = []
  for num, box in enumerate(root.iter(W + "txbxContent")):
    anchor = _nearest(box, parent, (WPD + "anchor",))
    if anchor is not None:
      decl = _anchor_decl(anchor)
    elif _nearest(box, parent, (WPD + "inline",)) is not None:
      decl = _empty_decl("inline")
    else:
      shape = None
      for cursor in _ancestors(box, parent):
        if cursor.tag.startswith(VML) and (cursor.get("style") or ""):
          shape = cursor
          break
      decl = _vml_decl(shape) if shape is not None else _empty_decl("없음")
    para = _nearest(box, parent, (W + "p",))
    run = _nearest(box, parent, (W + "r",))
    ins = _nearest(box, parent, (W + "ins",))
    cell = _nearest(box, parent, (W + "tc",))
    row = _nearest(box, parent, (W + "tr",))
    own = [(pindex[id(kid)], _para_text(kid, parent))
           for kid in owner[id(box)]]
    text = "".join(piece for _, piece in own)
    blips = []
    for blip in box.iter(A + "blip"):
      got = rels.get(blip.get(R + "embed"))
      if got:
        blips.append(got)
    boxes.append({
        "box": num,
        "copy": _copy_axis(box, parent),
        "nested": _nearest(box, parent, (W + "txbxContent",)) is not None,
        "anchor_p": pindex[id(para)] if para is not None else -1,
        "anchor_text": (_para_text(para, parent)[:40]
                        if para is not None else ""),
        "block": block_at.get(id(box), -1),
        "block_tag": (blocks[block_at[id(box)]].tag.split("}")[-1]
                      if id(box) in block_at else ""),
        "drawing": dindex.get(id(box), -1),
        "in_cell": cell is not None,
        "cell_at": cindex.get(id(cell), -1) if cell is not None else -1,
        "row_at": rindex.get(id(row), -1) if row is not None else -1,
        "decl": decl,
        "shape": _shape_decl(box, parent),
        "ins": (ins.get(W + "date") or "날짜 없음") if ins is not None
               else "",
        "marks": [node.get(W + "name") for node in box.iter(
            W + "bookmarkStart")],
        "rsid_run": (run.get(W + "rsidR") if run is not None else None),
        "rsid_para": (para.get(W + "rsidR") if para is not None else None),
        "blips": blips,
        "paras": [{"p": pos, "text": piece} for pos, piece in own],
        "chars": len(text),
        "text": text,
        "lead": lead_number(text),
    })
  return {"path": path, "ok": True, "part": name, "boxes": boxes}


def corpus(args) -> list:
  """경로 목록. **목록 파일에서 줄로 읽는다** — 공백이 든 파일명이 있다."""
  out = []
  for name in args.paths:
    with open(name, encoding="utf-8") as handle:
      out.extend(line.strip() for line in handle if line.strip())
  if args.test:
    out.extend(p for p in sorted(glob.glob(os.path.join(
        ROOT, "00_test", "**", "*.docx"), recursive=True))
        if not os.path.basename(p).startswith("~$"))
  return [os.path.relpath(p, ROOT) if os.path.isabs(p) else p for p in out]


def report(docs: list) -> list:
  """사람이 읽을 표. **0 인 갈래도 칸을 비우지 않는다** (D-79)."""
  lines = ["# Q-86 · 글상자 순서를 말할 수 있는 **선언**", ""]
  bad = [d for d in docs if not d["ok"]]
  good = [d for d in docs if d["ok"]]
  lines.append("문서 %d · 열지 못한 문서 %d" % (len(docs), len(bad)))
  for doc in bad:
    lines.append("   %-70s %s" % (doc["path"], doc["error"]))
  every = [box for doc in good for box in doc["boxes"]]
  read = [box for box in every if box["copy"] != "Fallback"]
  lines.append("본문 파트 상자 %d (읽을 것 %d · 사본 %d)"
               % (len(every), len(read), len(every) - len(read)))
  lines.append("상자 있는 문서 %d / %d"
               % (len({d["path"] for d in good if d["boxes"]}), len(good)))
  lines.append("")

  lines.append("## 선언이 **있는/없는** 상자 — 읽을 본문 상자 %d 에 대하여"
               % len(read))
  lines.append("")
  checks = [
      ("자리 선언이 `wp:anchor`", lambda b: b["decl"]["from"] == "anchor"),
      ("자리 선언이 VML `style`", lambda b: b["decl"]["from"] == "vml"),
      ("`wp:inline` (자리 없다)", lambda b: b["decl"]["from"] == "inline"),
      ("자리 선언을 못 찾았다", lambda b: b["decl"]["from"] == "없음"),
      ("`y` 가 수다", lambda b: b["decl"]["y"]["pt"] is not None),
      ("`y` 가 `align`", lambda b: b["decl"]["y"]["why"] == "align"),
      ("`x` 가 수다", lambda b: b["decl"]["x"]["pt"] is not None),
      ("`x` 가 `align`", lambda b: b["decl"]["x"]["why"] == "align"),
      ("`@relativeHeight` 또는 `z-index` 가 있다",
       lambda b: b["decl"]["relh"] is not None),
      ("`wp:extent/@cy` 가 있다", lambda b: b["decl"]["cy"] is not None),
      ("`wp:docPr/@id` 가 있다", lambda b: b["decl"]["doc_id"] is not None),
      ("`wp:docPr/@name` 이 있다",
       lambda b: bool(b["decl"]["doc_name"])),
      ("이름에 수가 있다",
       lambda b: name_number(b["decl"]["doc_name"]) is not None),
      ("도형 쪽 `wps:cNvPr/@name` 이 있다",
       lambda b: bool(b["shape"]["name"])),
      ("도형 쪽 `a:xfrm/a:off` 가 있다",
       lambda b: b["shape"]["off_x"] is not None),
      ("그림 묶음 `wpg:wgp` 안", lambda b: b["shape"]["in_wgp"]),
      ("표 칸 안", lambda b: b["in_cell"]),
      ("안긴 상자", lambda b: b["nested"]),
      ("`wp:docPr/@descr` (대체 글) 이 있다",
       lambda b: bool(b["decl"]["doc_descr"])),
      ("변경 추적 `w:ins` 안 (삽입 시각이 있다)", lambda b: bool(b["ins"])),
      ("상자 안에 책갈피가 있다", lambda b: bool(b["marks"])),
      ("`w:r/@w:rsidR` 이 있다", lambda b: bool(b["rsid_run"])),
      ("앵커 문단에 `@w:rsidR` 이 있다", lambda b: bool(b["rsid_para"])),
      ("글자 앞머리에 수가 있다", lambda b: b["lead"] is not None),
      ("글자가 0 자", lambda b: not b["chars"]),
      ("상자 안에 그림이 있다", lambda b: bool(b["blips"])),
  ]
  for title, test in checks:
    got = len([b for b in read if test(b)])
    lines.append("   %-40s %4d / %d" % (title, got, len(read)))
  lines.append("")

  lines.append("## 기준점 (`@relativeFrom`) — 값의 원점이다")
  lines.append("")
  for axis in ("y", "x"):
    tally = collections.Counter(b["decl"][axis]["rel"] or "(없음)"
                               for b in read)
    lines.append("   %s: %s" % (axis, " · ".join(
        "%s %d" % (key, tally[key]) for key in sorted(tally))))
  lines.append("")

  lines.append("## 감싸기 · 참·거짓 선언 — **순서를 말하는가**")
  lines.append("")
  for key in ("wrap", "behind", "layout_in_cell", "allow_overlap",
              "simple_pos", "locked"):
    tally = collections.Counter(str(b["decl"][key]) for b in read)
    lines.append("   %-16s %s" % (key, " · ".join(
        "%s %d" % (name, tally[name]) for name in sorted(tally))))
  lines.append("")

  lines.append("## 읽을 본문 상자가 있는 문서 (경로로 센다 · F-70)")
  lines.append("")
  for path in sorted({doc["path"] for doc in good
                      for box in doc["boxes"] if box["copy"] != "Fallback"}):
    got = [b for b in next(d for d in good if d["path"] == path)["boxes"]
           if b["copy"] != "Fallback"]
    lines.append("   %-72s %3d상자 %6d자"
                 % (path, len(got), sum(b["chars"] for b in got)))
  lines.append("")
  return lines


def main() -> int:
  ap = argparse.ArgumentParser()
  ap.add_argument("--paths", nargs="*", default=[os.path.join(
      ROOT, "05_external", "results", "Q81_paths.txt")])
  ap.add_argument("--test", action="store_true", default=True)
  ap.add_argument("--no-test", dest="test", action="store_false")
  ap.add_argument("--json", default=os.path.join(
      ROOT, "05_external", "results", "Q86_decl.json"))
  ap.add_argument("--txt", default=os.path.join(
      ROOT, "05_external", "results", "Q86_decl.txt"))
  args = ap.parse_args()

  paths = corpus(args)
  docs = []
  for path in paths:
    doc = scan_doc(os.path.join(ROOT, path))
    doc["path"] = path
    docs.append(doc)
  lines = report(docs)
  with open(args.txt, "w", encoding="utf-8") as handle:
    handle.write("\n".join(lines) + "\n")
  with open(args.json, "w", encoding="utf-8") as handle:
    json.dump(docs, handle, ensure_ascii=False, sort_keys=True, indent=1)
    handle.write("\n")
  print("\n".join(lines))
  return 0


if __name__ == "__main__":
  raise SystemExit(main())
