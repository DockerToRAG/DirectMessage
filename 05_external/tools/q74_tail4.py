# -*- coding: utf-8 -*-
"""Q-74 · `TOC` 캐시가 `2.2` 를 말하는데 우리가 `2.1` 을 내는 자리의 **원인**.

겨누는 것은 `dtf_annual_2024-25` 의 `_Toc210213996`…`999` 넷이다. 캐시가
정답을 글자로 들고 있으므로 묻는 것은 "어느 쪽이 맞나" 가 아니라
**"둘째 성분의 카운터가 어디서 하나 덜 오르나"** 다.

## 이 도구는 **제품을 import 한다**

과업 카드가 요구하는 칸 둘이 제품의 값이다 — `walk.Site.in_table` 과
`DN` 라벨. 그러므로 `--src` 로 받은 `03_src` 를 적재하고 **적재한 파일
경로를 출력 머리에 찍는다** (`q65_judge.py` 와 같은 규약). 작업 트리를
읽지 않는다.

**선언(`numId`·`abstractNumId`·`w:start`·`w:startOverride`)은 제품을 믿지
않고 `zipfile` + `xml.etree` 로 `word/numbering.xml` 을 직접 읽어 같은 표에
나란히 찍는다** — 제품의 전사가 틀렸을 경우를 가리기 위한 자리다.

캐시 읽기는 `q65_cache.py` 가 하고 그쪽도 제품을 import 하지 않는다.

## 무엇을 찍는가

1. **뼈대** — 네 앵커의 문단과, 그 앞에서 **같은 카운터 자리**(`_seat`)를
   건드린 문단 전부를 문서 순서로. 칸은 과업 카드 §2-① 이 정한 일곱이다
2. **`ilvl 1` 전수** — 네 문단 앞에서 `ilvl == 1` 인 문단 전부 (자리 무관).
   카드가 요구한 목록이다
3. **선언 대조** — 쓰인 `numId` 마다 원문 `numbering.xml` 의 선언

## §6.6 — 이 도구는 **출력 횟수를 세지 않는다**

묻는 것은 **번호 값의 옳음**이고 글자가 몇 번 나갔는가(0번 손실 · 1번 ·
2번 이상 중복)를 세지 않는다. 그러므로 이 수를 손실·중복의 근거로 쓸 수
없다.

사용법:

    python3 -I 05_external/tools/q74_tail4.py \
        --src /tmp/q74/base/03_src \
        --docx 05_external/data/au_gov/dtf_annual_2024-25.docx \
        --anchor _Toc210213996 --anchor _Toc210213997 \
        --anchor _Toc210213998 --anchor _Toc210213999

끝값은 언제나 0 이다 — **측정 도구이고 판정하지 않는다.**
"""

from __future__ import annotations

import argparse
import os
import sys
import xml.etree.ElementTree as ET
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import q65_cache as Q                                      # noqa: E402

W = Q.W


# ── 원문 선언 — 제품을 믿지 않는 쪽 ──────────────────────────────────
def declared(docx: str):
    """`word/numbering.xml` 직독. `numId → (abstractNumId, {ilvl: 선언})`."""
    with zipfile.ZipFile(docx) as archive:
        if "word/numbering.xml" not in archive.namelist():
            return {}, {}
        root = ET.fromstring(archive.read("word/numbering.xml"))
    abstracts = {}
    for node in root.findall(W + "abstractNum"):
        ident = node.get(W + "abstractNumId") or ""
        levels = {}
        for lvl in node.findall(W + "lvl"):
            ilvl = int(lvl.get(W + "ilvl") or 0)
            start = lvl.find(W + "start")
            text = lvl.find(W + "lvlText")
            fmt = lvl.find(W + "numFmt")
            restart = lvl.find(W + "lvlRestart")
            levels[ilvl] = {
                "start": None if start is None else start.get(W + "val"),
                "text": None if text is None else text.get(W + "val"),
                "fmt": None if fmt is None else fmt.get(W + "val"),
                "restart": None if restart is None else restart.get(W + "val"),
                "override": None,
            }
        abstracts[ident] = levels
    nums = {}
    for node in root.findall(W + "num"):
        ident = node.get(W + "numId") or ""
        ref = node.find(W + "abstractNumId")
        abstract = "" if ref is None else (ref.get(W + "val") or "")
        levels = {}
        for ilvl, one in abstracts.get(abstract, {}).items():
            levels[ilvl] = dict(one)
        for lvl in node.findall(W + "lvlOverride"):
            ilvl = int(lvl.get(W + "ilvl") or 0)
            seat = levels.setdefault(ilvl, {"start": None, "text": None,
                                            "fmt": None, "restart": None,
                                            "override": None})
            over = lvl.find(W + "startOverride")
            if over is not None:
                seat["override"] = over.get(W + "val")
            inner = lvl.find(W + "lvl")
            if inner is not None:
                start = inner.find(W + "start")
                text = inner.find(W + "lvlText")
                fmt = inner.find(W + "numFmt")
                if start is not None:
                    seat["start"] = start.get(W + "val")
                if text is not None:
                    seat["text"] = text.get(W + "val")
                if fmt is not None:
                    seat["fmt"] = fmt.get(W + "val")
        nums[ident] = (abstract, levels)
    return nums, abstracts


# ── 제품 쪽 ─────────────────────────────────────────────────────────
def _purge():
    for name in sorted(sys.modules):
        if name == "word2md" or name.startswith("word2md."):
            del sys.modules[name]


def product(src: str, docx: str):
    """`(sites, labels_by_path, defs_by_numid, 적재한 파일)`."""
    _purge()
    sys.path.insert(0, src)
    try:
        from word2md import parse                          # noqa: PLC0415
        from word2md.dla import numbers, walk              # noqa: PLC0415
        where = numbers.__file__
        doc = parse.parse(docx)
        sites = walk.paragraphs(doc)
        labels = numbers.label(doc, sites)
        by_path = {one.path: one for one in labels}
        rows = []
        for index, site in enumerate(sites):
            got = numbers.effective(site.para)
            rows.append({
                "index": index,
                "path": site.path,
                "in_table": site.in_table,
                "container": site.container,
                "text": site.para.text,
                "marks": tuple(getattr(m, "name", "")
                               for m in site.para.bookmarks),
                "num": got,
                "style": getattr(site.para.style, "name", ""),
            })
        seats = {}
        for one in doc.numbering_defs:
            seats[one.num_id] = {
                "abstract": one.abstract,
                "levels": {lvl.ilvl: {"start": lvl.start,
                                      "override": lvl.start_override,
                                      "fmt": lvl.fmt, "text": lvl.text,
                                      "restart": lvl.restart}
                           for lvl in one.levels},
            }
        return rows, by_path, seats, where
    finally:
        if sys.path and sys.path[0] == src:
            sys.path.pop(0)
        _purge()


def seat_of(seats, num_id):
    """제품의 `_seat` 과 같은 규칙 — `abstractNumId` 가 있으면 공유다."""
    one = seats.get(num_id)
    if one is None:
        return ("?", num_id)
    if one["abstract"]:
        return ("abstract", one["abstract"])
    return ("num", num_id)


def cell(value):
    if value is None:
        return "**(없다)**"
    if value == "":
        return "**(빈 글자)**"
    return "`%s`" % value


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, help="03_src 사본 경로")
    ap.add_argument("--docx", required=True)
    ap.add_argument("--anchor", action="append", default=[])
    args = ap.parse_args(argv)

    docx = args.docx
    rows, labels, seats, where = product(args.src, docx)
    nums, _abs = declared(docx)
    cache_rows, _marks, _fields = Q.read(docx)
    cache = {one["anchor"]: one for one in cache_rows}

    out = []
    out.append("# Q-74 · `TOC` 캐시가 하나 높은 네 자리 — 앞의 `ilvl 1` 전수")
    out.append("")
    out.append("출력 횟수(0번·1번·2번 이상)를 세지 않는다 — **값의 옳음**만 "
               "본다.")
    out.append("")
    out.append("| 칸 | 값 |")
    out.append("|---|---|")
    out.append("| 문서 | `%s` |" % docx)
    out.append("| 적재한 제품 | `%s` |" % where)
    out.append("| 본문 문단 | %d |" % len(rows))
    out.append("| 캐시 항목 | %d |" % len(cache_rows))
    out.append("")

    # 네 앵커의 문단
    want = list(args.anchor)
    target = {}
    for one in rows:
        for name in one["marks"]:
            if name in want:
                target.setdefault(name, one)
    missing = [name for name in want if name not in target]
    out.append("## 겨누는 앵커")
    out.append("")
    out.append("| 앵커 | 캐시 | 우리 라벨 | 경로 | `numId` | `ilvl` |")
    out.append("|---|---|---|---|---|---|")
    for name in want:
        one = target.get(name)
        if one is None:
            out.append("| `%s` | %s | **(문단을 못 찾았다)** | - | - | - |"
                       % (name, cell((cache.get(name) or {}).get("number"))))
            continue
        lab = labels.get(one["path"])
        got = one["num"] or ("", -1, "")
        out.append("| `%s` | %s | %s | `%s` | `%s` | `%s` |" % (
            name, cell((cache.get(name) or {}).get("number")),
            cell(None if lab is None else lab.text),
            one["path"], got[0], got[1]))
    out.append("")
    if missing:
        out.append("**못 찾은 앵커**: %s" % ", ".join("`%s`" % m
                                                   for m in missing))
        out.append("")

    if not target:
        sys.stdout.write("\n".join(out) + "\n")
        return 0

    last = max(one["index"] for one in target.values())
    target_paths = {one["path"] for one in target.values()}
    target_seats = set()
    for one in target.values():
        if one["num"]:
            target_seats.add(seat_of(seats, one["num"][0]))

    def block(title, picked, note=""):
        out.append("## %s" % title)
        out.append("")
        if note:
            out.append(note)
            out.append("")
        out.append("| # | 경로 | `numId` | `abstract` | 자리 | `ilvl` | "
                   "출처 | 글자 수 | 표 칸 | `startOverride` | `start` | "
                   "`lvlText` | 우리 라벨 | `_Toc` | 캐시 |")
        out.append("|---:|---|---|---|---|---:|---|---:|---|---|---|---|"
                   "---|---|---|")
        for one in picked:
            num_id, ilvl, source = one["num"]
            decl = nums.get(num_id, ("", {}))
            lvl = decl[1].get(ilvl, {})
            lab = labels.get(one["path"])
            toc = [m for m in one["marks"] if m.startswith(Q.TOC_PREFIX)]
            seat = seat_of(seats, num_id)
            said = None
            if toc:
                said = (cache.get(toc[0]) or {}).get("number")
                if toc[0] not in cache:
                    said = "(캐시에 없다)"
            out.append("| %d | `%s` | `%s` | %s | `%s:%s` | %d | `%s` | %d | "
                       "%s | %s | %s | %s | %s | %s | %s |" % (
                           one["index"], one["path"], num_id,
                           cell(decl[0] or None), seat[0], seat[1], ilvl,
                           source, len(one["text"].strip()),
                           "**예**" if one["in_table"] else "아니다",
                           cell(lvl.get("override")), cell(lvl.get("start")),
                           cell(lvl.get("text")),
                           cell(None if lab is None else lab.text),
                           cell(toc[0] if toc else None),
                           cell(said)))
        out.append("")
        out.append("문단 수 **%d**" % len(picked))
        out.append("")

    picked = [one for one in rows
              if one["num"] and one["index"] <= last
              and one["num"][1] == 1]
    block("① `ilvl 1` 전수 — 네 문단과 그 앞 (자리 무관)", picked,
          "과업 카드 §2-① 이 요구한 목록이다. 네 문단 자신을 포함한다.")

    kin = [one for one in rows
           if one["num"] and one["index"] <= last
           and seat_of(seats, one["num"][0]) in target_seats]
    block("② 같은 카운터 자리를 건드린 문단 전수 (모든 `ilvl`)", kin,
          "네 문단이 쓰는 자리 %s 를 건드린 문단 전부다 — 둘째 성분의 "
          "카운터가 오르내린 자리가 전부 여기 있다."
          % ", ".join("`%s:%s`" % s for s in sorted(target_seats)))

    # 선언 대조
    used = []
    for one in kin + picked:
        if one["num"][0] not in used:
            used.append(one["num"][0])
    out.append("## ③ 선언 대조 — 원문 `numbering.xml` 직독 · 제품 전사")
    out.append("")
    out.append("| `numId` | `abstract` | `ilvl` | 원문 `start` | "
               "원문 `startOverride` | 원문 `lvlText` | 원문 `lvlRestart` | "
               "제품 `start` | 제품 `start_override` | 제품 `lvlText` | "
               "제품 `restart` | 같나 |")
    out.append("|---|---|---:|---|---|---|---|---|---|---|---|---|")
    for num_id in used:
        raw_abs, raw_levels = nums.get(num_id, ("", {}))
        got = seats.get(num_id, {"abstract": "", "levels": {}})
        for ilvl in sorted(set(raw_levels) | set(got["levels"])):
            a = raw_levels.get(ilvl, {})
            b = got["levels"].get(ilvl, {})

            def same(x, y):
                if x is None and y is None:
                    return True
                if x is None or y is None:
                    return False
                return str(x) == str(y)

            ok = (same(a.get("start"), b.get("start"))
                  and same(a.get("override"), b.get("override"))
                  and same(a.get("text"), b.get("text"))
                  and same(a.get("restart"), b.get("restart")))
            out.append("| `%s` | %s | %d | %s | %s | %s | %s | %s | %s | "
                       "%s | %s | %s |" % (
                           num_id, cell(raw_abs or None), ilvl,
                           cell(a.get("start")), cell(a.get("override")),
                           cell(a.get("text")), cell(a.get("restart")),
                           cell(b.get("start")), cell(b.get("override")),
                           cell(b.get("text")), cell(b.get("restart")),
                           "같다" if ok else "**다르다**"))
    out.append("")
    sys.stdout.write("\n".join(out) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
