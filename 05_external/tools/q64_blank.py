# -*- coding: utf-8 -*-
"""Q-64 · **번호가 붙은 빈 문단**이 무엇인가 — F-52 의 277문단을 가린다.

## 묻는 것

F-52 는 "번호가 붙었는데 글자가 빈 문단의 라벨이 출력에서 **0번** 나간다"
이다. 고치는 길이 셋인데(라벨만 있는 줄을 낸다 / 다음 문단에 붙인다 /
버린다) 어느 것이 옳은지는 **그 문단이 무엇인지**에 달려 있다.

| 그 문단이 | 그러면 |
|---|---|
| 줄 간격용 빈 문단에 번호가 걸린 것 | 버리는 지금 동작이 옳다 |
| 원문에 글이 **있는데** 우리가 앞단에서 잃은 것 | 자리가 `emit.py` 가 아니다 |

**둘 다 아닌 셋째도 유효하다.** 재서 나온 대로 적는다.

## 두 쪽을 맞댄다

* **제품 쪽** — `q58_numshape.measure` 를 그대로 쓴다. 출력 횟수의 정의를
  F-52 와 **같은 계측기**로 유지하려는 것이다. 바꾸면 분모가 달라진다
* **원문 쪽** — `q64_xml.py` 가 낸 JSONL 이다. 그 파일은 제품을 import
  하지 않고 `w:t` 를 직접 모은다

두 쪽의 **경로 집합을 맞대어** 짝짓기가 맞는지 먼저 확인한다. 대칭차가
0 이 아니면 그 아래 표를 믿을 수 없으므로 **그 수를 §0 에 찍는다.**

## 세 갈래 (AGENTS.md §6.6)

0번(손실) · 1번(정상) · 2번 이상(중복)을 **같은 표에** 찍는다. 이 과업의
수는 0번 쪽이지만 한 갈래가 0 이어도 칸을 비우지 않는다.

## 번호 구멍

빈 문단을 버려도 뒤 항목의 카운터는 그대로이므로 출력에 `1.` `3.` 같은
구멍이 보일 수 있다. 같은 `(numId, ilvl)` 묶음을 문서 순서로 늘어놓고,
**나간 라벨 둘 사이에 버려진 라벨이 끼어 값이 2 이상 벌어진 자리**를
센다. 값이 내려가면 재시작으로 보고 묶음을 끊는다.

    python3 -I 05_external/tools/q64_blank.py --paths <목록> --xml <JSONL>

끝값은 언제나 0 이다 — **측정 도구이고 판정하지 않는다.**
"""

from __future__ import annotations

import argparse
import collections
import hashlib
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def _pinned(argv):
    """`--src <경로>` 를 **import 보다 먼저** 읽는다.

    `SUPERVISOR.md` §4 (2026-12-05 2차 정정) — 측정은 `git archive <커밋>
    03_src` 로 꺼낸 사본을 겨눈다. 그래야 남이 같은 작업 트리를 고쳐도
    읽는 제품이 그 커밋에 고정된다.

    `argparse` 를 기다릴 수 없다. 이 파일과 `q58_numshape.py` 가 **둘 다**
    `sys.path.insert(0, ROOT/03_src)` 를 하므로, 꺼낸 사본을 뒤에서 넣으면
    작업 트리가 앞에 와서 **거짓된 값**을 본다 (Q-46 이 `emitted.py` 에서
    겪은 함정과 같은 꼴이다). 그래서 여기서 `sys.argv` 를 먼저 훑는다.
    """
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

import q58_numshape as Q58                                  # noqa: E402
import q64_oracle as ORACLE                                 # noqa: E402

AXES = Q58.AXES
_INT = re.compile(r"(\d+)")
_EMPTY_FIRST_CELL = re.compile(r"^\| *\|")


def _src_digest():
    """적재된 `03_src` 의 **내용** 해시. 디렉터리 자리와 무관하다.

    `(상대 경로, 파일 sha1)` 을 경로로 정렬해 이어 붙인 뒤 한 번 더
    sha1 한다. 같은 값을 손으로 다시 내는 명령은 보고서에 적는다.
    """
    lines = []
    for here, _dirs, names in os.walk(SRC):
        for name in sorted(names):
            if not name.endswith(".py"):
                continue
            full = os.path.join(here, name)
            with io.open(full, "rb") as handle:
                body = handle.read()
            lines.append("%s %s" % (hashlib.sha1(body).hexdigest(),
                                    os.path.relpath(full, SRC)))
    joined = "\n".join(sorted(lines, key=lambda x: x.split(" ", 1)[1]))
    return hashlib.sha1(joined.encode("utf-8")).hexdigest()


def _ir0_class(para):
    """IR₀ 안에 **무엇이** 있는가. 카드 §1 (가) 의 다섯 칸이다."""
    kinds = collections.Counter(type(x).__name__ for x in para.inlines)
    text = para.text
    if not para.inlines:
        return "inlines 0개", kinds
    if text.strip():
        return "글자가 있다", kinds
    # 글자는 없다 — 무엇이 남았는가
    visual = kinds.get("Drawing", 0) + kinds.get("Chart", 0)
    if visual and visual == sum(kinds.values()):
        return "그림·차트만", kinds
    if text:
        return "공백·탭만", kinds
    if kinds.get("Tab", 0) or kinds.get("Break", 0):
        return "탭·줄바꿈만", kinds
    if visual:
        return "그림·차트 + 그 밖", kinds
    return "그 밖(글자 0)", kinds


def _xml_class(one):
    """원문 `w:t` 쪽. **가장 무거운 칸이다.**"""
    if one is None:
        return "짝 없음"
    raw = one.get("wt", "")
    if raw.strip():
        return "글자가 있다"
    if raw:
        return "공백만"
    return "`w:t` 가 0자"


def _value(text):
    """라벨 글자의 **마지막 정수**. 없으면 None (`a.` · `iv)` 등)."""
    found = _INT.findall(text or "")
    return int(found[-1]) if found else None


def measure(docx, xml):
    """한 문서. `(행, 진단)`."""
    rows, _n0, _n1, _total = Q58.measure(docx)
    doc = parse.parse(docx)
    bodies = {}
    for site in _walk.paragraphs(doc) + _walk.parts(doc):
        bodies[site.path] = site.para
    mine = {k[1]: v for k, v in xml.items() if k[0] == docx}
    # 경로 집합 맞대기 — **본문만** 비교한다 (원문 쪽은 파트를 읽지 않는다)
    prod_paths = {s.path for s in _walk.paragraphs(doc)}
    both = prod_paths & set(mine)
    note = {
        "docx": docx,
        "prod_body_paragraphs": len(prod_paths),
        "xml_paragraphs": len(mine),
        "only_prod": len(prod_paths - set(mine)),
        "only_xml": len(set(mine) - prod_paths),
        "shared": len(both),
    }
    # 짝지어진 문단에서 글자가 어긋나는 수 — 공백을 눌러 견준다
    drift = 0
    letters = 0
    cases = []
    for path in sorted(both):
        left = " ".join((bodies[path].text or "").split())
        right = " ".join((mine[path].get("wt", "") or "").split())
        if left == right:
            continue
        drift += 1
        # 공백을 **모두** 지워도 다르면 글자가 다른 것이다. 제품은 `w:tab`
        # 과 `w:br` 을 글자로 넣고 이 측정은 `w:t` 만 넣으므로, 공백만
        # 다른 것은 **구분자 차이**이고 잃은 글자가 아니다
        if "".join(left.split()) != "".join(right.split()):
            letters += 1
            if len(cases) < 2:
                cases.append((path, left[:50], right[:50]))
    note["text_drift"] = drift
    note["letter_drift"] = letters
    note["drift_cases"] = cases

    out = []
    for row in rows:
        one = mine.get(row.path)
        para = bodies.get(row.path)
        kind, kinds = (_ir0_class(para) if para is not None
                       else ("문단 없음", collections.Counter()))
        out.append({
            "docx": docx, "path": row.path, "label": row.text,
            "seen": row.seen, "lvl_text": row.lvl_text,
            "num_id": row.num_id, "ilvl": row.ilvl, "fmt": row.fmt,
            "tag": row.tag, "detail": row.detail,
            "blank": row.blank, "line": row.line,
            "ir0": kind, "kinds": dict(kinds),
            "xml": _xml_class(one),
            "xml_row": one or {},
        })
    return out, note


def _axis(count):
    return AXES[0] if count == 0 else (AXES[1] if count == 1 else AXES[2])


def _three(out, title, rows, key):
    """세 갈래 × `key` 를 **같은 표에**. 칸을 비우지 않는다."""
    seats = sorted({key(r) for r in rows})
    out.append("")
    out.append("%s — 분모 %d문단 · %d문서"
               % (title, len(rows), len({r["docx"] for r in rows})))
    out.append("| 출력 횟수 | " + " | ".join(seats) + " | 합 | 문서 |")
    out.append("|---|" + "---:|" * (len(seats) + 2))
    for axis in AXES:
        mine = [r for r in rows if _axis(r["seen"]) == axis]
        cells = [str(sum(1 for r in mine if key(r) == seat))
                 for seat in seats]
        out.append("| %s | %s | %d | %d |"
                   % (axis, " | ".join(cells), len(mine),
                      len({r["docx"] for r in mine})))


def _holes(rows):
    """번호 구멍. `(묶음별 기록, 합계)`."""
    groups = collections.defaultdict(list)
    for index, row in enumerate(rows):
        groups[(row["docx"], row["num_id"], row["ilvl"])].append(row)
    sites = []
    gap_total = 0
    edge = 0
    no_value = 0
    for key in sorted(groups, key=lambda k: (k[0], str(k[1]), k[2])):
        mine = groups[key]
        seq = []
        for row in mine:
            got = _value(row["label"])
            if got is None:
                no_value += 1
                continue
            seq.append((got, row))
        # 값이 내려가면 재시작으로 보고 끊는다
        runs = []
        cur = []
        for item in seq:
            if cur and item[0] < cur[-1][0]:
                runs.append(cur)
                cur = []
            cur.append(item)
        if cur:
            runs.append(cur)
        for run in runs:
            shown = [i for i, (_v, r) in enumerate(run) if r["seen"] >= 1]
            if not shown:
                edge += sum(1 for _v, r in run if r["seen"] == 0)
                continue
            for left, right in zip(shown, shown[1:]):
                if right - left < 2:
                    continue
                a = run[left][0]
                b = run[right][0]
                if b - a >= 2:
                    sites.append((key, run[left][1], run[right][1], a, b))
                    gap_total += b - a - 1
            edge += sum(1 for i, (_v, r) in enumerate(run)
                        if r["seen"] == 0 and (i < shown[0] or i > shown[-1]))
    return sites, gap_total, edge, no_value


def _empty_cells(docx):
    """그 문서 출력에서 **첫 칸이 빈 표 행**의 수. 번호 칸이 비는 모양이다."""
    doc = parse.parse(docx)
    labels = _pipeline.run(doc)
    result = materialize.apply(labels.refined, labels.tables,
                               _walk.tables(doc), pages=labels.pages1)
    text = emit.render(doc, labels, result).markdown
    lines = text.split("\n")
    hit = [one for one in lines if _EMPTY_FIRST_CELL.match(one)]
    table = [one for one in lines if one.startswith("|")]
    return len(hit), len(table), hit[:3]


def run(paths, xml_file, examples=6, lost_out=""):
    with io.open(xml_file, encoding="utf-8") as handle:
        xml = {}
        for line in handle:
            one = json.loads(line)
            xml[(one["docx"], one["path"])] = one

    rows = []
    notes = []
    broke = []
    for docx in paths:
        try:
            got, note = measure(docx, xml)
        except Exception as exc:                          # noqa: BLE001
            broke.append((docx, "%s: %s" % (type(exc).__name__, exc)))
            continue
        rows.extend(got)
        notes.append(note)

    out = []
    out.append("# Q-64 · 번호가 붙은 빈 문단이 무엇인가 (F-52)")
    out.append("")
    out.append("## 0. 분모와 **짝짓기 검증**")
    out.append("")
    out.append("| | 값 |")
    out.append("|---|---:|")
    out.append("| 받은 경로 | %d |" % len(paths))
    out.append("| 읽은 문서 | %d |" % len(notes))
    out.append("| 파싱 실패 | %d |" % len(broke))
    out.append("| 글자 있고 글머리표가 아닌 `DN` 라벨 | %d |" % len(rows))
    # **어느 제품으로 낸 값인가** (SUPERVISOR.md §4). 작업 트리는 남이
    # 고칠 수 있으므로 결과 파일이 스스로 제품을 가리켜야 한다.
    #
    # **자리가 아니라 내용 해시를 적는다** — 꺼낸 사본의 절대 경로를
    # 적으면 그 경로가 파일 안에 박혀 **다른 사람이 바이트로 다시 낼 수
    # 없다**. 해시는 디렉터리와 무관하다. 적재된 파일의 **자리**는
    # 표준오류로 따로 찍는다
    out.append("| 읽은 제품 — `03_src` 묶음 해시 | `%s` |" % _src_digest())
    out.append("| 적재 확인 | `%s` |"
               % os.path.join(*_numbers.__file__.split(os.sep)[-3:]))
    out.append("")
    out.append("경로 집합을 맞댄 결과다. **`제품만`·`원문만` 이 0 이어야**")
    out.append("아래 표의 짝짓기를 믿을 수 있다. `글자 어긋남` 은 짝지어진")
    out.append("문단 가운데 제품 `para.text` 와 원문 `w:t` 가 다른 수다 —")
    out.append("0 이 아니어도 괜찮지만 **그 수가 측정의 잡음 상한**이다.")
    out.append("")
    out.append("| 문서 | 제품 본문 문단 | 원문 문단 | 제품만 | 원문만 "
               "| 짝 | 어긋남 | 그 가운데 글자가 다르다 |")
    out.append("|---|---:|---:|---:|---:|---:|---:|---:|")
    for note in notes:
        out.append("| `%s` | %d | %d | %d | %d | %d | %d | %d |"
                   % (os.path.basename(note["docx"]),
                      note["prod_body_paragraphs"], note["xml_paragraphs"],
                      note["only_prod"], note["only_xml"], note["shared"],
                      note["text_drift"], note["letter_drift"]))
    out.append("")
    out.append("합계 — 제품 본문 문단 %d · 원문 문단 %d · 짝 %d · 제품만 %d "
               "· 원문만 %d · 어긋남 %d · 그 가운데 글자가 다르다 %d"
               % (sum(n["prod_body_paragraphs"] for n in notes),
                  sum(n["xml_paragraphs"] for n in notes),
                  sum(n["shared"] for n in notes),
                  sum(n["only_prod"] for n in notes),
                  sum(n["only_xml"] for n in notes),
                  sum(n["text_drift"] for n in notes),
                  sum(n["letter_drift"] for n in notes)))
    out.append("")
    out.append("### 글자 어긋남이 **무엇인가** — 보기")
    out.append("")
    out.append("`제품` 은 `ir0.Paragraph.text`, `원문` 은 `w:t` 이어 붙인")
    out.append("것이다. 제품은 `w:tab`·`w:br` 을 글자로 넣고 이 측정은")
    out.append("`w:t` 만 넣으므로 **구분자만 다른 자리**가 생긴다. 아래는")
    out.append("공백을 모두 지워도 다른 자리, 즉 **글자가 다른** 자리다.")
    out.append("")
    out.append("| 경로 | 제품 | 원문 `w:t` |")
    out.append("|---|---|---|")
    shown = 0
    for note in notes:
        for path, left, right in note.get("drift_cases", ()):
            if shown >= examples * 2:
                break
            shown += 1
            out.append("| `%s` `%s` | %r | %r |"
                       % (os.path.basename(note["docx"])[:20], path,
                          left, right))
    if broke:
        out.append("")
        for docx, why in broke:
            out.append("- 실패 `%s` — %s" % (docx, why))

    lost = [r for r in rows if r["seen"] == 0]
    if lost_out:
        with io.open(lost_out, "w", encoding="utf-8") as handle:
            for one in lost:
                handle.write(json.dumps(one, ensure_ascii=False,
                                        sort_keys=True) + "\n")

    out.append("")
    out.append("## 1. (나) **원문 XML 에 글자가 있는가** — 가장 무거운 칸")
    out.append("")
    out.append("`w:t` 만 글자로 센다. `w:instrText`(필드 코드) ·")
    out.append("`w:delText`(지운 글자)는 따로 센다.")
    _three(out, "### 출력 횟수 × 원문 `w:t`", rows, lambda r: r["xml"])
    out.append("")
    out.append("### 0번(손실) 안의 원문 `w:t`")
    out.append("")
    out.append("| 원문 쪽 | 문단 | 문서 |")
    out.append("|---|---:|---:|")
    seat = collections.Counter(r["xml"] for r in lost)
    docs = collections.defaultdict(set)
    for r in lost:
        docs[r["xml"]].add(r["docx"])
    for key in sorted(seat):
        out.append("| %s | %d | %d |" % (key, seat[key], len(docs[key])))

    out.append("")
    out.append("### 0번(손실) 의 원문 쪽 **다른 내용**")
    out.append("")
    out.append("| 칸 | 문단이 그것을 가진 수 | 합계 |")
    out.append("|---|---:|---:|")
    for field, name in (("n_r", "`w:r` 런"),
                        ("n_t", "`w:t`"),
                        ("n_tab", "`w:r/w:tab` 탭 글자"),
                        ("n_tabstop", "`w:pPr/w:tabs/w:tab` 탭 정지 선언"),
                        ("n_br", "`w:br`"),
                        ("n_sym", "`w:sym`"),
                        ("n_instrtext", "`w:instrText`"),
                        ("n_fldsimple", "`w:fldSimple`"),
                        ("n_bookmarkstart", "`w:bookmarkStart`"),
                        ("n_drawing", "`w:drawing`"),
                        ("n_pict", "`w:pict`"),
                        ("n_object", "`w:object`"),
                        ("n_chart", "`c:chart`"),
                        ("n_math", "`m:oMath`"),
                        ("n_txbx", "`w:txbxContent`"),
                        ("n_footnoteref", "`w:footnoteReference`"),
                        ("n_t_box", "상자 안 `w:t`"),
                        ("n_t_fall", "`mc:Fallback` 안 `w:t`")):
        have = sum(1 for r in lost if r["xml_row"].get(field, 0))
        total = sum(r["xml_row"].get(field, 0) for r in lost)
        out.append("| %s | %d | %d |" % (name, have, total))
    out.append("")
    out.append("| 칸 | 비지 않은 문단 | 보기 |")
    out.append("|---|---:|---|")
    for field, name in (("instr", "`w:instrText` 글자"),
                        ("deltext", "`w:delText` 글자"),
                        ("wt_box", "상자 안 글자"),
                        ("wt_fall", "`mc:Fallback` 안 글자")):
        mine = [r for r in lost if (r["xml_row"].get(field) or "").strip()]
        sample = (mine[0]["xml_row"][field][:40] if mine else "")
        out.append("| %s | %d | %r |" % (name, len(mine), sample))

    out.append("")
    out.append("## 2. (가) IR₀ 안이 정말 비었는가")
    _three(out, "### 출력 횟수 × IR₀ 안", rows, lambda r: r["ir0"])
    out.append("")
    out.append("### 0번(손실) × (IR₀ 안, 원문 `w:t`) 교차")
    out.append("")
    out.append("| IR₀ 안 | 원문 `w:t` | 문단 | 문서 |")
    out.append("|---|---|---:|---:|")
    seat = collections.Counter((r["ir0"], r["xml"]) for r in lost)
    docs = collections.defaultdict(set)
    for r in lost:
        docs[(r["ir0"], r["xml"])].add(r["docx"])
    for key in sorted(seat):
        out.append("| %s | %s | %d | %d |"
                   % (key[0], key[1], seat[key], len(docs[key])))
    out.append("")
    out.append("`inlines` 종류 모음 (0번 안):")
    out.append("")
    out.append("| 종류 | 문단 |")
    out.append("|---|---:|")
    kinds = collections.Counter()
    for r in lost:
        for name, count in r["kinds"].items():
            kinds[name] += 1 if count else 0
    if not kinds:
        out.append("| (없음 — 모든 0번 문단의 `inlines` 가 0개다) | 0 |")
    for name in sorted(kinds):
        out.append("| %s | %d |" % (name, kinds[name]))

    out.append("")
    out.append("## 3. (라) 분포 — 문서마다 · 자리마다")
    out.append("")
    out.append("| 문서 | 분모 | 0번 | 1번 | 2번 이상 | 0번 가운데 셀 안 "
               "| 0번 가운데 본문 직속 |")
    out.append("|---|---:|---:|---:|---:|---:|---:|")
    for docx in sorted({r["docx"] for r in rows}):
        mine = [r for r in rows if r["docx"] == docx]
        zero = [r for r in mine if r["seen"] == 0]
        cell = sum(1 for r in zero if ".r" in r["path"])
        out.append("| `%s` | %d | %d | %d | %d | %d | %d |"
                   % (os.path.basename(docx)[:28], len(mine), len(zero),
                      sum(1 for r in mine if r["seen"] == 1),
                      sum(1 for r in mine if r["seen"] >= 2),
                      cell, len(zero) - cell))
    out.append("")
    out.append("### 0번(손실) 의 자리 — 셀 열과 그 행의 다른 칸")
    out.append("")
    out.append("| 자리 | 열 | 그 행의 다른 칸 글자 | 그 셀의 블록 수 "
               "| 문단 | 문서 |")
    out.append("|---|---|---|---:|---:|---:|")
    seat = collections.Counter()
    docs = collections.defaultdict(set)
    for r in lost:
        row = r["xml_row"]
        where = "셀" if ".r" in r["path"] else "본문 직속"
        col = ("c%s/%s" % (row.get("col"), row.get("ncells"))
               if where == "셀" else "-")
        other = row.get("row_other_chars")
        band = "-"
        if other is not None:
            band = "0자" if other == 0 else ("1~20자" if other <= 20
                                             else "21자 이상")
        key = (where, col, band, row.get("cell_blocks", "-"))
        seat[key] += 1
        docs[key].add(r["docx"])
    for key in sorted(seat, key=lambda k: (-seat[k], str(k))):
        out.append("| %s | %s | %s | %s | %d | %d |"
                   % (key[0], key[1], key[2], key[3], seat[key],
                      len(docs[key])))

    out.append("")
    out.append("### 셀 안 0번 — 그 표 **첫 행의 같은 열** 글자")
    out.append("")
    out.append("`№` 꼴이면 그 열은 **행 번호 열**이고 번호가 그 칸의")
    out.append("내용이다. 비어 있으면 머리 행이 없는 표다.")
    out.append("")
    out.append("| 표 첫 행의 그 열 글자 | 열 수 | 문단 | 문서 |")
    out.append("|---|---|---:|---:|")
    seat = collections.Counter()
    docs = collections.defaultdict(set)
    for r in lost:
        if ".r" not in r["path"]:
            continue
        row = r["xml_row"]
        key = (repr(row.get("col_head", ""))[:30], str(row.get("ncells")))
        seat[key] += 1
        docs[key].add(r["docx"])
    for key in sorted(seat, key=lambda k: (-seat[k], str(k))):
        out.append("| %s | %s | %d | %d |"
                   % (key[0], key[1], seat[key], len(docs[key])))

    out.append("")
    out.append("### 본문 직속 0번 — `w:sectPr` 를 들고 있는가")
    out.append("")
    out.append("`w:pPr/w:sectPr` 가 있으면 **구역 끝 문단**이다. 글이 아니라")
    out.append("구역 경계를 담으려고 존재하는 문단이고, 번호 매기기 스타일이")
    out.append("걸려 있으면 카운터를 하나 쓴다.")
    out.append("")
    out.append("| 자리 | `w:sectPr` | 문단 | 문서 |")
    out.append("|---|---|---:|---:|")
    seat = collections.Counter()
    docs = collections.defaultdict(set)
    for r in lost:
        key = ("셀" if ".r" in r["path"] else "본문 직속",
               "있다" if r["xml_row"].get("sectpr") else "없다")
        seat[key] += 1
        docs[key].add(r["docx"])
    for key in sorted(seat, key=lambda k: (-seat[k], str(k))):
        out.append("| %s | %s | %d | %d |"
                   % (key[0], key[1], seat[key], len(docs[key])))

    out.append("")
    out.append("### 0번(손실) 의 번호 선언")
    out.append("")
    out.append("| `numFmt` | `lvlText` | 문단 | 문서 |")
    out.append("|---|---|---:|---:|")
    seat = collections.Counter()
    docs = collections.defaultdict(set)
    for r in lost:
        key = (r["fmt"], r["lvl_text"])
        seat[key] += 1
        docs[key].add(r["docx"])
    for key in sorted(seat, key=lambda k: (-seat[k], str(k))):
        out.append("| `%s` | `%s` | %d | %d |"
                   % (key[0], key[1], seat[key], len(docs[key])))
    out.append("")
    out.append("### 0번(손실) 의 문단 스타일과 `w:spacing`")
    out.append("")
    out.append("| 스타일 이름 | 번호 출처 | `w:spacing` | 문단 | 문서 |")
    out.append("|---|---|---|---:|---:|")
    seat = collections.Counter()
    docs = collections.defaultdict(set)
    for r in lost:
        row = r["xml_row"]
        source = ("문단 `w:numPr`" if row.get("numId") is not None
                  else ("스타일 `%s`" % row.get("style_num_from")
                        if row.get("style_numId") is not None else "?"))
        key = (row.get("style_name", ""), source,
               json.dumps(row.get("spacing", {}), sort_keys=True,
                          ensure_ascii=False))
        seat[key] += 1
        docs[key].add(r["docx"])
    for key in sorted(seat, key=lambda k: (-seat[k], str(k))):
        out.append("| `%s` | %s | `%s` | %d | %d |"
                   % (key[0], key[1], key[2], seat[key], len(docs[key])))

    out.append("")
    out.append("## 4. (마) 번호 구멍이 출력에 보이는가")
    out.append("")
    sites, gap_total, edge, no_value = _holes(rows)
    out.append("| | 값 |")
    out.append("|---|---:|")
    out.append("| 구멍 자리 (나간 라벨 둘 사이가 2 이상 벌어졌다) | %d |"
               % len(sites))
    out.append("| 그 구멍이 삼킨 번호 수 | %d |" % gap_total)
    out.append("| 묶음의 **끝**에서 버려져 구멍이 보이지 않는 문단 | %d |"
               % edge)
    out.append("| 라벨에 정수가 없어 셀 수 없는 문단 (`a.` · `iv)`) | %d |"
               % no_value)
    out.append("| 구멍이 있는 문서 | %d |"
               % len({k[0][0] for k in sites}))
    out.append("")
    out.append("구멍 보기:")
    for key, left, right, a, b in sites[:examples]:
        out.append("- `%s` numId=%s ilvl=%d — `%s`(%d) 다음이 `%s`(%d)"
                   % (os.path.basename(key[0])[:28], key[1], key[2],
                      left["label"], a, right["label"], b))
        out.append("  앞 줄: %r" % left["line"][:90])
        out.append("  뒤 줄: %r" % right["line"][:90])

    out.append("")
    out.append("### 번호 칸이 **빈 칸**으로 남는가")
    out.append("")
    out.append("| 문서 | 0번 가운데 셀 안 | 첫 칸이 빈 표 행 | 표 줄 전체 |")
    out.append("|---|---:|---:|---:|")
    shown = []
    for docx in sorted({r["docx"] for r in lost}):
        cell = sum(1 for r in lost
                   if r["docx"] == docx and ".r" in r["path"])
        try:
            hit, table, sample = _empty_cells(docx)
        except Exception as exc:                          # noqa: BLE001
            out.append("| `%s` | %d | 실패 %s | - |"
                       % (os.path.basename(docx)[:28], cell, exc))
            continue
        out.append("| `%s` | %d | %d | %d |"
                   % (os.path.basename(docx)[:28], cell, hit, table))
        if cell and sample:
            shown.append((docx, sample))
    out.append("")
    out.append("첫 칸이 빈 표 행 보기:")
    for docx, sample in shown[:examples]:
        out.append("- `%s`" % os.path.basename(docx)[:28])
        for line in sample:
            out.append("  %r" % line[:110])

    out.append("")
    out.append("### 0번이 **카운터를 쓰는가** — 그 뒤에 나간 라벨")
    out.append("")
    out.append("우리는 버린 문단에도 카운터를 하나 쓴다. Word 가 쓰지")
    out.append("않는다면 **그 뒤에 나간 라벨의 값이 그만큼 부풀어 있다.**")
    out.append("여기서는 Word 가 어떻게 하는지 묻지 않고 **영향을 받는")
    out.append("자리의 수**만 센다 — Word 쪽은 §7 오라클이 답한다.")
    out.append("")
    groups = collections.defaultdict(list)
    for row in rows:
        groups[(row["docx"], row["num_id"], row["ilvl"])].append(row)
    after = 0
    after_docs = set()
    for key in sorted(groups, key=lambda k: (k[0], str(k[1]), k[2])):
        mine = groups[key]
        dropped = 0
        for r in mine:
            if r["seen"] == 0:
                dropped += 1
            elif dropped:
                after += 1
                after_docs.add(r["docx"])
    out.append("| | 값 |")
    out.append("|---|---:|")
    out.append("| 0번 뒤에 나간 라벨 (값이 부풀 수 있는 자리) | %d |" % after)
    out.append("| 그 문서 | %d |" % len(after_docs))

    out.append("")
    out.append("## 5. 0번이 든 번호 묶음을 **차례대로** 늘어놓는다")
    out.append("")
    out.append("`(numId, ilvl)` 묶음을 문서 순서로 적는다. `·` 는 나간")
    out.append("라벨, `✗` 는 0번이다. 묶음이 24개를 넘으면 수만 적는다 —")
    out.append("248행 표 하나가 보고서를 덮지 않게 한다.")
    out.append("")
    for key in sorted(groups, key=lambda k: (k[0], str(k[1]), k[2])):
        mine = groups[key]
        if not any(r["seen"] == 0 for r in mine):
            continue
        out.append("- `%s` numId=%s ilvl=%d — %d개 (0번 %d)"
                   % (os.path.basename(key[0])[:28], key[1], key[2],
                      len(mine), sum(1 for r in mine if r["seen"] == 0)))
        if len(mine) > 24:
            out.append("  (24개를 넘어 생략)")
            continue
        for r in mine:
            body = (r["xml_row"].get("wt", "") or "").strip()
            out.append("  %s %-8s %r"
                       % ("·" if r["seen"] else "✗", r["label"], body[:46]))

    out.append("")
    out.append("## 6. 오라클 대조 — **문서 자신이 적어 둔 Word 번호**")
    out.append("")
    out.append("`TOC` 필드의 결과 구역은 Word 가 자기가 그린 제목 줄을")
    out.append("글자로 적어 둔 것이다. 그 글자에서 제목 본문을 떼면 남는")
    out.append("머리가 **Word 가 그 제목에 준 번호**다. 우리 라벨과 견준다.")
    out.append("")
    out.append("캐시에 그 제목이 없으면 **대조할 수 없다** — 목차는 Word 가")
    out.append("고른 수준만 담으므로 없다는 것이 틀렸다는 뜻이 아니다.")
    out.append("")
    out.append("| 문서 | 캐시 항목 | 대조한 제목 | 일치 | 다름 | 대조 못 함 |")
    out.append("|---|---:|---:|---:|---:|---:|")
    clash = []
    for docx in sorted({r["docx"] for r in rows}):
        try:
            cache = ORACLE.toc_cache(docx)
            marks = ORACLE.blanks(docx)[1]
        except Exception as exc:                          # noqa: BLE001
            out.append("| `%s` | 실패 %s | - | - | - | - |"
                       % (os.path.basename(docx)[:28], exc))
            continue
        hit = miss = none = 0
        for r in rows:
            if r["docx"] != docx:
                continue
            title = (r["xml_row"].get("wt") or "")
            texts = []
            for name in marks.get(r["path"], ()):
                if name.startswith("_Toc"):
                    texts.extend(cache.get(name, ()))
            if not title.strip() or not texts:
                none += 1
                continue
            got = None
            for text in texts:
                # 제목 글자를 **깎아서** 찾는다. 캐시는 `w:t` 를 이어 붙인
                # 것이므로 양끝 공백이 남지 않는데, 문단 글자에는 남을 수
                # 있다 — `body[1106]` 의 `'Administered items '` 가 그래서
                # 못 찾혔고 `대조 못 함` 으로 세어졌다 (검증 2026-12-05)
                at = text.find(title.strip())
                if at > 0:
                    got = text[:at]
                    break
            if got is None:
                none += 1
            elif got == r["label"]:
                hit += 1
            else:
                miss += 1
                clash.append((docx, r["path"], r["label"], got, title))
        out.append("| `%s` | %d | %d | %d | %d | %d |"
                   % (os.path.basename(docx)[:28],
                      len([k for k in cache if k.startswith("_Toc")]),
                      hit + miss, hit, miss, none))
    out.append("")
    out.append("### 다른 줄 전수")
    out.append("")
    out.append("| 경로 | 우리 | Word | 제목 |")
    out.append("|---|---|---|---|")
    if not clash:
        out.append("| (없다) | - | - | - |")
    for docx, path, ours, theirs, title in clash:
        out.append("| `%s` | `%s` | `%s` | %s |"
                   % (path, ours, theirs, title[:46]))

    out.append("")
    out.append("## 7. 0번(손실) 전수 보기")
    out.append("")
    shown = collections.Counter()
    for r in lost:
        if shown[r["docx"]] >= examples:
            continue
        shown[r["docx"]] += 1
        row = r["xml_row"]
        out.append("- `%s` `%s` 라벨 %r 선언 %r"
                   % (os.path.basename(r["docx"])[:28], r["path"],
                      r["label"], r["lvl_text"]))
        out.append("  IR₀ %s · 원문 %s · `w:t` %r · 런 %s · 열 %s/%s "
                   "· 그 행 다른 칸 %s자"
                   % (r["ir0"], r["xml"], row.get("wt", "")[:30],
                      row.get("n_r"), row.get("col"), row.get("ncells"),
                      row.get("row_other_chars")))

    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("docx", nargs="*")
    ap.add_argument("--paths", help="경로 목록 파일. 공백 든 이름 때문에 있다")
    ap.add_argument("--xml", required=True, help="q64_xml.py 가 낸 JSONL")
    ap.add_argument("--examples", type=int, default=6)
    ap.add_argument("--lost-out", default="",
                    help="0번(손실) 행을 JSONL 로 적는다. 1차 증거다")
    ap.add_argument("--src", default="",
                    help="제품 `03_src` 사본의 자리. `git archive <커밋> "
                         "03_src` 로 꺼낸 것을 겨눈다. **import 보다 먼저** "
                         "읽히므로 argparse 는 도움말만 맡는다")
    args = ap.parse_args(argv)

    paths = list(args.docx)
    if args.paths:
        with io.open(args.paths, encoding="utf-8") as handle:
            paths += [x.rstrip("\n") for x in handle if x.strip()]

    sys.stderr.write("읽은 제품 (자리) %s\n" % _numbers.__file__)
    sys.stderr.write("읽은 제품 (묶음 해시) %s\n" % _src_digest())
    sys.stdout.write(run(paths, args.xml, args.examples, args.lost_out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
