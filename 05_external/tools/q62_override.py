# -*- coding: utf-8 -*-
"""Q-62 · `w:startOverride` 뒤의 번호가 원래 카운터를 잇는가 (F-51).

## 무엇을 묻는가

F-51 은 "재시작 선언 뒤의 번호가 원래 카운터를 잇는다" 이고 기록된 분모는
**1문서**다. 그 1 은 **pandoc 정답이 딸려 온 문서만** 본 수다. 이 도구는
분모를 **선언으로** 다시 센다.

    ㉠  선언    `w:num/w:lvlOverride/w:startOverride` 가 몇 개인가
    ㉡  쓰임    그 `numId` 를 실제로 쓰는 문단이 있는가
    ㉢  잇는 자리  재시작 선언을 쓴 자리 뒤에서 **형제 `numId`** 가 같은
                수준을 **이어** 올리는가

갈래는 **선언으로만** 가른다 — 문서 이름도 라벨 글자의 낱말 목록도 쓰지
않는다 (`AGENTS.md` §6.5).

## ㉢ 의 조건 — 제품의 카운터를 흉내내지 않는다

"잇는다" 를 제품이 낸 숫자로 판정하면 제품 로직을 베끼는 셈이 된다. 그래서
**IR₀ 선언과 문서 순서만** 쓴다. 자리 `i` 가 ㉢ 이려면 넷이 모두 성립한다.

1. `i` 의 실효 `numPr` 이 `(A, L)` 이고 `A` 가 수준 `L` 에 `startOverride`
   를 선언했다
2. `i` 가 `(A, L)` 의 **첫 등장**이다 — 재시작이 일어나는 자리다
3. 같은 `w:abstractNum` 을 가리키는 형제 `B ≠ A` 가 `i` **앞에서** 수준
   `L` 을 올린 적이 있다 — 그래서 `B` 의 카운터가 0 이 아니다
4. `i` **뒤에** `(B, L)` 을 쓰는 자리가 있다

넷이 성립하면 카운터를 `numId` 마다 두는 규칙에서 4 의 자리는 **재시작
선언을 무시하고** `B` 의 옛 카운터를 잇는다. 라벨 글자는 **근거로 함께
찍을 뿐** 판정에 쓰지 않는다.

## 세 갈래를 **모두** 센다 (`AGENTS.md` §6.6)

출력 횟수를 **0번(손실) · 1번 · 2번 이상(중복)** 으로 같은 표에 찍는다.
한 갈래가 0 이어도 칸을 비우지 않는다. 두 가지를 센다.

    라벨 글자    `Q-58` 의 표지 치환(`q58_numshape.measure`)을 그대로 쓴다
    문단 글자    같은 글자를 가진 문단 수와 출력에 나타난 횟수를 견준다

문단 글자 쪽은 **같은 글자를 가진 문단을 묶어** 센다 — `Item 1` 처럼 한
문서에 두 번 있는 글자를 낱개로 세면 둘 다 "2번(중복)" 이 된다. 분모는
**묶음**이고 표의 머리에 적는다.

### 문단 글자 쪽 계측기의 한계 — 두 줄을 **함께** 찍는다

문단 글자를 **글자 그대로** 찾으면 출력 쪽의 표기가 끼어들어 손실로
보인다. 세 가지다.

    M-1  강조 표식     `**굵게**` 가 문단 글자 사이에 `*` 를 넣는다
    M-2  링크 표기     `[글자](주소)` 가 주소를 더한다
    M-3  문자 정규화   둥근 따옴표·U+2212·U+00A0 가 ASCII 로 바뀐다

그래서 **중화 전과 후를 같은 표에 나란히** 찍는다. 중화는 이 도구가
자기 표를 들고 한다 — 제품의 상수를 읽어 오면 그 상수를 바꾼 변이를
계측기가 함께 따라가 **거짓 초록**이 된다 (`AGENTS.md` §6.5).

**2번 이상 칸은 위값이다** — 짧은 글자(`2.0%`)가 긴 글자의 **부분
문자열**로 세어진다. 이 도구로 "중복이 N 건" 을 결론 내지 않는다.
0번 칸은 반대로 **아래값**이다.

    python3 -I 05_external/tools/q62_override.py --paths 05_external/results/Q22_paths.txt
    python3 -I 05_external/tools/q62_override.py <문서...>

끝값은 언제나 0 이다 — **측정 도구이고 판정하지 않는다.**
"""

from __future__ import annotations

import argparse
import collections
import io
import os
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))
sys.path.insert(0, HERE)

from word2md import emit, materialize, parse                # noqa: E402
from word2md.dla import numbers as _numbers                 # noqa: E402
from word2md.dla import pipeline as _pipeline               # noqa: E402
from word2md.dla import walk as _walk                       # noqa: E402

import q58_numshape                                         # noqa: E402

# 출력 횟수의 세 갈래. **이 차례로 찍는다** (AGENTS.md §6.6)
AXES = ("0번(손실)", "1번(정상)", "2번 이상(중복)")

# 계측기 중화 — 머리말의 M-1·M-2·M-3. **제품의 상수를 읽지 않고 여기 적는다**
_LINK = re.compile(r"\[([^\]]*)\]\([^)]*\)")        # M-2
_MARKS = re.compile(r"[*_`~]")                      # M-1
_SPACE = re.compile(r"\s+")
_CHARS = (("−", "-"), ("“", '"'), ("”", '"'),
          ("‘", "'"), ("’", "'"), (" ", " "))   # M-3


def neutral(text):
    """M-1·M-2·M-3 을 중화한다. **표기만 벗기고 글자는 지우지 않는다.**"""
    for old, new in _CHARS:
        text = text.replace(old, new)
    text = _LINK.sub(r"\1", text)
    text = _MARKS.sub("", text)
    return _SPACE.sub(" ", text).strip()


def _axis(count):
    if count == 0:
        return AXES[0]
    if count == 1:
        return AXES[1]
    return AXES[2]


def declared(docx):
    """`numbering.xml` **원문**만 읽는다. 제품을 import 하지 않는다.

    돌려주는 것은 `(열림, 선언 목록)` 이고 선언 하나는
    `(numId, abstractNumId, ilvl, 값, w:lvl 이 함께 있는가,
      그 ilvl 이 추상 정의에 선언돼 있는가)` 다.
    """
    try:
        with zipfile.ZipFile(docx) as archive:
            if "word/numbering.xml" not in archive.namelist():
                return False, []
            root = ET.fromstring(archive.read("word/numbering.xml"))
    except (KeyError, OSError, zipfile.BadZipFile, ET.ParseError):
        return False, []
    levels = {}
    for node in root.findall(W + "abstractNum"):
        ident = node.get(W + "abstractNumId", "")
        levels[ident] = {one.get(W + "ilvl") for one in node.findall(W + "lvl")}
    out = []
    nums = 0
    overs = 0
    for node in root.findall(W + "num"):
        nums += 1
        num_id = node.get(W + "numId", "")
        abstract = node.find(W + "abstractNumId")
        abstract = abstract.get(W + "val", "") if abstract is not None else ""
        for item in node.findall(W + "lvlOverride"):
            overs += 1
            start = item.find(W + "startOverride")
            if start is None:
                continue
            ilvl = item.get(W + "ilvl")
            out.append((num_id, abstract, ilvl, start.get(W + "val", ""),
                        item.find(W + "lvl") is not None,
                        ilvl in levels.get(abstract, set())))
    return True, (out, nums, overs)


def _sites(doc):
    """문서 순서의 `(path, numId, ilvl, 문단 글자)`. 번호 없는 자리는 뺀다."""
    out = []
    for site in _walk.paragraphs(doc) + _walk.parts(doc):
        got = _numbers.effective(site.para)
        if got is None or got[0] in ("", "0"):
            continue
        out.append((site.path, got[0], got[1], site.para.text or ""))
    return out


def _family(doc):
    """`numId` → 같은 `abstractNumId` 를 가리키는 **다른** `numId` 들."""
    kin = collections.defaultdict(set)
    for one in doc.numbering_defs:
        if one.abstract:
            kin[one.abstract].add(one.num_id)
    out = {}
    for one in doc.numbering_defs:
        out[one.num_id] = frozenset(kin.get(one.abstract, ()) - {one.num_id})
    return out


def joins(docx, decls):
    """㉡·㉢. 돌려주는 것은 `(쓰인 선언, 형제 있는 선언, 잇는 자리 목록)`.

    잇는 자리 하나는 `(앞 경로, A, L, 값, 뒤 경로, B, 앞 라벨, 뒤 라벨)` 다.
    **라벨 글자는 근거로 함께 찍을 뿐 판정에 쓰지 않는다** — 판정은 머리말의
    네 조건이고 IR₀ 선언과 문서 순서만 본다.
    """
    doc = parse.parse(docx)
    seq = _sites(doc)
    kin = _family(doc)
    over = collections.defaultdict(set)
    for num_id, _abstract, ilvl, _value, _has_lvl, _known in decls:
        try:
            over[num_id].add(int(ilvl))
        except (TypeError, ValueError):
            continue
    used = {(a, b) for _p, a, b, _t in seq}
    used_decl = 0
    kin_decl = 0
    for num_id, _abstract, ilvl, _value, _has_lvl, _known in decls:
        try:
            level = int(ilvl)
        except (TypeError, ValueError):
            continue
        if (num_id, level) in used:
            used_decl += 1
        if kin.get(num_id):
            kin_decl += 1

    value_of = {}
    for num_id, _abstract, ilvl, value, _has_lvl, _known in decls:
        try:
            value_of[(num_id, int(ilvl))] = value
        except (TypeError, ValueError):
            continue

    said = {one.path: one.text for one in _pipeline.run(doc).numbers}

    seen = set()
    found = []
    for index, (path, num_id, level, _text) in enumerate(seq):
        fresh = (num_id, level) not in seen
        seen.add((num_id, level))
        if not fresh or level not in over.get(num_id, ()):
            continue                   # 조건 1·2
        ahead = {other for other in kin.get(num_id, ())
                 if (other, level) in seen}
        if not ahead:
            continue                   # 조건 3
        for after in range(index + 1, len(seq)):
            later = seq[after]
            if later[2] == level and later[1] in ahead:
                found.append((path, num_id, level,
                              value_of.get((num_id, level), ""),
                              later[0], later[1],
                              said.get(path, ""), said.get(later[0], "")))
                break                  # 조건 4
    return used_decl, kin_decl, found


def label_axes(docx):
    """라벨 글자의 출력 횟수. `Q-58` 의 표지 치환을 그대로 쓴다."""
    rows, _n0, _n1, _total = q58_numshape.measure(docx)
    return rows


def body_axes(docx, fix=False):
    """문단 글자의 출력 횟수. **같은 글자를 가진 문단을 묶어** 센다.

    돌려주는 것은 `{글자: (문단 수, 출력 횟수)}` 다. 묶는 까닭은 머리말에
    적었다 — 낱개로 세면 한 문서에 두 번 있는 글자가 둘 다 중복이 된다.
    `fix` 가 참이면 M-1·M-2·M-3 을 **양쪽에서** 중화한다.
    """
    doc = parse.parse(docx)
    labels = _pipeline.run(doc)
    result = materialize.apply(labels.refined, labels.tables,
                               _walk.tables(doc), pages=labels.pages1)
    text = emit.render(doc, labels, result).markdown
    if fix:
        text = neutral(text)
    want = collections.Counter()
    for site in _walk.paragraphs(doc) + _walk.parts(doc):
        body = (site.para.text or "").strip()
        if fix:
            body = neutral(body)
        if body:
            want[body] += 1
    return {k: (v, text.count(k)) for k, v in want.items()}


def run(paths, dump=False):
    out = []
    out.append("# Q-62 · `w:startOverride` 와 형제 카운터 (F-51)")
    out.append("")

    opened = 0
    with_num = 0
    nums = 0
    overs = 0
    decl_rows = []
    for docx in paths:
        ok, got = declared(docx)
        if not ok:
            opened += 1
            continue
        opened += 1
        with_num += 1
        items, num_count, over_count = got
        nums += num_count
        overs += over_count
        for item in items:
            decl_rows.append((docx,) + item)

    out.append("## 0. 분모 — 받은 경로 전수")
    out.append("")
    out.append("| | 값 |")
    out.append("|---|---:|")
    out.append("| 받은 경로 | %d |" % len(paths))
    out.append("| 연 경로 | %d |" % opened)
    out.append("| `numbering.xml` 이 있는 경로 | %d |" % with_num)
    out.append("| `w:num` 선언 | %d |" % nums)
    out.append("| `w:lvlOverride` 선언 | %d |" % overs)

    sites = sorted({r[0] for r in decl_rows})
    out.append("")
    out.append("## 1. ㉠ 선언 — `w:startOverride`")
    out.append("")
    out.append("| | 선언 | 경로 |")
    out.append("|---|---:|---:|")
    out.append("| `w:startOverride` | %d | %d |" % (len(decl_rows), len(sites)))
    both = [r for r in decl_rows if r[5]]
    out.append("| 그중 `w:lvl` 과 **함께** 있는 것 | %d | %d |"
               % (len(both), len({r[0] for r in both})))
    unknown = [r for r in decl_rows if not r[6]]
    out.append("| 그중 가리킨 `ilvl` 이 추상 정의에 **없는** 것 | %d | %d |"
               % (len(unknown), len({r[0] for r in unknown})))

    out.append("")
    out.append("## 2. ㉡·㉢ 쓰임과 잇는 자리")
    out.append("")
    per = collections.defaultdict(list)
    for row in decl_rows:
        per[row[0]].append(row[1:])
    used_total = 0
    kin_total = 0
    join_rows = []
    broke = []
    for docx in sites:
        try:
            used, kin, found = joins(docx, per[docx])
        except Exception as exc:                          # noqa: BLE001
            broke.append((docx, "%s: %s" % (type(exc).__name__, exc)))
            continue
        used_total += used
        kin_total += kin
        for one in found:
            join_rows.append((docx,) + one)
    out.append("| | 값 | 경로 |")
    out.append("|---|---:|---:|")
    out.append("| ㉡ 쓰인 `startOverride` 선언 | %d | — |" % used_total)
    out.append("| 형제 `numId` 가 있는 `startOverride` 선언 | %d | — |"
               % kin_total)
    out.append("| **㉢ 잇는 자리** | **%d** | **%d** |"
               % (len(join_rows), len({r[0] for r in join_rows})))
    if broke:
        out.append("")
        out.append("읽지 못한 경로 %d개" % len(broke))
        for docx, why in broke:
            out.append("- `%s` — %s" % (docx, why))

    out.append("")
    out.append("### ㉢ 전수")
    out.append("")
    if not join_rows:
        out.append("없다.")
    else:
        out.append("| 경로 | 재시작 자리 | A | 수준 | 값 | 라벨(앞) "
                   "| 뒤 자리 | B | 라벨(뒤) |")
        out.append("|---|---|---|---:|---:|---|---|---|---|")
        for docx, path, a, level, value, later, b, said, next_said in join_rows:
            out.append("| `%s` | `%s` | %s | %d | %s | `%s` | `%s` | %s "
                       "| `%s` |"
                       % (docx, path, a, level, value, said, later, b,
                          next_said))

    hot = sorted({r[0] for r in join_rows})
    out.append("")
    out.append("## 3. §6.6 세 갈래 — 라벨 글자")
    out.append("")
    out.append("표지 치환은 `q58_numshape.measure` 를 그대로 쓴다.")
    groups = (("`startOverride` 선언이 있는 경로", sites),
              ("㉢ 잇는 자리가 있는 경로", hot))
    for title, group in groups:
        rows = []
        for docx in group:
            try:
                rows.extend(label_axes(docx))
            except Exception as exc:                      # noqa: BLE001
                out.append("")
                out.append("- 읽지 못함 `%s` — %s: %s"
                           % (docx, type(exc).__name__, exc))
        seat = collections.Counter(_axis(r.seen) for r in rows)
        docs = collections.defaultdict(set)
        for r in rows:
            docs[_axis(r.seen)].add(r.docx)
        out.append("")
        out.append("%s — 분모 %d라벨 · %d경로"
                   % (title, len(rows), len(group)))
        out.append("| 출력 횟수 | 라벨 | 경로 |")
        out.append("|---|---:|---:|")
        for axis in AXES:
            out.append("| %s | %d | %d |"
                       % (axis, seat.get(axis, 0), len(docs.get(axis, ()))))

    out.append("")
    out.append("## 4. §6.6 세 갈래 — 문단 글자 (㉢ 경로)")
    out.append("")
    out.append("같은 글자를 가진 문단을 **묶어** 센다. 분모는 묶음이다. "
               "중화 전·후를 **나란히** 찍는다 — 머리말의 M-1·M-2·M-3.")
    out.append("")
    out.append("| 출력 횟수 | 글자 묶음 (중화 전) | 경로 | "
               "글자 묶음 (M-1·2·3 중화) | 경로 |")
    out.append("|---|---:|---:|---:|---:|")
    sides = []
    for fix in (False, True):
        seat = collections.Counter()
        docs = collections.defaultdict(set)
        total = 0
        short = 0
        for docx in hot:
            got = body_axes(docx, fix)
            total += len(got)
            for _text, (want, saw) in got.items():
                if saw == 0:
                    axis = AXES[0]
                elif saw < want:
                    axis = AXES[0]      # 묶음 안에 못 나간 것이 있다
                    short += 1
                elif saw == want:
                    axis = AXES[1]
                else:
                    axis = AXES[2]
                seat[axis] += 1
                docs[axis].add(docx)
        sides.append((seat, docs, total, short))
    for axis in AXES:
        left, right = sides[0], sides[1]
        out.append("| %s | %d | %d | %d | %d |"
                   % (axis, left[0].get(axis, 0), len(left[1].get(axis, ())),
                      right[0].get(axis, 0), len(right[1].get(axis, ()))))
    out.append("| **분모** | **%d** | **%d** | **%d** | **%d** |"
               % (sides[0][2], len(hot), sides[1][2], len(hot)))
    out.append("")
    out.append("0번 칸에 든 `0 < 출력 < 문단`(묶음 안에 못 나간 것이 있다) — "
               "중화 전 %d · 중화 후 %d" % (sides[0][3], sides[1][3]))

    out.append("")
    out.append("## 5. ㉢ 경로마다의 문단 글자 (M-1·2·3 중화)")
    out.append("")
    out.append("| 경로 | 0번 | 1번 | 2번 이상 | 분모 |")
    out.append("|---|---:|---:|---:|---:|")
    for docx in hot:
        got = body_axes(docx, True)
        seat = collections.Counter()
        for _text, (want, saw) in got.items():
            seat[AXES[0] if saw < want else
                 (AXES[1] if saw == want else AXES[2])] += 1
        out.append("| `%s` | %d | %d | %d | %d |"
                   % (os.path.basename(docx), seat.get(AXES[0], 0),
                      seat.get(AXES[1], 0), seat.get(AXES[2], 0), len(got)))

    if dump:
        out.append("")
        out.append("## 6. `--dump` — ㉢ 경로의 문단 글자 전수 (중화 후)")
        for docx in hot:
            out.append("")
            out.append("### `%s`" % docx)
            for text, (want, saw) in sorted(body_axes(docx, True).items()):
                out.append("- 문단 %d · 출력 %d — %r" % (want, saw, text))

    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("docx", nargs="*")
    ap.add_argument("--paths", help="경로 목록 파일. 공백 든 이름 때문에 있다")
    ap.add_argument("--dump", action="store_true")
    args = ap.parse_args(argv)

    paths = list(args.docx)
    if args.paths:
        with io.open(args.paths, encoding="utf-8") as handle:
            paths += [x.rstrip("\n") for x in handle if x.strip()]
    if not paths:
        base = os.path.join(ROOT, "00_test")
        for here, _, names in os.walk(base):
            for name in sorted(names):
                if name.endswith(".docx") and not name.startswith("~$"):
                    paths.append(os.path.join(here, name))
        paths.sort()

    sys.stdout.write(run(paths, args.dump))
    return 0


if __name__ == "__main__":
    sys.exit(main())
