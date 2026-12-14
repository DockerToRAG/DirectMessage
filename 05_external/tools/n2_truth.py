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

## 세는 갈래 — **손실 쪽만** (AGENTS.md §6.6)

0번(손실)은 센다. 1번과 **2번 이상(중복)은 세지 않는다** — 같은 자리에서
글자가 두 번 나가도 이 도구의 어느 칸에도 나타나지 않는다. 이 도구의 수로
말할 수 있는 것은 손실뿐이다.

## 이 도구가 보지 못하는 것 — **여러 단계 번호**

정답 쪽 줄의 번호 글자는 `split_number` 가 `_NUMBER` 꼴로 뗀다. 그 꼴은
**글자 · 숫자 묶음 하나**와 그 둘레의 구두점이다 — `1.` · `가.` · `(3)` 은
집지만 `1.1` · `2.7.5` 처럼 **묶음이 둘 이상**인 번호는 집지 못한다. 그런
줄(`2.1 The …`)은 번호를 떼지 못해 꼬리가 우리 문단 글자와 맞지 않고
`못 찾은 것`(`missing`)으로 간다. 그래서 `앞 수준 손실` 칸은 여러 단계 번호의
앞자리 손실을 **볼 수 없는 구조**다 — Q-22 가 그 손실(㉮)을 못 본 자리다.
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


# 제품이 출력에서 하는 문자 정규화 (`lower.NORMALIZE`). **글자로 적는다**
# — 제품 상수에서 유도하면 상수가 바뀔 때 대조도 같이 바뀌어 변이를 못
# 잡는다 (AGENTS §6.5). 대신 `_check_normalize` 가 어긋나면 알려 준다
NORMALIZE = {
    "\u2212": "-",
    "\u201c": '"', "\u201d": '"',
    "\u2018": "'", "\u2019": "'",
    "\u00a0": " ",
}


def _check_normalize():
    """제품의 표와 **같은가**. 다르면 그 사실을 찍는다."""
    # 표는 ℓ 에 있다 (`lower.NORMALIZE`). `emit.NORMALIZE` 는 그 앞 제품의
    # 자리이고 Q-59a 가 그 별칭을 지웠다 — 앞 제품을 겨눌 때를 위해 남긴다
    try:
        from word2md.lower import NORMALIZE as THEIRS
    except ImportError:
        try:
            from word2md.emit import NORMALIZE as THEIRS
        except Exception:                                   # noqa: BLE001
            return "제품 표를 읽지 못했다"
    if dict(THEIRS) != NORMALIZE:
        return ("**제품의 `NORMALIZE` 와 다르다** — %r"
                % (sorted(set(THEIRS.items()) ^ set(NORMALIZE.items())),))
    return ""


def norm(text):
    """맞추기용 정규화. 제품이 출력에서 하는 것과 **같게** 한다.

    실측으로 겪었다 — 제품이 `‘sandboxes’` 를 `'sandboxes'` 로 적는데
    (의도된 정규화) 도구가 그러지 않아 **같은 문단이 못 찾음으로**
    잡혔다.
    """
    text = text or ""
    for old, new in NORMALIZE.items():
        text = text.replace(old, new)
    return _SPACE.sub(" ", text).strip()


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
    if found:
        # 제목 — `#` 은 수준 표시지 번호가 아니다. **그 뒤에 번호가 올 수
        # 있다** (S-2 가 붙인다). 떼고 다시 본다 — 안 그러면 번호가 붙은
        # 제목이 전부 "전체 손실" 로 잡힌다 (실측으로 겪었다)
        rest = body[found.end():]
        for pat in (_ORDERED, _BULLET):
            inner = pat.match(rest)
            if inner:
                return inner.group(1), norm(rest[inner.end():])
        head, tail = split_number(rest)
        return (head, tail) if head else ("", norm(rest))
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
    bad = _check_normalize()
    if bad:
        print("문자 정규화 — %s" % bad)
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
