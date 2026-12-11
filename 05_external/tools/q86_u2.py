# -*- coding: utf-8 -*-
"""묶음에서 **빈 앞머리 수가 어디 있는지** 찾는다 (Q-86 U2 · F-32).

반례 묶음의 앞머리 수가 `1,3,4` 로 `2` 가 빈다. `2` 가 어디 있는지에 따라
그 묶음이 **그림의 조각**일 수 있다 — 조각이면 묶음의 단위(U1)가 결론에
닿는다. 그래서 빈 수를 **기계로** 찾는다.

**제품을 import 하지 않는다.** `zipfile` + `xml.etree` 로 원문만 읽는다.

## 무엇을 세는가 · 무엇을 세지 않는가 (AGENTS §6.6)

세는 것은 **빈 수가 놓인 자리**다. 순서를 채점하지 않고 규칙을 고르지도
않는다. 찾는 자리는 다섯 갈래이고 **0 인 갈래도 적는다** (D-79).

| 갈래 | 뜻 |
|---|---|
| 같은 앵커 문단 | 묶음 안에 있다 (= 빈 수가 아니다) |
| 다른 앵커 문단 | 같은 문서의 다른 문단에 매달린 상자 — **그림의 조각** |
| 글자 없는 도형 | 상자가 없는 도형의 이름 수가 묶음의 이름 틈에 든다 |
| 본문 글자 | 상자 밖 본문 문단이 그 수로 시작한다 |
| 없다 | 어디서도 찾지 못했다 |

**파트는 본문만** 본다. 머리말·꼬리말의 상자는 출력에 나가지 않는다.

사용법:

    python3 -I 05_external/tools/q86_u2.py --doc <문서> --at <앵커 문단>

끝값은 늘 0 이다 — 자리를 적는 도구이고 판정하지 않는다.
"""

from __future__ import annotations

import argparse
import os
import re
import unicodedata
import xml.etree.ElementTree as ET
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
WPD = "{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}"
MC = "{http://schemas.openxmlformats.org/markup-compatibility/2006}"
REL = "{http://schemas.openxmlformats.org/package/2006/relationships}"
LEAD = re.compile(r"^[(\[]?([0-9]{1,3})\s*[).\]:．、.]?(\s|$)")
NAME_NUM = re.compile(r"([0-9]+)")
DEFAULT = ("05_external/data/docx-corpus/files/"
           "b718caa5122a1b4dbe4fa4f43f098c71e4255bb90a9f701be9d52c2662170bf1"
           ".docx")


def lead_number(text: str):
  """글자 앞머리의 수. 낱말 목록을 쓰지 않는다."""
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
  got = NAME_NUM.findall(name or "")
  return int(got[-1]) if got else None


def main_part(zf: zipfile.ZipFile) -> str:
  root = ET.fromstring(zf.read("_rels/.rels"))
  for rel in root.findall(REL + "Relationship"):
    if (rel.get("Type") or "").endswith("/officeDocument"):
      got = rel.get("Target") or ""
      return got.lstrip("/") if got.startswith("/") else got
  return ""


def shapes(path: str) -> tuple:
  """(도형 목록, 본문 문단 목록). 상자 없는 도형도 넣는다."""
  with zipfile.ZipFile(os.path.join(ROOT, path)) as zf:
    root = ET.fromstring(zf.read(main_part(zf)))
  parent = {kid: node for node in root.iter() for kid in node}
  paras = list(root.iter(W + "p"))
  pindex = {id(para): num for num, para in enumerate(paras)}
  body = root.find(W + "body")
  block_at = {}
  for num, block in enumerate(list(body) if body is not None else []):
    for node in block.iter():
      block_at[id(node)] = num

  def up(node, tags):
    cursor = parent.get(node)
    while cursor is not None:
      if cursor.tag in tags:
        return cursor
      cursor = parent.get(cursor)
    return None

  def own_text(node):
    """그 도형 **자기 몫**의 글자 (안긴 상자의 것은 그 상자 몫이다)."""
    return "".join(piece.text or "" for piece in node.iter(W + "t"))

  out = []
  for frame in list(root.iter(WPD + "anchor")) + list(root.iter(WPD
                                                               + "inline")):
    if up(frame, (MC + "Fallback",)) is not None:
      continue
    prop = frame.find(WPD + "docPr")
    para = up(frame, (W + "p",))
    boxes = list(frame.iter(W + "txbxContent"))
    out.append({
        "anchor_p": pindex[id(para)] if para is not None else -1,
        "block": block_at.get(id(frame), -1),
        "name": (prop.get("name") if prop is not None else "") or "",
        "id": (prop.get("id") if prop is not None else "") or "",
        "relh": frame.get("relativeHeight"),
        "boxes": len(boxes),
        "text": "".join(own_text(box) for box in boxes),
    })
  rows = []
  for para in paras:
    if up(para, (W + "txbxContent",)) is not None:
      continue
    if up(para, (MC + "Fallback",)) is not None:
      continue
    rows.append({"p": pindex[id(para)], "block": block_at.get(id(para), -1),
                 "text": own_text(para)})
  return out, rows


def main() -> int:
  ap = argparse.ArgumentParser()
  ap.add_argument("--doc", default=DEFAULT)
  ap.add_argument("--at", type=int, default=286)
  ap.add_argument("--txt", default=os.path.join(
      ROOT, "05_external", "results", "Q86_u2.txt"))
  args = ap.parse_args()
  every, body = shapes(args.doc)
  here = [row for row in every if row["anchor_p"] == args.at
          and row["boxes"]]
  nums = [lead_number(row["text"]) for row in here]
  names = [name_number(row["name"]) for row in here]

  lines = ["# Q-86 · U2 — 묶음의 **빈 앞머리 수**가 어디 있는가", ""]
  lines.append("문서 %s" % args.doc)
  lines.append("앵커 문단 %d · 상자 있는 도형 %d" % (args.at, len(here)))
  lines.append("")
  lines.append("## 묶음 안 — 도형마다")
  lines.append("")
  for row in here:
    lines.append("   %-20s id %-6s relh %-11s 앞머리 수 %-5s %r"
                 % (row["name"][:20], row["id"], row["relh"],
                    lead_number(row["text"]), row["text"][:40]))
  lines.append("")
  known = sorted(num for num in nums if num is not None)
  gap = ([num for num in range(known[0], known[-1] + 1) if num not in known]
         if known else [])
  lines.append("   있는 수 %s · **빈 수 %s**"
               % (",".join(str(num) for num in known),
                  ",".join(str(num) for num in gap) or "없다"))
  tidy = sorted(num for num in names if num is not None)
  namegap = ([num for num in range(tidy[0], tidy[-1] + 1)
              if num not in tidy] if tidy else [])
  lines.append("   이름 속 수 %s · 이름의 틈 %s"
               % (",".join(str(num) for num in tidy),
                  ",".join(str(num) for num in namegap) or "없다"))
  lines.append("")

  lines.append("## 빈 수를 찾는다 — **다섯 갈래 · 0 인 갈래도 적는다**")
  lines.append("")
  for want in gap:
    lines.append("### 빈 수 %d" % want)
    lines.append("")
    same = [row for row in every if row["anchor_p"] == args.at
            and lead_number(row["text"]) == want]
    other = [row for row in every if row["anchor_p"] != args.at
             and lead_number(row["text"]) == want]
    quiet = [row for row in every if not row["boxes"]
             and name_number(row["name"]) in namegap]
    plain = [row for row in body if lead_number(row["text"]) == want]
    lines.append("   같은 앵커 문단        %d" % len(same))
    lines.append("   다른 앵커 문단        %d" % len(other))
    for row in other:
      lines.append("     문단 %-5d 블록 %-5d %-20s id %-6s relh %-11s %r%s"
                   % (row["anchor_p"], row["block"], row["name"][:20],
                      row["id"], row["relh"], row["text"][:40],
                      "  ← **이름 틈에 든다 — 같은 그림의 조각이다**"
                      if name_number(row["name"]) in namegap else ""))
    lines.append("   글자 없는 도형(이름 틈)  %d" % len(quiet))
    for row in quiet:
      lines.append("     문단 %-5d 블록 %-5d %-20s id %-6s"
                   % (row["anchor_p"], row["block"], row["name"][:20],
                      row["id"]))
    lines.append("   본문 글자            %d" % len(plain))
    for row in plain[:5]:
      lines.append("     문단 %-5d 블록 %-5d %r"
                   % (row["p"], row["block"], row["text"][:60]))
    if not (same or other or quiet or plain):
      lines.append("   **찾지 못했다**")
    lines.append("")
  if not gap:
    lines.append("   빈 수가 없다 — 찾을 것이 없다")
    lines.append("")
  with open(args.txt, "w", encoding="utf-8") as handle:
    handle.write("\n".join(lines) + "\n")
  print("\n".join(lines))
  return 0


if __name__ == "__main__":
  raise SystemExit(main())
