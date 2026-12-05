# -*- coding: utf-8 -*-
"""Q-22 · 자동 번호 손실의 **잔여분**을 원인별로 — **오라클 없이** 센다.

## 왜 오라클 없이 세는가

A5(`N4_rest.txt`)의 "번호 손실 0" 은 **`pc_productivity_vol3` 한 문서**의
값이다. 그 문서에만 Word 가 저장한 평문 정답(`.txt`)이 있다. 다른 경로에는
없으므로 **"번호가 맞는가" 를 물을 수 없다.** 대신 오라클 없이 셀 수 있는
넷만 센다 (Q-22 카드 §1).

    (가) 라벨이 비었는가        `DN` 이 라벨을 만들었는데 `text` 가 빈 것
    (나) `unknown_fmt` 인가     D-77 이 모르는 `numFmt`
    (다) 라벨은 있는데 출력 앞자리에 없는가
    (라) 오라클 대기 꼴인가     Word 정답을 못 받은 `numFmt`

(다)가 **가장 센 물음**이다 — "제품이 스스로 만든 라벨을 제품이 내지
않았다" 는 오라클이 필요 없는 **모순**이기 때문이다.

## 비교 코드를 새로 쓰지 않는다

`n4_rest.py` 의 비교는 거짓 양성을 **네 번** 낸 뒤 고쳐진 것이고 원인이
전부 같았다 — **출력이 글자 사이에 무언가를 끼워 넣는다**(`<br>` · 링크 ·
`[^N]` · `**`). 그래서 이 도구는 `n4_rest` 의 `bare_out`(강조 표시를 떼고
본다) · `ahead`(앞자리 14글자) · `_numbered`(표기를 끝에서 벗긴다) ·
`emitted_pieces`(Emit 열람 계측) · `N2_WAITING` 을 **그대로 가져다 쓴다.**
`n4_rest` 가 요구하는 정답 `.txt` 의존은 그 모듈의 `run()` 에만 있으므로
`run()` 을 쓰지 않는다 — 분모를 **Word 가 번호를 낸 문단**에서 **`DN` 이
라벨을 만든 문단**으로 바꾸면 오라클이 빠진다.

## 측정 불가를 **손실로 세지 않는다**

`ahead` 는 꼬리 조각이 **10자 이상**일 때만 자리를 찾는다. 그보다 짧은
문단과, 출력에 아예 없는 문단(머리말·꼬리말은 정책상 버린다)은 **(다)를
물을 수 없는 자리**다. 그 둘을 `missing` 과 섞으면 손실이 부푼다 —
갈래를 따로 두고 수를 적는다.

같은 이유로 **라벨에 강조 글자(`*` · `` ` `` · `_`)가 든 것**도 가른다.
`bare_out` 이 출력에서 그 글자를 떼므로 `_numbered` 의 `endswith` 가
라벨 쪽에서는 떼지 않아 어긋난다 — 비교가 성립하지 않는 자리다.

## `--dump` — 한 갈래의 **모든 줄을 그대로** 낸다

갈래의 수만 보면 거짓 양성을 가릴 수 없다. `--dump` 는 그 갈래의 줄마다
**출력 앞자리를 자리마다** 찍고, 라벨 글자가 그 창 **안에 있는가**를
함께 적는다. 창 안에 있는데 끝에 없으면 **라벨과 꼬리 사이에 무언가가
끼어든 것**이다 — 그 판별을 사람이 글자로 확인할 수 있게 한다.

    python3 -I 05_external/tools/q22_numloss.py --paths <목록> \
        [--examples 3] [--fail-list <파일>]
    python3 -I 05_external/tools/q22_numloss.py <문서...>
    python3 -I 05_external/tools/q22_numloss.py --paths <목록> --dump 1

끝값은 언제나 0 이다 — **측정 도구이고 판정하지 않는다.**

## 세는 갈래 — **손실 쪽만** (AGENTS.md §6.6)

0번(손실)은 센다. 1번과 **2번 이상(중복)은 세지 않는다** — 같은 자리에서
글자가 두 번 나가도 이 도구의 어느 칸에도 나타나지 않는다. 이 도구의 수로
말할 수 있는 것은 손실뿐이다.
"""

from __future__ import annotations

import argparse
import collections
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))
sys.path.insert(0, HERE)

from word2md import emit, materialize, parse                # noqa: E402
from word2md.dla import numbers as _numbers                 # noqa: E402
from word2md.dla import pipeline as _pipeline               # noqa: E402
from word2md.dla import walk as _walk                       # noqa: E402

import n2_truth as N2                                       # noqa: E402
import n4_rest as N4                                        # noqa: E402

# 출력으로 나가는 파트. 머리말·꼬리말은 정책상 버린다 (`q04_cause.py`)
EMITTED = ("body", "cell", "footnotes")

# 라벨을 만들지 못한 까닭. `numbers.label` 의 `continue` 네 자리와 짝이다
NO_LABEL = ("번호 끔(numId 0·빈 값)", "정의 없음(numId)", "수준 없음(ilvl)")

# 라벨이 있는 문단의 갈래. **이 차례로 찍는다**
STATE = ("(가) 라벨 글자가 비었다",
         "(다) 꼬리는 출력에 있는데 앞자리에 라벨이 없다",
         "출력 앞자리에 라벨이 있다",
         "측정 불가 — 꼬리가 10자 미만",
         "측정 불가 — 꼬리가 출력에 없다",
         "측정 불가 — 라벨에 강조 글자가 있다")

EMPTY = STATE[0]
MISSING = STATE[1]
SHOWN = STATE[2]
SHORT = STATE[3]
ABSENT = STATE[4]
UNCOMPARABLE = STATE[5]

# `bare_out` 이 출력에서 떼는 글자. 라벨에 이것이 들면 비교가 어긋난다.
# **글자를 적는다** — 제품이나 `n4_rest` 의 정규식에서 끌어오면 그쪽이
# 바뀔 때 갈래도 같이 움직여 변이를 못 잡는다 (AGENTS §6.5)
STRIPPED = ("*", "`", "_")

# `ahead` 가 자리를 찾는 가장 짧은 조각 (`n4_rest.ahead` 의 마지막 span).
# 같은 이유로 **숫자를 적는다**
MIN_FRAG = 10

# **둘째 신호.** `n4_rest._numbered` 는 앞자리 끝에서 `>` 와 `#` 만
# 벗긴다. 실측해 보니 출력이 라벨 **바로 뒤에** 링크의 `[` 와 글자
# 이스케이프 `\` 를 끼워 넣는다 — `- [제목](주소)` · `(a) \1.` 이 그
# 꼴이다. 그 둘을 더 벗겼을 때 라벨이 드러나는 수를 **따로** 센다.
# 첫째 신호(`n4_rest` 의 값)를 바꾸지 않고 **나란히** 둔다 (`TOOLS.md`
# 동결 규약 3).
DECOR_MORE = ("[", "\\")


def _numbered_more(front, label):
    """`_numbered` 에 `[` 와 `\\` 를 더 벗긴 판정. **둘째 신호**다."""
    body = front
    while True:
        for one in N4.DECOR + DECOR_MORE:
            if body.endswith(one):
                body = body[:-len(one)]
                break
        else:
            break
    if label and body.endswith(N4.squash(label)):
        return True
    # 우리가 내는 글머리표. **글자로 적는다** (AGENTS §6.5)
    return body.endswith("-")


def _origin(site) -> str:
    """문단의 자리 — 본문 · 표 칸 · 글상자 · 파트 이름."""
    if getattr(site.para, "origin", "") == "textbox":
        return "글상자"
    if site.container not in ("body", "cell"):
        return site.container
    return "표 칸" if site.in_table else "본문"


def measure(src: str) -> dict:
    """문서 하나. 문단마다 `(갈래, 곁가지…)` 를 낸다."""
    doc = parse.parse(src)
    labels = _pipeline.run(doc)
    result = materialize.apply(labels.refined, labels.tables,
                               _walk.tables(doc), pages=labels.pages1)
    looked, _pieces = N4.emitted_pieces(doc, labels, result)
    md = emit.render(doc, labels, result).markdown
    flat = N4.bare_out(md)
    # 증거용 — 출력 **줄 그대로**. 갈래를 가르는 데 쓰지 않는다
    lines = tuple((N4.bare_out(one), one) for one in md.split("\n")
                  if one.strip())

    marks = {one.path: one for one in labels.numbers}
    kinds = {one.path: (one.kind, one.detail) for one in labels.blocks}
    defs = {one.num_id: one for one in doc.numbering_defs}

    rows, nolabel = [], []
    for site in _walk.paragraphs(doc) + _walk.parts(doc):
        got = _numbers.effective(site.para)
        if got is None:
            continue
        num_id, ilvl, source = got
        spot = _origin(site)
        mark = marks.get(site.path)
        if mark is None:
            # `numbers.label` 이 건너뛴 까닭을 **같은 재료로** 되짚는다
            one = defs.get(num_id)
            if num_id in ("", "0"):
                why = NO_LABEL[0]
            elif one is None:
                why = NO_LABEL[1]
            else:
                why = NO_LABEL[2]
            nolabel.append((why, site.path, num_id, ilvl, source, spot))
            continue

        kind = kinds.get(site.path, ("(라벨 없음)", ""))
        tail = N2.norm(site.text)
        bare = N4.bare_out(tail)
        spots = ()
        if not mark.text:
            state, front = EMPTY, ""
        elif any(one in mark.text for one in STRIPPED):
            state, front = UNCOMPARABLE, ""
        else:
            spots = tuple(N4.ahead(flat, bare))
            if spots:
                hit = any(N4._numbered(one, mark.text) for one in spots)
                state = SHOWN if hit else MISSING
                front = spots[0]
            elif len(bare) < MIN_FRAG:
                state, front = SHORT, ""
            else:
                state, front = ABSENT, ""
        # 라벨 글자가 앞자리 창 **안에** 있는가. 끝에 없는데 창 안에
        # 있으면 라벨과 꼬리 사이에 무언가가 끼어든 것이다
        inside = any(N4.squash(mark.text) in one for one in spots)
        relaxed = any(_numbered_more(one, mark.text) for one in spots)
        raw = ()
        if state in (MISSING, ABSENT) and len(bare) >= MIN_FRAG:
            raw = tuple(one for flat_line, one in lines
                        if bare[:MIN_FRAG] in flat_line)[:2]
        rows.append(dict(state=state, path=site.path, spot=spot,
                         label=mark.text, fmt=mark.fmt or "(없음)",
                         unknown=bool(mark.unknown_fmt), num_id=num_id,
                         ilvl=ilvl, source=source, kind=kind[0],
                         detail=kind[1], looked=site.path in looked,
                         front=front[-24:], tail=bare[:24],
                         inside=inside, relaxed=relaxed,
                         spots=spots[:3], raw=raw))
    return dict(src=src, rows=rows, nolabel=nolabel)


def _tally(items, key):
    """`(건수, 문서 수)` 집계. 문서 수는 **문서마다 한 번만** 센다."""
    count = collections.Counter()
    docs = collections.defaultdict(set)
    for src, item in items:
        name = key(item)
        count[name] += 1
        docs[name].add(src)
    return count, {k: len(v) for k, v in docs.items()}


def _line(label, count, docs, total):
    print("   %-46s %6d %6d %7s"
          % (label, count, docs,
             "%.1f%%" % (100.0 * count / total) if total else "—"))


def _examples(items, pick, many):
    out = [(src, one) for src, one in items if pick(one)]
    for src, one in out[:many]:
        print("      %-26s %-30s 라벨=%-10r numFmt=%-14s %s"
              % (os.path.basename(src)[:26], one["path"][:30],
                 one["label"], one["fmt"],
                 "%s%s" % (one["spot"], "" if one["looked"]
                           else " · Emit 미열람")))
        if one["front"] or one["tail"]:
            print("         꼬리 %-26r 출력 앞자리 %r"
                  % (one["tail"], one["front"]))


def report(got, bad, files, examples):
    rows = [(one["src"], r) for one in got for r in one["rows"]]
    nolab = [(one["src"], r) for one in got for r in one["nolabel"]]
    seen = len(got)
    docs_with = len(set(src for src, _ in rows + nolab))

    print("# Q-22 · 자동 번호 손실의 잔여분 — 오라클 없이 센 것")
    print()
    print("경로 **%d개** · 읽은 것 **%d개** · 파싱 실패 **%d개**"
          % (files, seen, len(bad)))
    print()
    print("**오라클은 한 문서에만 있다.** 아래 어느 수도 \"번호가 맞다\"")
    print("거나 \"틀렸다\" 를 말하지 않는다 — 셀 수 있는 것만 센다.")
    print()

    print("## 0. 분모")
    print()
    print("   %-46s %6s %6s" % ("", "건수", "문서"))
    print("   %-46s %6d %6d"
          % ("번호 선언이 있는 문단 (`numbers.effective`)",
             len(rows) + len(nolab), docs_with))
    count, docs = _tally(nolab, lambda one: one[0])
    for key in NO_LABEL:
        print("   %-46s %6d %6d"
              % ("  `DN` 라벨 없음 — " + key, count.get(key, 0),
                 docs.get(key, 0)))
    print("   %-46s %6d %6d"
          % ("  `DN` 라벨 있음 — **이 측정의 분모**", len(rows),
             len(set(src for src, _ in rows))))
    print()
    total = len(rows)
    print("`DN` 라벨이 있는 **%d문단**을 갈래로 가른다." % total)
    print()

    print("## 1. 라벨 × 출력 — (가)와 (다)")
    print()
    print("   %-46s %6s %6s %7s" % ("갈래", "건수", "문서", "비율"))
    count, docs = _tally(rows, lambda one: one["state"])
    for key in STATE:
        _line(key, count.get(key, 0), docs.get(key, 0), total)
    print()
    empty = [key for key in STATE if not count.get(key)]
    if empty:
        print("**0 건인 갈래** — %s. 분모는 **%d문단**이다 (D-79)."
              % (" · ".join("`%s`" % one for one in empty), total))
        print()

    print("### 갈래 × 자리")
    print()
    spots = sorted(set(one["spot"] for _s, one in rows))
    print("   %-46s %s" % ("갈래", " ".join("%8s" % one[:8]
                                           for one in spots)))
    cross = collections.Counter((one["state"], one["spot"])
                                for _s, one in rows)
    for key in STATE:
        if not count.get(key):
            continue
        print("   %-46s %s"
              % (key, " ".join("%8d" % cross[(key, one)] for one in spots)))
    print()

    print("### 갈래 × 블록 라벨 (DB)")
    print()
    kinds = sorted(set(one["kind"] for _s, one in rows))
    print("   %-46s %s" % ("갈래", " ".join("%10s" % one[:10]
                                           for one in kinds)))
    cross = collections.Counter((one["state"], one["kind"])
                                for _s, one in rows)
    for key in STATE:
        if not count.get(key):
            continue
        print("   %-46s %s"
              % (key, " ".join("%10d" % cross[(key, one)] for one in kinds)))
    print()

    for key in (MISSING, EMPTY):
        print("### %s — 예시 %d개" % (key, examples))
        print()
        _examples(rows, lambda one, k=key: one["state"] == k, examples)
        print()

    print("### (다)의 `numFmt`")
    print()
    hit = [(src, one) for src, one in rows if one["state"] == MISSING]
    count2, docs2 = _tally(hit, lambda one: one["fmt"])
    for key in sorted(count2):
        print("   %-46s %6d %6d" % (key, count2[key], docs2[key]))
    print()
    print("### (다) 25줄에 **둘째 신호**를 댄다")
    print()
    print("`n4_rest._numbered` 는 앞자리 끝에서 `>` 와 `#` 만 벗긴다.")
    print("`[`(링크 여는 글자)와 `\\`(이스케이프)를 더 벗긴 것이 둘째")
    print("신호다. 첫째 신호의 값을 **바꾸지 않고 나란히** 둔다.")
    print()
    print("   %-46s %6s %6s" % ("", "건수", "문서"))
    for name, pick in (("첫째 신호에서 (다) — `n4_rest` 의 규칙",
                        lambda one: True),
                       ("  그 가운데 둘째 신호로는 라벨이 드러난다",
                        lambda one: one["relaxed"]),
                       ("  둘째 신호로도 드러나지 않는다",
                        lambda one: not one["relaxed"]),
                       ("  (참고) 라벨 글자가 앞자리 창 안에는 있다",
                        lambda one: one["inside"])):
        print("   %-46s %6d %6d"
              % (name, sum(1 for _s, one in hit if pick(one)),
                 len(set(src for src, one in hit if pick(one)))))
    print()

    print("## 2. (나) `unknown_fmt`")
    print()
    hit = [(src, one) for src, one in rows if one["unknown"]]
    print("   건수 **%d** · 문서 **%d** (분모 %d문단)"
          % (len(hit), len(set(src for src, _ in hit)), total))
    print()
    if hit:
        count2, docs2 = _tally(hit, lambda one: one["fmt"])
        print("   %-46s %6s %6s" % ("numFmt", "건수", "문서"))
        for key, num in count2.most_common():
            print("   %-46s %6d %6d" % (key, num, docs2[key]))
        print()
        _examples(rows, lambda one: one["unknown"], examples)
        print()

    print("## 3. (라) 오라클 대기 꼴")
    print()
    print("   꼴 — %s" % " · ".join("`%s`" % one
                                    for one in sorted(N4.N2_WAITING)))
    hit = [(src, one) for src, one in rows if one["fmt"] in N4.N2_WAITING]
    print("   건수 **%d** · 문서 **%d** (분모 %d문단)"
          % (len(hit), len(set(src for src, _ in hit)), total))
    print()
    if hit:
        count2, docs2 = _tally(hit, lambda one: one["fmt"])
        for key in sorted(count2):
            print("   %-46s %6d %6d" % (key, count2[key], docs2[key]))
        print()
        _examples(rows, lambda one: one["fmt"] in N4.N2_WAITING, examples)
        print()

    print("## 4. 라벨이 붙은 문단의 `numFmt` 분포")
    print()
    count2, docs2 = _tally(rows, lambda one: one["fmt"])
    print("   %-26s %6s %6s %8s %8s %8s"
          % ("numFmt", "건수", "문서", "빈 라벨", "모르는꼴", "(다)"))
    cross = collections.Counter((one["fmt"], one["state"])
                                for _s, one in rows)
    bad_fmt = collections.Counter(one["fmt"] for _s, one in rows
                                  if one["unknown"])
    for key, num in count2.most_common():
        print("   %-26s %6d %6d %8d %8d %8d"
              % (key, num, docs2[key], cross[(key, EMPTY)],
                 bad_fmt[key], cross[(key, MISSING)]))
    print()

    print("## 5. 판정 대상의 규모 — **이 과업에서 판정하지 않는다**")
    print()
    print("   %-46s %6s %6s" % ("판정이 필요한 것", "건수", "문서"))
    print("   %-46s %6d %6d"
          % ("(다) 둘째 신호로도 라벨이 드러나지 않는 자리",
             sum(1 for _s, one in rows
                 if one["state"] == MISSING and not one["relaxed"]),
             len(set(src for src, one in rows
                     if one["state"] == MISSING and not one["relaxed"]))))
    want = ((MISSING, "(다) 라벨과 출력이 어긋난 자리 — 첫째 신호"),
            (EMPTY, "(가) 빈 라벨이 옳은가"),
            (SHORT, "꼬리가 짧아 재지 못한 자리"),
            (ABSENT, "꼬리가 출력에 없는 자리"),
            (UNCOMPARABLE, "라벨에 강조 글자가 있는 자리"))
    for key, name in want:
        print("   %-46s %6d %6d"
              % (name, count.get(key, 0), docs.get(key, 0)))
    print("   %-46s %6d %6d"
          % ("(나) `unknown_fmt` 의 값이 옳은가",
             sum(1 for _s, one in rows if one["unknown"]),
             len(set(src for src, one in rows if one["unknown"]))))
    print("   %-46s %6d %6d"
          % ("(라) 오라클 대기 꼴의 값이 옳은가",
             sum(1 for _s, one in rows if one["fmt"] in N4.N2_WAITING),
             len(set(src for src, one in rows
                     if one["fmt"] in N4.N2_WAITING))))
    print()

    print("## 6. `DN` 라벨이 없는 문단의 자리")
    print()
    count2, docs2 = _tally(nolab, lambda one: (one[0], one[5]))
    print("   %-46s %6s %6s" % ("까닭 · 자리", "건수", "문서"))
    for key in sorted(count2):
        print("   %-46s %6d %6d"
              % ("%s · %s" % key, count2[key], docs2[key]))
    print()

    if bad:
        print("## 파싱 실패")
        print()
        for src, why in bad:
            print("   %-60s %s" % (src[-60:], why))
        print()


def dump(got, which):
    """갈래 하나의 **모든 줄**. 자리마다 앞자리 창을 그대로 찍는다."""
    key = STATE[which]
    rows = [(one["src"], r) for one in got for r in one["rows"]
            if r["state"] == key]
    print("# Q-22 · `%s` 전수 — %d줄" % (key, len(rows)))
    print()
    for src, one in rows:
        print("%s" % src)
        print("   %-30s 라벨=%-10r numFmt=%-14s %s%s · DB=%s/%s"
              % (one["path"][:30], one["label"], one["fmt"], one["spot"],
                 "" if one["looked"] else " · Emit 미열람",
                 one["kind"], one["detail"] or "—"))
        print("   꼬리 %r · 둘째 신호 %s"
              % (one["tail"], "드러난다" if one["relaxed"] else "안 드러난다"))
        for seat, front in enumerate(one["spots"]):
            print("   앞자리[%d] %-30r 창 안에 라벨 %s"
                  % (seat, front,
                     "있다" if N4.squash(one["label"]) in front else "없다"))
        if not one["spots"]:
            print("   앞자리 (자리를 찾지 못했다)")
        for seat, raw in enumerate(one["raw"]):
            print("   출력 줄[%d] %r" % (seat, raw[:100]))
        if not one["raw"] and one["state"] in (MISSING, ABSENT):
            print("   출력 줄 (꼬리 앞 10자를 담은 줄이 없다)")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="q22_numloss")
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--paths", dest="listing",
                    help="경로 목록 파일 (한 줄에 하나)")
    ap.add_argument("--examples", type=int, default=3)
    ap.add_argument("--dump", type=int, default=None,
                    help="갈래 하나(%s)의 모든 줄을 낸다"
                         % "·".join(str(i) for i in range(len(STATE))))
    ap.add_argument("--fail-list", dest="fails",
                    help="파싱 실패 경로를 적을 파일")
    args = ap.parse_args(argv)

    todo = list(args.paths)
    if args.listing:
        with open(args.listing, encoding="utf-8") as handle:
            todo += [one.strip() for one in handle if one.strip()]
    got, bad = [], []
    for src in todo:
        try:
            got.append(measure(src))
        except BaseException as exc:                         # noqa: BLE001
            bad.append((src, "%s: %s" % (type(exc).__name__, exc)))
    if args.dump is None:
        report(got, bad, len(todo), args.examples)
    else:
        dump(got, args.dump)
    if args.fails:
        with open(args.fails, "w", encoding="utf-8") as handle:
            for src, why in bad:
                handle.write("%s\t%s\n" % (src, why))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
