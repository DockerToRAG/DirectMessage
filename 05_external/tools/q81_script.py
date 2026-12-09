# -*- coding: utf-8 -*-
"""Q-81 §10 · 문서의 **으뜸 문자 갈래**를 제품 없이 센다 (측정 4 의 독립 잣대).

`q81_ladder.py` 의 측정 4 는 **본문 문단**(`container == "body"` · 글상자
제외)의 글자만 본다. 그 모집단이 사다리 판정의 모집단과 같아야 하기 때문이다.
이 도구는 **같은 물음을 다른 모집단과 다른 길로** 센다 — `zipfile` +
정규식으로 `word/document.xml` **전체**(표 칸과 글상자를 포함한다)를 읽고
제품을 import 하지 않는다. 두 수가 갈리면 **모집단 차이**이고, 그 차이를
보고에 적는다.

## 겪은 함정 — `<w:t[^>]*>` 는 `<w:tbl…>` 도 잡는다

처음에 `<w:t[^>]*>(.*?)</w:t>` 로 적었더니 `<w:tblPr>`·`<w:tblW …>`·`<w:tc>`
같은 **태그 이름이 `w:t` 로 시작하는 모든 원소**가 걸려, 표가 많은 한국어
문서에서 `val`·`color`·`rPr` 같은 **XML 낱말**이 라틴 글자로 세어졌다. 그
잣대는 한글 으뜸 문서를 **21** 로 찍었고 제품 쪽 도구는 **58** 로 찍었다 —
갈린 쪽이 **이 도구**였다. 고친 모양은 `<w:t(?:\\s[^>]*)?>` 다 (닫는 `>` 가
바로 오거나 **공백 뒤** 속성이 온다).

측정값이 이상하면 제품보다 먼저 측정 도구를 의심한다 (F-38 의 교훈).

## 갈래는 Unicode 블록이고 임계값이 없다

문서 안에서 **가장 많은 갈래**를 쓴다 — 문서 내 비교이고 고정 비율이 없다.
동점이면 `가를수없음`, 글자가 하나도 없으면 `없음` 이다. 블록은
`q81_ladder.py` 의 `SCRIPTS` 와 **같은 글자 범위**로 적었다.

사용법:

    python3 -I 05_external/tools/q81_script.py --paths <목록 파일> \\
        [--out <결과 파일>]

경로는 **목록 파일**에서 읽는다 — 코퍼스에 공백 든 파일명이 있다.
끝값은 언제나 0 이다 — 측정 도구이고 판정하지 않는다.
"""

from __future__ import annotations

import argparse
import collections
import os
import re
import sys
import zipfile

SCRIPTS = (
    ("한글", re.compile(r"[가-힣ᄀ-ᇿ㄰-㆏]")),
    ("라틴", re.compile(r"[A-Za-zÀ-ɏ]")),
    ("키릴", re.compile(r"[Ѐ-ӿ]")),
    ("한자", re.compile(r"[㐀-䶿一-鿿]")),
    ("가나", re.compile(r"[぀-ヿ]")),
)
# `<w:t>` 와 `<w:t 속성…>` 만. `<w:tbl…>`·`<w:tc>` 를 잡지 않는다
RUN_TEXT = re.compile(r"<w:t(?:\s[^>]*)?>(.*?)</w:t>", re.S)
NAMES = [name for name, _ in SCRIPTS] + ["가를수없음", "없음", "열수없음"]


def top_script(text):
    """으뜸 갈래. 동점은 `가를수없음`, 글자 없음은 `없음`."""
    count = [(name, len(pattern.findall(text))) for name, pattern in SCRIPTS]
    best = max(value for _, value in count)
    if best == 0:
        return "없음"
    top = [name for name, value in count if value == best]
    return top[0] if len(top) == 1 else "가를수없음"


def one_doc(path):
    with zipfile.ZipFile(path) as bundle:
        xml = bundle.read("word/document.xml").decode("utf-8", "replace")
    return top_script("".join(RUN_TEXT.findall(xml)))


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--paths", required=True)
    ap.add_argument("--out", default=None)
    args = ap.parse_args(argv)

    with open(args.paths, encoding="utf-8") as handle:
        paths = [line.rstrip("\n") for line in handle
                 if line.strip() and not line.startswith("#")]

    tally = collections.Counter()
    rows = []
    for path in paths:
        try:
            verdict = one_doc(path)
        except BaseException:                               # noqa: BLE001
            verdict = "열수없음"
        tally[verdict] += 1
        rows.append((path, verdict))

    lines = ["# Q-81 §10 측정 4 의 독립 잣대 — `word/document.xml` 전체",
             "",
             "모집단은 **표 칸과 글상자를 포함한 문서 전체**다 "
             "(`q81_ladder.py` 는 본문 문단만 본다).",
             "분모 **%d**" % len(paths), "",
             "| 으뜸 문자 갈래 | 문서 수 |", "|---|---:|"]
    for name in NAMES:
        lines.append("| %s | %d |" % (name, tally[name]))
    lines.append("")
    lines.append("## 문서마다")
    lines.append("")
    for path, verdict in rows:
        lines.append("- %s `%s`" % (verdict, path))
    text = "\n".join(lines) + "\n"
    if args.out:
        with open(args.out, "w", encoding="utf-8") as handle:
            handle.write(text)
    print(" · ".join("%s %d" % (name, tally[name]) for name in NAMES))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
