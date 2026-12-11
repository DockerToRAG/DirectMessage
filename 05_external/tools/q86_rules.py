# -*- coding: utf-8 -*-
"""글상자 순서의 **후보 규칙을 오라클로 채점한다** (Q-86 · F-32 · D-114).

**제품을 import 하지 않는다.** `q86_decl.py` 가 원문에서 꺼낸 선언 JSON 과
코퍼스에 딸려 온 평문(녹음·주석)만 읽는다. 제품의 출력 순서는 이미
Q-85 가 쟀다 — 거기서 **출력 줄 순서가 언제나 XML 순서**임을 확인했으므로
이 도구의 `R0`(XML 순서)이 곧 지금 제품의 순서다.

## 무엇을 세는가 · 무엇을 세지 않는가 (AGENTS §6.6)

세는 것은 **순서**이므로 0번·1번·2번 이상의 세 갈래가 아니다. 대신
규칙마다 **맞다 / 틀리다 / 답할 수 없다** 를 같은 표에 **셋 다** 적는다.
한 갈래가 0 이어도 칸을 비우지 않는다 (D-79).

세지 않는 것:

- **어느 규칙을 채택할지 판정하지 않는다.** 수를 내고 판정은 사람 몫이다
  (F-32 의 사람 승인 ㉡)
- 제품을 고치는 방법을 설계하지 않는다
- `Rf`(작성자 앞머리 수)를 **작성자 앞머리 수로 채점하지 않는다** —
  자명하게 100% 가 되어 아무것도 확인하지 않는다. 그 칸은 **비운다**

## 판정은 **한 곳**에서만 한다 — `judge()`

규칙이 내는 열쇠 `k` 와 오라클이 내는 값 `o` 의 쌍만 본다.

| 어떤 쌍이 있으면 | 판정 |
|---|---|
| `k_i < k_j` 인데 `o_i > o_j` | **틀리다** |
| `k_i == k_j` 인데 `o_i != o_j` | **답할 수 없다** (동점 — 가름이 뒤집기에 달렸다) |
| 열쇠가 **없는** 상자가 있다 | **답할 수 없다** (선언 없음) |
| 그 밖 | **맞다** |

동점을 XML 순서로 깨고 "맞다" 로 적지 않는다 — 그러면 **규칙이 아니라
뒤집기 방법이 답을 낸 것**이 보이지 않는다. 오라클 쪽 동점(같은 수가 둘)
은 허용한다 — 그때는 둘의 앞뒤를 묻지 않는 것이 오라클의 뜻이다.

## 띠(`Rb`)의 폭은 **고정 수치가 아니다**

상자의 선언된 높이에서 유도한다 (AGENTS §4).

    h = wp:extent/@cy (EMU → pt)
    상자 i, j 가 같은 띠  ⟺  y_i < y_j + h_j  그리고  y_j < y_i + h_i
    (세로 구간 [y, y+h] 가 겹친다 · 겹침 관계의 추이 닫힘으로 띠를 만든다)
    띠의 차례는 그 띠의 가장 작은 y

## 자리 선언의 **기준점**을 지킨다

`wp:positionV/@relativeFrom` 이 `paragraph`·`line` 이면 값의 원점이 앵커
문단이다. 앵커가 다른 상자끼리 `y` 를 견주면 **다른 원점의 수를 비교**하는
것이므로 `Ra`·`Rb` 의 열쇠를 **없음**으로 둔다 (최상위 블록 단위에서만
생긴다). 도형 안 좌표(`Rg`)도 같은 `wpg:wgp` 안에서만 견준다.

## 오라클

| 종류 | 어떻게 서는가 |
|---|---|
| 골든 | `00_test/*.golden.md` — 우리 정답지 |
| pandoc | `05_external/data/pandoc/**` 의 같은 줄기 녹음 (`.golden.md`·`.native`) |
| 외부 주석 | `05_external/data/**/annotations/**` 과 코퍼스에 딸려 온 평문 |
| 작성자 앞머리 수 | 상자 글자 앞머리의 수. **사다리 둘로 센다** — ⓐ 모두 수를 가진다 · ⓒ 다르고 빈틈이 없다. ⓐ 에는 **수량**(`83чел.`·`424 семьий`)이 섞이고 ⓒ 가 그것을 걸러낸다 |
| 증인 | `00_test/textbox_sample.docx` — **우리가 일부러 섞어 만든 것이다.** 따로 센다 |

녹음·주석 오라클은 **구조로 좁힌다** — 묶음의 모든 상자 글자가 그 평문에
**정확히 한 번** 나오고, 상자끼리 글자가 서로 달라야 선다. 짧은 글자가
큰 평문에서 우연히 걸리는 것을 고정 수치(몇 자 이상) 없이 막는다.

`.native` 는 `Str "낱말"` 토큰 열이라 **겹따옴표 안만** 모아 읽는다.
이진 꼴(xlsx·parquet)은 UTF-8 로 풀리지 않으므로 읽지 않고 센다.

사용법:

    python3 -I 05_external/tools/q86_rules.py --decl <Q86_decl.json> \\
        --txt <나올 TXT> --json <나올 JSON>

끝값은 늘 0 이다 — 수를 적는 도구이고 판정하지 않는다.
"""

from __future__ import annotations

import argparse
import collections
import glob
import itertools
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
EMU_PER_PT = 12700.0
NAME_NUM = re.compile(r"([0-9]+)")
QUOTED = re.compile(r'"((?:[^"\\]|\\.)*)"')
WITNESS = "00_test/textbox_sample.docx"
UNITS = (("앵커 문단", "anchor_p"), ("최상위 블록", "block"))
# **0 인 종류도 표에 남긴다** — 자리 수가 0 이면 그것이 결론의 일부다
KINDS = ("골든", "pandoc", "외부 주석", "우리 자료",
         "작성자 수 ⓐ", "작성자 수 ⓒ")


def proj(text: str) -> str:
  """글자만 남긴 투영 — 서식·이스케이프가 섞이지 않게 한다."""
  return "".join(ch for ch in text if ch.isalnum())


def name_number(name):
  """도형 이름 속 **마지막 수**. 없으면 None."""
  if not name:
    return None
  got = NAME_NUM.findall(name)
  return int(got[-1]) if got else None


def groups_of(docs: list, unit: str) -> list:
  """단위 하나로 묶는다. 상자 둘 이상인 자리만 묶음이다."""
  out = []
  for doc in docs:
    if not doc["ok"]:
      continue
    bucket = collections.defaultdict(list)
    for box in doc["boxes"]:
      if box["copy"] == "Fallback":
        continue
      bucket[box[unit]].append(box)
    for key in sorted(bucket):
      if len(bucket[key]) >= 2:
        out.append({"path": doc["path"], "unit": unit, "key": key,
                    "boxes": bucket[key]})
  return out


def _origin_ok(boxes: list, axis: str) -> bool:
  """그 축의 값을 서로 견줄 수 있는가 — 기준점이 같아야 한다."""
  rels = {box["decl"][axis]["rel"] for box in boxes}
  if len(rels) > 1:
    return False
  if rels & {"paragraph", "line"}:
    return len({box["anchor_p"] for box in boxes}) == 1
  return True


def key_xml(boxes):
  return [box["box"] for box in boxes], ""


def _x_usable(boxes) -> bool:
  """가로를 쓸 수 있는가. **못 쓰면 같은 세로는 동점**이 된다 —
  `align` 은 서열이 없고(`C3_txbx.txt`) 기준점이 섞이면 원점이 다르다."""
  return (_origin_ok(boxes, "x")
          and all(box["decl"]["x"]["pt"] is not None for box in boxes))


def key_yx(boxes):
  """`(y, x)` 오름. 가로를 쓸 수 없으면 **세로만**으로 매긴다 — 그러면
  같은 세로가 동점이 되고 판정은 `judge()` 가 동점으로 다룬다."""
  if not _origin_ok(boxes, "y"):
    return [None] * len(boxes), "세로 기준점 섞임"
  if any(box["decl"]["y"]["pt"] is None for box in boxes):
    return [None] * len(boxes), "세로 좌표 선언 없음"
  wide = _x_usable(boxes)
  return [(box["decl"]["y"]["pt"],
           box["decl"]["x"]["pt"] if wide else 0.0) for box in boxes], ""


def key_band(boxes):
  """띠 — 세로 구간이 겹치는 상자를 한 띠로 묶고 띠 안에서 `x` 오름."""
  if not _origin_ok(boxes, "y"):
    return [None] * len(boxes), "세로 기준점 섞임"
  span = []
  for box in boxes:
    top, cy = box["decl"]["y"]["pt"], box["decl"]["cy"]
    if top is None or cy is None:
      return [None] * len(boxes), "세로 좌표 또는 높이 선언 없음"
    span.append((top, top + cy / EMU_PER_PT))
  wide = _x_usable(boxes)
  band = list(range(len(boxes)))
  changed = True
  while changed:                         # 겹침 관계의 추이 닫힘
    changed = False
    for i, j in itertools.combinations(range(len(boxes)), 2):
      if span[i][0] < span[j][1] and span[j][0] < span[i][1]:
        low = min(band[i], band[j])
        if band[i] != low or band[j] != low:
          old = {band[i], band[j]}
          for num in range(len(boxes)):
            if band[num] in old:
              band[num] = low
          changed = True
  floor = {}
  for num, mark in enumerate(band):
    floor[mark] = min(floor.get(mark, span[num][0]), span[num][0])
  rank = {mark: num for num, mark in enumerate(
      sorted(floor, key=lambda m: (floor[m], m)))}
  return [(rank[band[num]],
           boxes[num]["decl"]["x"]["pt"] if wide else 0.0)
          for num in range(len(boxes))], ""


def key_relh(boxes):
  return [box["decl"]["relh"] for box in boxes], "relativeHeight 선언 없음"


def key_name(boxes):
  return ([name_number(box["decl"]["doc_name"]) for box in boxes],
          "이름에 수가 없다")


def key_docid(boxes):
  out = []
  for box in boxes:
    got = box["decl"]["doc_id"]
    try:
      out.append(int(got))
    except (TypeError, ValueError):
      out.append(None)
  return out, "docPr/@id 선언 없음"


def key_lead(boxes):
  return [box["lead"] for box in boxes], "앞머리 수 없다"


def key_shape(boxes):
  """도형 안 좌표 — **같은 `wpg:wgp`** 안에서만 견준다."""
  if not all(box["shape"]["in_wgp"] for box in boxes):
    return [None] * len(boxes), "그림 묶음 안이 아니다"
  if len({box["drawing"] for box in boxes}) > 1:
    return [None] * len(boxes), "다른 그림이다"
  out = []
  for box in boxes:
    off = box["shape"]["off_y"], box["shape"]["off_x"]
    out.append(None if off[0] is None or off[1] is None else off)
  return out, "a:xfrm/a:off 선언 없음"


def key_rsid(boxes):
  """편집 차례 — `w:rsid` 는 **차례를 선언하지 않는다.** 16진 값으로
  매겨 보고 결과를 적는다 (뜻이 없을 수 있음을 보고서가 적는다)."""
  out = []
  for box in boxes:
    got = box["rsid_run"] or box["rsid_para"]
    try:
      out.append(int(got, 16))
    except (TypeError, ValueError):
      out.append(None)
  return out, "rsid 선언 없음"


RULES = [
    ("R0", "XML 순서 (지금 · 영점)", key_xml),
    ("Ra", "(y, x) 오름", key_yx),
    ("Rb", "띠(겹침) 안에서 x 오름", key_band),
    ("Rc", "relativeHeight 오름", key_relh),
    ("Rd", "도형 이름 속 수", key_name),
    ("Re", "docPr/@id 오름", key_docid),
    ("Rf", "작성자 앞머리 수", key_lead),
    ("Rg", "도형 안 좌표 (wpg 자식)", key_shape),
    ("Rh", "rsid 값 오름", key_rsid),
]


def judge(keys: list, oracle: list) -> tuple:
  """**판정은 여기 한 곳에서만 한다.** (판정, 사유)."""
  if any(key is None for key in keys):
    return "답할 수 없다", "선언 없음"
  split = False
  for i, j in itertools.combinations(range(len(keys)), 2):
    if keys[i] == keys[j]:
      if oracle[i] != oracle[j]:
        split = True
      continue
    low, high = (i, j) if keys[i] < keys[j] else (j, i)
    if oracle[low] > oracle[high]:
      return "틀리다", ""
  if split:
    return "답할 수 없다", "동점"
  return "맞다", ""


def read_text(path: str):
  """평문 한 벌. UTF-8 로 풀리지 않으면 None (이진 꼴)."""
  try:
    with open(path, "rb") as handle:
      blob = handle.read()
  except OSError:
    return None
  try:
    text = blob.decode("utf-8")
  except UnicodeDecodeError:
    return None
  if path.endswith(".native"):
    text = "".join(QUOTED.findall(text))
  return proj(text)


def recordings(path: str) -> list:
  """(종류, 경로) — 같은 줄기의 평문. 종류는 자리로 가른다."""
  stem = os.path.basename(path)
  stem = stem[: -len(".docx")] if stem.endswith(".docx") else stem
  spots = set()
  for pattern in (os.path.join(ROOT, "00_test", "**", stem + ".*"),
                  os.path.join(ROOT, "05_external", "data", "**",
                               stem + ".*")):
    spots.update(glob.glob(pattern, recursive=True))
  spots.update(glob.glob(os.path.join(
      ROOT, os.path.dirname(path), stem + ".*")))
  out = []
  for spot in sorted(spots):
    rel = os.path.relpath(spot, ROOT)
    if rel.endswith(".docx"):
      continue
    if rel.startswith("00_test" + os.sep):
      kind = "골든" if rel.endswith(".golden.md") else "우리 자료"
    elif "annotations" in rel.split(os.sep):
      kind = "외부 주석"
    elif os.path.join("data", "pandoc") in rel:
      kind = "pandoc"
    else:
      kind = "외부 주석"
    out.append((kind, rel))
  return out


def recording_oracle(group: dict, flat: str):
  """녹음이 묶음의 순서를 말하는가. 말하면 자리 값 목록."""
  pieces = [proj(box["text"]) for box in group["boxes"]]
  if any(not piece for piece in pieces):
    return None, "상자 글자가 비었다"
  if len(set(pieces)) != len(pieces):
    return None, "상자끼리 글자가 같다"
  seats = []
  for piece in pieces:
    if flat.count(piece) != 1:
      return None, "평문에 없거나 두 번 이상 나온다"
    seats.append(flat.find(piece))
  return seats, ""


def lead_rungs(group: dict) -> dict:
  """작성자 앞머리 수의 사다리. ⓐ 모두 · ⓑ 다르다 · ⓒ 빈틈 없다."""
  nums = [box["lead"] for box in group["boxes"]]
  out = {"nums": nums, "a": False, "b": False, "c": False}
  if any(num is None for num in nums):
    return out
  out["a"] = True
  if len(set(nums)) == len(nums):
    out["b"] = True
    span = sorted(nums)
    out["c"] = span == list(range(span[0], span[0] + len(span)))
  return out


def flip(group: dict) -> str:
  """XML 순서와 `(y, x)` 순서가 어긋나는가. 셋 가운데 하나."""
  keys, _ = key_yx(group["boxes"])
  if any(key is None for key in keys):
    return "견줄 수 없다"
  order = sorted(range(len(keys)), key=lambda num: (keys[num], num))
  return "역전" if order != list(range(len(keys))) else "같다"


def flip_modes(boxes: list) -> dict:
  """**견주는 방식 셋**에서 역전 판정. 옛 수와 어긋나는 까닭이 여기 있다.

  | 이름 | 두 축을 다 요구하는가 | 기준점을 보는가 |
  |---|---|---|
  | ㄱ | 그렇다 | 보지 않는다 (옛 도구 `txbx_order.py` · Q-85) |
  | ㄴ | 그렇다 | 본다 |
  | ㄷ | 아니다 — 세로만으로도 가른다 | 본다 (이 도구) |
  """
  out = {}
  flat = [(box["decl"]["y"]["pt"], box["decl"]["x"]["pt"]) for box in boxes]
  both = all(pair[0] is not None and pair[1] is not None for pair in flat)
  for name, keys in (
      ("ㄱ", flat if both else None),
      ("ㄴ", flat if both and _origin_ok(boxes, "y")
       and _origin_ok(boxes, "x") else None),
      ("ㄷ", key_yx(boxes)[0])):
    if keys is None or any(key is None for key in keys):
      out[name] = "견줄 수 없다"
      continue
    order = sorted(range(len(keys)), key=lambda num: (keys[num], num))
    out[name] = "역전" if order != list(range(len(keys))) else "같다"
  return out


def signature(group: dict) -> tuple:
  """같은 그림이 한 문서에 여러 번 나온 것을 **한 벌로** 센다."""
  return (group["path"],
          tuple(sorted(proj(box["text"]) for box in group["boxes"])),
          tuple(sorted(str(box["decl"]["doc_name"])
                       for box in group["boxes"])))


def oracles_of(group: dict) -> list:
  """그 묶음에서 서는 오라클 — (종류, 값 목록, 근거)."""
  out = []
  rung = lead_rungs(group)
  if rung["a"]:
    out.append(("작성자 수 ⓐ", rung["nums"], "앞머리 수 모두"))
  if rung["c"]:
    out.append(("작성자 수 ⓒ", rung["nums"], "앞머리 수 · 빈틈 없다"))
  for kind, rel in recordings(group["path"]):
    flat = read_text(os.path.join(ROOT, rel))
    if flat is None:
      continue
    seats, _ = recording_oracle(group, flat)
    if seats is not None:
      out.append((kind, seats, rel))
  return out


def tally(groups: list) -> dict:
  """규칙 × 오라클 종류 × 판정. 사람이 읽을 표의 재료."""
  rows = []
  for group in groups:
    stand = oracles_of(group)
    item = {"path": group["path"], "key": group["key"],
            "boxes": len(group["boxes"]), "flip": flip(group),
            "witness": group["path"] == WITNESS,
            "sig": signature(group), "oracles": [], "rules": {}}
    for name, _, keyfn in RULES:
      keys, why = keyfn(group["boxes"])
      item["rules"][name] = {"keys": [list(k) if isinstance(k, tuple)
                                      else k for k in keys], "why": why}
    for kind, values, where in stand:
      marks = {}
      for name, _, keyfn in RULES:
        keys, why = keyfn(group["boxes"])
        if name == "Rf" and kind.startswith("작성자 수"):
          marks[name] = ["자기 채점 불가", "오라클을 규칙으로 쓸 수 없다"]
          continue
        got, note = judge(keys, values)
        if got == "답할 수 없다" and note == "선언 없음":
          note = why or note
        marks[name] = [got, note]
      item["oracles"].append({"kind": kind, "where": where,
                              "values": values, "marks": marks})
    rows.append(item)
  return rows


def unit_table(docs: list) -> list:
  """U1 — 두 단위를 **나란히**. 바뀐 묶음을 하나씩 적는다."""
  lines = ["## U1 · 묶음의 단위를 둘로 재서 나란히", ""]
  lines.append("   %-12s %6s %6s %6s %10s %6s"
               % ("단위", "묶음", "문서", "상자", "좌표견줌", "역전"))
  spots = {}
  for title, unit in UNITS:
    groups = groups_of(docs, unit)
    marks = [flip(group) for group in groups]
    spots[unit] = groups
    lines.append("   %-12s %6d %6d %6d %10d %6d"
                 % (title, len(groups), len({g["path"] for g in groups}),
                    sum(len(g["boxes"]) for g in groups),
                    len([m for m in marks if m != "견줄 수 없다"]),
                    len([m for m in marks if m == "역전"])))
  lines.append("")
  lines.append("   바뀐 묶음 — 앵커 문단 단위에 없고 최상위 블록 단위에 있는 것")
  seen = {(g["path"], tuple(sorted(b["box"] for b in g["boxes"])))
          for g in spots["anchor_p"]}
  changed = 0
  for group in spots["block"]:
    mark = (group["path"], tuple(sorted(b["box"] for b in group["boxes"])))
    if mark in seen:
      continue
    changed += 1
    lines.append("     %-44s 블록 %-5d 상자 %d · 앵커 문단 %s · %s"
                 % (os.path.basename(group["path"])[:42], group["key"],
                    len(group["boxes"]),
                    ",".join(str(num) for num in sorted(
                        {b["anchor_p"] for b in group["boxes"]})),
                    flip(group)))
  if not changed:
    lines.append("     없다")
  lines.append("")
  lines.append("   사라진 묶음 — 앵커 문단 단위에 있고 블록 단위에 없는 것")
  seen2 = {(g["path"], tuple(sorted(b["box"] for b in g["boxes"])))
           for g in spots["block"]}
  gone = 0
  for group in spots["anchor_p"]:
    mark = (group["path"], tuple(sorted(b["box"] for b in group["boxes"])))
    if mark in seen2:
      continue
    gone += 1
    lines.append("     %-44s 문단 %-5d 상자 %d · %s"
                 % (os.path.basename(group["path"])[:42], group["key"],
                    len(group["boxes"]), flip(group)))
  if not gone:
    lines.append("     없다 — 합친 묶음이 없다")
  lines.append("")
  lines.append("   역전을 **견주는 방식 셋**으로 (옛 수와 어긋나는 까닭)")
  lines.append("")
  lines.append("   %-12s %-34s %6s %6s %10s"
               % ("단위", "방식", "역전", "같다", "견줄수없다"))
  names = {"ㄱ": "두 축 다 요구 · 기준점 무시 (옛 도구)",
           "ㄴ": "두 축 다 요구 · 기준점 확인",
           "ㄷ": "세로만으로도 가른다 · 기준점 확인"}
  for title, unit in UNITS:
    for mark in ("ㄱ", "ㄴ", "ㄷ"):
      marks = [flip_modes(group["boxes"])[mark] for group in spots[unit]]
      lines.append("   %-12s %-34s %6d %6d %10d"
                   % (title, "%s %s" % (mark, names[mark]),
                      marks.count("역전"), marks.count("같다"),
                      marks.count("견줄 수 없다")))
  lines.append("")
  lines.append("   방식이 갈리는 묶음 — 앵커 문단 단위")
  for group in spots["anchor_p"]:
    got = flip_modes(group["boxes"])
    if len(set(got.values())) == 1:
      continue
    lines.append("     %-44s 자리 %-5d ㄱ %s · ㄴ %s · ㄷ %s"
                 % (os.path.basename(group["path"])[:42], group["key"],
                    got["ㄱ"], got["ㄴ"], got["ㄷ"]))
  lines.append("")
  return lines


def score_table(rows: list, title: str) -> list:
  """M2 — 규칙 × 맞다/틀리다/답할 수 없다. **분모를 오라클 종류별로.**"""
  lines = ["## %s" % title, ""]
  kinds = list(KINDS)                     # **0 인 종류도 적는다** (D-79)
  for row in rows:
    for item in row["oracles"]:
      if item["kind"] not in kinds:
        kinds.append(item["kind"])
  for scope, pick in (("증인 밖", lambda r: not r["witness"]),
                      ("증인", lambda r: r["witness"])):
    picked = [row for row in rows if pick(row)]
    lines.append("### %s — 묶음 %d" % (scope, len(picked)))
    lines.append("")
    lines.append("   %-4s %-24s %5s %5s %5s %s"
                 % ("규칙", "오라클", "맞다", "틀리다", "못함", "자리(분모)"))
    lines.append("   (**합** 은 종류를 겹쳐 센다 — `작성자 수 ⓒ` 는 `ⓐ` 의"
                 " 부분집합이다)")
    for kind in kinds + ["**합**"]:
      stand = [item for row in picked for item in row["oracles"]
               if kind == "**합**" or item["kind"] == kind]
      if not stand:
        lines.append("   %-4s %-24s %5s %5s %5s %d"
                     % ("—", kind, "—", "—", "—", 0))
        lines.append("")
        continue
      for name, _, _ in RULES:
        marks = [item["marks"][name][0] for item in stand]
        lines.append("   %-4s %-24s %5d %5d %5d %d"
                     % (name, kind,
                        marks.count("맞다"), marks.count("틀리다"),
                        marks.count("답할 수 없다")
                        + marks.count("자기 채점 불가"),
                        len(marks)))
      lines.append("")
  return lines


def main() -> int:
  ap = argparse.ArgumentParser()
  ap.add_argument("--decl", default=os.path.join(
      ROOT, "05_external", "results", "Q86_decl.json"))
  ap.add_argument("--txt", default=os.path.join(
      ROOT, "05_external", "results", "Q86_rules.txt"))
  ap.add_argument("--json", default=os.path.join(
      ROOT, "05_external", "results", "Q86_groups.json"))
  args = ap.parse_args()

  with open(args.decl, encoding="utf-8") as handle:
    docs = json.load(handle)

  lines = ["# Q-86 · 글상자 순서의 후보 규칙을 오라클로 채점한다", ""]
  lines.extend(unit_table(docs))

  every = {}
  for title, unit in UNITS:
    groups = groups_of(docs, unit)
    rows = tally(groups)
    every[unit] = rows
    lines.extend(score_table(rows, "M2 · 채점 — 단위 %s" % title))

    lines.append("### 오라클이 서는 자리 — 종류마다 (단위 %s)" % title)
    lines.append("")
    tallies = collections.Counter()
    flips = collections.Counter()
    spots = collections.defaultdict(set)
    for row in rows:
      for item in row["oracles"]:
        mark = "증인" if row["witness"] else "증인 밖"
        tallies[(item["kind"], mark)] += 1
        spots[item["kind"]].add((row["path"], row["key"]))
        if row["flip"] == "역전" and not row["witness"]:
          flips[item["kind"]] += 1
    flipped = [row for row in rows
               if row["flip"] == "역전" and not row["witness"]]
    lines.append("   묶음 %d (증인 밖 %d) · 역전 묶음 %d (증인 밖 %d)"
                 % (len(rows), len([r for r in rows if not r["witness"]]),
                    len([r for r in rows if r["flip"] == "역전"]),
                    len(flipped)))
    lines.append("   자리 = **묶음 × 평문** 짝이다. 한 묶음에 녹음이 둘이면"
                 " 자리도 둘이므로 **묶음 수**를 함께 적는다")
    for kind in KINDS:
      lines.append("   %-16s 자리 %2d (증인 밖 %2d) · 묶음 %2d ·"
                   " 역전 묶음에서 %2d / %d"
                   % (kind, tallies[(kind, "증인 밖")]
                      + tallies[(kind, "증인")],
                      tallies[(kind, "증인 밖")], len(spots[kind]),
                      flips[kind], len(flipped)))
    lines.append("")
    seen, solo = set(), []
    for row in rows:
      if row["flip"] != "역전" or row["witness"] or not row["oracles"]:
        continue
      if row["sig"] in seen:
        continue
      seen.add(row["sig"])
      solo.append(row)
    lines.append("   **독립 오라클 자리** (역전 · 증인 밖 · 같은 그림을 한 벌로)"
                 " %d" % len(solo))
    for row in solo:
      lines.append("     %-44s 자리 %-5d 상자 %d · 오라클 %s"
                   % (os.path.basename(row["path"])[:42], row["key"],
                      row["boxes"],
                      " · ".join(item["kind"] for item in row["oracles"])))
    lines.append("")
    lines.append("   **독립 자리에서 규칙마다** (맞다/틀리다/못함)")
    for name, what, _ in RULES:
      marks = [item["marks"][name][0] for row in solo
               for item in row["oracles"]]
      lines.append("     %-4s %-26s 맞다 %d · 틀리다 %d · 못함 %d / %d"
                   % (name, what, marks.count("맞다"), marks.count("틀리다"),
                      marks.count("답할 수 없다")
                      + marks.count("자기 채점 불가"), len(marks)))
    lines.append("")

  lines.append("## M3 · 결정성(D1)과 선언 부재(D2) — 단위 앵커 문단")
  lines.append("")
  rows = every["anchor_p"]
  lines.append("   %-4s %-26s %8s %8s %8s"
               % ("규칙", "무엇", "동점", "선언없음", "분모"))
  for name, what, keyfn in RULES:
    ties, missing = 0, 0
    for row in rows:
      keys = row["rules"][name]["keys"]
      flat = [tuple(k) if isinstance(k, list) else k for k in keys]
      if any(key is None for key in flat):
        missing += 1
      elif len(set(flat)) != len(flat):
        ties += 1
    lines.append("   %-4s %-26s %8d %8d %8d"
                 % (name, what, ties, missing, len(rows)))
  lines.append("")
  anchored = groups_of(docs, "anchor_p")
  narrow = [g for g in anchored
            if _origin_ok(g["boxes"], "y")
            and all(b["decl"]["y"]["pt"] is not None for b in g["boxes"])
            and not _x_usable(g["boxes"])]
  lines.append("")
  lines.append("   가로를 쓸 수 없어 **세로만**으로 매긴 묶음 (Ra·Rb) %d / %d"
               % (len(narrow), len(anchored)))
  for group in narrow:
    lines.append("     %-44s 자리 %-5d 사유 %s"
                 % (os.path.basename(group["path"])[:42], group["key"],
                    " · ".join(sorted({
                        "%s(%s)" % (b["decl"]["x"]["why"] or "값 있음",
                                    b["decl"]["x"]["rel"] or "기준점 없음")
                        for b in group["boxes"]}))))
  lines.append("")
  lines.append("   동점 = 열쇠가 같은 상자가 있어 **보조 기준이 필요한** 묶음")
  lines.append("   선언없음 = 그 규칙이 요구하는 선언이 없는 묶음 (사유를"
               " 아래 상세에 적는다)")
  lines.append("")

  lines.append("## 묶음마다 상세 — 단위 앵커 문단 (사람이 감사할 자료)")
  lines.append("")
  for row in rows:
    lines.append("### %s  자리 %d · 상자 %d · %s%s"
                 % (row["path"], row["key"], row["boxes"], row["flip"],
                    "  ← 증인 (우리가 만든 것)" if row["witness"] else ""))
    for name, what, _ in RULES:
      keys = row["rules"][name]["keys"]
      flat = [tuple(k) if isinstance(k, list) else k for k in keys]
      note = row["rules"][name]["why"] if any(k is None for k in flat) else ""
      lines.append("   %-4s %-26s %-46s %s"
                   % (name, what,
                      ",".join("-" if k is None else str(k)
                               for k in flat)[:46], note))
    if not row["oracles"]:
      lines.append("   오라클 — 없다")
    for item in row["oracles"]:
      lines.append("   오라클 %-14s %s" % (item["kind"], item["where"]))
      lines.append("     값 %s" % ",".join(str(v) for v in item["values"]))
      lines.append("     %s" % " · ".join(
          "%s %s%s" % (name, item["marks"][name][0],
                       "(%s)" % item["marks"][name][1]
                       if item["marks"][name][1] else "")
          for name, _, _ in RULES))
    lines.append("")

  with open(args.txt, "w", encoding="utf-8") as handle:
    handle.write("\n".join(lines) + "\n")
  with open(args.json, "w", encoding="utf-8") as handle:
    json.dump({unit: [{key: value for key, value in row.items()
                       if key != "sig"} for row in rows]
               for unit, rows in every.items()},
              handle, ensure_ascii=False, sort_keys=True, indent=1)
    handle.write("\n")
  print("\n".join(lines))
  return 0


if __name__ == "__main__":
  raise SystemExit(main())
