# -*- coding: utf-8 -*-
"""Q-79 · 445줄에 오라클 다섯이 몇 줄 서는가 — 판정표와 오라클을 **잇는다**.

**이 도구는 제품을 import 한다. 그것이 이 도구의 일이다.** 두 가지에만
쓴다.

| 쓰는 곳 | 왜 제품이어야 하는가 |
|---|---|
| **주소** — `body[N]` ↔ 문단 · 책갈피 이름 ↔ `body[N]` | 판정표의 줄 이름이 `walk.paragraphs` 의 경로다. `parse._blocks` 가 `w:p` 뒤에 **글상자 블록을 끼워 넣으므로**(D-53) XML 자식 차례로는 그 색인을 다시 낼 수 없다 |
| **대조** — 판정표의 `현행`·`지금판정` 열이 **base 의 값인가** | 그 열은 2026-11-30·12-04 에 찍힌 값이고 그 뒤 `03_src` 가 여러 번 바뀌었다. 다시 내어 글자로 견준다 |

**오라클이 말하는 값은 이 도구가 만들지 않는다.** 다섯 다
`q79_toclevel.py`(③⑤) 와 `q79_oracle.py`(①②④)가 내고 둘 다 제품을
import 하지 않는다. 이 도구는 그 값을 **옮겨 적기만** 한다.

제품은 `--src <디렉터리>` 로 겨눈다 — **`argparse` 보다 먼저** `sys.argv`
를 훑는다. 뒤에서 넣으면 작업 트리의 `03_src` 가 `sys.path` 앞에 와서
남의 미커밋 변경을 내 수로 적게 된다.

## 판정표의 두 꼴

| 판정표 | 제품 값이 든 열 | 뜻 |
|---|---|---|
| `H0_gold/*.tsv` | `현행수준` | 수. `0` 이 본문이다 |
| `D87_gold/*.tsv` | `지금판정` | 수, 또는 `평문` — `c2_d87.write` 가 `str(now) if now else "평문"` 로 찍는다. 즉 `평문` 은 **0** 이다 |

## 수준을 견주는 눈

판정표가 묻는 `정답수준` 은 **문서 안의 상대 수준**이다. 오라클 ②(`Header
N`) · ⑤(`toc N`) · ③④(번호 성분 수)는 **절대 수준**을 낸다. 둘을 같은
수로 견주는 것은 "문서의 첫 단이 1 단이다" 를 전제한다 — 전제이므로
**어긋난 자리를 수로 찍고** 비율로 뭉개지 않는다.

## §6.6 — 이 도구는 **출력 횟수를 세지 않는다**

묻는 것은 **값**(오라클이 수준을 못 박는가 · 제품과 같은가)이다. 글자가
몇 번 나갔는가(0번 손실 · 1번 · 2번 이상 중복)는 세지 않는다. 다만 ②·④
는 **글자로 맞추므로 맞은 자리 수**를 0·1·2 이상으로 함께 찍는다.

    python3 -I 05_external/tools/q79_join.py --src <03_src 사본> \\
        --out 05_external/results

끝값은 언제나 0 이다 — **측정 도구이고 판정하지 않는다.**
"""

from __future__ import annotations

import argparse
import collections
import glob
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))

# **`argparse` 보다 먼저** 제품 자리를 정한다
_SRC = os.path.join(ROOT, "03_src")
for _i, _a in enumerate(sys.argv):
    if _a == "--src" and _i + 1 < len(sys.argv):
        _SRC = os.path.abspath(sys.argv[_i + 1])
    elif _a.startswith("--src="):
        _SRC = os.path.abspath(_a.split("=", 1)[1])
sys.path.insert(0, _SRC)
sys.path.insert(0, HERE)

from word2md import parse                                   # noqa: E402
from word2md.dla import pipeline as _pipeline                # noqa: E402
from word2md.dla import walk as _walk                        # noqa: E402

import q79_oracle as ORA                                     # noqa: E402
import q79_toclevel as TOC                                   # noqa: E402

H0 = os.path.join(ROOT, "05_external", "results", "H0_gold")
D87 = os.path.join(ROOT, "05_external", "results", "D87_gold")

NAMES = {1: "① Word 평문", 2: "② pandoc `.native` 의 `Header N`",
         3: "③ `TOC` 캐시의 번호 글자", 4: "④ 작성자 상호참조",
         5: "⑤ `TOC` 캐시의 수준 (`toc 1`…`toc 9`)"}

MARK = "①②③④⑤"


def read_table(path):
    """판정표 하나. `(원문 경로, [줄])`."""
    with io.open(path, encoding="utf-8") as handle:
        lines = [x.rstrip("\n") for x in handle]
    src = ""
    for one in lines:
        if one.startswith("# ") and ".docx" in one:
            src = one[2:].strip()
            break
    data = [x for x in lines if not x.startswith("#")]
    head = data[0].split("\t")
    rows = []
    for one in data[1:]:
        cell = one.split("\t")
        rows.append({head[i]: (cell[i] if i < len(cell) else "")
                     for i in range(len(head))})
    return src, rows


def product_of(docx):
    """`(수준 사전, 자리 사전, 책갈피→경로)`. **제품이 낸다.**"""
    doc = parse.parse(docx)
    labels = _pipeline.run(doc)
    level = {item.path: item.level for item in labels.headings}
    sites = {}
    marks = collections.defaultdict(list)
    for site in _walk.paragraphs(doc):
        sites[site.path] = site
        for mark in getattr(site.para, "bookmarks", ()):
            name = getattr(mark, "name", "")
            if name:
                marks[name].append(site.path)
    return level, sites, marks


def _axis(count):
    """맞은 자리 수의 세 갈래 (AGENTS.md §6.6)."""
    return "0자리" if count == 0 else ("1자리" if count == 1 else "2자리 이상")


def _shape_of(meta):
    """선언의 꼴. `\\o` 와 `\\t` 가 ⑤ 의 뜻을 바꾼다."""
    if not meta["decls"]:
        return "-"
    if meta["tpairs"] and meta.get("span_o") is None:
        return "`\\t` 만"
    if meta["tpairs"]:
        return "`\\o` + `\\t`"
    return "`\\o` 만"


def measure():
    """재는 것 전부. `dict` 하나로 낸다."""
    tables = ([(p, "H0_gold") for p in sorted(glob.glob(H0 + "/*.tsv"))]
              + [(p, "D87_gold") for p in sorted(glob.glob(D87 + "/*.tsv"))])

    box = {
        "tables": len(tables),
        "need_lines": 0, "need_docs": 0, "default_lines": 0,
        "note_lines": 0, "filled": 0, "all_lines": 0,
        "cur_checked": 0, "cur_same": 0, "cur_diff": [],
        "text_checked": 0, "text_diff": [],
        "cover": {k: 0 for k in NAMES},
        "same": {k: 0 for k in NAMES},
        "diff": {k: 0 for k in NAMES},
        "union": 0, "clash": [],
        "seats": collections.Counter(),
        "per_line": [],
        "toc_docs": 0, "no_toc_docs": 0, "lines_no_toc": 0,
        "d87_pointed": 0, "d87_not": 0,
        "d87_why": collections.Counter(),
        "why": collections.Counter(),
        "whole": collections.Counter(),
        "whole_doc": collections.Counter(),
        "pairs": collections.Counter(),
        "sig5": collections.Counter(),
        "ab_clash": [],
        "ladder": [],
    }

    for table, band in tables:
        src, rows = read_table(table)
        level, sites, marks = product_of(src)
        cut = 60 if band == "H0_gold" else 52
        col = "현행수준" if band == "H0_gold" else "지금판정"

        # ── 제품 열 대조 ──
        for row in rows:
            box["all_lines"] += 1
            path = row["블록ID"]
            want = level.get(path, 0)
            got = row[col].strip()
            got = "0" if got == "평문" else got
            box["cur_checked"] += 1
            if got == str(want):
                box["cur_same"] += 1
            else:
                box["cur_diff"].append((src, path, got, str(want)))
            site = sites.get(path)
            if site is not None:
                box["text_checked"] += 1
                want_text = site.text.strip().replace("\t", " ")[:cut]
                if row["글자앞부분"] != want_text:
                    box["text_diff"].append((src, path, row["글자앞부분"],
                                             want_text,
                                             row["판정필요"].strip()))

        need = [r for r in rows if r["판정필요"].strip() == "판정 필요"]
        box["default_lines"] += sum(1 for r in rows
                                    if r["판정필요"].strip() == "기본값")
        box["note_lines"] += sum(1 for r in rows
                                 if r["판정필요"].strip() == "참고")
        box["filled"] += sum(1 for r in need if r["정답수준"].strip())
        box["need_lines"] += len(need)
        if need:
            box["need_docs"] += 1

        # ── 오라클 ──
        try:
            toc_rows, toc_meta = TOC.rows_of(src)
        except Exception:                                   # noqa: BLE001
            toc_rows = []
            toc_meta = {"span": None, "span_o": None, "decls": 0,
                        "tpairs": {}}
        if toc_meta["decls"]:
            box["toc_docs"] += 1
        else:
            box["no_toc_docs"] += 1
            box["lines_no_toc"] += len(need)
        by_anchor = collections.defaultdict(list)
        for one in toc_rows:
            if one["anchor"]:
                by_anchor[one["anchor"]].append(one)
            span = one["span"]
            if one["lvl5"] and span and not (span[0] <= one["lvl5"]
                                             <= span[1]):
                box["ab_clash"].append((src, one["order"], one["lvl5"],
                                        span))
            box["sig5"][one["sig5"]] += 1

        # ⑤ 를 **캐시 항목 전부**에 대고 본다 — 445줄 밖까지. 오라클이
        # 쓸 만한가는 445줄만 보고는 알 수 없다
        shape = _shape_of(toc_meta)
        for one in toc_rows:
            if not one["anchor"]:
                bag = "앵커를 정하지 못했다"
            else:
                paths = marks.get(one["anchor"], [])
                if not paths:
                    bag = "앵커가 본문 블록에 없다"
                elif len(paths) > 1:
                    bag = "앵커가 블록 여럿을 가리킨다"
                elif not one["lvl5"]:
                    bag = "⑤ 수준이 없다 (`toc N` 이 아니다)"
                else:
                    now = level.get(paths[0], 0)
                    bag = ("⑤ == 제품" if now == one["lvl5"]
                           else "⑤ != 제품")
                    if bag == "⑤ != 제품":
                        box["pairs"][(one["lvl5"], now)] += 1
            box["whole"][bag] += 1
            box["whole_doc"][(os.path.basename(src), shape, bag)] += 1

        native = ORA.native_path(src)
        nat_map, nat_extra = ({}, {"meta_keys": set()})
        if native:
            nat_map, nat_extra = ORA.native_map(native)
        plain = ORA.plain_truth(src)
        texts = ORA.body_texts(src)
        box["ladder"].append((band, src, len(rows), len(need),
                              toc_meta["decls"], len(toc_rows), shape,
                              bool(native), bool(plain)))

        for row in need:
            path = row["블록ID"]
            site = sites.get(path)
            text = site.text.strip() if site is not None else ""
            now = level.get(path, 0)
            says = {}

            # ① 평문 — 정답 파일이 있어도 수준을 못 박지 못한다
            if plain:
                says[1] = ("짝은 있으나 수준을 못 박는다", None)

            # ② pandoc `.native`
            key = ORA.tight(text)
            if native and key:
                hits = nat_map.get(key, [])
                heads = [lvl for kind, lvl in hits if kind == "Header"]
                box["seats"]["② %s" % _axis(len(hits))] += 1
                if heads:
                    says[2] = ("Header %d" % heads[0], heads[0])
                elif key in nat_extra["meta_keys"]:
                    says[2] = ("Meta 제목 — 본문 블록이 아니다", None)
                elif hits:
                    says[2] = ("%s — 본문" % hits[0][0], 0)

            # ③⑤ `TOC` 캐시
            hit = []
            for mark in (getattr(site.para, "bookmarks", ())
                         if site else ()):
                name = getattr(mark, "name", "")
                if name and name in by_anchor:
                    hit.extend(by_anchor[name])
            hit.sort(key=lambda x: x["order"])
            if hit:
                one = hit[0]
                if one["lvl5"]:
                    says[5] = ("%d (%s · `%s`)"
                               % (one["lvl5"], one["sig5"],
                                  one["style_name"] or one["style_id"]),
                               one["lvl5"])
                else:
                    says[5] = ("항목은 있으나 `toc N` 이 아니다 (`%s`)"
                               % (one["style_name"] or one["style_id"]
                                  or "스타일 없음"), None)
                if one["check"] == "가름 확인" and one["lvl3"]:
                    says[3] = ("번호 `%s` → 성분 %d"
                               % (one["number"], one["lvl3"]), one["lvl3"])
                elif one["number"]:
                    says[3] = ("번호 `%s` · %s"
                               % (one["number"], one["check"]), None)
                else:
                    says[3] = ("번호 없음", None)

            # ④ 작성자 상호참조
            got = ORA.xref_levels(texts, text) if text else []
            deep = [x for x in got if x[2] >= 2]
            box["seats"]["④ %s" % _axis(len(got))] += 1
            box["seats"]["④깊음 %s" % _axis(len(deep))] += 1
            if got:
                says[4] = ("번호 `%s` → 성분 %d"
                           % (got[0][1], got[0][2]), got[0][2])

            voted = {}
            for which, (word, value) in sorted(says.items()):
                box["cover"][which] += 1
                if value is None:
                    continue
                voted[which] = value
                if value == now:
                    box["same"][which] += 1
                else:
                    box["diff"][which] += 1
            if voted:
                box["union"] += 1
            if len(set(voted.values())) > 1:
                box["clash"].append((src, path, dict(voted)))

            box["per_line"].append((band, src, path, text[:40], now, says))
            marks_here = [getattr(m, "name", "")
                          for m in (getattr(site.para, "bookmarks", ())
                                    if site else ())
                          if getattr(m, "name", "")]
            if not toc_meta["decls"]:
                box["why"]["⑤ 를 쓸 수 없다 — `TOC` 선언이 없다"] += 1
            elif hit:
                box["why"]["캐시가 가리킨다"] += 1
            elif not marks_here:
                box["why"]["`TOC` 선언은 있으나 그 블록에 책갈피가 0개"] += 1
            else:
                box["why"]["책갈피는 있으나 캐시 앵커에 없다"] += 1
            if band == "D87_gold":
                if hit:
                    box["d87_pointed"] += 1
                else:
                    box["d87_not"] += 1
                if toc_meta["decls"] and not hit:
                    box["d87_why"]["%s · %s"
                                   % (os.path.basename(src),
                                      "책갈피 0개" if not marks_here
                                      else "책갈피는 있으나 캐시에 없다")] += 1
    return box


def report(box, note=""):
    lines = []
    add = lines.append
    add("# Q-79 · 445줄에 오라클 다섯이 몇 줄 서는가")
    add("")
    if note:
        add("기준 — %s" % note)
        add("")
    add("`q79_join.py` 가 낸다. 오라클 값은 `q79_toclevel.py`(③⑤)·"
        "`q79_oracle.py`(①②④)가 내고 **둘 다 제품을 import 하지 않는다**.")
    add("")
    add("## ㉠ 분모가 지금도 참인가")
    add("")
    add("| | 값 |")
    add("|---|---:|")
    add("| 판정표 | %d |" % box["tables"])
    add("| 판정표의 줄 (전부) | %d |" % box["all_lines"])
    add("| **`판정 필요` 줄** | **%d** |" % box["need_lines"])
    add("| `판정 필요` 줄을 하나 이상 가진 문서 | %d |" % box["need_docs"])
    add("| **그 가운데 정답 칸이 이미 채워진 줄** | **%d** |" % box["filled"])
    add("| `기본값` 으로 표시된 줄 | %d |" % box["default_lines"])
    add("| `참고` 로 표시된 줄 | %d |" % box["note_lines"])
    add("")
    add("## 판정표의 제품 열이 이 사본의 값과 같은가")
    add("")
    add("| | 값 |")
    add("|---|---:|")
    add("| 견준 줄 | %d |" % box["cur_checked"])
    add("| **같다** | **%d** |" % box["cur_same"])
    add("| **다르다** | **%d** |" % len(box["cur_diff"]))
    add("| 글자앞부분을 견준 줄 | %d |" % box["text_checked"])
    add("| 글자앞부분이 다르다 | %d |" % len(box["text_diff"]))
    add("")
    for src, path, got, want in box["cur_diff"][:40]:
        add("- 수준 다르다 `%s` `%s` — 판정표 `%s` · 사본 `%s`"
            % (src, path, got, want))
    for src, path, got, want, flag in box["text_diff"][:40]:
        add("- 글자 다르다 (`%s` 줄) `%s` `%s` — 판정표 `%s` · 사본 `%s`"
            % (flag, src, path, got, want))
    add("")
    add("## 분모 사다리 — 판정표마다")
    add("")
    add("| 판정표 | 문서 | 줄 | `판정 필요` | `TOC` 선언 | 캐시 항목 |"
        " 선언 꼴 | `.native` | 평문 `.txt` |")
    add("|---|---|---:|---:|---:|---:|---|---|---|")
    for band, src, rows, need, decls, items, shape, native, plain \
            in box["ladder"]:
        add("| %s | `%s` | %d | %d | %d | %d | %s | %s | %s |"
            % (band, os.path.basename(src), rows, need, decls, items,
               shape, "있다" if native else "없다",
               "있다" if plain else "없다"))
    add("")
    add("## ㉡ 오라클이 그 줄을 몇 덮고, 덮은 줄에서 제품이 몇 맞히는가")
    add("")
    add("`닿는 줄` 은 오라클이 그 자리를 **말하는** 줄이고, 그 가운데 수준을"
        " 수로 못 박지 못하는 줄을 뺀 것이 `덮는 줄` 이다.")
    add("")
    add("| | 오라클 | 닿는 줄 | 그중 수준을 못 박는다 | **덮는 줄** | "
        "그중 제품(현행)과 같다 | 그중 다르다 | 분모 |")
    add("|---|---|---:|---:|---:|---:|---:|---:|")
    for which in sorted(NAMES):
        pin = box["same"][which] + box["diff"][which]
        add("| %s | %s | %d | %d | %d | %d | %d | %d |"
            % (MARK[which - 1], NAMES[which], box["cover"][which],
               box["cover"][which] - pin, pin,
               box["same"][which], box["diff"][which], box["need_lines"]))
    add("| | **적어도 하나가 덮는 줄 (합집합)** | | | **%d** | | | %d |"
        % (box["union"], box["need_lines"]))
    add("")
    add("| | 값 |")
    add("|---|---:|")
    add("| **오라클끼리 수준이 어긋나는 줄** | %d |" % len(box["clash"]))
    add("")
    for src, path, voted in box["clash"][:40]:
        add("- 어긋남 `%s` `%s` — %s"
            % (src, path, " · ".join("%s=%d" % (MARK[k - 1], v)
                                     for k, v in sorted(voted.items()))))
    add("")
    add("### ②·④ 가 글자로 맞은 자리 수 (§6.6 의 세 갈래)")
    add("")
    add("`④깊음` 은 번호 성분이 **둘 이상**인 것만 센 것이다 — 성분 하나는"
        " 맨 정수여서 절 번호인지 아닌지 글자만으로 가를 수 없다.")
    add("")
    add("| 갈래 | 줄 |")
    add("|---|---:|")
    for which in ("②", "④", "④깊음"):
        for axis in ("0자리", "1자리", "2자리 이상"):
            add("| %s %s | %d |"
                % (which, axis, box["seats"]["%s %s" % (which, axis)]))
    add("")
    add("## ㉢ ⑤ 의 한계")
    add("")
    add("| | 값 |")
    add("|---|---:|")
    add("| `TOC` 선언이 있어 ⑤ 를 쓸 수 있는 문서 / 견준 전체 | %d / %d |"
        % (box["toc_docs"], box["toc_docs"] + box["no_toc_docs"]))
    add("| **⑤ 를 쓸 수 없는 문서** | %d |" % box["no_toc_docs"])
    add("| 445줄 가운데 ⑤ 를 쓸 수 없는 줄 | %d |" % box["lines_no_toc"])
    add("")
    add("### ⑤ 의 신호 — 캐시 항목마다")
    add("")
    add("| 신호 | 항목 |")
    add("|---|---:|")
    for name, count in sorted(box["sig5"].items()):
        add("| %s | %d |" % (name, count))
    add("| **(ㄱ) 과 (ㄴ) 이 어긋난 항목** | %d |" % len(box["ab_clash"]))
    add("")
    for src, order, lvl, span in box["ab_clash"][:40]:
        add("- (ㄱ)(ㄴ) 어긋남 `%s` 항목 %d — (ㄱ) %d · (ㄴ) %d-%d"
            % (src, order, lvl, span[0], span[1]))
    add("")
    add("### ⑤ 를 **캐시 항목 전부**에 대어 본다 — 445줄 밖까지")
    add("")
    add("오라클이 쓸 만한가는 445줄만 보고는 알 수 없다. 견준 상대는"
        " **제품의 그 블록 수준**이고 `0` 이 본문이다.")
    add("")
    add("| 갈래 | 항목 |")
    add("|---|---:|")
    for name, count in sorted(box["whole"].items()):
        add("| %s | %d |" % (name, count))
    add("| **합** | %d |" % sum(box["whole"].values()))
    add("")
    add("| ⑤ 수준 → 제품 수준 | 항목 |")
    add("|---|---:|")
    for (lvl, now), count in sorted(box["pairs"].items()):
        add("| %d → %d | %d |" % (lvl, now, count))
    add("")
    add("**선언의 꼴이 ⑤ 의 뜻을 바꾼다.** `\\o` 는 **윤곽 수준**으로"
        " 모으므로 `toc N` 이 계층의 N 이다. `\\t` 는 **스타일마다 수준을"
        " 글자로 지정**하므로 `toc N` 이 목차의 보임 수준이고 계층의 N 이"
        " 아니다 — 그 자리에서 ⑤ 를 계층 오라클로 쓸 수 없다.")
    add("")
    add("| 문서 | 선언 꼴 | 갈래 | 항목 |")
    add("|---|---|---|---:|")
    for (name, shape, bag), count in sorted(box["whole_doc"].items()):
        if shape == "-":
            continue
        add("| `%s` | %s | %s | %d |" % (name, shape, bag, count))
    add("")
    add("### 445줄이 ⑤ 에 닿지 못하는 **까닭별** 수")
    add("")
    add("| 까닭 | 줄 |")
    add("|---|---:|")
    for name, count in sorted(box["why"].items()):
        add("| %s | %d |" % (name, count))
    add("")
    add("## ㉣ ⑤ 가 `D87_gold` 에서 무엇을 말하는가")
    add("")
    add("**가리키지 않는 것을 \"제목이 아니다\" 로 읽지 않는다** — 갈래를"
        " 수로 나눈다.")
    add("")
    add("| 갈래 | 줄 |")
    add("|---|---:|")
    add("| 캐시가 그 블록을 **가리킨다** | %d |" % box["d87_pointed"])
    add("| 캐시가 **가리키지 않는다** | %d |" % box["d87_not"])
    add("")
    add("| 가리키지 않는 까닭 (`TOC` 선언이 있는 문서만) | 줄 |")
    add("|---|---:|")
    for name, count in sorted(box["d87_why"].items()):
        add("| %s | %d |" % (name, count))
    add("")
    add("## 줄마다 — 오라클이 말한 것")
    add("")
    add("| 판정표 | 문서 | 블록 | 글자 | 현행 | 오라클 |")
    add("|---|---|---|---|---:|---|")
    for band, src, path, text, now, says in box["per_line"]:
        if not says:
            continue
        add("| %s | `%s` | `%s` | %s | %d | %s |"
            % (band, os.path.basename(src), path,
               text.replace("|", "\\|"), now,
               " · ".join("%s %s" % (MARK[k - 1], v[0])
                          for k, v in sorted(says.items()))))
    add("")
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(prog="q79_join")
    ap.add_argument("--src", default="")
    ap.add_argument("--out", default="")
    # 결과 파일에 사본의 **자리가 아니라 묶음 해시**를 적는다. 절대 경로를
    # 박으면 남이 바이트로 다시 낼 수 없다
    ap.add_argument("--note", default="")
    args = ap.parse_args(argv)

    text = report(measure(), args.note)
    where = args.out or os.path.join(ROOT, "05_external", "results")
    with io.open(os.path.join(where, "Q79_oracles.md"), "w",
                 encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
