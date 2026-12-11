# -*- coding: utf-8 -*-
"""③ 의 순서에 답하는 **오라클을 후보마다 자리 수로** 센다 (Q-85 · F-32).

**0 인 후보도 적는다** — "오라클이 없다 → 사람 결정" 을 ① 에서 두 번
틀렸다 (Q-10). 그래서 후보마다 **분모와 수**를 적는다.

## 어느 방향을 세는가 (AGENTS §6.6)

이 도구는 **오라클이 답하는 자리 수**만 센다 — 손실·중복은 세지 않는다
(`q85_boxout.py` 의 일이다). 그리고 **순서의 정답을 판정하지 않는다.**
오라클이 어느 순서를 지지하는지는 세지만 어느 쪽이 맞다고 적지 않는다.

제품을 import 하지 않는다 — 원문(`zipfile`·`xml.etree`)과 앞선 두 도구의
결과 파일만 읽는다.

## 자리의 뜻

**자리 = 묶음 하나** (앵커 문단에 읽을 본문 상자가 둘 이상). 묶음이
아니면 순서를 물을 것이 없다. 그리고 두 순서(XML · `(y, x)`)가 **같은**
묶음에서는 오라클이 답해도 **가르지 못한다** — 그래서 `역전 묶음에서
답하는 자리` 를 따로 센다. 그것이 수용 기준 **T4** 다.

## 후보 다섯

| 후보 | 어떻게 세는가 |
|---|---|
| ㉠ 골든 4문서 | 그 네 `.docx` 의 `w:txbxContent` 수. 0 이면 답할 자리가 0 이다 |
| ㉡ pandoc | ① 이 기계에 설치됐는가 ② 녹음된 점수 파일이 상자 문서에 닿는가 ③ 같은 이름의 녹음(`.golden.md`·`.native`)이 상자 글자를 담는가 ④ 그 녹음이 **묶음의 상자를 전부** 담아 순서를 말하는가 |
| ㉢ 외부 주석 평문 | 코퍼스에 딸려 온 사람이 만든 정답이 상자 문서·묶음에 닿는가 |
| ㉣ 작성자가 **글자에 적은 차례** | 묶음의 상자 글자가 **앞머리 수**를 가지는가. 가지면 작성자가 차례를 글자로 선언한 것이고 좌표와 **독립**이다 |
| ㉤ 증인 `textbox_sample` | **우리가 일부러 섞어 만든 것**이다. 자리 수에 넣되 일반화 근거가 아님을 같은 칸에 적는다 |

㉣ 의 앞머리 수는 **낱말 목록이 아니라** `unicodedata.digit` 과 숫자
정규식으로 읽는다 — 동그라미 숫자(①)도 표준 데이터베이스가 값을 준다.
사다리를 세 칸으로 나눠 센다: ⓐ 모든 상자가 수를 가진다 · ⓑ 그 수가
서로 다르다 · ⓒ 다르고 빈틈이 없다. **ⓒ 가 가장 엄격하고 ⓐ 가 가장
넓다** — 어느 칸의 수인지 적지 않으면 비교할 수 없다.

`.native` 녹음은 `Str "낱말"` 토큰 열이라 그대로 투영하면 `Str` 이 글자에
섞인다. 그래서 그 꼴은 **겹따옴표 안의 글자만** 모아 읽는다.

사용법:

    python3 -I 05_external/tools/q85_oracle.py --src <Q85_src.json> \\
        --out <Q85_groups.json>

`--out` 은 `Q85_out.json`(단위 전문까지) 도 `Q85_groups.json`(묶음만) 도
받는다.

끝값은 늘 0 이다 — 수를 적는 도구이고 판정하지 않는다.
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import re
import shutil
import unicodedata
import xml.etree.ElementTree as ET
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
LEAD = re.compile(r"^[(\[]?([0-9]{1,3})\s*[).\]:．、.]?(\s|$)")
QUOTED = re.compile(r'"((?:[^"\\]|\\.)*)"')
WITNESS = "00_test/textbox_sample.docx"


def proj(text: str) -> str:
  return "".join(ch for ch in text if ch.isalnum())


def lead_number(text: str):
  """글자 앞머리의 수. 없으면 None."""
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


def recording(name: str) -> str:
  """녹음 한 벌을 투영한 글자. `.native` 는 겹따옴표 안만 모은다."""
  try:
    with open(os.path.join(ROOT, name), encoding="utf-8",
              errors="replace") as handle:
      blob = handle.read()
  except OSError:
    return ""
  if name.endswith(".native"):
    blob = "".join(QUOTED.findall(blob))
  return proj(blob)


def box_pieces(doc: dict, num: int) -> list:
  return [proj(para["text"]) for para in doc["boxes"][num]["paras"]
          if proj(para["text"])]


def verdict(group: dict, order: list) -> str:
  """그 차례가 어느 순서를 지지하는가. 판정이 아니라 대조다."""
  if order == group["xml_text"]:
    return "XML"
  if group["sorted_text"] and order == group["sorted_text"]:
    return "(y, x)"
  if not group["sorted_text"]:
    return "좌표 못 견줌"
  return "둘 다 아니다"


def order_in(flat: str, doc: dict, group: dict):
  """녹음 안에서 묶음 상자들이 나오는 차례. 하나라도 없으면 None."""
  seat = {}
  for num in group["xml_text"]:
    spots = [flat.find(piece) for piece in box_pieces(doc, num)]
    spots = [spot for spot in spots if spot >= 0]
    if not spots:
      return None
    seat[num] = min(spots)
  return [num for num in sorted(seat, key=lambda n: seat[n])]


def golden_boxes() -> list:
  """㉠ — 골든 네 문서의 상자 수."""
  out = []
  for name in sorted(glob.glob(os.path.join(ROOT, "00_test",
                                            "*.golden.md"))):
    doc = name.replace(".golden.md", ".docx")
    count = -1
    if os.path.isfile(doc):
      with zipfile.ZipFile(doc) as zf:
        count = 0
        for part in zf.namelist():
          if not (part.startswith("word/") and part.endswith(".xml")):
            continue
          blob = zf.read(part)
          if b"txbxContent" not in blob:
            continue
          count += len(list(ET.fromstring(blob).iter(W + "txbxContent")))
    out.append((os.path.relpath(doc, ROOT), count))
  return out


def near(path: str, same_dir: bool) -> list:
  """같은 이름의 녹음. `same_dir` 이면 같은 디렉터리만, 아니면 코퍼스 전체."""
  full = os.path.join(ROOT, path)
  if same_dir:
    spots = glob.glob(os.path.splitext(full)[0] + ".*")
  else:
    stem = os.path.basename(path)[: -len(".docx")]
    spots = glob.glob(os.path.join(ROOT, "05_external", "data", "**",
                                   stem + ".*"), recursive=True)
  return sorted(os.path.relpath(spot, ROOT) for spot in spots
                if not spot.endswith(".docx"))


def main() -> int:
  ap = argparse.ArgumentParser()
  ap.add_argument("--src", default=os.path.join(
      ROOT, "05_external", "results", "Q85_src.json"))
  ap.add_argument("--out", default=os.path.join(
      ROOT, "05_external", "results", "Q85_out.json"))
  ap.add_argument("--txt", default=os.path.join(
      ROOT, "05_external", "results", "Q85_oracle.txt"))
  args = ap.parse_args()

  with open(args.src, encoding="utf-8") as handle:
    docs = {d["path"]: d for d in json.load(handle)}
  with open(args.out, encoding="utf-8") as handle:
    got = json.load(handle)
  groups = got if isinstance(got, list) else got["groups"]

  boxdocs = sorted(path for path, doc in docs.items()
                   if doc["ok"] and any(b["kind"] == "body"
                                        and b["copy"] != "Fallback"
                                        for b in doc["boxes"]))
  flips = [g for g in groups if g["flip_text"] and g["with_text"] >= 2]
  outside = [g for g in groups if g["path"] != WITNESS]
  lines = ["# Q-85 · ③ 의 순서 오라클 — 후보마다 자리 수", ""]
  lines.append("자리의 분모")
  lines.append("   읽을 본문 상자가 있는 문서           %3d" % len(boxdocs))
  lines.append("   상자가 2개 이상인 묶음 (자리 전체)     %3d" % len(groups))
  lines.append("   그 가운데 증인 밖                  %3d" % len(outside))
  lines.append("   XML 순서 ≠ (y, x) 순서 인 묶음       %3d" % len(flips))
  lines.append("   그 가운데 증인 밖                  %3d"
               % len([g for g in flips if g["path"] != WITNESS]))
  lines.append("")

  lines.append("## ㉠ 골든 4문서 — 상자 수")
  lines.append("")
  total = 0
  for path, count in golden_boxes():
    total += max(count, 0)
    lines.append("   %-40s %d상자" % (path, count))
  lines.append("   네 문서의 상자 합 %d → **답하는 자리 %d / %d**"
               % (total, total, len(groups)))
  lines.append("")

  for mark, title, same_dir in (("㉡", "pandoc", True),
                                ("㉢", "외부 주석 평문", False)):
    lines.append("## %s %s" % (mark, title))
    lines.append("")
    if mark == "㉡":
      lines.append("   이 기계에 설치됐는가        %s"
                   % ("있다" if shutil.which("pandoc") else "없다"))
      recorded = os.path.join(ROOT, "05_external", "results",
                              "A_pandoc.json")
      cases = []
      if os.path.isfile(recorded):
        with open(recorded, encoding="utf-8") as handle:
          cases = [row.get("case", "") for row in json.load(handle)]
      touch = [p for p in boxdocs
               if os.path.basename(p)[: -len(".docx")] in set(cases)]
      lines.append("   녹음된 점수 파일의 케이스    %d" % len(cases))
      lines.append("   그 가운데 상자 문서        %d / %d"
                   % (len(touch), len(boxdocs)))
      for path in touch:
        lines.append("     %s" % path)
      lines.append("")
    lines.append("   녹음이 상자 글자를 담는가 — 문서마다")
    hit_doc, hit_unit = 0, 0
    for path in boxdocs:
      pieces = [piece for num, box in enumerate(docs[path]["boxes"])
                if box["kind"] == "body" and box["copy"] != "Fallback"
                for piece in box_pieces(docs[path], num)]
      for name in near(path, same_dir):
        flat = recording(name)
        got = sum(1 for piece in pieces if piece in flat)
        if got:
          hit_doc += 1
          hit_unit += got
        lines.append("     %-44s %-40s 담은 단위 %d / %d"
                     % (os.path.basename(path)[:42],
                        os.path.basename(name)[:38], got, len(pieces)))
    lines.append("   상자 글자를 담은 녹음 %d · 담긴 단위 합 %d"
                 % (hit_doc, hit_unit))
    lines.append("")
    lines.append("   묶음의 상자를 **전부** 담아 순서를 말하는 녹음")
    seats, flipseats = 0, 0
    for group in groups:
      doc = docs[group["path"]]
      for name in near(group["path"], same_dir):
        got = order_in(recording(name), doc, group)
        if got is None:
          continue
        seats += 1
        if group in flips and group["path"] != WITNESS:
          flipseats += 1
        lines.append("     %-40s p%-5d %-30s %s"
                     % (os.path.basename(group["path"])[:38],
                        group["anchor"], os.path.basename(name)[:28],
                        verdict(group, got)))
    if not seats:
      lines.append("     없다")
    lines.append("   **답하는 자리 %d / %d** · 역전 묶음에서 %d / %d"
                 % (seats, len(groups), flipseats,
                    len([g for g in flips if g["path"] != WITNESS])))
    lines.append("")

  lines.append("## ㉣ 작성자가 글자에 적은 차례 — 앞머리 수")
  lines.append("")
  lines.append("   %-46s %4s %4s %16s %12s %s"
               % ("묶음", "상자", "역전", "앞머리 수", "지지", "사다리"))
  rung = {"ⓐ 모두 수를 가진다": [], "ⓑ 수가 서로 다르다": [],
          "ⓒ 다르고 빈틈이 없다": []}
  for group in groups:
    doc = docs[group["path"]]
    nums = [lead_number(" ".join(p["text"] for p in doc["boxes"][n]["paras"]))
            for n in group["xml_text"]]
    if not nums or any(n is None for n in nums):
      continue
    rung["ⓐ 모두 수를 가진다"].append(group)
    span = sorted(nums)
    if len(set(nums)) == len(nums):
      rung["ⓑ 수가 서로 다르다"].append(group)
      if span == list(range(span[0], span[0] + len(span))):
        rung["ⓒ 다르고 빈틈이 없다"].append(group)
    step = "ⓒ" if group in rung["ⓒ 다르고 빈틈이 없다"] else (
        "ⓑ" if group in rung["ⓑ 수가 서로 다르다"] else "ⓐ")
    pairs = sorted(zip(nums, group["xml_text"]))   # 겹치면 XML 순서로 깬다
    order = [num for _, num in pairs]
    lines.append("   %-46s %4d %4s %16s %12s %s%s"
                 % ("%s p%d" % (os.path.basename(group["path"])[:34],
                                group["anchor"]),
                    group["with_text"],
                    "예" if group in flips else "아니오",
                    ",".join(str(n) for n in nums)[:16],
                    verdict(group, order), step,
                    "  ← 증인 (우리가 만든 것)"
                    if group["path"] == WITNESS else ""))
  lines.append("")
  for key in ("ⓐ 모두 수를 가진다", "ⓑ 수가 서로 다르다",
              "ⓒ 다르고 빈틈이 없다"):
    got = rung[key]
    flip_out = [g for g in got if g in flips and g["path"] != WITNESS]
    lines.append("   %-20s 자리 %d / %d · 증인 밖 %d · **역전 묶음에서 %d / %d**"
                 % (key, len(got), len(groups),
                    len([g for g in got if g["path"] != WITNESS]),
                    len(flip_out),
                    len([g for g in flips if g["path"] != WITNESS])))
  lines.append("")

  lines.append("## ㉤ 증인 — **우리가 일부러 섞어 만든 것이다**")
  lines.append("")
  wit = [g for g in groups if g["path"] == WITNESS]
  lines.append("   증인 묶음 %d / 전체 묶음 %d — **일반화 근거가 아니다**"
               % (len(wit), len(groups)))
  for group in wit:
    lines.append("     p%-4d 상자 %d · 역전 %s"
                 % (group["anchor"], group["with_text"],
                    "예" if group in flips else "아니오"))
  lines.append("")
  with open(args.txt, "w", encoding="utf-8") as handle:
    handle.write("\n".join(lines) + "\n")
  print("\n".join(lines))
  return 0


if __name__ == "__main__":
  raise SystemExit(main())
