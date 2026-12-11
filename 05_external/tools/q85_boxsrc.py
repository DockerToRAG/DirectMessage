# -*- coding: utf-8 -*-
"""③ 의 **분모** — 원문 텍스트 상자를 세 축으로 **독립해** 센다 (Q-85 · D-53).

**제품을 import 하지 않는다.** `zipfile` + `xml.etree` 로 원문만 읽는다
(`startover.py` · `fullrow.py` 선례). 베끼면 자명하게 같아진다.

## 어느 방향을 세는가 (AGENTS §6.6)

이 도구는 **원문 쪽만** 센다 — 상자가 몇 개이고 글자가 몇 자인가. 출력
횟수의 세 갈래(0번 · 1번 · 2번 이상)는 `q85_boxout.py` 가 센다. 그러므로
**이 도구 하나로는 손실도 중복도 결론할 수 없다.**

## 세 축을 뭉치지 않는다

| 축 | 값 |
|---|---|
| **자리** | 상자가 든 파트 — `body` · `footnotes` · `endnotes` · `part`(머리말·꼬리말) · `comments` · `기타` |
| **사본** | 상자를 감싼 가장 가까운 `mc:Choice` / `mc:Fallback` / 없으면 `단독` |
| **언어** | 상자를 감싼 가장 가까운 꼴 — `DrawingML`(`wps:txbx`) / `VML`(`v:*`) / `기타` |

셋을 한 축에 넣으면 `mc:Choice` **안의 VML 상자**가 Choice 쪽 셈에서 빠져
"짝 없는 사본" 이 가짜로 생긴다 (감독이 1판에서 겪었다). 그래서 짝은
축으로 세지 않고 **`mc:AlternateContent` 원소마다** Choice 쪽 상자 수와
Fallback 쪽 상자 수를 견준다 — 구조로 짝지으므로 언어에 기대지 않는다.

## 자리는 **관계로** 찾는다

파일 이름 규칙(`word/header1.xml`)에 기대지 않는다 — 본문 파트가
`word/document.xml` 이 아닌 입력이 코퍼스에 있다. `_rels/.rels` 의
`officeDocument` 관계로 본문을 찾고, 본문의 관계로 머리말·꼬리말·각주를
가른다.

## 글자의 뜻

`w:t` 의 글자 + `w:tab` 하나를 한 글자로 센다 — IR₀ 가 탭을 `"\\t"` 로
전사하므로 `w:t` 만 세면 원문 쪽이 적어 보인다. **안긴 상자(상자 안
상자)의 글자는 안쪽 상자 몫으로만 센다** (바깥에 겹쳐 세지 않는다).

## 단위

출력 대조의 단위는 **문단 하나**다 — 상자 안의 `w:p` 하나, 표 칸 안의
`w:p` 도 하나. D-53 이 상자의 블록을 앵커 문단 **바로 뒤**에 펼치므로
문단이 출력 줄과 맞물리는 가장 작은 조각이다.

사용법:

    python3 -I 05_external/tools/q85_boxsrc.py            # 기본 코퍼스
    python3 -I 05_external/tools/q85_boxsrc.py --paths <목록파일> ...

끝값은 늘 0 이다 — 분모를 적는 도구이고 판정하지 않는다.
"""

from __future__ import annotations

import argparse
import collections
import glob
import json
import os
import re
import xml.etree.ElementTree as ET
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
MC = "{http://schemas.openxmlformats.org/markup-compatibility/2006}"
WPS = "{http://schemas.microsoft.com/office/word/2010/wordprocessingShape}"
WPD = "{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}"
VML = "{urn:schemas-microsoft-com:vml}"
REL = "{http://schemas.openxmlformats.org/package/2006/relationships}"
EMU_PER_PT = 12700.0
STYLE_NUM = re.compile(r"^(-?[0-9.]+)([a-z%]*)$")


def _target(base: str, target: str) -> str:
  """관계의 Target 을 zip 이름으로 바꾼다."""
  if target.startswith("/"):
    return target.lstrip("/")
  joined = os.path.join(base, target) if base else target
  return os.path.normpath(joined).replace("\\", "/")


def part_kinds(zf: zipfile.ZipFile) -> tuple:
  """(본문 파트 이름, {파트 이름: 자리}). 이름 규칙이 아니라 관계로 본다."""
  kinds = {}
  main = ""
  try:
    root = ET.fromstring(zf.read("_rels/.rels"))
  except (KeyError, ET.ParseError):
    root = None
  if root is not None:
    for rel in root.findall(REL + "Relationship"):
      if (rel.get("Type") or "").endswith("/officeDocument"):
        main = _target("", rel.get("Target") or "")
  if not main:
    return "", kinds
  kinds[main] = "body"
  base = os.path.dirname(main)
  name = os.path.basename(main)
  rels = "%s/_rels/%s.rels" % (base, name) if base else "_rels/%s.rels" % name
  try:
    sub = ET.fromstring(zf.read(rels))
  except (KeyError, ET.ParseError):
    sub = None
  if sub is None:
    return main, kinds
  table = {"header": "part", "footer": "part", "footnotes": "footnotes",
           "endnotes": "endnotes", "comments": "comments"}
  for rel in sub.findall(REL + "Relationship"):
    kind = table.get((rel.get("Type") or "").rsplit("/", 1)[-1])
    if kind:
      kinds.setdefault(_target(base, rel.get("Target") or ""), kind)
  return main, kinds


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
  """사본 축 — 가장 가까운 `mc:Choice` / `mc:Fallback` / `단독`."""
  found = _nearest(box, parent, (MC + "Choice", MC + "Fallback"))
  if found is None:
    return "단독"
  return "Choice" if found.tag == MC + "Choice" else "Fallback"


def _lang_axis(box, parent) -> str:
  """언어 축 — 상자를 감싼 가장 가까운 꼴."""
  for cursor in _ancestors(box, parent):
    if cursor.tag == WPS + "txbx":
      return "DrawingML"
    if cursor.tag.startswith(VML):
      return "VML"
  return "기타"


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


def _coord(box, parent) -> dict:
  """상자의 자리 선언 — `offset` 만 견줄 수 있다 (`align` 은 상대 낱말)."""
  for cursor in _ancestors(box, parent):
    if cursor.tag == WPD + "anchor":
      out = {}
      for key, tag in (("y", "positionV"), ("x", "positionH")):
        node = cursor.find(WPD + tag)
        if node is None:
          out[key], out[key + "_why"] = None, "선언 없음"
          continue
        off = node.find(WPD + "posOffset")
        if off is not None and (off.text or "").strip():
          out[key] = int(off.text.strip()) / EMU_PER_PT
          out[key + "_why"] = ""
        elif node.find(WPD + "align") is not None:
          out[key], out[key + "_why"] = None, "align"
        else:
          out[key], out[key + "_why"] = None, "선언 없음"
      out["from"] = "anchor"
      return out
    if cursor.tag == WPD + "inline":
      return {"y": None, "y_why": "inline", "x": None, "x_why": "inline",
              "from": "inline"}
    if cursor.tag.startswith(VML) and (cursor.get("style") or ""):
      style = cursor.get("style") or ""
      you, why_y = _style_pt(style, "margin-top")
      ex, why_x = _style_pt(style, "margin-left")
      return {"y": you, "y_why": why_y, "x": ex, "x_why": why_x,
              "from": "vml"}
  return {"y": None, "y_why": "선언 없음", "x": None, "x_why": "선언 없음",
          "from": "없음"}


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


def scan_part(blob: bytes, kind: str, name: str) -> dict:
  """한 파트의 상자 · 문단 · 짝."""
  root = ET.fromstring(blob)
  parent = {kid: node for node in root.iter() for kid in node}
  boxes = list(root.iter(W + "txbxContent"))
  index = {id(box): num for num, box in enumerate(boxes)}
  paras = list(root.iter(W + "p"))
  pindex = {id(para): num for num, para in enumerate(paras)}

  unit_of = []          # 문단마다 (소속 상자 번호 | None, 글자, 사본쪽인가)
  for para in paras:
    owner = _nearest(para, parent, (W + "txbxContent",))
    unit_of.append((index[id(owner)] if owner is not None else None,
                    _para_text(para, parent),
                    _nearest(para, parent, (MC + "Fallback",)) is not None))

  out_boxes = []
  for num, box in enumerate(boxes):
    anchor = _nearest(box, parent, (W + "p",))
    own = [(pos, text) for pos, (owner, text, _) in enumerate(unit_of)
           if owner == num]
    out_boxes.append({
        "part": name,
        "kind": kind,
        "copy": _copy_axis(box, parent),
        "lang": _lang_axis(box, parent),
        "nested": _nearest(box, parent, (W + "txbxContent",)) is not None,
        "in_cell": _nearest(box, parent, (W + "tc",)) is not None,
        "in_sdt": _nearest(box, parent, (W + "sdt",)) is not None,
        "chars": sum(len(text) for _, text in own),
        "paras": [{"p": pos, "text": text} for pos, text in own],
        "anchor": pindex[id(anchor)] if anchor is not None else -1,
        "anchor_text": _para_text(anchor, parent)[:40] if anchor is not None
                       else "",
        "coord": _coord(box, parent),
    })

  # **짝은 구조로 센다** — `mc:AlternateContent` 원소마다 양쪽 상자 수
  pairs = []
  for alt in root.iter(MC + "AlternateContent"):
    choice = sum(len(list(node.iter(W + "txbxContent")))
                 for node in alt.findall(MC + "Choice"))
    shadow = sum(len(list(node.iter(W + "txbxContent")))
                 for node in alt.findall(MC + "Fallback"))
    pairs.append({"kind": kind, "choice": choice, "fallback": shadow})

  outside = [(text, shadow) for owner, text, shadow in unit_of
             if owner is None]
  return {"boxes": out_boxes, "pairs": pairs, "outside": outside,
          "kind": kind, "name": name}


def _props(zf: zipfile.ZipFile) -> list:
  """`docProps` 의 속성 값 — frontmatter 로 나갈 수 있는 글자다."""
  out = []
  for name in ("docProps/core.xml", "docProps/app.xml"):
    try:
      root = ET.fromstring(zf.read(name))
    except (KeyError, ET.ParseError):
      continue
    for node in root.iter():
      if (node.text or "").strip():
        out.append(node.text)
  return out


def scan_doc(path: str) -> dict:
  """문서 하나. 열지 못하면 사유를 적는다."""
  try:
    zf = zipfile.ZipFile(path)
  except Exception as err:                       # noqa: BLE001 — 사유를 적는다
    return {"path": path, "ok": False, "error": "%s: %s"
            % (type(err).__name__, err)}
  with zf:
    main, kinds = part_kinds(zf)
    if not main:
      return {"path": path, "ok": False, "error": "officeDocument 관계 없음"}
    names = sorted(set(list(kinds) + [n for n in zf.namelist()
                                      if n.startswith("word/")
                                      and n.endswith(".xml")]))
    boxes, pairs, outside = [], [], []
    for name in names:
      try:
        blob = zf.read(name)
      except KeyError:
        continue
      if b"<w:p" not in blob and b"txbxContent" not in blob:
        continue
      kind = kinds.get(name, "기타")
      try:
        got = scan_part(blob, kind, name)
      except ET.ParseError as err:
        return {"path": path, "ok": False,
                "error": "%s 파싱 실패: %s" % (name, err)}
      boxes.extend(got["boxes"])
      pairs.extend(got["pairs"])
      outside.extend({"part": name, "kind": kind, "text": text,
                      "fallback": shadow}
                     for text, shadow in got["outside"])
    if not boxes:
      # 상자가 없는 문서는 **본문 글자를 싣지 않는다** — 결과 파일이
      # 코퍼스 전문을 담으면 저장소에 둘 수 없다. 분모에 드는 수(상자 0 ·
      # 파트 짝)는 그대로 남는다
      return {"path": path, "ok": True, "main": main, "boxes": [],
              "pairs": pairs, "outside": [], "props": [],
              "outside_dropped": len(outside)}
    return {"path": path, "ok": True, "main": main, "boxes": boxes,
            "pairs": pairs,
            "outside": [item for item in outside if item["text"].strip()],
            "props": _props(zf), "outside_dropped": 0}


def corpus(args) -> list:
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
  """사람이 읽을 표. 0 인 갈래도 칸을 비우지 않는다."""
  lines = ["# Q-85 · ③ 의 분모 — 원문 상자를 세 축으로 독립해 센다", ""]
  bad = [d for d in docs if not d["ok"]]
  lines.append("문서 %d · 열지 못한 문서 %d" % (len(docs), len(bad)))
  good = [d for d in docs if d["ok"]]
  boxed = [d for d in good if d["boxes"]]
  lines.append("상자 있는 문서 %d / %d" % (len(boxed), len(good)))
  lines.append("")
  if bad:
    lines.append("## 열지 못한 문서 — 분모에서 가른다")
    lines.append("")
    for doc in bad:
      lines.append("   %-70s %s" % (doc["path"], doc["error"]))
    lines.append("")

  every = [box for doc in good for box in doc["boxes"]]
  kinds = ["body", "footnotes", "endnotes", "part", "comments", "기타"]

  lines.append("## 자리 × 사본 — 상자 수 · 글자 수 (**0 인 갈래도 적는다**)")
  lines.append("")
  lines.append("   %-10s %18s %18s %18s" % ("자리", "읽을 것(Choice)",
                                            "읽을 것(단독)", "사본(Fallback)"))
  for kind in kinds:
    cells = []
    for copy in ("Choice", "단독", "Fallback"):
      got = [b for b in every if b["kind"] == kind and b["copy"] == copy]
      cells.append("%d상자 %d자" % (len(got), sum(b["chars"] for b in got)))
    lines.append("   %-10s %18s %18s %18s" % (kind, cells[0], cells[1],
                                              cells[2]))
  lines.append("")
  lines.append("## 자리 × 언어 — 상자 수 (**독립 축**이다)")
  lines.append("")
  lines.append("   %-10s %12s %12s %12s" % ("자리", "DrawingML", "VML", "기타"))
  for kind in kinds:
    row = [len([b for b in every if b["kind"] == kind and b["lang"] == lang])
           for lang in ("DrawingML", "VML", "기타")]
    lines.append("   %-10s %12d %12d %12d" % (kind, row[0], row[1], row[2]))
  lines.append("")
  lines.append("## 사본 × 언어 — 상자 수")
  lines.append("")
  lines.append("   %-10s %12s %12s %12s" % ("사본", "DrawingML", "VML", "기타"))
  for copy in ("Choice", "단독", "Fallback"):
    row = [len([b for b in every if b["copy"] == copy and b["lang"] == lang])
           for lang in ("DrawingML", "VML", "기타")]
    lines.append("   %-10s %12d %12d %12d" % (copy, row[0], row[1], row[2]))
  lines.append("")

  lines.append("## 짝 — `mc:AlternateContent` 원소마다 (구조로 센다)")
  lines.append("")
  pairs = [p for doc in good for p in doc["pairs"]]
  lines.append("   원소 %d · Choice 쪽 상자 %d · Fallback 쪽 상자 %d"
               % (len(pairs), sum(p["choice"] for p in pairs),
                  sum(p["fallback"] for p in pairs)))
  lines.append("   짝 없는 사본 (Fallback > Choice) %d"
               % sum(1 for p in pairs if p["fallback"] > p["choice"]))
  lines.append("   짝 없는 읽을 것 (Choice > Fallback) %d"
               % sum(1 for p in pairs if p["choice"] > p["fallback"]))
  lines.append("")

  lines.append("## 원소별 분모 (D-79) — **0 인 갈래도 적는다**")
  lines.append("")
  read = [b for b in every if b["copy"] in ("Choice", "단독")]
  for name, got in (("상자 전체", every), ("읽을 상자", read)):
    lines.append("   %s %d" % (name, len(got)))
    lines.append("     표 칸 안          %d" % len([b for b in got
                                                 if b["in_cell"]]))
    lines.append("     w:sdt 안          %d" % len([b for b in got
                                                 if b["in_sdt"]]))
    lines.append("     안긴 상자          %d" % len([b for b in got
                                                 if b["nested"]]))
    lines.append("     글자 0 인 상자      %d" % len([b for b in got
                                                 if not b["chars"]]))
    lines.append("     문단 수            %d" % sum(len(b["paras"])
                                                 for b in got))
    lines.append("")

  lines.append("## 상자 있는 문서 — 자리마다 (경로로 센다 · F-70)")
  lines.append("")
  for kind in kinds:
    docs_with = sorted({doc["path"] for doc in good
                        for box in doc["boxes"] if box["kind"] == kind})
    lines.append("   %-10s %3d문서" % (kind, len(docs_with)))
  lines.append("")
  lines.append("## 읽을 본문 상자가 있는 문서 (출력 대조의 대상)")
  lines.append("")
  for path in sorted({doc["path"] for doc in good for box in doc["boxes"]
                      if box["kind"] == "body"
                      and box["copy"] in ("Choice", "단독")}):
    doc = [d for d in good if d["path"] == path][0]
    got = [b for b in doc["boxes"] if b["kind"] == "body"
           and b["copy"] in ("Choice", "단독")]
    lines.append("   %-72s %3d상자 %6d자" % (path, len(got),
                                           sum(b["chars"] for b in got)))
  lines.append("")
  return lines


def main() -> int:
  ap = argparse.ArgumentParser()
  ap.add_argument("--paths", nargs="*", default=[os.path.join(
      ROOT, "05_external", "results", "Q81_paths.txt")])
  ap.add_argument("--test", action="store_true", default=True)
  ap.add_argument("--no-test", dest="test", action="store_false")
  ap.add_argument("--json", default=os.path.join(
      ROOT, "05_external", "results", "Q85_src.json"))
  ap.add_argument("--txt", default=os.path.join(
      ROOT, "05_external", "results", "Q85_src.txt"))
  args = ap.parse_args()

  docs = [scan_doc(os.path.join(ROOT, path)) for path in corpus(args)]
  for doc, path in zip(docs, corpus(args)):
    doc["path"] = path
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
