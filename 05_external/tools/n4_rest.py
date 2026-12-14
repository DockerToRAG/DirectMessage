# -*- coding: utf-8 -*-
"""N-4 · S-2 뒤 남은 **"전체 손실" 52개**(32.1%)를 원인별로 나눈다.

`N2_truth.txt` 의 분류에서 "전체 손실" 은 **우리 줄에 번호 글자가 없다**
는 뜻이고, `n2_truth.run` 은 **출력에서 그 문단의 꼬리를 못 찾았을 때도**
같은 칸에 넣는다 (`our_head = ""`). 두 수가 다 52 인 것이 그 신호다.
그래서 먼저 **번호가 없는 것**과 **줄을 못 찾은 것**을 가른다.

## 줄 단위 대조를 버린다

첫 판에서 52개가 (ㄱ) 40 · (ㄹ) 12 로 갈렸는데 **(ㄹ) 도 거짓 양성이었다.**
`body[178]` 의 글자는 출력에 있고, 끼어든 것은 **굵게 표시** `**` 였다.

    -**Small groups of contractors would lack bargaining power.** Unlike…

번호는 `-` 로 제대로 나갔다. 줄에서 번호를 떼는 방식은 출력이 글자
**사이에** 끼워 넣는 것(`<br>` · `[글자](주소)` · `[^N]` · `**` · `*`)
때문에 거짓 양성을 낸다 — F-33 측정에서 네 번 겪은 그 함정이다.

그래서 **우리 쪽 번호를 두 곳에서 읽는다.**

    ① `DN` 라벨          `labels.numbers[path].text` — 표기가 섞이지 않는다
    ② 출력의 **앞자리**    꼬리의 앞 조각으로 출력에서 자리를 찾고 **그
                        앞 글자**를 본다. 조각을 24 → 16 → 10 자로 줄여
                        가며 찾는다 — `**` 가 꼬리 안쪽에 끼어들기도
                        한다 (`body[219]`: 24 자는 안 맞고 15 자가 맞았다)

②를 Emit 계측이 아니라 출력 자리로 보는 까닭: 목록 문단은 `_list` 가
내고 `_paragraph` 를 거치지 않는다. 계측 지점을 늘려 쫓는 것보다
**출력에서 번호가 실제로 그 자리에 있는가**를 보는 편이 틀릴 데가 적다.

①만 보면 "라벨은 맞는데 Emit 이 안 낸다" 를 놓치고, ②만 보면 표기에
속는다. 원인은 그 둘의 **네 조합**에서 나온다.

    (ㄱ) 라벨 있고 Emit 도 냈다   → 거짓 양성. 손실이 아니다
    (ㄴ) 오라클 대기 꼴           Word 정답을 받지 못한 `numFmt` (D-77)
    (ㄷ) `unknown_fmt`          `DN` 이 모르는 `numFmt`
    (ㄹ) 라벨은 있는데 Emit 이 안 냈다
    (ㅁ) 라벨이 아예 없다

    python3 -I 05_external/tools/n4_rest.py <문서.docx> <정답.txt>

## 세는 갈래 — **손실 쪽만** (AGENTS.md §6.6)

0번(손실)은 센다. 1번과 **2번 이상(중복)은 세지 않는다** — 같은 자리에서
글자가 두 번 나가도 이 도구의 어느 칸에도 나타나지 않는다. 이 도구의 수로
말할 수 있는 것은 손실뿐이다.

## 결과 머리에 **읽은 제품의 묶음 해시**를 적는다 (Q-36)

결과가 어느 제품의 값인지 결과 안에 없으면, 제품이 바뀌어 같은 명령이 다른
수를 내도 아무도 모른다 — 이 도구의 결과(`N4_rest.txt`)가 `51147cb` 에서
움직였는데 그랬다. 그래서 import 한 `03_src` 를 git 의 tree 객체 규칙으로 다시
세어(`git rev-parse <커밋>:03_src` 와 같다) 둘째 줄에 적는다. 자리는 적지
않는다 — 남이 바이트로 다시 낼 수 없다 (`SUPERVISOR.md` §4-2).

지금 제품에서는 이 도구가 스스로 멈춘다(아래 `emitted_pieces` — Q-90b 뒤 문단이
`emit._paragraph` 를 지나지 않는다). 다시 내려면 그 앞 커밋의 `03_src` 를
`git archive` 로 꺼내 이 도구를 그 사본의 `05_external/tools/` 에 두고 돌린다.
"""

from __future__ import annotations

import argparse
import collections
import hashlib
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

# **Q-90b 부터 이 계측은 눈이 먼다 — 멈춘다.** 제품이 표 밖 문단과 목록
# 항목을 ℓ(`lower.paragraph`)에서 직접 내리고 `emit._paragraph` 를 지나지
# 않는다. 감싸 두면 일부만 보면서 오류를 내지 않는다. 새 자리를 가로채게
# 고치면 값을 다시 내야 하므로 고치지 않는다 (Q-90b 카드 §3-2)
try:
    from word2md import lower as _lower                     # noqa: E402
except ImportError:                                         # Q-90a 이전 제품
    _lower = None
if _lower is not None and hasattr(_lower, "paragraph"):
    raise SystemExit(
        "n4_rest 멈춤 — 표 밖 문단과 목록 항목이 `lower.paragraph` 에서 "
        "바로 내려가 `emit._paragraph` 를 지나지 않는다 (Q-90b). 문단별 "
        "조각을 그 입구에서 받는 이 도구(`emitted_pieces`)는 그 문단의 "
        "조각을 못 받는다")

import n1_census as N1                                      # noqa: E402
import n2_truth as N2                                       # noqa: E402
import t1_lost as T1                                        # noqa: E402

_SPACE = re.compile(r"\s+")


def squash(text):
    return _SPACE.sub("", (text or "").replace(" ", " "))



_EMPH = re.compile(r"\*\*|[*`_]")


def bare_out(text):
    """출력에서 **강조 표시를 뗀** 공백 없는 글자.

    `**` 는 꼬리의 **안쪽**에도 들어온다. 조각을 24 → 16 → 10 자로 줄여도
    `the**lesserduty**` 처럼 네 글자 뒤에 끼어들면 못 찾는다 — 실측으로
    겪었다(`body[676].r1c0[1]`). 조각을 더 줄이면 거짓 양성이 늘어나므로
    **출력 쪽에서 표시를 떼는** 편이 맞다.

    `-` · `|` · `<br>` 은 **남긴다** — 표지와 경계라서 번호 판정에 쓴다.
    """
    return _EMPH.sub("", squash(text))


def run(docx, truth):
    doc = parse.parse(docx)
    labels = _pipeline.run(doc)
    result = materialize.apply(labels.refined, labels.tables,
                               _walk.tables(doc), pages=labels.pages1)
    looked, pieces = emitted_pieces(doc, labels, result)
    md = emit.render(doc, labels, result).markdown
    flat = bare_out(md)
    styles = N1.styles_of(docx)

    text, enc = N2.decode(truth)
    word_by_tail = {}
    for line in text.split("\n"):
        if not line.strip():
            continue
        head, tail = N2.split_number(line)
        word_by_tail.setdefault(tail, (head, line))
    # N-2 의 줄 단위 분류를 함께 싣는다 — 32.1% 가 어디로 갔는지 본다
    ours_by_tail = {}
    for line in md.split("\n"):
        if not line.strip():
            continue
        head, tail2 = N2.split_ours(line)
        ours_by_tail.setdefault(tail2, head)

    # `DN` 라벨 — `unknown_fmt` 는 여기서만 알 수 있다
    marks = {one.path: one for one in labels.numbers}

    out = []
    for site in _walk.paragraphs(doc):
        num = site.para.numbering
        chain = N1.style_num(getattr(site.para.style, "ident", ""), styles)
        if num is None and chain is None:
            continue
        tail = N2.norm(site.text)
        if not tail:
            continue
        got = word_by_tail.get(tail)
        if got is None:
            continue
        word_head = got[0]
        if not word_head:
            continue

        mark = marks.get(site.path)
        label = (mark.text or "") if mark is not None else ""
        fmt = getattr(mark, "fmt", "") or (num.fmt if num is not None else "")
        unknown = bool(getattr(mark, "unknown_fmt", False))
        spots = ahead(flat, bare_out(tail))
        shown = any(_numbered(one, label) for one in spots)
        front = spots[0] if spots else ""
        if shown:
            why = "(ㄱ) 라벨·출력 둘 다 있다"
        elif unknown:
            why = "(ㄷ) unknown_fmt"
        elif fmt in N2_WAITING:
            why = "(ㄴ) 오라클 대기 꼴"
        elif label:
            why = "(ㄹ) 라벨은 있는데 Emit 이 안 냈다"
        else:
            why = "(ㅁ) 라벨이 아예 없다"
        side = []
        if unknown:
            side.append("unknown_fmt")
        if fmt in N2_WAITING:
            side.append("오라클 대기 " + fmt)
        if site.path not in looked:
            side.append("Emit 미열람")
        if site.in_table:
            side.append("표 칸")
        if bare_out(tail) not in flat:
            side.append("꼬리가 출력에 글자로도 없다")
        was = N2.classify(word_head, ours_by_tail.get(tail, ""))
        out.append((why, site.path, word_head, label, fmt or "(없음)",
                    ",".join(side), front[:44], was))
    return dict(rows=out, enc=enc, docx=docx, truth=truth)


# 번호가 올 수 있는 앞자리의 너비. 표기(`-` · `**` · `#` · `[^N]` ·
# `<br>` · `|`)가 몇 자 끼어들어도 번호가 이 안에 든다
AHEAD = 14


# 번호가 아닌 **글자 꾸밈**. 앞자리 끝에서 벗기고 남은 끝을 본다.
# **`<br>` 과 `|` 는 넣지 않는다** — 그 둘은 문단·칸의 **경계**이고
# 번호는 경계 **뒤**에 와야 한다. 벗기면 앞 문단의 마지막 글자가
# 번호로 오인된다 (하이픈으로 끝나는 문단이 그렇다)
# `bare_out` 이 강조를 이미 뗐으므로 여기서는 **구조 표시만** 벗긴다.
# `<br>` 과 `|` 는 넣지 않는다 — 문단·칸의 **경계**이고 번호는 경계
# 뒤에 와야 한다
DECOR = (">", "#")


def ahead(flat, tail):
    """공백 없는 출력 `flat` 에서 `tail` **모든 자리**의 앞 글자 목록.

    못 찾으면 `[]`. 조각을 줄여 가며 찾는다 — `**` 가 꼬리 안쪽에
    끼어들면 긴 조각이 안 맞는다. 자리가 여럿인 까닭은 목차가 같은
    글자를 한 번 더 내기 때문이다 — **하나라도** 번호를 달고 있으면
    출력에 닿은 것으로 본다.
    """
    for span in (24, 16, 10):
        frag = tail[:span]
        if len(frag) < span:
            continue
        spots = []
        at = flat.find(frag)
        while at >= 0:
            spots.append(flat[max(0, at - AHEAD):at])
            at = flat.find(frag, at + 1)
        if spots:
            return spots
    return []


def _numbered(front, label):
    """앞자리 끝에 번호가 붙어 있는가. 표기를 끝에서부터 벗긴다."""
    body = front
    while True:
        for one in DECOR:
            if body.endswith(one):
                body = body[:-len(one)]
                break
        else:
            break
    if label and body.endswith(squash(label)):
        return True
    return body.endswith(N2._OUR_BULLET)


def emitted_pieces(doc, labels, result):
    """`(들여다본 경로, {경로: 그 문단이 낸 글자})`.

    `t1_lost.visited` 와 같은 계측인데 **반환값까지 받는다** — 표기가
    섞인 출력 전체가 아니라 **문단 하나의 조각**이라서 앞머리를 볼 수
    있다. 표 칸은 `_cell_text` 가 `<br>` 로 이으므로 문단별로 가른다.
    """
    seen, pieces = set(), {}
    cell_text, paragraph = emit._cell_text, emit._paragraph

    def spy_cell(paths, pen):
        seen.update(paths)
        got = cell_text(paths, pen)
        parts = got.split("<br>")
        if len(parts) == len(paths):
            for one, part in zip(paths, parts):
                pieces.setdefault(one, part)
        else:
            for one in paths:
                pieces.setdefault(one, got)
        return got

    def spy_para(node, pen, *a, **k):
        got = paragraph(node, pen, *a, **k)
        path = getattr(node, "path", "")
        if path:
            seen.add(path)
            pieces.setdefault(path, "\n".join(got) if isinstance(got, list)
                              else str(got))
        return got

    emit._cell_text, emit._paragraph = spy_cell, spy_para
    try:
        emit.render(doc, labels, result)
    finally:
        emit._cell_text, emit._paragraph = cell_text, paragraph
    return seen, pieces


# Word 정답을 받지 못한 꼴 (D-77). **낱말을 적는다** — 제품 상수에서
# 유도하면 상수가 바뀔 때 갈래도 같이 움직여 변이를 못 잡는다 (§6.5)
N2_WAITING = frozenset(("ganada", "chosung", "decimalEnclosedCircle"))

ORDER = ("(ㄱ) 라벨·출력 둘 다 있다", "(ㄴ) 오라클 대기 꼴",
         "(ㄷ) unknown_fmt", "(ㄹ) 라벨은 있는데 Emit 이 안 냈다",
         "(ㅁ) 라벨이 아예 없다")


def tree_hash(path: str) -> str:
    """디렉터리의 git tree 객체 해시 — `git rev-parse <커밋>:<경로>` 와 같다.

    `q135_cases.py` 의 것과 같다. `__pycache__` 는 import 가 만드는 것이라
    뺀다.
    """
    entries = []
    for name in os.listdir(path):
        if name == "__pycache__":
            continue
        full = os.path.join(path, name)
        if os.path.isdir(full):
            entries.append((name + "/", b"40000", name,
                            bytes.fromhex(tree_hash(full))))
            continue
        with open(full, "rb") as handle:
            data = handle.read()
        mode = b"100755" if os.stat(full).st_mode & 0o100 else b"100644"
        entries.append((name, mode, name,
                        hashlib.sha1(b"blob %d\0" % len(data) + data).digest()))
    entries.sort(key=lambda entry: entry[0].encode("utf-8"))
    body = b"".join(mode + b" " + name.encode("utf-8") + b"\0" + digest
                    for _, mode, name, digest in entries)
    return hashlib.sha1(b"tree %d\0" % len(body) + body).hexdigest()


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("docx")
    ap.add_argument("truth")
    ap.add_argument("--examples", type=int, default=3)
    args = ap.parse_args(argv)

    got = run(args.docx, args.truth)
    rows = got["rows"]
    print("# N-4 · 남은 \"전체 손실\" 을 원인별로")
    # 읽은 제품 — 이 결과가 어느 `03_src` 의 값인가 (Q-36)
    print("제품 `03_src` 묶음 해시 `%s`"
          % tree_hash(os.path.dirname(os.path.dirname(
              os.path.abspath(emit.__file__)))))
    print()
    print("문서 `%s`" % got["docx"])
    print("정답 `%s` (인코딩 **%s**)" % (got["truth"], got["enc"]))
    print()
    print("Word 가 번호를 낸 문단 **%d개**를 원인별로 가른다 — "
          "`N2_truth.txt` 의 분류를 줄 단위가 아니라" % len(rows))
    print("**`DN` 라벨과 Emit 조각** 두 곳에서 다시 본다.")
    print()
    print("%-20s %7s %8s" % ("원인", "문단", "비율"))
    count = collections.Counter(one[0] for one in rows)
    total = len(rows) or 1
    for key in ORDER:
        if not count.get(key):
            continue
        print("%-20s %7d %7.1f%%"
              % (key, count[key], 100.0 * count[key] / total))
    print()
    print("## 원인 × 자리")
    print()
    print("%-34s %8s %8s" % ("원인", "본문", "표 칸"))
    for key in ORDER:
        part = [one for one in rows if one[0] == key]
        if not part:
            continue
        cell = sum(1 for one in part if "표 칸" in one[5])
        print("%-34s %8d %8d" % (key, len(part) - cell, cell))
    print()
    print("## N-2 의 줄 단위 분류 × 이 측정의 원인")
    print()
    cross = collections.Counter((one[7], one[0]) for one in rows)
    was_keys = [one for one in N2.ORDER
                if any(k[0] == one for k in cross)]
    print("%-14s %s" % ("N-2 분류",
                        " ".join("%12s" % one.split()[0] for one in ORDER)))
    for was in was_keys:
        print("%-14s %s"
              % (was, " ".join("%12d" % cross[(was, one)] for one in ORDER)))
    print()
    empty = [one for one in ORDER if not count.get(one)]
    if empty:
        print("**0 건인 갈래** — %s. 분모는 %d개다 (D-79)."
              % (" · ".join(empty), len(rows)))
        print()
    print("## 원인마다 예시 %d개" % args.examples)
    print()
    for key in ORDER:
        part = [one for one in rows if one[0] == key]
        if not part:
            continue
        print("### %s — %d개" % (key, len(part)))
        print()
        for row in part[:args.examples]:
            _why, path, head, label, fmt, side, front = row[:7]
            print("   %-18s Word=%-6r 라벨=%-6r numFmt=%-10s %s"
                  % (path, head, label, fmt, side or "—"))
            print("      출력 %r" % front)
        print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
