# -*- coding: utf-8 -*-
"""Q-58 · Word 정답과 **번호 글자**를 대조한다 — 꼬리를 IR₀ 에서 가져온다.

## 왜 또 만드는가

`n2_truth.py` 는 같은 일을 하지만 **우리 쪽 번호를 출력 줄에서 다시
파싱한다** — `^(\\d+[.)])\\s+` 꼴만 번호로 읽는다. 그래서 `1.1` ·
`2.7.5` 처럼 **자리표시가 둘 이상인 번호를 아예 번호로 보지 못하고**,
그 문단은 "정답에서 꼬리를 못 찾음" 으로 빠진다. ㉮(여러 단계)를 재려면
그 눈이 안 통한다.

이 도구는 **꼬리를 IR₀ 문단 글자에서** 가져온다. 우리 쪽 번호는 `DN`
라벨을 그대로 쓰고 출력 줄을 파싱하지 않는다. 정답 줄 가운데 **그 꼬리로
끝나는** 줄을 찾고, 앞에 남은 것이 Word 의 번호 글자다.

## 세 갈래를 **모두** 센다 (AGENTS.md §6.6)

정답에서 꼬리가 나타난 **횟수**를 센다.

    0번       정답에 그 문단이 없다 — 대조할 수 없다
    1번       한 자리
    2번 이상  정답에 여러 자리 — 목차가 같은 글자를 한 번 더 적는다

그리고 1번 이상인 것에 대해 `일치 / 다름` 을 가른다. 한 갈래가 0 이어도
칸을 비우지 않는다.

## 인코딩

맥 Word 의 "일반 텍스트" 기본값이 **Mac Roman + CR** 이다. `n2_truth.decode`
가 이미 그것을 고르므로 **그 함수를 쓴다** — 두 곳에서 고르면 갈린다.

    python3 -I 05_external/tools/q58_oracle.py <문서.docx> <정답.txt>

끝값은 언제나 0 이다 — **측정 도구이고 판정하지 않는다.**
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

from word2md import parse                                   # noqa: E402
from word2md.dla import numbers as _numbers                 # noqa: E402
from word2md.dla import pipeline as _pipeline               # noqa: E402
from word2md.dla import walk as _walk                       # noqa: E402

import n2_truth as N2                                       # noqa: E402
import q58_numshape as Q58                                  # noqa: E402

_SPACE = re.compile(r"[\s ​]+")


def flat(text):
    """공백을 한 칸으로 누르고 양끝을 떼어 낸다."""
    return _SPACE.sub(" ", (text or "")).strip()


def run(docx, truth):
    out = []
    doc = parse.parse(docx)
    labels = _pipeline.run(doc)
    decl = {}
    for one in doc.numbering_defs:
        decl[one.num_id] = {lvl.ilvl: lvl for lvl in one.levels}
    body = {}
    for site in _walk.paragraphs(doc) + _walk.parts(doc):
        body[site.path] = site.para.text or ""

    data, encoding = N2.decode(truth)
    lines = [flat(one) for one in re.split(r"[\r\n]+", data)]
    lines = [one for one in lines if one]

    rows = []
    for one in labels.numbers:
        if not one.text or one.fmt == "bullet":
            continue
        tail = flat(body.get(one.path, ""))
        if not tail:
            rows.append((one, "", 0, ()))
            continue
        heads = tuple(line[:-len(tail)].strip() for line in lines
                      if line.endswith(tail) and line != tail)
        same = tuple(line for line in lines if line == tail)
        rows.append((one, tail, len(heads) + len(same), heads))

    lvl = {}
    for one, _tail, _count, _heads in rows:
        got = decl.get(one.num_id, {}).get(one.ilvl)
        lvl[one.path] = got.text if got is not None else ""

    out.append("# Q-58 · Word 정답과 번호 글자 대조 (꼬리는 IR₀)")
    out.append("")
    out.append("| | 값 |")
    out.append("|---|---|")
    out.append("| 문서 | `%s` |" % docx)
    out.append("| 정답 | `%s` |" % truth)
    out.append("| 정답 인코딩 | %s |" % encoding)
    out.append("| 정답 줄 (빈 줄 뺀 것) | %d |" % len(lines))
    out.append("| 글자 있고 글머리표가 아닌 `DN` 라벨 | %d |" % len(rows))

    out.append("")
    out.append("## 1. 꼬리가 정답에 나타난 횟수 — 세 갈래 (§6.6)")
    out.append("")
    out.append("| 갈래 | 0번 | 1번 | 2번 이상 |")
    out.append("|---|---:|---:|---:|")
    for key, name in (("", "전체"), ("ㄱ", "㉮ 여러 단계"),
                      ("ㄴ", "㉯ 닫는 괄호")):
        mine = [r for r in rows
                if not key or key in Q58.classes(lvl[r[0].path])]
        seat = collections.Counter()
        for _one, _tail, count, _heads in mine:
            seat[0 if count == 0 else (1 if count == 1 else 2)] += 1
        out.append("| %s (분모 %d) | %d | %d | %d |"
                   % (name, len(mine), seat[0], seat[1], seat[2]))

    out.append("")
    out.append("## 2. 번호 글자가 같은가")
    out.append("")
    out.append("| 갈래 | 대조한 문단 | 일치 | 다름 | 대조 못 함 |")
    out.append("|---|---:|---:|---:|---:|")
    # 분모는 §1 의 표가 이미 적는다 — 여기서는 대조가 된 수만 가른다
    for key, name in (("", "전체"), ("ㄱ", "㉮ 여러 단계"),
                      ("ㄴ", "㉯ 닫는 괄호")):
        mine = [r for r in rows
                if not key or key in Q58.classes(lvl[r[0].path])]
        hit = miss = none = 0
        for one, _tail, count, heads in mine:
            if count == 0:
                none += 1
            elif any(head == one.text for head in heads):
                hit += 1
            else:
                miss += 1
        out.append("| %s | %d | %d | %d | %d |"
                   % (name, hit + miss, hit, miss, none))

    out.append("")
    out.append("## 3. 다른 줄 전수")
    out.append("")
    out.append("| 경로 | 선언 | 우리 | Word | 꼬리 |")
    out.append("|---|---|---|---|---|")
    for one, tail, count, heads in rows:
        if count == 0 or any(head == one.text for head in heads):
            continue
        out.append("| `%s` | `%s` | `%s` | %s | %s |"
                   % (one.path, lvl[one.path], one.text,
                      " · ".join("`%s`" % h for h in heads[:3]) or "(빈 값)",
                      tail[:52]))

    out.append("")
    out.append("## 4. 같은 줄 전수 — 갈래 ㉮ · ㉯")
    out.append("")
    out.append("| 경로 | 선언 | 우리 = Word | 꼬리 |")
    out.append("|---|---|---|---|")
    for one, tail, count, heads in rows:
        if count == 0 or not any(head == one.text for head in heads):
            continue
        if not Q58.classes(lvl[one.path]):
            continue
        out.append("| `%s` | `%s` | `%s` | %s |"
                   % (one.path, lvl[one.path], one.text, tail[:52]))

    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("docx")
    ap.add_argument("truth")
    args = ap.parse_args(argv)
    sys.stdout.write(run(args.docx, args.truth))
    return 0


if __name__ == "__main__":
    sys.exit(main())
