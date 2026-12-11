# -*- coding: utf-8 -*-
"""Q-87 · 빈 번호 문단의 **오라클을 센다** — 찾지 못한 것도 적는다.

## 묻는 것

A 무리(표 칸의 행 번호)와 B 무리(표 밖)의 번호가 Word 에서 **무엇이었나**를
말해 줄 수 있는 바깥 증거가 있는가. Q-64 는 "A 오라클 없음 · B 있음
(문서 자신의 `TOC` 결과 캐시)" 으로 적었다. 그것이 **지금도** 그런지 센다.

## 제품을 import 하지 않는다

`zipfile` + `xml.etree` 로 원문을 직접 읽는다 — 제품의 판정을 베끼면
두 쪽이 한 쪽이 되어 대조가 뜻을 잃는다 (`fullrow` · `startover` 와 같은
규약). 그래서 이 도구의 "빈 번호 문단" 셈은 **제품 셈과 맞대는 독립
구현**이고, 두 수가 다르면 그 사실을 찍는다.

**이 도구가 세는 빈 번호 문단은 `w:pPr/w:numPr` 을 직접 든 것만이다** —
스타일 사슬로 물려받은 번호는 세지 않는다. 제품 쪽 279자리가 **전부
`direct`** 이므로 맞댈 수 있다 (`q87_census.py`). 물려받은 쪽을 세는
도구는 이것이 아니다.

## 오라클 후보 — **0 인 칸도 비우지 않는다**

| 후보 | 무엇을 말해 주는가 | 어떻게 센다 |
|---|---|---|
| ① `TOC` 결과 캐시 | Word 가 그린 목차 줄이 그 제목의 번호를 **글자로** 들고 있다 | `w:instrText` 에 `TOC` 가 있는 필드의 개수와 그 뒤 `w:t` 글자 |
| ② `REF` · `PAGEREF` 캐시 | 상호 참조가 가리킨 문단의 **번호 글자**를 캐시로 들고 있다 | `REF` 필드의 책갈피 이름 ∩ 빈 번호 문단 안의 책갈피 이름 |
| ③ `w:fldSimple` 캐시 | 위 둘의 축약 꼴 | `w:fldSimple/@w:instr` 와 그 안의 `w:t` |
| ④ 코퍼스가 딸려 보낸 정답 | 같은 이름의 평문·Markdown·JSON | 같은 디렉터리와 `repo/annotations/` 를 이름으로 찾는다 |
| ⑤ Word "일반 텍스트" 정답 | 사람이 Word 로 저장한 `.txt` (D-106 이 자리를 적어 두었다) | 그 자리에 파일이 있는가 |
| ⑥ 표 머리의 선언 | 첫 행 첫 칸의 글자 — `№` 꼴이면 그 열이 번호 열이라는 **문서 자신의 말** | 글자를 **날값으로** 찍는다. 낱말 목록으로 판정하지 않는다 |

⑥ 은 "번호 열이다" 를 말해 줄 수는 있어도 **그 칸의 값이 무엇이었나**는
말하지 못한다. 그 구별을 표에 적는다.

    python3 -I 05_external/tools/q87_oracle.py --paths <목록> --out <결과>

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

# D-106 이 "정답이 들어올 자리" 로 적어 둔 파일들
WANT = (
    "05_external/data/docx-corpus/files/"
    "342a9a307ebf61d86ca754bb97f18adae66531027b8929171537b726ce52c745.txt",
    "05_external/data/docx-corpus/files/"
    "3f0585fac165eafb63e6a91412693091e6ad1146ee529e9e82444a49d30edee5.txt",
    "05_external/data/witness/witness9_shared_counter.txt",
)

_REF = re.compile(r"\b(REF|PAGEREF|NOTEREF)\s+([^\s\\]+)")


def read_paths(name):
    out = []
    for line in io.open(name, encoding="utf-8"):
        line = line.rstrip("\n")
        if line.strip():
            out.append(line)
    return out


def _text(para):
    return "".join(node.text or "" for node in para.iter(W + "t"))


def _blank_numbered(root):
    """`(빈 번호 문단, 표 안인가, numId, ilvl)` 목록. **직접 `numPr` 만**."""
    out = []

    def walk(node, in_table):
        for child in node:
            if child.tag == W + "p":
                pr = child.find(W + "pPr")
                num = pr.find(W + "numPr") if pr is not None else None
                if num is not None and not _text(child).strip():
                    ident = num.find(W + "numId")
                    level = num.find(W + "ilvl")
                    out.append((child, in_table,
                                ident.get(W + "val") if ident is not None
                                else None,
                                int(level.get(W + "val") or 0)
                                if level is not None else 0))
                # 문단 안의 표(글상자 등)는 `w:p` 아래로 내려가지 않는다
                continue
            walk(child, in_table or child.tag == W + "tbl")

    body = root.find(W + "body")
    if body is not None:
        walk(body, False)
    return out


def _declared(zf):
    """`numId` → 선언된 `ilvl` 집합. `numbering.xml` 을 직접 읽는다.

    `w:num` 이 가리킨 `w:abstractNum` 의 `w:lvl` 과, 그 실례가 덮어쓴
    `w:lvlOverride/w:lvl` 을 합친다. **제품의 함수를 부르지 않는다.**
    """
    if "word/numbering.xml" not in set(zf.namelist()):
        return {}
    root = ET.fromstring(zf.read("word/numbering.xml"))
    abstract = {}
    for node in root.iter(W + "abstractNum"):
        ident = node.get(W + "abstractNumId")
        abstract[ident] = {int(lvl.get(W + "ilvl") or 0)
                           for lvl in node.findall(W + "lvl")}
    out = {}
    for node in root.iter(W + "num"):
        ident = node.get(W + "numId")
        ref = node.find(W + "abstractNumId")
        got = set(abstract.get(ref.get(W + "val"), ())
                  if ref is not None else ())
        for over in node.findall(W + "lvlOverride"):
            for lvl in over.findall(W + "lvl"):
                got.add(int(lvl.get(W + "ilvl") or 0))
            if over.get(W + "ilvl") is not None:
                got.add(int(over.get(W + "ilvl")))
        out[ident] = got
    return out


def _fields(root):
    """`(instr 글자, 그 필드 구간의 결과 글자)` 목록 — `w:instrText` 꼴."""
    out = []
    instr = []
    result = []
    state = 0
    for node in root.iter():
        if node.tag == W + "fldChar":
            kind = node.get(W + "fldCharType")
            if kind == "begin":
                state = 1
                instr, result = [], []
            elif kind == "separate":
                state = 2
            elif kind == "end":
                if state:
                    out.append(("".join(instr), "".join(result)))
                state = 0
        elif node.tag == W + "instrText" and state == 1:
            instr.append(node.text or "")
        elif node.tag == W + "t" and state == 2:
            result.append(node.text or "")
    return out


def _simple(root):
    """`w:fldSimple` — `(instr, 결과 글자)`."""
    out = []
    for node in root.iter(W + "fldSimple"):
        out.append((node.get(W + "instr") or "", _text(node)))
    return out


def _marks(para):
    """문단 안 `w:bookmarkStart` 의 이름."""
    return [node.get(W + "name") or ""
            for node in para.iter(W + "bookmarkStart")]


def _beside(docx):
    """같은 이름의 딸려 온 정답 파일. 찾은 것만 목록으로."""
    here = os.path.dirname(docx)
    stem = os.path.splitext(os.path.basename(docx))[0]
    found = []
    for ext in (".txt", ".md", ".json", ".content.md", ".tables.json"):
        guess = os.path.join(here, stem + ext)
        if os.path.exists(guess):
            found.append(guess)
    # 코퍼스가 `repo/annotations/<갈래>/` 에 두는 꼴
    root = os.path.dirname(here)
    ann = os.path.join(root, "repo", "annotations")
    if os.path.isdir(ann):
        for kind in sorted(os.listdir(ann)):
            place = os.path.join(ann, kind)
            if not os.path.isdir(place):
                continue
            for name in sorted(os.listdir(place)):
                if name.startswith(stem + "."):
                    found.append(os.path.join(place, name))
    return found


def measure(docx):
    """문서 하나."""
    with zipfile.ZipFile(docx) as zf:
        names = set(zf.namelist())
        if "word/document.xml" not in names:
            return {"docx": docx, "broke": "word/document.xml 이 없다"}
        root = ET.fromstring(zf.read("word/document.xml"))
        decl = _declared(zf)
    found = _blank_numbered(root)
    # 제품이 보는 자리와 맞대려면 **같은 걸러내기**를 해야 한다.
    # `numId ∈ {없다, "", "0"}` 은 OOXML 에서 "번호를 끈다" 이고,
    # 정의나 수준 선언이 없으면 `dla/numbers.py` 가 그 앞에서 끊는다
    off = [x for x in found if x[2] in (None, "", "0")]
    undef = [x for x in found
             if x not in off and x[2] not in decl]
    nolvl = [x for x in found
             if x not in off and x not in undef
             and x[3] not in decl.get(x[2], ())]
    blanks = [(p, t) for (p, t, _n, _l) in found
              if (p, t, _n, _l) not in off
              and (p, t, _n, _l) not in undef
              and (p, t, _n, _l) not in nolvl]
    fields = _fields(root) + _simple(root)
    toc = [(i, r) for i, r in fields if "TOC" in i.upper()]
    refs = []
    for instr, result in fields:
        got = _REF.search(instr)
        if got:
            refs.append((got.group(2), result))
    bookmarks = collections.Counter()
    for para, _in_table in blanks:
        for name in _marks(para):
            bookmarks[name] += 1
    hit = sorted({name for name, _r in refs} & set(bookmarks))
    return {
        "docx": docx,
        "broke": "",
        "raw": len(found),
        "off": len(off),
        "undef": len(undef),
        "nolvl": len(nolvl),
        "blank": len(blanks),
        "blank_in_table": sum(1 for _p, t in blanks if t),
        "blank_outside": sum(1 for _p, t in blanks if not t),
        "toc": len(toc),
        "toc_with_digit": sum(1 for _i, r in toc
                              if any(c.isdigit() for c in r)),
        "fields": len(fields),
        "refs": len(refs),
        "bookmarks_in_blank": sum(bookmarks.values()),
        "ref_hits": hit,
        "beside": _beside(docx),
    }


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--paths", required=True)
    ap.add_argument("--out", default="")
    args = ap.parse_args(argv)

    rows = []
    for docx in read_paths(args.paths):
        got = measure(docx)
        if got.get("broke") or got.get("raw"):
            rows.append(got)

    out = []
    w = out.append
    w("# Q-87 · 빈 번호 문단의 **오라클** — 찾지 못한 것도 적는다")
    w("")
    w("도구: `05_external/tools/q87_oracle.py` · **제품을 import 하지")
    w("않는다** (`zipfile` + `xml.etree`). 센 것은 `w:pPr/w:numPr` 을")
    w("**직접 든** 빈 문단뿐이다 — 스타일로 물려받은 번호는 세지 않는다.")
    w("")
    good = [r for r in rows if not r["broke"]]
    w("## 0. 독립 셈 — 제품 쪽과 맞댄다")
    w("")
    w("**사다리로 적는다** — 걸러내기마다 몇이 빠지는가. 제품이 `numId ∈")
    w("{없다, \"\", \"0\"}` 과 정의·수준 선언 없음을 그 앞에서 끊으므로,")
    w("같은 걸러내기를 하지 않으면 두 수가 맞을 수 없다.")
    w("")
    w("| 칸 | 값 | 분모 |")
    w("|---|---:|---|")
    raw = sum(r["raw"] for r in good)
    w("| `w:numPr` 를 직접 들고 글자가 없는 `w:p` | %d | 날값 |" % raw)
    w("| − `numId` 가 없거나 `\"\"`·`0` (번호를 끈다) | %d | /%d |"
      % (sum(r["off"] for r in good), raw))
    w("| − `numbering.xml` 에 그 `w:num` 이 없다 | %d | /%d |"
      % (sum(r["undef"] for r in good), raw))
    w("| − 그 `ilvl` 의 `w:lvl` 선언이 없다 | %d | /%d |"
      % (sum(r["nolvl"] for r in good), raw))
    w("| **= 맞댈 수 있는 빈 번호 문단** | %d | /%d |"
      % (sum(r["blank"] for r in good), raw))
    w("| 그 가운데 표 안 | %d | /%d |"
      % (sum(r["blank_in_table"] for r in good),
         sum(r["blank"] for r in good)))
    w("| 표 밖 | %d | /%d |"
      % (sum(r["blank_outside"] for r in good),
         sum(r["blank"] for r in good)))
    w("| 맞댈 자리가 있는 문서 | %d | /%d 날값 문서 |"
      % (sum(1 for r in good if r["blank"]), len(good)))
    w("")
    w("제품 쪽 수는 `Q87_census.md` 가 가진다 — 두 수를 보고서에서 맞댄다.")
    w("")
    w("## 1. 오라클 후보 — 문서별")
    w("")
    w("| 문서 | 빈 자리 | ① `TOC` 필드 | 그 캐시에 숫자 | 필드 전체 |"
      " ② `REF` 꼴 | 빈 문단 안 책갈피 | ②가 가리킨 빈 문단 |")
    w("|---|---:|---:|---:|---:|---:|---:|---:|")
    for r in sorted(good, key=lambda x: (-x["blank"], x["docx"])):
        if not r["blank"]:
            continue
        w("| `%s` | %d | %d | %d | %d | %d | %d | %d |"
          % (os.path.basename(r["docx"]), r["blank"], r["toc"],
             r["toc_with_digit"], r["fields"], r["refs"],
             r["bookmarks_in_blank"], len(r["ref_hits"])))
    w("")
    w("| 후보 | 합 | 분모 |")
    w("|---|---:|---|")
    live = [r for r in good if r["blank"]]
    w("| ① `TOC` 필드가 있는 문서 | %d | /%d 문서 |"
      % (sum(1 for r in live if r["toc"]), len(live)))
    w("| ② `REF` 꼴 필드가 있는 문서 | %d | /%d 문서 |"
      % (sum(1 for r in live if r["refs"]), len(live)))
    w("| ② 가 **빈 번호 문단을** 가리킨 자리 | %d | /%d 빈 자리 |"
      % (sum(len(r["ref_hits"]) for r in live),
         sum(r["blank"] for r in good)))
    w("| 빈 번호 문단 안에 책갈피가 있는 자리 | %d | /%d 빈 자리 |"
      % (sum(r["bookmarks_in_blank"] for r in live),
         sum(r["blank"] for r in good)))
    w("| ④ 딸려 온 정답 파일이 있는 문서 | %d | /%d 문서 |"
      % (sum(1 for r in live if r["beside"]), len(live)))
    w("")
    w("④ 가 찾은 파일 전수:")
    w("")
    any_beside = False
    for r in sorted(live, key=lambda x: x["docx"]):
        for name in r["beside"]:
            any_beside = True
            w("* `%s` → `%s`" % (os.path.basename(r["docx"]), name))
    if not any_beside:
        w("* (없다)")
    w("")
    w("## 2. ⑥ 표 머리의 선언 — **값을 말하지 못한다**")
    w("")
    w("첫 행 첫 칸의 날값은 `Q87_census.md` §3 이 가진다. ⑥ 은 \"그 열이")
    w("번호 열이다\" 를 말할 수는 있어도 **그 칸의 값이 무엇이었나**는")
    w("말하지 못한다 — 오라클이 아니다. 낱말 목록으로 판정하지도 않는다.")
    w("")
    w("## 3. ⑤ Word \"일반 텍스트\" 정답 — D-106 이 적어 둔 자리")
    w("")
    w("| 기다리는 파일 | 있는가 |")
    w("|---|---|")
    for name in WANT:
        w("| `%s` | %s |" % (name, "있다" if os.path.exists(name) else "없다"))
    w("")
    if [r for r in rows if r["broke"]]:
        w("읽지 못한 문서:")
        w("")
        for r in rows:
            if r["broke"]:
                w("* `%s` — %s" % (r["docx"], r["broke"]))
        w("")

    body = "\n".join(out) + "\n"
    if args.out:
        with io.open(args.out, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(body)
    else:
        sys.stdout.write(body)
    return 0


if __name__ == "__main__":
    sys.exit(main())
