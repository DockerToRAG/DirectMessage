# -*- coding: utf-8 -*-
"""순서 오라클의 **여섯째 후보**와 남은 규칙 후보를 센다 (Q-86 M4 · F-32).

**제품을 import 하지 않는다.** `q86_decl.py` 가 낸 선언 JSON 과 원문
(`zipfile` + `xml.etree`)만 읽는다.

## 무엇을 세는가 · 무엇을 세지 않는가 (AGENTS §6.6)

세는 것은 **오라클이 서는 자리 수**와 **선언이 순서를 말하는 자리 수**다.
채점은 `q86_rules.py` 가 한다 — 이 도구는 **판정하지 않는다.** 그러므로
이 도구 하나로는 어느 규칙이 맞는지 결론할 수 없다.

**0 인 후보도 분모와 함께 적는다** (D-79). "오라클이 없다 → 사람 결정" 을
① 에서 두 번 틀렸으므로(Q-10) 후보마다 수를 적는다.

## 낱말 목록을 쓰는 칸이 있다 — **측정에만 쓴다**

차례 낱말(`먼저`·`다음`·`마지막`)과 본문이 그림을 가리키는 글
(`왼쪽부터`·`위에서부터`)은 낱말 목록 없이 찾을 수 없다. AGENTS §6.5 가
금지한 것은 **판정에 낱말 목록을 쓰는 것**이고, 여기서는 "그런 글이 몇
자리에 있는가" 를 세기만 한다. 이 목록을 제품 규칙으로 쓰지 않는다 —
그리고 목록에 없는 낱말은 **세지 못한다**(이 도구의 한계다).

## 본문의 어디를 보는가 — **고정 수치를 쓰지 않는다**

앵커의 **최상위 블록**과 그 **바로 앞·뒤 블록**을 본다 (구조로 센다 ·
"몇 자" 나 "몇 문단" 이 아니다). 상자 안 글자는 빼고 본문 글자만 본다.

사용법:

    python3 -I 05_external/tools/q86_more.py --decl <Q86_decl.json> \\
        --txt <나올 TXT>

끝값은 늘 0 이다 — 수를 적는 도구이고 판정하지 않는다.
"""

from __future__ import annotations

import argparse
import collections
import json
import os
import re
import shutil
import xml.etree.ElementTree as ET
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
REL = "{http://schemas.openxmlformats.org/package/2006/relationships}"
NUM = re.compile(r"([0-9]+)")
WITNESS = "00_test/textbox_sample.docx"

# **측정 전용 낱말 목록** — 제품 규칙으로 쓰지 않는다 (머리말 참조)
STEP_WORDS = ("먼저", "우선", "다음", "그다음", "이어", "마지막", "끝으로",
              "첫째", "둘째", "셋째", "넷째",
              "first", "next", "then", "finally", "last", "second", "third")
POINT_WORDS = ("왼쪽부터", "왼쪽에서", "위에서부터", "위에서 아래", "시계",
               "차례", "순서", "순으로", "아래 그림", "위 그림", "다음 그림",
               "left to right", "clockwise", "in order", "following figure",
               "figure above", "figure below")


def groups_of(docs: list) -> list:
  """앵커 문단 단위 묶음. **판정은 하지 않는다** — 판정은
  `q86_rules.py` 의 `judge()` 한 곳이다."""
  out = []
  for doc in docs:
    if not doc["ok"]:
      continue
    bucket = collections.defaultdict(list)
    for box in doc["boxes"]:
      if box["copy"] == "Fallback":
        continue
      bucket[box["anchor_p"]].append(box)
    for key in sorted(bucket):
      if len(bucket[key]) >= 2:
        out.append({"path": doc["path"], "key": key, "boxes": bucket[key]})
  return out


def main_part(zf: zipfile.ZipFile) -> str:
  try:
    root = ET.fromstring(zf.read("_rels/.rels"))
  except (KeyError, ET.ParseError):
    return ""
  for rel in root.findall(REL + "Relationship"):
    if (rel.get("Type") or "").endswith("/officeDocument"):
      got = rel.get("Target") or ""
      return got.lstrip("/") if got.startswith("/") else got
  return ""


def body_near(path: str, blocks: set) -> str:
  """그 블록과 **바로 앞·뒤 블록**의 본문 글자 (상자 안은 뺀다)."""
  with zipfile.ZipFile(os.path.join(ROOT, path)) as zf:
    name = main_part(zf)
    root = ET.fromstring(zf.read(name))
  body = root.find(W + "body")
  if body is None:
    return ""
  kids = list(body)
  want = set()
  for num in blocks:
    want.update({num - 1, num, num + 1})
  out = []
  for num, block in enumerate(kids):
    if num not in want:
      continue
    parent = {kid: node for node in block.iter() for kid in node}
    for node in block.iter(W + "t"):
      cursor, inside = parent.get(node), False
      while cursor is not None:
        if cursor.tag == W + "txbxContent":
          inside = True
          break
        cursor = parent.get(cursor)
      if not inside:
        out.append(node.text or "")
  return "".join(out)


def hits(text: str, words) -> list:
  low = text.lower()
  return [word for word in words if word.lower() in low]


def main() -> int:
  ap = argparse.ArgumentParser()
  ap.add_argument("--decl", default=os.path.join(
      ROOT, "05_external", "results", "Q86_decl.json"))
  ap.add_argument("--txt", default=os.path.join(
      ROOT, "05_external", "results", "Q86_more.txt"))
  args = ap.parse_args()
  with open(args.decl, encoding="utf-8") as handle:
    docs = json.load(handle)
  groups = groups_of(docs)
  outside = [g for g in groups if g["path"] != WITNESS]

  lines = ["# Q-86 · M4 — 오라클의 **여섯째 후보**와 남은 규칙 후보", ""]
  lines.append("분모 — 묶음 %d (증인 밖 %d) · 상자 %d"
               % (len(groups), len(outside),
                  sum(len(g["boxes"]) for g in groups)))
  lines.append("")

  lines.append("## 오라클 후보 — **0 인 후보도 적는다**")
  lines.append("")
  lines.append("   %-34s %10s %10s %s"
               % ("후보", "닿는 자리", "순서를 말함", "비고"))

  rows = []
  # ㉥ 상자 글자 안의 차례 낱말
  touch, says, where = 0, 0, []
  for group in groups:
    got = [hits(box["text"], STEP_WORDS) for box in group["boxes"]]
    if any(got):
      touch += 1
      where.append((group, [",".join(piece) for piece in got]))
    if all(got):
      says += 1
  rows.append(("㉥ 상자 글자의 차례 낱말", touch, says,
               "낱말 목록으로 센다 — 목록 밖은 못 센다"))
  words_detail = where

  # ㉦ 본문이 그림을 가리키는 글
  touch, says, near_detail = 0, 0, []
  for group in groups:
    text = body_near(group["path"], {box["block"] for box in group["boxes"]})
    got = hits(text, POINT_WORDS)
    if got:
      touch += 1
      near_detail.append((group, got, text))
  rows.append(("㉦ 본문이 그림을 가리키는 글", touch, says,
               "가리키기만 하면 순서를 **말하지 않는다** — 사람이 읽어야 한다"))

  # ㉧ 상자 안 그림 파일 이름
  touch = len([g for g in groups if any(b["blips"] for b in g["boxes"])])
  says = len([g for g in groups
              if all(b["blips"] for b in g["boxes"])
              and len({tuple(b["blips"]) for b in g["boxes"]})
              == len(g["boxes"])])
  rows.append(("㉧ 상자 안 그림 파일 이름", touch, says,
               "파일 이름의 수는 **넣은 차례**가 아니라 관계 차례다"))

  # ㉨ 대체 글 `@descr`
  touch = len([g for g in groups
               if any(b["decl"]["doc_descr"] for b in g["boxes"])])
  says = len([g for g in groups
              if all(b["decl"]["doc_descr"] for b in g["boxes"])])
  rows.append(("㉨ 대체 글 `wp:docPr/@descr`", touch, says, "—"))

  # ㉩ 변경 추적 삽입 시각
  touch = len([g for g in groups if any(b["ins"] for b in g["boxes"])])
  says = len([g for g in groups if all(b["ins"] for b in g["boxes"])])
  rows.append(("㉩ 변경 추적 `w:ins/@w:date`", touch, says,
               "있으면 **편집 차례**를 선언한다"))

  # ㉪ 책갈피 이름
  touch = len([g for g in groups if any(b["marks"] for b in g["boxes"])])
  says = len([g for g in groups if all(b["marks"] for b in g["boxes"])])
  rows.append(("㉪ 상자 안 책갈피 이름", touch, says, "—"))

  # ㉫ pandoc 설치
  rows.append(("㉫ pandoc 을 돌려 본다", 0, 0,
               "이 기계에 %s" % ("있다" if shutil.which("pandoc")
                              else "**없다** — 돌려 볼 수 없다")))
  # ㉬ 원본의 다른 판본
  rows.append(("㉬ 원본의 PDF·HTML 판본", 0, 0,
               "저장소에 없다 · 네트워크 금지 (AGENTS §2)"))
  for name, touch, says, note in rows:
    lines.append("   %-34s %10d %10d %s" % (name, touch, says, note))
  lines.append("")

  if words_detail:
    lines.append("### ㉥ 차례 낱말이 걸린 자리 — 사람이 읽을 자료")
    lines.append("")
    for group, got in words_detail:
      lines.append("   %-44s 자리 %-5d %s"
                   % (os.path.basename(group["path"])[:42], group["key"],
                      " | ".join("%s→[%s]" % (box["text"][:18], piece)
                                 for box, piece in zip(group["boxes"], got))))
    lines.append("")
  if near_detail:
    lines.append("### ㉦ 본문이 가리키는 글이 걸린 자리 — 사람이 읽을 자료")
    lines.append("")
    for group, got, text in near_detail:
      lines.append("   %-44s 자리 %-5d 낱말 %s"
                   % (os.path.basename(group["path"])[:42], group["key"],
                      ",".join(got)))
      lines.append("     본문 %r" % text[:160])
    lines.append("")

  lines.append("## 남은 규칙 후보 — 선언이 **순서를 말하는가**")
  lines.append("")
  lines.append("   %-30s %8s %8s %8s %s"
               % ("선언", "있는 묶음", "값이 갈림", "값이 같다",
                  "차례가 선언됐는가"))
  flags = [("`@behindDoc`", "behind"), ("`@layoutInCell`", "layout_in_cell"),
           ("`@allowOverlap`", "allow_overlap"),
           ("`@simplePos`", "simple_pos"), ("`@locked`", "locked"),
           ("감싸기 꼴 `wrap*`", "wrap")]
  for title, key in flags:
    have = [g for g in groups
            if all(b["decl"][key] not in (None, "") for b in g["boxes"])]
    split = [g for g in have
             if len({b["decl"][key] for b in g["boxes"]}) > 1]
    lines.append("   %-30s %8d %8d %8d %s"
                 % (title, len(have), len(split), len(have) - len(split),
                    "아니다 — 참·거짓과 꼴에는 서열이 없다"))
  wgp = [g for g in groups if all(b["shape"]["in_wgp"] for b in g["boxes"])]
  one = [g for g in wgp if len({b["drawing"] for b in g["boxes"]}) == 1]
  same = len([g for g in one
              if [b["shape"]["wgp_child"] for b in g["boxes"]]
              == sorted(b["shape"]["wgp_child"] for b in g["boxes"])])
  lines.append("   %-30s %8d %8d %8d %s"
               % ("`wpg:wgp` 자식 차례", len(wgp), len(one),
                  len(wgp) - len(one),
                  "그렇다 — 다만 XML 순서와 같은 자리 %d / %d" % (same, len(one))))
  rsid = [g for g in groups
          if all(b["rsid_run"] or b["rsid_para"] for b in g["boxes"])]
  tie = [g for g in rsid
         if len({b["rsid_run"] or b["rsid_para"] for b in g["boxes"]})
         < len(g["boxes"])]
  lines.append("   %-30s %8d %8d %8d %s"
               % ("`w:rsid*` 값", len(rsid), len(rsid) - len(tie), len(tie),
                  "아니다 — 값에 차례가 선언돼 있지 않다"))
  lines.append("")
  lines.append("   `w:settings` 의 `w:rsids` 목록 차례를 편집 차례로 읽는 길은"
               " **쓰지 않았다** — 그 차례의 뜻이 선언돼 있지 않다")
  lines.append("")
  with open(args.txt, "w", encoding="utf-8") as handle:
    handle.write("\n".join(lines) + "\n")
  print("\n".join(lines))
  return 0


if __name__ == "__main__":
  raise SystemExit(main())
