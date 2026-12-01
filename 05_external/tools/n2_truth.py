# -*- coding: utf-8 -*-
"""N-2 · Word 정답과 번호 글자를 대조한다.

**정답은 Word 의 렌더링이다.** 사용자가 Word 에서 "일반 텍스트" 로 저장한
파일에는 자동 번호가 **글자로** 들어 있다. 우리 출력과 문단 단위로 맞춰
번호 글자만 견준다.

## 맞추는 법

번호를 뗀 **꼬리 글자**로 맞춘다. 우리 출력에는 번호가 없거나 다른 번호가
붙으므로 앞은 믿을 수 없고, 뒤는 양쪽이 같다. 꼬리가 같은 줄을 찾고
**그 앞에 남은 것**이 각자의 번호 글자다.

## 분류

    일치          두 번호 글자가 같다
    앞 수준 손실    Word 쪽이 `1.1.2`, 우리 쪽이 한 수준뿐
    꼴 손실        숫자·글자는 같은데 둘레가 다르다 (`3)` → `3.`)
    값 오류        둘레는 같은데 값이 다르다
    전체 손실      우리 쪽에 번호 글자가 없다
    글머리표       Word 가 `•`, 우리가 `-` — **의도된 차이**다
    그 밖

인코딩은 자동으로 고른다 — 맥 Word 의 기본값이 **Mac Roman + CR** 이다.

    python3 05_external/tools/n2_truth.py <문서.docx> <정답.txt>
"""

from __future__ import annotations

import argparse
import collections
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))
sys.path.insert(0, HERE)

from word2md import emit, materialize, parse                # noqa: E402
from word2md.dla import pipeline as _pipeline               # noqa: E402
from word2md.dla import walk as _walk                       # noqa: E402

import n1_census as N1                                      # noqa: E402

_SPACE = re.compile(r"\s+")
# 번호 글자로 볼 수 있는 앞머리. **낱말 목록이 아니라 꼴**이다 —
# 글자·숫자 묶음과 그 둘레의 구두점, 그리고 글머리표 기호
_NUMBER = re.compile(r"^[\s ]*([^\w\s]*[0-9A-Za-zㄱ-힝]+"
                     r"[^\w\s]*|[^\w\s]+)[\s \t]+")
_TOKEN = re.compile(r"[0-9A-Za-zㄱ-힝]+")
# 우리가 내는 글머리표와 Word 가 내는 글머리표
_OUR_BULLET = "-"


def norm(text):
    return _SPACE.sub(" ", (text or "").replace(" ", " ")).strip()


def decode(path):
    """맥 Word 의 기본값이 Mac Roman + CR 이다. 차례로 시도한다."""
    data = open(path, "rb").read()
    for enc in ("utf-8-sig", "utf-16", "cp949", "mac-roman", "latin-1"):
        try:
            text = data.decode(enc)
        except (UnicodeDecodeError, UnicodeError):
            continue
        return text.replace("\r\n", "\n").replace("\r", "\n"), enc
    return data.decode("latin-1", "replace"), "latin-1(강제)"


def split_number(line):
    """줄을 `(번호 글자, 꼬리)` 로 가른다. 번호가 없으면 `("", 줄)`."""
    found = _NUMBER.match(line)
    if not found:
        return "", norm(line)
    head = found.group(1).strip()
    tail = norm(line[found.end():])
    if not tail:
        return "", norm(line)
    return head, tail


# 우리 출력의 **Markdown 표시**. 번호 글자가 아니다 — 떼고 본다.
# 실측으로 겪었다: `# Competitive and…` 의 `#` 을 번호로 읽어 제목 셋이
# "앞 수준 손실" 로 잡혔다
_HEAD = re.compile(r"^(#{1,6})\s+")
_BULLET = re.compile(r"^(-|\*|\+)\s+")
_ORDERED = re.compile(r"^(\d+[.)])\s+")
_CELL = re.compile(r"^\|(.*)\|$")


def split_ours(line):
    """우리 줄을 `(번호 글자, 꼬리)` 로. Markdown 표시는 번호가 아니다."""
    body = line.strip()
    found = _CELL.match(body)
    if found:                      # 표 행 — 칸마다 번호가 없다
        return "", norm(found.group(1).split("|")[0])
    body = re.sub(r"^>\s*", "", body)
    found = _HEAD.match(body)
    if found:                      # 제목 — `#` 은 수준 표시지 번호가 아니다
        return "", norm(body[found.end():])
    for pat in (_ORDERED, _BULLET):
        found = pat.match(body)
        if found:
            return found.group(1), norm(body[found.end():])
    return "", norm(body)


def classify(word, ours):
    """두 번호 글자의 관계."""
    if not word:
        return "번호 없음"
    if word == ours:
        return "일치"
    if not _TOKEN.search(word):
        # Word 가 글머리표를 냈다. 우리가 `-` 를 내면 **의도된 차이**이고,
        # 아무것도 내지 않으면 **손실**이다 — 둘을 같이 세면 안 된다
        if ours == _OUR_BULLET:
            return "글머리표"
        return "전체 손실" if not ours else "그 밖"
    if not ours:
        return "전체 손실"
    w_tok = _TOKEN.findall(word)
    o_tok = _TOKEN.findall(ours)
    if len(w_tok) > len(o_tok):
        return "앞 수준 손실"
    if w_tok == o_tok:
        return "꼴 손실"
    w_deco = _TOKEN.sub("#", word)
    o_deco = _TOKEN.sub("#", ours)
    if w_deco == o_deco:
        return "값 오류"
    return "그 밖"


def run(docx, truth):
    doc = parse.parse(docx)
    labels = _pipeline.run(doc)
    result = materialize.apply(labels.refined, labels.tables,
                               _walk.tables(doc), pages=labels.pages1)
    md = emit.render(doc, labels, result).markdown
    styles = N1.styles_of(docx)

    text, enc = decode(truth)
    word_lines = [l for l in text.split("\n") if l.strip()]
    word_by_tail = {}
    for line in word_lines:
        head, tail = split_number(line)
        word_by_tail.setdefault(tail, (head, line))

    ours_by_tail = {}
    for line in md.split("\n"):
        if not line.strip():
            continue
        head, tail = split_ours(line)
        ours_by_tail.setdefault(tail, (head, line))

    rows, missing = [], 0
    for site in _walk.paragraphs(doc):
        num = site.para.numbering
        chain = N1.style_num(getattr(site.para.style, "ident", ""), styles)
        if num is None and chain is None:
            continue
        tail = norm(site.text)
        if not tail:
            continue
        got = word_by_tail.get(tail)
        if got is None:
            missing += 1
            continue
        mine = ours_by_tail.get(tail)
        word_head = got[0]
        our_head = mine[0] if mine else ""
        source = "직접" if num is not None else "스타일 사슬"
        fmt = num.fmt if num is not None else ""
        lvl_text = num.lvl_text if num is not None else ""
        rows.append((classify(word_head, our_head), site.path, word_head,
                     our_head, source, fmt, lvl_text, tail[:46],
                     mine is None))
    return dict(docx=docx, truth=truth, enc=enc, rows=rows,
                missing=missing, word_lines=len(word_lines))


ORDER = ("일치", "앞 수준 손실", "꼴 손실", "값 오류", "전체 손실",
         "글머리표", "번호 없음", "그 밖")


def report(got, args):
    rows = got["rows"]
    print("# N-2 · Word 정답과의 번호 글자 대조")
    print()
    print("문서 `%s`" % got["docx"])
    print("정답 `%s`  (인코딩 **%s** · 줄 %d)"
          % (got["truth"], got["enc"], got["word_lines"]))
    print()
    print("번호가 붙은 문단 가운데 정답에서 꼬리를 찾은 것 **%d개**, "
          "못 찾은 것 **%d개**." % (len(rows), got["missing"]))
    print("못 찾은 것은 Word 의 평문 저장이 그 문단을 빼먹었거나 "
          "글자가 달라진 경우다 —")
    print("**대조에서 빼고 그 수를 적는다.**")
    print()

    print("## 1. 분류")
    print()
    count = collections.Counter(r[0] for r in rows)
    print("%-14s %8s %8s" % ("분류", "문단", "비율"))
    total = len(rows) or 1
    for key in ORDER:
        if not count.get(key):
            continue
        print("%-14s %8d %7.1f%%"
              % (key, count[key], 100.0 * count[key] / total))
    print()

    print("## 2. 분류 × 번호의 출처")
    print()
    cross = collections.Counter((r[0], r[4]) for r in rows)
    print("%-14s %12s %14s" % ("분류", "직접", "스타일 사슬"))
    for key in ORDER:
        if not count.get(key):
            continue
        print("%-14s %12d %14d"
              % (key, cross[(key, "직접")], cross[(key, "스타일 사슬")]))
    print()

    print("## 3. 분류마다 예시 %d개" % args.examples)
    print()
    for key in ORDER:
        part = [r for r in rows if r[0] == key]
        if not part:
            continue
        print("### %s — %d개" % (key, len(part)))
        print()
        for row in part[:args.examples]:
            print("   %-18s Word=%-12r 우리=%-10r %s"
                  % (row[1], row[2], row[3], row[4]))
            print("      lvlText=%-10r numFmt=%-10r %r"
                  % (row[6], row[5], row[7]))
        print()

    print("## 4. 출력에서 그 문단을 아예 못 찾은 경우")
    print()
    gone = [r for r in rows if r[8]]
    print("우리 출력에 꼬리가 없는 문단 **%d개** — 번호뿐 아니라 "
          "**글자가 사라졌을** 수 있다." % len(gone))
    for row in gone[:args.examples]:
        print("   %-18s Word=%-12r %r" % (row[1], row[2], row[7]))
    print()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="n2_truth")
    ap.add_argument("docx")
    ap.add_argument("truth")
    ap.add_argument("--examples", type=int, default=5)
    args = ap.parse_args(argv)
    report(run(args.docx, args.truth), args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
