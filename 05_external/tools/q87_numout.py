# -*- coding: utf-8 -*-
"""Q-87 · 번호가 붙은 빈 문단의 번호가 **출력에 몇 번 나가는가** — 세 갈래.

## 왜 새 도구인가 — `q58_numshape.py` 의 길이 막혀 있다

`q58_numshape.py` 는 **라벨의 글자를 표지로 갈아 끼우고** 출력에서 그 표지를
센다. 빈 문단에는 지금 라벨이 **0개**이므로(`q87_census.py`) 갈아 끼울
글자가 없다 — 그 도구의 분모에서 그 자리가 **빠진다**. 분모가 조용히 줄면
비율만 보던 눈에는 "고쳐진 것" 으로 보인다 (`AGENTS.md` §6.4 · F-47).

## 세는 방법 — **고른 길과 고르지 않은 길을 둘 다 적는다**

### 고른 길 ①  `MUT-D` — **선언을 복제해 표지를 심는다** (문단 단위)

자리마다 **새 `w:num` 실례**(새 `abstractNumId`)를 IR₀ 에 더하고 그 수준의
`lvlText` 앞에 **그 자리만의 표지**를 붙인다. 문단의 `numPr` 을 그 실례로
돌린다. **글자가 빈 것은 그대로 둔다** — 재는 대상(빈 문단)을 바꾸지
않는다. 그 다음 **제품을 그대로 돌려** 출력에서 표지를 센다.

* 거짓 양성 **없다** — 표지는 자리마다 다르고 출력에 자연히 나타나지 않는다
* 거짓 음성 **셋**
  (가) 선언된 수준이 `w:numFmt="none"` 이거나 `lvlText` 가 비면
       `dla/numbers.py` 가 라벨 글자를 **빈 값으로** 만든다 → 표지가
       사라진다
  (나) **글머리표**(`w:numFmt="bullet"`)는 `emit` 이 라벨 글자를 바라보지
       않고 `-` 를 낸다 (D-77 · `_list` · `_cell_mark`). 그러므로 표지가
       **항상 0번**이다 — 이 자리에 어떤 결도 말할 수 없다
  (다) 번호가 `NumberLabel.text` 를 **거치지 않는** 길로 출력에 닿으면
       보이지 않는다. `NumberLabel.text` 를 읽는 자리는 `emit` 의 셋
       (`_Pen.number_of` · `_cell_mark` · `_list`)뿐이라는 것이 근거이고,
       그 사실은 보고서에 `grep` 으로 붙인다

(가)(나) 는 세어 **계측 부가**로 따로 찍고, 그 자리는 칸 단위(`MUT-T`)로만
잡는다. 칸 단위는 가늠이 아니라 **그 자리가 비었는가**를 묻기 때문이다.
* 흔들리는 것: 실례를 복제하면 그 자리의 **카운터 자리**가 갈라지므로
  같은 묶음을 쓰던 **다른 라벨의 값**이 달라진다. 표지의 유무는 자리마다
  독립이므로 셈에는 닿지 않는다 — 그러나 **출력이 원본과 바이트로 같지
  않다**는 사실은 적어 둔다

### 고른 길 ②  `MUT-T` — **글자 자리표시를 넣어 자리를 집는다** (칸 단위)

빈 문단에 **그 자리만의 글자**를 넣어 (더 이상 비지 않으므로) 제품이 그
항목을 내게 한다. 그 출력(`Q`)에서 표지가 앉은 **줄과 칸**을 찾고, 원본
출력(`P`)의 **같은 자리**를 `difflib` 정렬로 집어 **그 칸에 무엇이
있는지** 읽는다.

* 이것이 "칸이 비는 것이 손실의 모양" 을 세는 길이다
* 거짓 양성: 한 칸에 문단이 여럿이면 `P` 의 그 칸에 **다른 문단의 글자**가
  있고, 그 글자가 번호 글자와 겹치면 "나갔다" 로 보인다 → 그런 칸은
  **낱낱이 찍는다**
* 거짓 음성: 글자를 넣으면 빈 문단이 아니게 되므로 **D-102 의 셈이
  달라진다**. 그래서 `Q` 의 라벨 **값**은 "원본에서 잃은 값" 이 아니다 —
  값은 보고하지 않고 **자리**만 쓴다

### 고르지 않은 길 ③  독립 계산 + 출력 전체 검색

선언에서 번호를 우리가 **다시 계산해** 출력 전체에서 그 글자를 찾는 길이다.
**고르지 않았다** — `3.` 같은 짧은 글자가 출력 곳곳에 있어 **거짓 양성이
1번·2번 칸을 부풀리고 0번 칸을 비운다** (F-46 에서 겪은 꼴). 거짓 음성도
있다: 우리 계산이 제품과 다른 값을 내면 없는 글자를 찾게 된다.

### 곁들인 길 ④  `MUT-L` — **라벨을 세워 주면 emit 이 내는가** (L2 뒤쪽)

파이프라인이 낸 라벨 목록에 그 자리의 라벨을 **표지 글자로 더해** 다시
직렬화한다. 제품 코드는 한 줄도 고치지 않는다 — `q58_numshape.py` 가 이미
쓰는 수법(라벨 글자 갈아 끼우기)의 **더하기 꼴**이다.

표지가 나가면 끊는 자리는 `dla/numbers.py` **하나**이고, 나가지 않으면
`emit` 도 같은 자리를 끊는다 — **둘이 겹쳐 있다**는 사실이 L2 의 답이다.

### 양성 대조 `CTRL`

`MUT-D` 와 **똑같은 변형**을 같은 문서의 **글자 있는** 번호 문단에 걸어
표지를 센다. 1번 칸이 차지 않으면 계측기가 **아무것도 볼 수 없는** 것이고,
그러면 빈 문단의 `0번` 은 증거가 아니다.

## 세 갈래는 **같은 표에** (AGENTS.md §6.6)

    0번       손실 — 출력 어디에도 없다
    1번       정상
    2번 이상  중복

한 갈래가 0 이어도 **칸을 비우지 않는다.**

    python3 05_external/tools/q87_numout.py --paths <목록> \
        --src <사본>/03_src --src-id <묶음 해시> --out <결과>

끝값은 언제나 0 이다 — **측정 도구이고 판정하지 않는다.**
"""

from __future__ import annotations

import argparse
import collections
import dataclasses
import difflib
import hashlib
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def _pinned(argv):
    """`--src <경로>` 를 **import 보다 먼저** 읽는다 (Q-46 의 함정)."""
    for index, item in enumerate(argv):
        if item == "--src" and index + 1 < len(argv):
            return argv[index + 1]
        if item.startswith("--src="):
            return item.split("=", 1)[1]
    return ""


SRC = _pinned(sys.argv) or os.path.join(ROOT, "03_src")
sys.path.insert(0, SRC)
sys.path.insert(0, HERE)

from word2md import emit, ir0, materialize, parse           # noqa: E402
from word2md.dla import numbers as _numbers                 # noqa: E402
from word2md.dla import pipeline as _pipeline               # noqa: E402
from word2md.dla import walk as _walk                       # noqa: E402

import q87_census as CENSUS                                 # noqa: E402

# 표지. **ASCII 글자와 숫자만** 쓴다 — `emit.NORMALIZE` 가 `’‘“”−`·NBSP 를
# 바꾸고 `_escape` 가 줄 머리 숫자에 `\` 를 넣으므로, 그 손이 닿지 않는
# 글자여야 **거짓 0번**이 생기지 않는다 (Q-85 에서 겪었다)
MARK = "ZQ87x%04dx"
MARK_FIND = re.compile(r"ZQ87x(\d{4})x")

# 출력 횟수의 세 갈래. **이 차례로 찍는다** (AGENTS.md §6.6)
AXES = ("0번(손실)", "1번(정상)", "2번 이상(중복)")

NO_TEXT = _numbers.NO_TEXT
BULLET = _numbers.BULLET


def _blind(level):
    """표지를 심어도 **출력에 닿지 않는** 선언인가.

    글머리표는 `emit` 이 `-` 로 내고(D-77), `numFmt=none` 과 빈 `lvlText`
    는 `dla/numbers.py` 가 빈 글자로 만든다. 이 자리는 `MUT-D` 가 어떤
    결도 밝힐 수 없다 — `0번` 으로 찍히지만 그것은 **증거가 아니다**.
    """
    return level.fmt in (NO_TEXT, BULLET) or not level.text


def _axis(count):
    if count == 0:
        return AXES[0]
    if count == 1:
        return AXES[1]
    return AXES[2]


def _set(obj, name, value):
    """frozen dataclass 를 **자리 그대로** 고친다.

    IR₀ 는 frozen 이고 트리는 튜플이다. 자리를 지키며 바꾸려면
    `object.__setattr__` 이 가장 좁은 손이다 — 트리를 다시 쌓으면
    `id()` 가 바뀌어 `emit._INDEX`(셀 캐시)와 어긋난다.
    """
    object.__setattr__(obj, name, value)


def _pipe(doc):
    """DLA → Materialize → 출력. 제품을 그대로 부른다."""
    labels = _pipeline.run(doc)
    result = materialize.apply(labels.refined, labels.tables,
                               _walk.tables(doc), pages=labels.pages1)
    return labels, result, emit.render(doc, labels, result).markdown


def _sites(doc):
    return _walk.paragraphs(doc) + _walk.parts(doc)


def _targets(doc, want_blank):
    """재는 자리. `(site, numId, ilvl, 선언)` 목록 — 문서 순서."""
    defs = {one.num_id: one for one in doc.numbering_defs}
    out = []
    for site in _sites(doc):
        got = _numbers.effective(site.para)
        if got is None:
            continue
        num_id, ilvl, _source = got
        if num_id in ("", "0"):
            continue
        one = defs.get(num_id)
        if one is None:
            continue
        here = {lvl.ilvl: lvl for lvl in one.levels}.get(ilvl)
        if here is None:
            continue
        if bool(site.para.text.strip()) == want_blank:
            continue
        out.append((site, num_id, ilvl, here))
    return out


def _clone(doc, targets):
    """`MUT-D` — 자리마다 **새 실례**를 더하고 표지를 심는다.

    선언을 그대로 베끼고 그 수준의 `lvlText` **앞에만** 표지를 붙인다 —
    `numFmt` 을 바꾸면 블록 분류(`dla/blocks.py`)가 흔들린다.
    """
    added = []
    for seat, (site, _num_id, ilvl, here) in enumerate(targets):
        token = MARK % seat
        level = dataclasses.replace(here, text=token + here.text)
        ident = "q87c%d" % seat
        added.append(ir0.NumDef(num_id=ident, abstract="q87a%d" % seat,
                                levels=(level,)))
        _set(site.para, "numbering",
             ir0.NumRef(num_id=ident, level=ilvl, fmt=here.fmt,
                        lvl_text=level.text))
    _set(doc, "numbering_defs", doc.numbering_defs + tuple(added))
    return added


def _inject(targets):
    """`MUT-T` — 빈 문단에 **그 자리만의 글자**를 넣는다."""
    for seat, (site, _num_id, _ilvl, _here) in enumerate(targets):
        _set(site.para, "inlines",
             site.para.inlines + (ir0.Run(text=MARK % seat),))


def _hits(text):
    """표지마다 `(횟수, 처음 나온 줄 번호)`."""
    count = collections.Counter()
    where = {}
    for index, line in enumerate(text.split("\n")):
        for found in MARK_FIND.finditer(line):
            seat = int(found.group(1))
            count[seat] += 1
            where.setdefault(seat, index)
    return count, where


def _align(left, right):
    """`right` 줄 번호 → `left` 줄 번호. 짝이 없으면 `None`.

    `difflib` 의 묶음으로 잇는다. `equal`·`replace` 묶음 안에서는 같은
    치우침을 쓰고, `insert` 묶음(오른쪽에만 있는 줄)은 짝이 없다.
    """
    out = {}
    match = difflib.SequenceMatcher(None, left, right, autojunk=False)
    for tag, i1, i2, j1, j2 in match.get_opcodes():
        for j in range(j1, j2):
            if tag == "equal":
                out[j] = i1 + (j - j1)
            elif tag == "replace":
                step = i1 + (j - j1)
                out[j] = step if step < i2 else None
            else:
                out[j] = None
    return out


def _cells(line):
    """파이프 줄을 칸으로. 파이프 줄이 아니면 `None`."""
    body = line.strip()
    if not (body.startswith("|") and body.endswith("|")):
        return None
    return [x.strip() for x in body[1:-1].split("|")]


def _seat_cell(line, token):
    """표지가 앉은 칸 번호. 파이프 줄이 아니면 `None`."""
    cells = _cells(line)
    if cells is None:
        return None
    for index, cell in enumerate(cells):
        if token in cell:
            return index
    return None


def _label_before(cell, token):
    """표지 **바로 앞** 조각 — 그 자리에 섰을 라벨 글자.

    `_cell_text` 가 `"<표지말> <몸>"` 으로 잇고 `_list` 도 같은 꼴이다.
    값은 **주입된 사본에서의 값**이고 원본에서 잃은 값이 아니다.
    """
    at = cell.find(token)
    if at < 0:
        return ""
    head = cell[:at].rstrip()
    if not head:
        return ""
    return head.split("<br>")[-1].strip().split(" ")[-1]


def measure(docx):
    """문서 하나. 자리마다 한 줄씩 낸다."""
    doc = parse.parse(docx)
    blanks = _targets(doc, want_blank=True)
    if not blanks:
        return [], [], {}
    _labels, _result, plain = _pipe(doc)
    plain_lines = plain.split("\n")

    # ── MUT-L — 라벨을 세워 준다 (제품 0줄) ───────────────────────────
    extra = []
    for seat, (site, num_id, ilvl, here) in enumerate(blanks):
        extra.append(_numbers.NumberLabel(
            path=site.path, text=MARK % seat, depth=ilvl + 1,
            source="q87", num_id=num_id, ilvl=ilvl, fmt="decimal"))
    doc_l = parse.parse(docx)
    labels_l, result_l, _plain_l = _pipe(doc_l)
    hurt = dataclasses.replace(labels_l,
                               numbers=labels_l.numbers + tuple(extra))
    marked_l = emit.render(doc_l, hurt, result_l).markdown
    hit_l, _where_l = _hits(marked_l)

    # ── MUT-D — 선언을 복제해 표지를 심는다 ──────────────────────────
    doc_d = parse.parse(docx)
    blanks_d = _targets(doc_d, want_blank=True)
    _clone(doc_d, blanks_d)
    _l, _r, out_d = _pipe(doc_d)
    hit_d, _where_d = _hits(out_d)

    # ── CTRL — 같은 변형을 **글자 있는** 번호 문단에 ──────────────────
    doc_c = parse.parse(docx)
    full = _targets(doc_c, want_blank=False)
    _clone(doc_c, full)
    _l, _r, out_c = _pipe(doc_c)
    hit_c, _where_c = _hits(out_c)

    # ── MUT-T — 글자를 넣어 자리를 집는다 ────────────────────────────
    doc_t = parse.parse(docx)
    blanks_t = _targets(doc_t, want_blank=True)
    _inject(blanks_t)
    _l, _r, out_t = _pipe(doc_t)
    lines_t = out_t.split("\n")
    hit_t, where_t = _hits(out_t)
    back = _align(plain_lines, lines_t)

    rows = []
    for seat, (site, num_id, ilvl, here) in enumerate(blanks):
        token = MARK % seat
        line_t = where_t.get(seat)
        seat_cell = (_seat_cell(lines_t[line_t], token)
                     if line_t is not None else None)
        mate = back.get(line_t) if line_t is not None else None
        plain_line = plain_lines[mate] if mate is not None else None
        plain_cells = _cells(plain_line) if plain_line is not None else None
        here_cell = None
        if plain_cells is not None and seat_cell is not None:
            if seat_cell < len(plain_cells):
                here_cell = plain_cells[seat_cell]
        would = ""
        if line_t is not None:
            cells_t = _cells(lines_t[line_t])
            if cells_t is not None and seat_cell is not None:
                would = _label_before(cells_t[seat_cell], token)
            else:
                would = _label_before(lines_t[line_t], token)
        seen = 0
        if would and here_cell:
            seen = here_cell.count(would)
        rows.append({
            "docx": docx,
            "path": site.path,
            "num_id": num_id,
            "ilvl": ilvl,
            "in_table": bool(site.in_table),
            "cell": CENSUS.cell_of(site.path),
            "fmt": here.fmt,
            "lvl_text": here.text,
            "blind": _blind(here),
            # MUT-D — 제품이 그 자리의 번호를 출력에 낸 횟수
            "out_decl": hit_d.get(seat, 0),
            # MUT-L — 라벨을 세워 줬을 때 emit 이 낸 횟수
            "out_label": hit_l.get(seat, 0),
            # MUT-T — 자리를 집었는가 · 글자를 넣었을 때 **몇 번** 나가는가
            "placed": line_t is not None,
            "out_text": hit_t.get(seat, 0),
            "pipe_row": seat_cell is not None,
            "mate": mate is not None,
            "seat_cell": seat_cell,
            "plain_cell": here_cell,
            "would_label": would,
            "seen_at_place": seen,
        })

    ctrl = []
    for seat, (site, num_id, ilvl, here) in enumerate(full):
        ctrl.append({
            "docx": docx,
            "path": site.path,
            "in_table": bool(site.in_table),
            "fmt": here.fmt,
            "blind": _blind(here),
            "out_decl": hit_c.get(seat, 0),
        })
    note = {
        "docx": docx,
        "plain_lines": len(plain_lines),
        "mutd_lines": len(out_d.split("\n")),
        "mutt_lines": len(lines_t),
        "mutd_same": out_d == plain,
        "mutl_same": marked_l == plain,
        "blank_sites": len(blanks),
        "full_sites": len(full),
    }
    return rows, ctrl, note


def _three(out, title, rows, key, unit, extra_note=""):
    """세 갈래를 **같은 표에**. 한 갈래가 0 이어도 칸을 비우지 않는다."""
    out.append("")
    out.append("%s — 분모 **%d%s · %d문서**"
               % (title, len(rows), unit, len({r["docx"] for r in rows})))
    if extra_note:
        out.append("")
        out.append(extra_note)
    out.append("")
    out.append("| 출력 횟수 | %s | 문서 | 분모 |" % unit)
    out.append("|---|---:|---:|---|")
    seat = collections.Counter(_axis(r[key]) for r in rows)
    docs = collections.defaultdict(set)
    for r in rows:
        docs[_axis(r[key])].add(r["docx"])
    for axis in AXES:
        out.append("| %s | %d | %d | /%d%s |"
                   % (axis, seat.get(axis, 0), len(docs.get(axis, ())),
                      len(rows), unit))
    out.append("")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--paths", required=True)
    ap.add_argument("--src", default="")
    ap.add_argument("--src-id", default="")
    ap.add_argument("--out", default="")
    ap.add_argument("--jsonl", default="")
    args = ap.parse_args(argv)

    paths = CENSUS.read_paths(args.paths)
    rows = []
    ctrl = []
    notes = []
    broke = []
    for docx in paths:
        try:
            got, got_ctrl, note = measure(docx)
        except Exception as exc:                        # noqa: BLE001
            broke.append((docx, type(exc).__name__, str(exc)[:70]))
            continue
        if not got:
            continue
        rows.extend(got)
        ctrl.extend(got_ctrl)
        notes.append(note)

    out = []
    w = out.append
    w("# Q-87 · 빈 번호 문단의 번호가 **출력에 몇 번 나가는가**")
    w("")
    w("| 칸 | 값 |")
    w("|---|---|")
    w("| `03_src` 자리 | `%s` |" % ("사본" if args.src else "작업 트리"))
    w("| `03_src` 묶음 해시 | `%s` |" % (args.src_id or "(주지 않았다)"))
    w("| `03_src` 내용 해시 | `%s` |" % CENSUS.src_digest())
    w("| 경로 목록 | `%s` (%d줄) |" % (args.paths, len(paths)))
    w("| 빈 번호 문단이 있는 문서 | %d |" % len(notes))
    w("")
    if broke:
        w("재지 못한 문서:")
        w("")
        for docx, kind, msg in broke:
            w("* `%s` — `%s`: %s" % (docx, kind, msg))
        w("")

    w("## 1. L1 — 문단 단위 세 갈래 (`MUT-D` · 선언 복제 표지)")
    w("")
    w("제품은 **한 줄도 고치지 않았다.** 빈 문단은 그대로 비어 있고,")
    w("그 자리의 선언만 복제해 표지를 심었다.")
    _three(out, "빈 번호 문단", rows, "out_decl", "문단")
    blind = [r for r in rows if r["blind"]]
    w("계측 부가 (글머리표 · `numFmt=\"none\"` · 빈 `lvlText`) — "
      "**%d문단 · %d문서** / %d문단. 이 자리는 라벨 글자가 출력에 닿지"
      % (len(blind), len({r["docx"] for r in blind}), len(rows)))
    w("않는 선언이므로 표지도 사라진다 — `0번` 칸에 들어 있으나")
    w("**증거가 아니다.** 선언 꼴 분포:")
    w("")
    w("| numFmt | `lvlText` | 문단 | 분모 |")
    w("|---|---|---:|---|")
    for (fmt, text), count in sorted(collections.Counter(
            (r["fmt"], r["lvl_text"]) for r in blind).items(),
            key=lambda x: -x[1]):
        w("| %s | `%s` | %d | /%d 계측 부가 |"
          % (fmt or "(없음)", text.replace("|", "\\|"), count, len(blind)))
    w("")
    sharp = [r for r in rows if not r["blind"]]
    _three(out, "그 가운데 **계측 가능한 것만**", sharp, "out_decl",
           "문단")

    w("## 2. 양성 대조 `CTRL` — 같은 변형을 **글자 있는** 번호 문단에")
    w("")
    w("1번 칸이 차지 않으면 계측기가 아무것도 보지 못하는 것이다.")
    _three(out, "글자 있는 번호 문단 (같은 문서들)", ctrl, "out_decl",
           "문단")
    cblind = [r for r in ctrl if r["blind"]]
    w("대조군의 계측 부가: **%d문단** / %d문단 — 거의 모두 글머리표다"
      % (len(cblind), len(ctrl)))
    w("(`emit` 이 `-` 를 내므로 라벨 글자가 출력에 닿지 않는다 · D-77).")
    _three(out, "대조군 가운데 **계측 가능한 것만**",
           [r for r in ctrl if not r["blind"]], "out_decl", "문단")
    w("| 대조군 계측 부가의 꼴 | 문단 | 분모 |")
    w("|---|---:|---|")
    for fmt, count in sorted(collections.Counter(
            r["fmt"] for r in cblind).items(), key=lambda x: -x[1]):
        w("| %s | %d | /%d 계측 부가 |" % (fmt or "(없음)", count, len(cblind)))
    w("")

    w("## 3. L1 — 표 칸 단위 세 갈래 (`MUT-T` · 자리 짝짓기)")
    w("")
    w("칸은 경로의 마지막 `.rNcM` 조각이다. 같은 칸의 빈 문단 둘은 **한 칸**")
    w("으로 센다. `seen_at_place` 는 **그 칸에서** 번호 글자를 센 수다 —")
    w("출력 전체를 찾지 않는다.")
    cells = {}
    for r in rows:
        if not r["in_table"] or not r["cell"]:
            continue
        key = (r["docx"], r["cell"])
        old = cells.get(key)
        if old is None or r["seen_at_place"] > old["seen_at_place"]:
            cells[key] = r
    cell_rows = list(cells.values())
    _three(out, "빈 번호 문단이 든 **표 칸**", cell_rows,
           "seen_at_place", "칸")
    w("| 자리 짝짓기 | 칸 | 분모 |")
    w("|---|---:|---|")
    w("| `MUT-T` 에서 표지를 찾았다 | %d | /%d 칸 |"
      % (sum(1 for r in cell_rows if r["placed"]), len(cell_rows)))
    w("| 그 줄이 **파이프 줄**이다 | %d | /%d 칸 |"
      % (sum(1 for r in cell_rows if r["pipe_row"]), len(cell_rows)))
    w("| 원본 출력에 **짝 줄**이 있다 | %d | /%d 칸 |"
      % (sum(1 for r in cell_rows if r["mate"]), len(cell_rows)))
    w("| 그 짝 칸이 **비어 있다** | %d | /%d 칸 |"
      % (sum(1 for r in cell_rows
             if r["plain_cell"] == ""), len(cell_rows)))
    w("| 그 짝 칸에 **글자가 있다** | %d | /%d 칸 |"
      % (sum(1 for r in cell_rows if r["plain_cell"]), len(cell_rows)))
    w("| 짝 칸을 집지 못했다 | %d | /%d 칸 |"
      % (sum(1 for r in cell_rows if r["plain_cell"] is None),
         len(cell_rows)))
    w("")
    lost = [r for r in cell_rows if not r["placed"]]
    if lost:
        w("`MUT-T` 에서 표지가 **한 번도 나가지 않은** 칸 전수 — 글자를 넣어도")
        w("그 칸이 출력에 서지 않는다. 자리를 집을 길이 없으므로 이 칸의")
        w("`0번` 은 **칸이 비었다**가 아니라 **칸이 없다**다:")
        w("")
        w("| 문서 | 경로 | numFmt |")
        w("|---|---|---|")
        for r in sorted(lost, key=lambda x: (x["docx"], x["path"])):
            w("| `%s` | `%s` | %s |"
              % (os.path.basename(r["docx"]), r["path"], r["fmt"]))
        w("")
    w("곁들여 — **글자를 넣으면 몇 번 나가는가** (`MUT-T` 표지 셈).")
    w("번호가 아니라 **그 자리의 글자**를 센 것이고, 2번 이상은 `vMerge`")
    w("이어짐 행이 으뜸 칸의 글자를 **되풀이해** 내는 자리다:")
    _three(out, "빈 문단에 글자를 넣었을 때", rows, "out_text", "문단")
    dirty = [r for r in cell_rows if r["plain_cell"]]
    if dirty:
        w("짝 칸에 글자가 있는 자리 전수 — **거짓 양성이 생기는 자리다**:")
        w("")
        w("| 문서 | 경로 | 섰을 라벨 | 원본 칸 | 그 칸에서 센 수 |")
        w("|---|---|---|---|---:|")
        for r in sorted(dirty, key=lambda x: (x["docx"], x["path"])):
            w("| `%s` | `%s` | `%s` | `%s` | %d |"
              % (os.path.basename(r["docx"]), r["path"],
                 r["would_label"].replace("|", "\\|"),
                 (r["plain_cell"] or "")[:40].replace("|", "\\|"),
                 r["seen_at_place"]))
        w("")
    body_rows = [r for r in rows if not r["in_table"]]
    w("표 밖 자리(B) 전수 %d — 칸이 아니라 **줄**이다:" % len(body_rows))
    w("")
    w("| 문서 | 경로 | `MUT-T` 에서 자리를 집었나 | 섰을 라벨 | `MUT-D` |")
    w("|---|---|---|---|---:|")
    for r in sorted(body_rows, key=lambda x: (x["docx"], x["path"])):
        w("| `%s` | `%s` | %s | `%s` | %d |"
          % (os.path.basename(r["docx"]), r["path"],
             "집었다" if r["placed"] else "못 집었다",
             r["would_label"].replace("|", "\\|"), r["out_decl"]))
    w("")

    w("## 4. L2 뒤쪽 — `MUT-L`: 라벨을 세워 주면 `emit` 이 내는가")
    w("")
    _three(out, "라벨을 세워 준 빈 문단", rows, "out_label", "문단")
    w("| 칸 | 값 | 분모 |")
    w("|---|---:|---|")
    w("| `MUT-L` 출력이 원본과 **바이트 동일**인 문서 | %d | /%d 문서 |"
      % (sum(1 for n in notes if n["mutl_same"]), len(notes)))
    w("| `MUT-D` 출력이 원본과 **바이트 동일**인 문서 | %d | /%d 문서 |"
      % (sum(1 for n in notes if n["mutd_same"]), len(notes)))
    w("")
    w("`MUT-L` 이 바이트 동일이면 **라벨을 세워 줘도 출력이 꿈쩍하지**")
    w("**않는다** — 끊는 자리가 `dla/numbers.py` 하나가 아니라는 뜻이다.")
    w("")

    w("## 5. 문서별")
    w("")
    w("| 문서 | 빈 자리 | 글자 있는 번호 자리 | 원본 줄 | `MUT-T` 줄 |"
      " `MUT-L` 바이트 동일 | `MUT-D` 바이트 동일 |")
    w("|---|---:|---:|---:|---:|---|---|")
    for n in sorted(notes, key=lambda x: -x["blank_sites"]):
        w("| `%s` | %d | %d | %d | %d | %s | %s |"
          % (os.path.basename(n["docx"]), n["blank_sites"], n["full_sites"],
             n["plain_lines"], n["mutt_lines"],
             "같다" if n["mutl_same"] else "다르다",
             "같다" if n["mutd_same"] else "다르다"))
    w("")

    body = "\n".join(out) + "\n"
    if args.out:
        with io.open(args.out, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(body)
    else:
        sys.stdout.write(body)
    if args.jsonl:
        with io.open(args.jsonl, "w", encoding="utf-8",
                     newline="\n") as handle:
            for r in rows:
                handle.write(json.dumps(r, ensure_ascii=False,
                                        sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
