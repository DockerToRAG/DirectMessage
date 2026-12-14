# -*- coding: utf-8 -*-
"""Q-79 · `TOC` 결과 캐시에서 **수준**을 읽는다 — 오라클 ⑤ (와 ③).

목차가 있는 문서에서 **결과 캐시는 Word 가 본 제목 계층**이다. 캐시 항목
문단의 스타일이 `toc 1`…`toc 9` 이면 Word 가 그 제목을 **몇 단으로**
담았는지가 글자로 적혀 있다.

**제품을 import 하지 않는다** — `zipfile` + `xml.etree` 뿐이다. 항목을
고르고 번호·제목·쪽을 가르고 앵커를 푸는 길은 `q65_cache.py` 의 **2판**을
그대로 쓴다 (그 도구도 제품을 import 하지 않는다). 새로 짜면 Q-76 이 고친
세 까닭(`\\h` 없는 런 꼴 · `_Toc` 으로 시작하지 않는 앵커 · 길이 0 책갈피)을
다시 틀리게 된다.

## 쓰는 신호

| 신호 | 무엇 | 어디서 |
|---|---|---|
| (ㄱ) | 항목 문단의 스타일 **자신의 `w:name`** 이 `toc 1`…`toc 9` (ECMA-376 붙박이 이름) 또는 `w:styleId` 가 `TOC1`…`TOC9` | `styles.xml` · 항목 문단의 `w:pStyle` |
| (ㄴ) | 선언의 `\\o "1-3"` 범위 · `\\t "스타일,수준"` 짝 · `\\u` | `TOC` 필드 지시 |
| (ㄷ) | 항목 → 본문 문단을 잇는 길 (앵커) | `q65_cache._scan` |

**`basedOn` 으로 물려받은 이름은 세지 않는다** — D-66 이 목차 스타일
신호에서 같은 함정을 이미 적었다. 물려받은 이름을 세면 `toc 1` 을
`basedOn` 으로 둔 사용자 정의 스타일이 전부 수준 1 이 된다.

**들여쓰기(`w:ind`)를 수준으로 쓰지 않는다.** 서식이지 선언이 아니다 —
쓰면 계측기가 값을 지어내는 쪽(F-38 가족)이 된다. 이 파일에 `w:ind` 를
읽는 줄은 **없다**.

## ③ — 같은 캐시에서 **번호 글자**도 읽는다

번호 `2.1` 은 성분이 둘이므로 **수준 2** 를 말한다. 이것은 **번호 매김과
제목 계층이 같은 깊이로 걸려 있다는 가정**에 기댄다 — 가정이므로 ⑤ 와
어긋나는 자리를 **수로 찍어** 함께 낸다. 성분이 전부 숫자가 아닌 번호
(`A.` · `제1장` 꼴)는 **수준을 못 박는다** 로 센다.

## §6.6 — 이 도구는 **출력 횟수를 세지 않는다**

묻는 것은 **값**(Word 가 몇 단으로 담았는가)이고 글자가 몇 번 나갔는가
(0번 손실 · 1번 · 2번 이상 중복)를 세지 않는다. 그러므로 이 수를
손실·중복의 근거로 쓸 수 없다.

    python3 -I 05_external/tools/q79_toclevel.py --paths <목록 파일>

경로는 **목록 파일**에서 읽는다 — 코퍼스에 공백 든 파일명이 있다.
끝값은 언제나 0 이다 — **측정 도구이고 판정하지 않는다.**
"""

from __future__ import annotations

import argparse
import io
import os
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import q65_cache as Q65                                     # noqa: E402

W = Q65.W

# ECMA-376 의 붙박이 목차 문단 스타일 이름과 `styleId` 관례
_TOC_NAME = re.compile(r"^toc\s*([1-9])$", re.IGNORECASE)
_TOC_ID = re.compile(r"^toc\s*([1-9])$", re.IGNORECASE)

# `\o "1-3"` · `\t "스타일,수준;…"` · `\u`
_SW_O = re.compile(r'\\o\s*"\s*(\d+)\s*-\s*(\d+)\s*"')
_SW_T = re.compile(r'\\t\s*"([^"]*)"')
_SW_U = re.compile(r"\\u(?![A-Za-z])")

# 점으로 이은 숫자 번호. 꼬리 점은 있어도 없어도 된다
_DOTTED = re.compile(r"^(\d+(?:\.\d+)*)\.?$")


def style_names(docx):
    """`styleId → 자신의 w:name`. **`basedOn` 을 따라가지 않는다.**"""
    out = {}
    with zipfile.ZipFile(docx) as archive:
        if "word/styles.xml" not in archive.namelist():
            return out
        root = ET.fromstring(archive.read("word/styles.xml"))
    for node in root.iter(W + "style"):
        ident = node.get(W + "styleId") or ""
        name = node.find(W + "name")
        out[ident] = (name.get(W + "val") or "") if name is not None else ""
    return out


def entry_style(para):
    """항목 문단의 `w:pStyle/@w:val`. 없으면 빈 글자."""
    if para is None:
        return ""
    props = para.find(W + "pPr")
    if props is None:
        return ""
    node = props.find(W + "pStyle")
    return "" if node is None else (node.get(W + "val") or "")


def level_of(ident, names):
    """(ㄱ). `(수준, 신호)`. 수준이 없으면 `(0, "없음")`."""
    name = names.get(ident, "")
    got = _TOC_NAME.match(name.strip())
    if got:
        return int(got.group(1)), "ㄱ-이름"
    got = _TOC_ID.match(ident.strip())
    if got:
        return int(got.group(1)), "ㄱ-ID"
    return 0, "없음"


def switches(instrs):
    """(ㄴ). `(범위, 스타일→수준 짝, \\u 있나, 글자)`. 범위가 없으면 `None`.

    `\\t` 의 속은 `스타일,수준,스타일,수준,…` 이다 — 짝을 둘씩 끊어 읽는다.
    로캘에 따라 `;` 로 묶음을 가르는 문서가 있으므로 먼저 `;` 로 가른다.
    **이 짝은 상한이지 항목마다의 수준이 아니다** — (ㄱ) 과 어긋나면
    둘 다 적는다.
    """
    low, high = None, None
    pairs = {}
    has_u = False
    for text in instrs:
        for one in _SW_O.finditer(text):
            a, b = int(one.group(1)), int(one.group(2))
            low = a if low is None else min(low, a)
            high = b if high is None else max(high, b)
        for one in _SW_T.finditer(text):
            for chunk in one.group(1).split(";"):
                bits = [x.strip() for x in chunk.split(",")]
                for index in range(0, len(bits) - 1, 2):
                    name, value = bits[index], bits[index + 1]
                    if name and value.isdigit():
                        pairs[name] = int(value)
        if _SW_U.search(text):
            has_u = True
    span = None if low is None else (low, high)
    return span, pairs, has_u, " · ".join(x.strip() for x in instrs)


def number_level(text):
    """③. `(수준, 신호)`. 숫자 성분이 아니면 `(0, "못 박는다")`."""
    raw = (text or "").strip()
    if not raw:
        return 0, "번호 없음"
    got = _DOTTED.match(raw)
    if not got:
        return 0, "수준을 못 박는다"
    return len(got.group(1).split(".")), "③-성분수"


def rows_of(docx):
    """문서 하나의 항목 줄. `q65_cache` 의 항목 차례와 **같다**."""
    with zipfile.ZipFile(docx) as archive:
        if "word/document.xml" not in archive.namelist():
            raise ValueError("word/document.xml 이 없다")
        root = ET.fromstring(archive.read("word/document.xml"))
    items, decls, _marks, _clash = Q65._scan(root)
    items = sorted(items, key=lambda x: x["seq"])
    judged, _m, _f, extra = Q65.read_full(docx)
    if len(judged) != len(items):
        raise ValueError("항목 수가 어긋난다: %d != %d"
                         % (len(judged), len(items)))
    names = style_names(docx)
    span_o, tpairs, has_u, instr = switches(
        [one["field"].get("instr", "") for one in extra["decls"]])
    # `span_o` 는 **`\o` 만**의 범위다 — 선언의 꼴을 가르는 데 쓴다.
    # `span` 은 `\t` 가 지정한 수준까지 합친 **상한**이고 (ㄴ) 대조에 쓴다.
    # 둘을 한 변수에 담았다가 `\t` 만 있는 문서를 `\o` 가 있는 것으로
    # 읽었다 — 그래서 따로 둔다
    span = span_o
    if tpairs:
        bound = (min(tpairs.values()), max(tpairs.values()))
        span = bound if span is None else (min(span[0], bound[0]),
                                           max(span[1], bound[1]))
    out = []
    for item, row in zip(items, judged):
        raw = "".join(value for kind, value, _p in item["tokens"]
                      if kind == "t")
        if raw != row["raw"]:
            raise ValueError("항목 짝이 어긋난다: %r != %r" % (raw, row["raw"]))
        ident = entry_style(item["para"]) if item["kind"] == "문단" else ""
        lvl, sig = level_of(ident, names)
        nlvl, nsig = number_level(row["number"])
        out.append({
            "docx": docx,
            "order": row["order"],
            "shape": row["shape"],
            "anchor": row["anchor"],
            "anchor_count": row["anchor_count"],
            "number": row["number"],
            "title": row["title"],
            "check": row["check"],
            "style_id": ident,
            "style_name": names.get(ident, ""),
            "lvl5": lvl,
            "sig5": sig,
            "lvl3": nlvl,
            "sig3": nsig,
            "span": span,
        })
    return out, {"span": span, "span_o": span_o, "tpairs": tpairs,
                 "has_u": has_u, "instr": instr, "decls": len(decls)}


COLS = ("문서", "항목순", "꼴", "앵커", "앵커수", "번호", "제목", "가름",
        "항목스타일ID", "항목스타일이름", "⑤수준", "⑤신호", "③수준", "③신호",
        "ㄴ상한")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="q79_toclevel")
    ap.add_argument("--paths", required=True)
    ap.add_argument("--out", default="")
    args = ap.parse_args(argv)

    with io.open(args.paths, encoding="utf-8") as handle:
        paths = [x.rstrip("\n") for x in handle if x.strip()]

    lines = ["\t".join(COLS)]
    heads = []
    for path in paths:
        try:
            rows, meta = rows_of(path)
        except Exception as exc:                            # noqa: BLE001
            heads.append("# 실패\t%s\t%s: %s"
                         % (path, type(exc).__name__, exc))
            continue
        heads.append("# 선언\t%s\t선언 %d\tㄴ상한 %s\tㄴt짝 %d\tㄴ\\u %s\t%s"
                     % (path, meta["decls"],
                        "-" if meta["span"] is None
                        else "%d-%d" % meta["span"],
                        len(meta["tpairs"]),
                        "있다" if meta["has_u"] else "없다",
                        meta["instr"]))
        for row in rows:
            lines.append("\t".join([
                row["docx"], str(row["order"]), row["shape"], row["anchor"],
                str(row["anchor_count"]), row["number"],
                row["title"].replace("\t", " ")[:60], row["check"],
                row["style_id"], row["style_name"],
                str(row["lvl5"]), row["sig5"], str(row["lvl3"]), row["sig3"],
                "-" if row["span"] is None else "%d-%d" % row["span"],
            ]))
    text = "\n".join(heads + lines) + "\n"
    if args.out:
        with io.open(args.out, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
