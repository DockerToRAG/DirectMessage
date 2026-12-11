# -*- coding: utf-8 -*-
"""Q-87 · **번호가 붙은 빈 문단**의 전수 census — 분모를 먼저 적는다.

## 묻는 것

`numbering` 선언이 있고 **런 글자가 없는** 문단이 몇이고, 그 가운데

* `dla/numbers.py` 가 **라벨을 세우지 않는** 자리가 몇인가 (L2 앞쪽)
* **라벨이 섰는데** 뒤 단계가 버리는 자리가 몇인가 (L2 뒤쪽)
* 표 칸 안 / 표 밖으로 갈리는 수가 각각 몇인가 (L3 의 A·B)

**세 갈래(0번·1번·2번 이상)는 세지 않는다** — 그것은 출력을 보는
`q87_numout.py` 몫이다. 이 도구는 **선언 쪽 한 방향만** 센다
(`AGENTS.md` §6.6 — 이 사실을 결론에도 붙인다).

## 두 기준을 따로 센다 — 분모가 다르다

| 기준 | 무엇 |
|---|---|
| **선언 기준** | `numbers.effective` 가 `numId ∉ {"", "0"}` 이고 `para.text.strip()` 이 빈 자리 |
| **닿는 기준** | 위에 더해 `numId` 의 `w:num` 정의가 있고 그 `ilvl` 의 `w:lvl` 선언도 있는 자리 — `dla/numbers.py` 가 **빈 문단 분기에 실제로 닿는** 자리다 |

둘이 다르면 "선언은 있는데 정의가 없어" 앞에서 끊긴 자리가 있는 것이다.
두 수를 **같은 표에** 찍는다.

## A·B 를 가르는 근거는 **선언**이다

`walk.Site.in_table`(IR₀ 격자가 말하는 자리)로만 가른다 — 문서 이름도,
`№` 같은 **글자 목록도 쓰지 않는다**. 표 안 자리의 열 번호와 그 표 첫 행의
글자는 **날값으로 찍기만** 하고 판정에 넣지 않는다 (`AGENTS.md` §4).

표 밖 자리의 "구역 끝" 은 `ir0.Section.at` 이 적은 **선언**이다 —
본문 블록 번호가 어떤 절의 `at` 과 같으면 그 문단이 `w:sectPr` 을 들었다.

## 칸 단위

경로의 마지막 `.rNcM` 조각이 칸이다. 같은 칸에 빈 번호 문단이 둘 있으면
**칸은 하나**다 — 칸 단위 분모는 그렇게 센다.

    python3 05_external/tools/q87_census.py --paths <목록> \
        --src <사본>/03_src --src-id <03_src 묶음 해시> --out <결과>

경로는 **목록 파일에서 한 줄씩** 읽는다. 쉘 인자로 넘기면 공백이 든
파일명이 쪼개진다.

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
    """`--src <경로>` 를 **import 보다 먼저** 읽는다 (Q-46 의 함정).

    `argparse` 를 기다리면 작업 트리의 `03_src` 가 `sys.path` 앞에 와서
    남의 미커밋 변경을 내 수로 적는다.
    """
    for index, item in enumerate(argv):
        if item == "--src" and index + 1 < len(argv):
            return argv[index + 1]
        if item.startswith("--src="):
            return item.split("=", 1)[1]
    return ""


SRC = _pinned(sys.argv) or os.path.join(ROOT, "03_src")
sys.path.insert(0, SRC)

from word2md import ir0, parse                              # noqa: E402
from word2md.dla import numbers as _numbers                 # noqa: E402
from word2md.dla import pipeline as _pipeline               # noqa: E402
from word2md.dla import walk as _walk                       # noqa: E402

_CELL = re.compile(r"\.r(\d+)c(\d+)")


def src_digest(root=None):
    """적재된 `03_src` 의 **내용** 해시. 디렉터리 자리와 무관하다."""
    root = root or SRC
    lines = []
    for here, _dirs, names in os.walk(root):
        for name in sorted(names):
            if not name.endswith(".py"):
                continue
            full = os.path.join(here, name)
            with io.open(full, "rb") as handle:
                body = handle.read()
            lines.append("%s %s" % (hashlib.sha1(body).hexdigest(),
                                    os.path.relpath(full, root)))
    joined = "\n".join(sorted(lines, key=lambda x: x.split(" ", 1)[1]))
    return hashlib.sha1(joined.encode("utf-8")).hexdigest()


def read_paths(name):
    """경로 목록. **파일에서 읽는다** — 공백이 든 파일명이 있다."""
    out = []
    for line in io.open(name, encoding="utf-8"):
        line = line.rstrip("\n")
        if line.strip():
            out.append(line)
    return out


def cell_of(path):
    """경로의 **가장 안쪽** 칸. `(표 경로, r, c)` 또는 `None`."""
    found = list(_CELL.finditer(path))
    if not found:
        return None
    last = found[-1]
    return (path[:last.start()], int(last.group(1)), int(last.group(2)))


def site_rows(docx, doc, labels):
    """한 문서의 번호 선언 문단 전부. 빈 것과 글자 있는 것 **둘 다**."""
    defs = {one.num_id: one for one in doc.numbering_defs}
    ends = {sec.at for sec in doc.sections if sec.at >= 0}
    label_of = {one.path: one for one in labels.numbers}
    out = []
    sites = _walk.paragraphs(doc) + _walk.parts(doc)
    for site in sites:
        got = _numbers.effective(site.para)
        if got is None:
            continue
        num_id, ilvl, source = got
        if num_id in ("", "0"):
            continue
        one = defs.get(num_id)
        levels = {lvl.ilvl: lvl for lvl in one.levels} if one else {}
        here = levels.get(ilvl)
        label = label_of.get(site.path)
        top = site.path.split(".")[0]
        block = int(top[1:-1]) if top.startswith("[") else -1
        out.append({
            "docx": docx,
            "path": site.path,
            "num_id": num_id,
            "ilvl": ilvl,
            "source": source,
            "container": site.container,
            "in_table": bool(site.in_table),
            "blank": not site.para.text.strip(),
            "inlines": len(site.para.inlines),
            "def_found": one is not None,
            "level_found": here is not None,
            "fmt": here.fmt if here is not None else "",
            "lvl_text": here.text if here is not None else "",
            "start_override": (here.start_override
                               if here is not None else None),
            "labelled": label is not None,
            "label_text": label.text if label is not None else "",
            "cell": cell_of(site.path),
            "sect_end": (not site.in_table) and block in ends,
            "block": block,
        })
    return out


def table_head(doc, path):
    """표 첫 행 첫 칸의 글자. **날값이고 판정에 쓰지 않는다.**"""
    for site in _walk.tables(doc):
        if site.path != path:
            continue
        rows = site.table.rows
        if not rows or not rows[0].cells:
            return ""
        first = rows[0].cells[0]
        got = " ".join(b.text.strip() for b in first.blocks
                       if isinstance(b, ir0.Paragraph) and b.text.strip())
        return got[:40]
    return ""


def heads_of(doc, rows):
    """빈 자리가 든 표마다 첫 행 첫 칸 글자. 경로 → 글자."""
    want = {r["cell"][0] for r in rows if r["cell"]}
    return {p: table_head(doc, p) for p in sorted(want)}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--paths", required=True)
    ap.add_argument("--src", default="")
    ap.add_argument("--src-id", default="", help="`git rev-parse <커밋>:03_src`")
    ap.add_argument("--out", default="")
    ap.add_argument("--jsonl", default="")
    args = ap.parse_args(argv)

    paths = read_paths(args.paths)
    broke = []
    rows = []
    heads = {}
    for docx in paths:
        try:
            doc = parse.parse(docx)
            labels = _pipeline.run(doc)
        except Exception as exc:                        # noqa: BLE001
            broke.append((docx, type(exc).__name__, str(exc)[:80]))
            continue
        got = site_rows(docx, doc, labels)
        rows.extend(got)
        blanks = [r for r in got if r["blank"]]
        if blanks:
            heads[docx] = heads_of(doc, blanks)

    out = []
    w = out.append
    w("# Q-87 census — 번호가 붙은 **빈 문단**")
    w("")
    w("도구: `05_external/tools/q87_census.py` · **선언 쪽 한 방향만 센다**")
    w("(`AGENTS.md` §6.6). 출력에 나갔는지는 `q87_numout.py` 가 센다.")
    w("")
    w("| 칸 | 값 |")
    w("|---|---|")
    w("| `03_src` 자리 | `%s` |" % ("사본" if args.src else "작업 트리"))
    w("| `03_src` 묶음 해시 | `%s` |" % (args.src_id or "(주지 않았다)"))
    w("| `03_src` 내용 해시 | `%s` |" % src_digest())
    w("| 경로 목록 | `%s` |" % args.paths)
    w("")

    docs_read = len({r["docx"] for r in rows})
    w("## 0. 분모")
    w("")
    w("| 칸 | 값 | 분모 |")
    w("|---|---:|---|")
    w("| 받은 경로 | %d | 목록 파일 줄 수 |" % len(paths))
    w("| 읽지 못한 문서 | %d | /%d 경로 |" % (len(broke), len(paths)))
    w("| 읽은 문서 | %d | /%d 경로 |" % (len(paths) - len(broke), len(paths)))
    w("| 번호 선언이 있는 문단 | %d | /%d 읽은 문서 |"
      % (len(rows), len(paths) - len(broke)))
    w("| 그 가운데 **빈 문단** | %d | /%d 선언 문단 |"
      % (sum(1 for r in rows if r["blank"]), len(rows)))
    w("| 빈 문단이 있는 문서 | %d | /%d 읽은 문서 |"
      % (len({r["docx"] for r in rows if r["blank"]}),
         len(paths) - len(broke)))
    w("| 번호 선언 문단이 있는 문서 | %d | /%d 읽은 문서 |"
      % (docs_read, len(paths) - len(broke)))
    w("")
    if broke:
        w("읽지 못한 문서:")
        w("")
        for docx, kind, msg in broke:
            w("* `%s` — `%s`: %s" % (docx, kind, msg))
        w("")

    blank = [r for r in rows if r["blank"]]
    reach = [r for r in blank if r["def_found"] and r["level_found"]]
    w("## 1. 두 기준 — **선언 기준**과 **닿는 기준**")
    w("")
    w("| 기준 | 문단 | 문서 | 분모 |")
    w("|---|---:|---:|---|")
    w("| 선언 기준 (`numId ∉ {\"\",\"0\"}` · 글자 없음) | %d | %d | /%d 선언 문단 |"
      % (len(blank), len({r["docx"] for r in blank}), len(rows)))
    w("| 닿는 기준 (+ `w:num` 정의 · `w:lvl` 선언 있음) | %d | %d | /%d 빈 문단 |"
      % (len(reach), len({r["docx"] for r in reach}), len(blank)))
    w("| 정의가 없어 **앞에서** 끊긴 자리 | %d | %d | /%d 빈 문단 |"
      % (len(blank) - len(reach),
         len({r["docx"] for r in blank if r not in reach}), len(blank)))
    w("")

    w("## 2. L2 — 끊는 자리를 **따로** 센다 (선언 쪽에서 보이는 것만)")
    w("")
    no_label = [r for r in reach if not r["labelled"]]
    yes_label = [r for r in reach if r["labelled"]]
    blank_text = [r for r in yes_label if r["label_text"]]
    w("| 자리 | 문단 | 문서 | 분모 |")
    w("|---|---:|---:|---|")
    w("| `dla/numbers.py` 가 **라벨을 세우지 않았다** | %d | %d | /%d 닿는 빈 문단 |"
      % (len(no_label), len({r["docx"] for r in no_label}), len(reach)))
    w("| 라벨이 **섰다** | %d | %d | /%d 닿는 빈 문단 |"
      % (len(yes_label), len({r["docx"] for r in yes_label}), len(reach)))
    w("| 라벨이 섰고 **글자가 있다** | %d | %d | /%d 닿는 빈 문단 |"
      % (len(blank_text), len({r["docx"] for r in blank_text}), len(reach)))
    w("")
    w("표 밖(`continue` · D-102) / 표 칸 안(`blank_cell` · D-106) 으로 가른 값:")
    w("")
    w("| 자리 | 문단 | 문서 | 분모 |")
    w("|---|---:|---:|---|")
    for flag, name in ((False, "표 밖 — `numbers.py` `continue` (D-102)"),
                       (True, "표 칸 안 — `blank_cell` (D-106)")):
        got = [r for r in reach if r["in_table"] == flag]
        w("| %s | %d | %d | /%d 닿는 빈 문단 |"
          % (name, len(got), len({r["docx"] for r in got}), len(reach)))
    w("")
    w("라벨이 **섰는데** 뒤 단계가 버리는 자리는 이 도구가 셀 수 없다 —")
    w("출력을 봐야 한다 (`q87_numout.py` 의 MUT-L).")
    w("")

    w("## 3. L3 — A·B 를 다시 가른다 (근거: `walk.Site.in_table`)")
    w("")
    a = [r for r in blank if r["in_table"]]
    b = [r for r in blank if not r["in_table"]]
    w("| 무리 | 근거 | 문단 | 문서 | 분모 |")
    w("|---|---|---:|---:|---|")
    w("| **A** 표 칸 안 | `in_table=True` | %d | %d | /%d 빈 문단 |"
      % (len(a), len({r["docx"] for r in a}), len(blank)))
    w("| **B** 표 밖 | `in_table=False` | %d | %d | /%d 빈 문단 |"
      % (len(b), len({r["docx"] for r in b}), len(blank)))
    w("")
    cells = {(r["docx"], r["cell"]) for r in a if r["cell"]}
    tables = {(r["docx"], r["cell"][0]) for r in a if r["cell"]}
    w("A 의 칸 단위: **칸 %d개 · 표 %d개** (분모 %d 문단)"
      % (len(cells), len(tables), len(a)))
    w("")
    w("A 의 열 번호 분포 (`.rNcM` 의 M · **날값**):")
    w("")
    w("| 열 | 문단 | 분모 |")
    w("|---|---:|---|")
    for col, count in sorted(collections.Counter(
            r["cell"][2] for r in a if r["cell"]).items()):
        w("| c%d | %d | /%d A 문단 |" % (col, count, len(a)))
    w("")
    w("A 가 든 표의 **첫 행 첫 칸 글자** — 날값이고 판정에 쓰지 않는다:")
    w("")
    w("| 문서 | 표 | 첫 칸 글자 | 그 표의 빈 자리 |")
    w("|---|---|---|---:|")
    per = collections.Counter((r["docx"], r["cell"][0])
                              for r in a if r["cell"])
    for (docx, tbl), count in sorted(per.items(), key=lambda x: -x[1]):
        w("| `%s` | `%s` | `%s` | %d |"
          % (os.path.basename(docx), tbl,
             heads.get(docx, {}).get(tbl, "").replace("|", "\\|"), count))
    w("")
    w("B 전수 (%d 자리) — `sect_end` 는 `ir0.Section.at` 이 적은 선언이다:" % len(b))
    w("")
    w("| 문서 | 경로 | numId | ilvl | 출처 | `w:sectPr` | `lvlText` | fmt |")
    w("|---|---|---|---:|---|---|---|---|")
    for r in sorted(b, key=lambda x: (x["docx"], x["block"])):
        w("| `%s` | `%s` | %s | %d | %s | %s | `%s` | %s |"
          % (os.path.basename(r["docx"]), r["path"], r["num_id"], r["ilvl"],
             r["source"], "있다" if r["sect_end"] else "없다",
             r["lvl_text"].replace("|", "\\|"), r["fmt"] or "(없음)"))
    w("")
    w("| B 의 갈래 | 문단 | 분모 |")
    w("|---|---:|---|")
    w("| `w:sectPr` 를 든다 (구역 끝) | %d | /%d B |"
      % (sum(1 for r in b if r["sect_end"]), len(b)))
    w("| 들지 않는다 | %d | /%d B |"
      % (sum(1 for r in b if not r["sect_end"]), len(b)))
    w("")

    w("## 4. 문서별 (빈 문단)")
    w("")
    w("| 문서 | 빈 문단 | A | B | 분모(그 문서 선언 문단) |")
    w("|---|---:|---:|---:|---:|")
    per_doc = collections.Counter(r["docx"] for r in blank)
    all_doc = collections.Counter(r["docx"] for r in rows)
    for docx, count in sorted(per_doc.items(), key=lambda x: (-x[1], x[0])):
        w("| `%s` | %d | %d | %d | %d |"
          % (docx, count,
             sum(1 for r in blank if r["docx"] == docx and r["in_table"]),
             sum(1 for r in blank if r["docx"] == docx
                 and not r["in_table"]),
             all_doc[docx]))
    w("")
    w("## 5. 선언의 꼴 — 빈 자리의 `numFmt` 와 `lvlText`")
    w("")
    w("| numFmt | `lvlText` | 문단 | 분모 |")
    w("|---|---|---:|---|")
    for (fmt, text), count in sorted(collections.Counter(
            (r["fmt"], r["lvl_text"]) for r in blank).items(),
            key=lambda x: -x[1]):
        w("| %s | `%s` | %d | /%d 빈 문단 |"
          % (fmt or "(없음)", text.replace("|", "\\|"), count, len(blank)))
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
            for r in blank:
                handle.write(json.dumps(r, ensure_ascii=False,
                                        sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
