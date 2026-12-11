# -*- coding: utf-8 -*-
"""③ 의 물음 — 원문 상자 글자가 **출력에 몇 번 나가는가** (Q-85 · D-53).

## 어느 방향을 세는가 — **세 갈래 전부** (AGENTS §6.6)

| 횟수 | 뜻 |
|---|---|
| **0번** | 손실 — 원문 상자에 있고 출력에 없다 |
| 1번 | 정상 |
| **2번 이상** | 중복 — 되풀이해 나간다 |

세 갈래를 **같은 표에** 찍고 **한 갈래가 0 이어도 칸을 비우지 않는다.**

## 제품을 쓰는 자리 — **CLI 로만** 돌린다

원문 쪽 셈(`q85_boxsrc.py`)은 제품을 import 하지 않는다. 출력은 제품이
내는 것이므로 이 도구가 `python3 -m word2md` 를 **하위 프로세스로**
돌린다 — import 는 하지 않는다. 결정성을 위해 `--media` 는 늘 같은 자리를
준다 (D-38).

## 단위 — **상자 안의 문단 하나**

D-53 이 상자의 블록을 앵커 문단 **바로 뒤**에 펼치므로 문단이 출력 줄과
맞물리는 가장 작은 조각이다. 상자 전체를 한 문자열로 묶으면 블록 사이에
빈 줄과 표 구분자가 끼어 맞춰 볼 수 없고, 낱말로 쪼개면 본문 글자와
섞여 셈이 무의미해진다.

## 투영 — 비교 전에 글자만 남긴다

출력은 서식을 입힌 것이라(`**굵게**` · `\\|` 이스케이프 · 여러 문단 셀의
`<br>` · 목록 표지) 원문 글자와 **바이트로 같지 않다.** 그래서 양쪽을
같은 규칙으로 투영한다 — `<br>` 꼴을 지우고 **`str.isalnum()` 인 글자만**
남긴다. 공백·따옴표·표식·이스케이프가 모두 사라지므로 서식 때문에
"손실" 로 보이는 일이 없다.

투영이 지우지 못하는 것: 제품이 문단 **가운데에** 글자를 끼워 넣으면
(하이퍼링크의 주소 · 각주 번호 · 그림 alt) 이은 글자가 끊긴다. 그래서
0번으로 찍힌 단위는 **사람이 하나씩 확인해야** 한다 — 이 도구는 그
단위의 전문을 결과 파일에 적는다.

## 좁힌 분모 — 가를 수 있는 단위만

상자 글자가 **본문에도 있으면** 출력의 그 글자가 상자 몫인지 가를 수
없다. 그대로 세면 "2번 이상" 에 거짓 양성이 든다 (F-46 의 계측기 결함이
그 꼴이다). 그래서 단위를 하나 고르는 조건을 **구조로** 둔다.

> 그 투영이 문서의 **원문 글자 단위 집합에서 정확히 한 번** 나타난다.

집합은 모든 파트의 `w:p` 글자 + `docProps` 속성 값이고, **`mc:Fallback`
안의 것은 넣지 않는다** — 사본은 제품이 읽지 않는 같은 글자이므로 넣으면
짝이 있는 상자가 전부 분모에서 빠지고 **사본이 새어 나오는 것을 볼 수
없게 된다** (그것이 2번 이상의 가장 그럴듯한 기제다).

고정 수치(글자 길이 몇 자 이상)로 좁히지 않는다. 짧은 글자는 거의 늘
문서 안에서 유일하지 않아 이 조건에 걸러진다.

## 순서 — F-32 를 **출력 줄에서** 다시 센다

앵커 문단에 읽을 본문 상자가 둘 이상인 묶음마다 ① XML 선언 순서 ②
`(y, x)` 순서 ③ **출력 줄 순서**를 견준다. `offset` 선언이 없는 상자가
있으면 좌표를 견줄 수 없으므로 그 묶음은 따로 센다 — `align` 은 상대
낱말이다.

**순서의 정답을 판정하지 않는다.** 어긋남이 출력에서 보이는지만 센다.

사용법:

    python3 -I 05_external/tools/q85_boxout.py --src <Q85_src.json> \\
        --work <빈 디렉터리>

`--json` 은 단위 전문까지 싣는 **중간 파일**이고 `--groups` 는 묶음만
싣는다 — 저장소에 두는 것은 `--txt` 와 `--groups` 다.

끝값은 늘 0 이다 — 수를 적는 도구이고 판정하지 않는다.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
BR = re.compile(r"<br\s*/?>")
KINDS = ("body", "footnotes", "endnotes", "part", "comments", "기타")
COPIES = ("Choice", "단독", "Fallback")


def proj(text: str) -> str:
  """비교용 투영 — `<br>` 꼴을 지우고 글자·숫자만 남긴다."""
  return "".join(ch for ch in BR.sub("", text) if ch.isalnum())


def convert(path: str, work: str, num: int, tree: str) -> tuple:
  """제품을 **CLI 로** 돌린다. (출력 글자, 사유).

  `tree` 는 `03_src` 의 자리다 — `git archive` 로 꺼낸 **사본**을 겨눌 수
  있어야 한다. 작업 트리를 읽으면 남의 미커밋 변경이 내 수가 된다.
  """
  dst = os.path.join(work, "%03d.md" % num)
  env = dict(os.environ)
  env["PYTHONPATH"] = tree
  done = subprocess.run(
      ["python3", "-m", "word2md", os.path.join(ROOT, path), "-o", dst,
       "--media", os.path.join(work, "media")],
      cwd=ROOT, env=env, capture_output=True, text=True, check=False)
  if done.returncode != 0 or not os.path.isfile(dst):
    return "", "rc=%d %s" % (done.returncode,
                             (done.stderr or "").strip()[:120])
  with open(dst, encoding="utf-8") as handle:
    return handle.read(), ""


def baseline(doc: dict) -> list:
  """유일성을 재는 원문 글자 단위 집합. **사본은 넣지 않는다.**"""
  out = [proj(item["text"]) for item in doc["outside"]
         if not item.get("fallback")]
  for box in doc["boxes"]:
    if box["copy"] == "Fallback":
      continue
    out.extend(proj(para["text"]) for para in box["paras"])
  out.extend(proj(value) for value in doc["props"])
  return [piece for piece in out if piece]


def units(doc: dict, text: str) -> list:
  """단위마다 좁힘 여부와 출력 횟수."""
  base = baseline(doc)
  flat = proj(text)
  lines = text.split("\n")
  flats = [proj(line) for line in lines]
  out = []
  for num, box in enumerate(doc["boxes"]):
    for para in box["paras"]:
      piece = proj(para["text"])
      row = {"box": num, "kind": box["kind"], "copy": box["copy"],
             "lang": box["lang"], "anchor": box["anchor"],
             "part": box["part"], "text": para["text"],
             "chars": len(para["text"]), "proj": len(piece)}
      if not piece:
        row["why"] = "투영이 빈 단위"
        out.append(row)
        continue
      seen = sum(unit.count(piece) for unit in base)
      if box["copy"] == "Fallback":
        seen += 1                      # 사본은 집합 밖이다 — 자기 몫을 더한다
      if seen != 1:
        row["why"] = "문서 안에서 유일하지 않다 (원문 %d번)" % seen
        row["outside_hit"] = any(piece in proj(item["text"])
                                 for item in doc["outside"]
                                 if not item.get("fallback"))
        out.append(row)
        continue
      row["why"] = ""
      row["seen"] = flat.count(piece)
      row["lines"] = [pos for pos, one in enumerate(flats)
                      if piece in one]
      out.append(row)
  return out


def order_groups(doc: dict, rows: list) -> list:
  """앵커마다 상자가 둘 이상인 묶음 — XML · `(y, x)` · 출력 줄."""
  groups = {}
  for num, box in enumerate(doc["boxes"]):
    if box["kind"] != "body" or box["copy"] == "Fallback":
      continue
    groups.setdefault((box["part"], box["anchor"]), []).append((num, box))
  out = []
  for key in sorted(groups):
    members = groups[key]
    if len(members) < 2:
      continue
    withtext = [(num, box) for num, box in members if box["chars"]]
    coords = {num: (box["coord"]["y"], box["coord"]["x"])
              for num, box in members}
    why = sorted({box["coord"]["y_why"] for _, box in members
                  if box["coord"]["y"] is None}
                 | {box["coord"]["x_why"] for _, box in members
                    if box["coord"]["x"] is None})
    ok = all(coords[num][0] is not None and coords[num][1] is not None
             for num, _ in members)
    okt = all(coords[num][0] is not None and coords[num][1] is not None
              for num, _ in withtext)
    xml_all = [num for num, _ in members]
    xml_text = [num for num, _ in withtext]
    place = {"y": None}
    item = {"path": doc["path"], "part": key[0], "anchor": key[1],
            "anchor_text": members[0][1]["anchor_text"],
            "boxes": len(members), "with_text": len(withtext),
            "coord_ok": ok, "coord_ok_text": okt, "coord_why": why,
            "xml": xml_all, "xml_text": xml_text,
            "sorted": sorted(xml_all, key=lambda n: coords[n])
                      if ok else [],
            "sorted_text": sorted(xml_text, key=lambda n: coords[n])
                           if okt else [],
            "coords": {str(n): coords[n] for n, _ in members}}
    item["flip"] = bool(ok and item["sorted"] != xml_all)
    item["flip_text"] = bool(okt and item["sorted_text"] != xml_text)
    # 출력 줄 — 상자마다 **좁힌 단위 가운데 출력에 한 번** 나간 첫 단위
    seat = {}
    for row in rows:
      if row.get("why") or row.get("seen") != 1 or not row.get("lines"):
        continue
      if row["box"] in [num for num, _ in members]:
        seat.setdefault(row["box"], row["lines"][0])
    item["lines"] = {str(num): seat[num] for num in sorted(seat)}
    place = [num for num in sorted(seat, key=lambda n: seat[n])]
    item["out_order"] = place
    item["out_seen"] = len(seat)
    xml_seen = [num for num in xml_all if num in seat]
    item["out_is_xml"] = bool(len(seat) >= 2 and place == xml_seen)
    item["out_vs_sorted"] = bool(
        len(seat) >= 2 and okt
        and place != [num for num in item["sorted"] if num in seat])
    out.append(item)
  return out


def cell(rows: list, kind: str, copy: str) -> dict:
  got = [r for r in rows if r["kind"] == kind and r["copy"] == copy]
  kept = [r for r in got if not r["why"]]
  out = {"units": len(got), "chars": sum(r["chars"] for r in got),
         "kept": len(kept), "kept_chars": sum(r["chars"] for r in kept),
         "empty": len([r for r in got if r["why"] == "투영이 빈 단위"]),
         "notuniq": len([r for r in got
                         if r["why"].startswith("문서 안에서")]),
         "notuniq_chars": sum(r["chars"] for r in got
                              if r["why"].startswith("문서 안에서"))}
  for name, pick in (("zero", lambda n: n == 0), ("one", lambda n: n == 1),
                     ("many", lambda n: n >= 2)):
    hit = [r for r in kept if pick(r["seen"])]
    out[name] = len(hit)
    out[name + "_chars"] = sum(r["chars"] for r in hit)
  return out


def report(docs: list, rows: list, groups: list, failed: list) -> list:
  lines = ["# Q-85 · 원문 상자 글자가 출력에 몇 번 나가는가", ""]
  lines.append("상자 있는 문서 %d · 변환 실패 %d" % (len(docs), len(failed)))
  for path, why in failed:
    lines.append("   실패 %-60s %s" % (path, why))
  lines.append("")
  lines.append("## 출력 횟수 — 세 갈래를 같은 표에 (AGENTS §6.6)")
  lines.append("")
  lines.append("   단위 = 상자 안 문단 하나 · 괄호 안은 원문 글자 수")
  lines.append("")
  head = ("자리/사본", "단위", "글자", "좁힌단위", "좁힌글자", "0번",
          "1번", "2번이상")
  lines.append("   %-16s %6s %7s %8s %8s %12s %12s %12s  비고"
               % head)
  for kind in KINDS:
    for copy in COPIES:
      got = cell(rows, kind, copy)
      note = []
      if kind == "part":
        note.append("정책 몫 — 내보내지 않는다 (AGENTS §5)")
      if copy == "Fallback":
        note.append("사본 — 읽을 쪽과 같은 글자다")
      lines.append("   %-16s %6d %7d %8d %8d %6d(%5d) %6d(%5d) %6d(%5d)  %s"
                   % ("%s/%s" % (kind, copy), got["units"], got["chars"],
                      got["kept"], got["kept_chars"],
                      got["zero"], got["zero_chars"],
                      got["one"], got["one_chars"],
                      got["many"], got["many_chars"],
                      " · ".join(note)))
  lines.append("")
  lines.append("## 좁히며 버린 것 — 자리/사본마다")
  lines.append("")
  lines.append("   %-16s %10s %12s %14s %14s"
               % ("자리/사본", "투영이 빈 단위", "유일하지 않다",
                  "버린 글자(유일X)", "버린 단위 합"))
  for kind in KINDS:
    for copy in COPIES:
      got = cell(rows, kind, copy)
      lines.append("   %-16s %10d %12d %14d %14d"
                   % ("%s/%s" % (kind, copy), got["empty"], got["notuniq"],
                      got["notuniq_chars"], got["empty"] + got["notuniq"]))
  lines.append("")
  lines.append("## 0번 · 2번 이상 — 단위 전문 (사람이 확인할 자리)")
  lines.append("")
  shown = 0
  for row in rows:
    if row["why"] or row["seen"] == 1:
      continue
    shown += 1
    lines.append("   [%s] %s %s 상자#%d 앵커p%d %d번"
                 % ("0번" if row["seen"] == 0 else "%d번" % row["seen"],
                    row["kind"] + "/" + row["copy"], row["path"],
                    row["box"], row["anchor"], row["seen"]))
    lines.append("        %r" % row["text"])
  if not shown:
    lines.append("   없다 — 좁힌 단위 전부가 1번이다")
  lines.append("")
  lines.append("## 순서 — F-32 를 출력 줄에서 다시 센다")
  lines.append("")
  lines.append("   읽을 본문 상자가 2개 이상인 묶음            %d" % len(groups))
  lines.append("   그 묶음이 있는 문서                      %d"
               % len({g["path"] for g in groups}))
  lines.append("   좌표를 견줄 수 있는 묶음 (상자 전부)         %d"
               % len([g for g in groups if g["coord_ok"]]))
  lines.append("   좌표를 견줄 수 없는 묶음                   %d"
               % len([g for g in groups if not g["coord_ok"]]))
  lines.append("   글자 있는 상자가 2개 이상인 묶음            %d"
               % len([g for g in groups if g["with_text"] >= 2]))
  lines.append("   XML 순서 ≠ (y, x) 순서 — 상자 전부          %d"
               % len([g for g in groups if g["flip"]]))
  lines.append("   XML 순서 ≠ (y, x) 순서 — 글자 있는 상자만    %d"
               % len([g for g in groups if g["flip_text"]
                      and g["with_text"] >= 2]))
  seen = [g for g in groups if g["flip_text"] and g["with_text"] >= 2
          and g["out_seen"] >= 2]
  lines.append("   그 가운데 출력 줄에서 자리를 잡은 묶음        %d" % len(seen))
  lines.append("   출력 줄 순서 = XML 순서 인 묶음             %d"
               % len([g for g in seen if g["out_is_xml"]]))
  lines.append("   출력 줄 순서 ≠ (y, x) 순서 인 묶음  **T3**   %d"
               % len([g for g in seen if g["out_vs_sorted"]]))
  lines.append("")
  lines.append("   좌표를 못 읽은 사유 — 묶음 수")
  why = {}
  for group in groups:
    for one in group["coord_why"]:
      why[one] = why.get(one, 0) + 1
  for one in sorted(why):
    lines.append("     %-12s %d" % (one, why[one]))
  if not why:
    lines.append("     없다")
  lines.append("")
  lines.append("### 묶음마다 — XML · (y, x) · 출력 줄")
  lines.append("")
  for group in groups:
    lines.append("   %s %s 앵커p%d — 상자 %d (글자 있는 것 %d)"
                 % (group["path"], group["part"], group["anchor"],
                    group["boxes"], group["with_text"]))
    lines.append("     앵커 글자   %r" % group["anchor_text"])
    lines.append("     XML        %s" % group["xml"])
    lines.append("     (y, x)     %s%s"
                 % (group["sorted"] or "견줄 수 없다",
                    "" if group["coord_ok"]
                    else "  (%s)" % ", ".join(group["coord_why"])))
    lines.append("     글자 있는 것 XML %s · (y, x) %s"
                 % (group["xml_text"],
                    group["sorted_text"] or "견줄 수 없다"))
    lines.append("     출력 줄     %s  (자리 잡은 상자 %d)"
                 % (group["out_order"], group["out_seen"]))
    lines.append("     좌표        %s"
                 % {k: tuple(round(v, 1) if v is not None else None
                             for v in val)
                    for k, val in sorted(group["coords"].items(),
                                         key=lambda kv: int(kv[0]))})
    lines.append("")
  return lines


def main() -> int:
  ap = argparse.ArgumentParser()
  ap.add_argument("--src", default=os.path.join(
      ROOT, "05_external", "results", "Q85_src.json"))
  ap.add_argument("--work", required=True)
  ap.add_argument("--txt", default=os.path.join(
      ROOT, "05_external", "results", "Q85_out.txt"))
  ap.add_argument("--json", default=os.path.join(
      ROOT, "05_external", "results", "Q85_out.json"))
  ap.add_argument("--groups", default=os.path.join(
      ROOT, "05_external", "results", "Q85_groups.json"))
  ap.add_argument("--tree", default=os.path.join(ROOT, "03_src"))
  args = ap.parse_args()

  with open(args.src, encoding="utf-8") as handle:
    every = json.load(handle)
  docs = [d for d in every if d["ok"] and d["boxes"]]
  docs.sort(key=lambda d: d["path"])
  os.makedirs(args.work, exist_ok=True)

  rows, groups, failed = [], [], []
  for num, doc in enumerate(docs):
    text, why = convert(doc["path"], args.work, num, args.tree)
    if why:
      failed.append((doc["path"], why))
      continue
    got = units(doc, text)
    for row in got:
      row["path"] = doc["path"]
    rows.extend(got)
    groups.extend(order_groups(doc, got))

  lines = report(docs, rows, groups, failed)
  with open(args.txt, "w", encoding="utf-8") as handle:
    handle.write("\n".join(lines) + "\n")
  with open(args.json, "w", encoding="utf-8") as handle:
    json.dump({"rows": rows, "groups": groups, "failed": failed},
              handle, ensure_ascii=False, sort_keys=True, indent=1)
    handle.write("\n")
  # 묶음만 따로 — `--json` 은 단위 전문을 싣어 저장소에 두기엔 크다
  with open(args.groups, "w", encoding="utf-8") as handle:
    json.dump(groups, handle, ensure_ascii=False, sort_keys=True, indent=1)
    handle.write("\n")
  print("\n".join(lines))
  return 0


if __name__ == "__main__":
  raise SystemExit(main())
