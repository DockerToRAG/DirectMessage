# -*- coding: utf-8 -*-
"""Q-77 · 오라클이 **본문 목록 자리**를 몇 덮는가 — 세 오라클을 따로 센다.

## 무엇을 묻는가

회의 문제 ① 의 남은 절반은 본문 목록(`1)` `2)` · `가나다` · `①`)이다.
`DECISIONS.md` 가 적은 오라클 넷 가운데 **어느 것이 그 자리를 덮는가**를
자리 수로 센다. "목차는 제목만 담는다" 같은 **말로 결론을 내지 않는다** —
교집합을 센 수로 낸다.

| | 오라클 | 이 도구의 모드 |
|---|---|---|
| ① | Word "일반 텍스트" 평문 정답 | `--plain <docx> <txt>` |
| ② | pandoc `.native` | `--native <docx> <native>` |
| ③ | `TOC` 결과 캐시 | `--toc --paths <목록>` |
| ④ | 작성자 상호참조 | **없다** — 아래를 읽어라 |

**④ 는 이 도구가 재지 않는다.** 작성자가 본문에 적은 `note 2.1` 꼴은
**어느 문단을 가리키는지 글자만으로 정할 수 없다** — 제목 번호는 그 글자가
절 번호와 같은 꼴이라 맞출 수 있었지만, 본문 목록의 `3)` 은 문서 안에서
되풀이되는 글자여서 자리를 특정하는 규칙이 없다. 그래서 **재지 않았다** 로
적고 추측으로 채우지 않는다.

## ① 평문 — **꼬리로 맞춘다** (`n2_truth` · `q58_oracle` 과 같은 방법)

번호를 뗀 꼬리 글자로 정답 줄을 찾고, 그 앞에 남은 것이 Word 의 번호
글자다. **출력 글자를 다시 파싱하지 않는다** — 꼬리는 원문 `w:t` 에서
가져온다.

세 갈래를 **모두** 센다 (AGENTS.md §6.6) — 꼬리가 정답에 나타난 횟수가
`0번`(정답에 그 문단이 없다) · `1번` · `2번 이상`(목차가 같은 글자를 한 번
더 적는다)이다. **한 갈래가 0 이어도 칸을 비우지 않는다.**

인코딩은 `n2_truth.decode` 가 고른 차례와 같게 둔다 — 맥 Word 의 "일반
텍스트" 기본값이 Mac Roman + CR 이다. **그 모듈을 import 하지 않는다**:
그 모듈이 `sys.path` 앞에 작업 트리의 `03_src` 를 넣어 제품을 끌고 온다.
대신 고른 인코딩 이름을 함께 찍어 `q58_oracle` 의 값과 견줄 수 있게 둔다.

## ② pandoc `.native` — 몇 **항목**을 못 박는가

`OrderedList (start, Style, Delim)` 은 그 목록의 **시작 수와 꼴**을 못
박는다. 항목이 n 개면 `start … start+n-1` 이 정답이다. 그래서 덮는 자리는
`.native` 의 **`OrderedList` 항목 수**다. 괄호를 세어 항목을 가른다 —
글자 안의 대괄호는 따옴표를 따라가며 건너뛴다.

## ③ `TOC` 결과 캐시 — **교집합을 센다**

캐시 항목(`w:hyperlink/@w:anchor` 가 `_Toc…`)이 가리키는 **본문 문단**을
찾고 그 문단이 번호 자리인지, 제목 번호인지 본문 목록인지 센다. 책갈피가
앞 문단에서 열렸을 수 있으므로 **±1 문단 창**도 함께 센다 — 넓게 재도
0 이면 그 0 은 창 폭의 몫이 아니다.

**`q65_cache.py` 를 import 하지 않는다.** 그 도구는 Q-76 이 고치는
중이고(F-59), 캐시 항목을 번호/제목/쪽으로 **가르는** 일은 이 도구가 묻는
것이 아니다. 여기서 묻는 것은 "캐시가 **어느 문단**을 가리키는가" 뿐이다.
그러므로 이 도구가 내는 캐시 항목 집합은 `q65_cache` 의 **판정 분모를
포함한다** — 넓은 집합에서 교집합이 0 이면 좁은 집합에서도 0 이다.
**수는 여기 적지 않는다**: 주석은 측정보다 오래 남고 같이 갱신되지 않는다.
분모의 값과 기준 커밋은 `05_external/results/Q77_bodylist.md` 가 가진다.

**이 도구의 캐시 셈에도 F-59 의 눈이 있다** — `w:hyperlink` 를 신호로
쓰므로 링크를 만들지 않는 목차(`\\h` 없는 `TOC`)의 항목을 0 개로 읽는다.
그래서 그 눈과 **무관한 상한**(`_Toc` 책갈피가 박힌 문단)을 같은 표에
함께 찍는다.

    python3 -I 05_external/tools/q77_oracle.py --plain <docx> <txt>
    python3 -I 05_external/tools/q77_oracle.py --native <docx> <native>
    python3 -I 05_external/tools/q77_oracle.py --toc --paths <목록 파일>

끝값은 언제나 0 이다 — **측정 도구이고 판정하지 않는다.**
"""

from __future__ import annotations

import argparse
import collections
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import q77_shape as Q77                                     # noqa: E402

# 출력 횟수의 세 갈래. **이 차례로 찍는다** (AGENTS.md §6.6)
AXES = ("0번(정답에 없다)", "1번", "2번 이상")

# `OrderedList (start, Style, Delim)`. 촘촘한 꼴과 예쁜 꼴을 둘 다 받는다
_OL = re.compile(r"OrderedList\s*\(\s*(\d+)\s*,\s*(\w+)\s*,\s*(\w+)\s*\)")


def decode(path):
    """맥 Word 의 "일반 텍스트" 기본값이 Mac Roman + CR 이다.

    차례는 `n2_truth.decode` 와 **같게 둔다.** 고른 이름을 돌려주므로
    그 도구의 값과 견줄 수 있다.
    """
    with io.open(path, "rb") as handle:
        data = handle.read()
    for enc in ("utf-8-sig", "utf-16", "cp949", "mac-roman", "latin-1"):
        try:
            text = data.decode(enc)
        except (UnicodeDecodeError, UnicodeError):
            continue
        return text.replace("\r\n", "\n").replace("\r", "\n"), enc
    return data.decode("latin-1", "replace"), "latin-1(강제)"


def _axis(count):
    return AXES[0] if count == 0 else (AXES[1] if count == 1 else AXES[2])


def plain(out, docx, truth):
    """① Word 평문 정답이 자리를 몇 덮는가."""
    one = Q77.read(docx)
    data, encoding = decode(truth)
    lines = [Q77.flat(x) for x in re.split(r"[\r\n]+", data)]
    lines = [x for x in lines if x]

    rows = []
    for site in one.seats:
        tail = site.text
        if not tail:
            rows.append((site, 0, ()))
            continue
        heads = tuple(line[:-len(tail)].strip() for line in lines
                      if line.endswith(tail) and line != tail)
        same = tuple(line for line in lines if line == tail)
        rows.append((site, len(heads) + len(same), heads))

    out.append("")
    out.append("## ① Word 평문 정답 — `%s`" % os.path.basename(docx))
    out.append("")
    out.append("| | 값 |")
    out.append("|---|---|")
    out.append("| 정답 | `%s` |" % os.path.basename(truth))
    out.append("| 정답 인코딩 | %s |" % encoding)
    out.append("| 정답 줄 (빈 줄 뺀 것) | %d |" % len(lines))
    out.append("| 주 부분 문단 | %d |" % one.paras)
    out.append("| 번호 자리 | %d |" % len(one.seats))
    out.append("| 제목 번호 자리 | %d |"
               % sum(1 for s in one.seats if s.heading))
    out.append("| **본문 목록 자리** | %d |"
               % sum(1 for s in one.seats if not s.heading))

    out.append("")
    out.append("꼬리가 정답에 나타난 횟수 — 세 갈래 (§6.6). **0 인 칸도 "
               "비우지 않는다**")
    out.append("")
    out.append("| 자리 갈래 | 분모 | %s | %s | %s |" % AXES)
    out.append("|---|---:|---:|---:|---:|")
    for name, pick in (("제목 번호", lambda s: s.heading),
                       ("**본문 목록**", lambda s: not s.heading)):
        mine = [r for r in rows if pick(r[0])]
        seat = collections.Counter(_axis(r[1]) for r in mine)
        out.append("| %s | %d | %d | %d | %d |"
                   % (name, len(mine), seat.get(AXES[0], 0),
                      seat.get(AXES[1], 0), seat.get(AXES[2], 0)))

    out.append("")
    out.append("번호 글자가 같은가 — 꼴마다")
    out.append("")
    out.append("| 자리 갈래 | 꼴 | 분모 | 덮는 자리(1번 이상) | 일치 | 다름 |")
    out.append("|---|---|---:|---:|---:|---:|")
    for name, pick in (("제목 번호", lambda s: s.heading),
                       ("**본문 목록**", lambda s: not s.heading)):
        for form in Q77.SHAPES:
            mine = [r for r in rows if pick(r[0]) and r[0].shape == form]
            if not mine and form != "그 밖":
                out.append("| %s | %s | 0 | 0 | 0 | 0 |" % (name, form))
                continue
            cover = [r for r in mine if r[1] >= 1]
            # Word 쪽 번호 글자는 꼬리 앞에 남은 것이다. 우리 쪽 번호는
            # 여기서 만들지 않는다 — 이 도구는 **덮는가**를 센다
            out.append("| %s | %s | %d | %d | 재지 않았다 | 재지 않았다 |"
                       % (name, form, len(mine), len(cover)))

    out.append("")
    out.append("정답이 덮은 자리 전수 — Word 가 적은 번호 글자")
    out.append("")
    out.append("| 문단 # | 자리 갈래 | 꼴 | `lvlText` | Word 번호 글자 "
               "| 꼬리 |")
    out.append("|---:|---|---|---|---|---|")
    for site, count, heads in rows:
        if count == 0:
            continue
        out.append("| %d | %s | %s | `%s` | %s | %s |"
                   % (site.index,
                      "제목 번호" if site.heading else "**본문 목록**",
                      site.shape, site.lvl_text,
                      " · ".join("`%s`" % h for h in heads[:3])
                      or "(빈 값)", site.text[:44]))
    return rows


def _items(text, at):
    """`at` 뒤의 첫 대괄호 묶음에서 **깊이 1 의 항목 수**를 센다.

    글자 안의 대괄호는 따옴표를 따라가며 건너뛴다.
    """
    seat = text.find("[", at)
    if seat < 0:
        return 0
    depth = 0
    count = 0
    quoted = False
    index = seat
    while index < len(text):
        char = text[index]
        if quoted:
            if char == "\\":
                index += 2
                continue
            if char == '"':
                quoted = False
            index += 1
            continue
        if char == '"':
            quoted = True
        elif char == "[":
            depth += 1
            if depth == 2:
                count += 1
        elif char == "]":
            depth -= 1
            if depth == 0:
                break
        index += 1
    return count


def native(out, docx, path):
    """② pandoc `.native` 가 자리를 몇 덮는가."""
    one = Q77.read(docx)
    with io.open(path, encoding="utf-8") as handle:
        text = handle.read()
    lists = []
    for found in _OL.finditer(text):
        lists.append((int(found.group(1)), found.group(2), found.group(3),
                      _items(text, found.end())))
    body = [s for s in one.seats if not s.heading]
    out.append("")
    out.append("### `%s`" % os.path.basename(docx))
    out.append("")
    out.append("| | 값 |")
    out.append("|---|---:|")
    out.append("| 주 부분 문단 | %d |" % one.paras)
    out.append("| 번호 자리 | %d |" % len(one.seats))
    out.append("| 제목 번호 자리 | %d |"
               % sum(1 for s in one.seats if s.heading))
    out.append("| **본문 목록 자리** | %d |" % len(body))
    out.append("| `.native` 의 `OrderedList` | %d |" % len(lists))
    out.append("| 그 항목 합 = **덮는 자리** | %d |"
               % sum(x[3] for x in lists))
    out.append("")
    out.append("| `OrderedList` | start | Style | Delim | 항목 |")
    out.append("|---:|---:|---|---|---:|")
    for seat, (start, style, delim, count) in enumerate(lists, 1):
        out.append("| %d | %d | %s | %s | %d |"
                   % (seat, start, style, delim, count))
    out.append("")
    out.append("docx 쪽 본문 목록 자리의 꼴:")
    out.append("")
    out.append("| 꼴 | `w:numFmt` | 꾸밈 | 자리 |")
    out.append("|---|---|---|---:|")
    seat = collections.Counter((s.shape, s.num_fmt, s.deco) for s in body)
    for key in sorted(seat, key=lambda k: (-seat[k], k)):
        out.append("| %s | `%s` | %s | %d |"
                   % (key[0], key[1], key[2], seat[key]))
    if not seat:
        out.append("| (없다) | — | — | 0 |")
    return lists, body


def toc(out, paths):
    """③ `TOC` 결과 캐시가 가리키는 문단을 가른다."""
    out.append("")
    out.append("## ③ `TOC` 결과 캐시 — 캐시가 가리키는 문단")
    out.append("")
    rows = []
    broke = []
    for docx in paths:
        one = Q77.read(docx)
        if one.note:
            broke.append((docx, one.note))
            continue
        rows.append(one)

    total = 0
    on_head = 0
    on_body = 0
    on_none = 0
    on_body_window = 0
    missing = 0
    per_doc = []
    for one in rows:
        if not one.toc_anchors:
            continue
        seat_at = {}
        for site in one.seats:
            seat_at[site.index] = site
        # 책갈피 이름 → 문단 차례. **자리가 아닌 문단의 것도 든다** —
        # 좁혀 재면 교집합이 창 폭 때문에 0 이 될 수 있다
        where = {}
        for name, index in one.marks:
            where.setdefault(name, index)
        here = collections.Counter()
        for anchor in one.toc_anchors:
            total += 1
            index = where.get(anchor)
            if index is None:
                missing += 1
                here["본문에 없다"] += 1
                continue
            site = seat_at.get(index)
            if site is None:
                on_none += 1
                here["번호 자리가 아니다"] += 1
                near = [seat_at[index + d] for d in (-1, 1)
                        if index + d in seat_at]
                if any(not x.heading for x in near):
                    on_body_window += 1
                    here["±1 창에 본문 목록"] += 1
            elif site.heading:
                on_head += 1
                here["제목 번호"] += 1
            else:
                on_body += 1
                here["본문 목록"] += 1
        per_doc.append((one.docx, len(one.toc_anchors), here))

    out.append("| | 값 |")
    out.append("|---|---:|")
    out.append("| 받은 경로 | %d |" % len(paths))
    out.append("| 읽지 못함 | %d |" % len(broke))
    out.append("| 캐시 항목이 있는 문서 | %d |" % len(per_doc))
    out.append("| 캐시 항목 (= `_Toc` 앵커를 가진 `w:hyperlink`) | %d |"
               % total)
    out.append("| 가리킨 문단이 **제목 번호 자리** | %d |" % on_head)
    out.append("| 가리킨 문단이 **본문 목록 자리** | %d |" % on_body)
    out.append("| 가리킨 문단이 번호 자리가 아니다 | %d |" % on_none)
    out.append("| 그 가운데 ±1 문단 창에 본문 목록 자리가 있다 | %d |"
               % on_body_window)
    out.append("| 앵커가 본문 책갈피에 없다 (유령 항목) | %d |" % missing)

    # **F-59 의 눈을 피하는 상한**. 위의 셈은 `w:hyperlink` 를 신호로 쓰므로
    # `\\h` 없는 목차(링크를 만들지 않는 목차)의 항목을 0 개로 읽는다
    # (F-59 · Q-76 이 고친다). 그 눈과 **무관한** 상한을 함께 센다 —
    # Word 가 목차에 담을 문단에 박는 `_Toc` 책갈피다. 목차가 링크를
    # 만들지 않아도 그 책갈피는 박힌다. 이 상한에서 0 이면 위의 0 은
    # 창 폭의 몫도 F-59 의 몫도 아니다
    on_mark_head = 0
    on_mark_body = 0
    mark_docs = set()
    for one in rows:
        here = {index for name, index in one.marks
                if name.startswith("_Toc")}
        if not here:
            continue
        mark_docs.add(one.docx)
        for site in one.seats:
            if site.index not in here:
                continue
            if site.heading:
                on_mark_head += 1
            else:
                on_mark_body += 1
    out.append("")
    out.append("`w:hyperlink` 와 **무관한 상한** — `_Toc` 책갈피가 박힌 문단")
    out.append("")
    out.append("| | 값 |")
    out.append("|---|---:|")
    out.append("| `_Toc` 책갈피가 있는 문서 | %d |" % len(mark_docs))
    out.append("| 그 책갈피가 박힌 문단이 **제목 번호 자리** | %d |"
               % on_mark_head)
    out.append("| 그 책갈피가 박힌 문단이 **본문 목록 자리** | %d |"
               % on_mark_body)
    out.append("")
    out.append("그 상한을 **문서마다** — 캐시 항목이 0 으로 읽히는 문서도 "
               "여기에는 있다")
    out.append("")
    out.append("| 문서 | `_Toc` 책갈피가 박힌 문단 | 제목 번호 "
               "| **본문 목록** | 캐시 항목 |")
    out.append("|---|---:|---:|---:|---:|")
    for one in rows:
        here = {index for name, index in one.marks
                if name.startswith("_Toc")}
        if not here:
            continue
        head = sum(1 for s in one.seats
                   if s.index in here and s.heading)
        bodyn = sum(1 for s in one.seats
                    if s.index in here and not s.heading)
        out.append("| `%s` | %d | %d | %d | %d |"
                   % (os.path.basename(one.docx), len(here), head, bodyn,
                      len(one.toc_anchors)))
    out.append("")
    out.append("문서마다 — 캐시 항목:")
    out.append("")
    out.append("| 문서 | 캐시 항목 | 제목 번호 | **본문 목록** "
               "| 번호 자리 아님 | ±1 창에 본문 목록 | 본문에 없다 |")
    out.append("|---|---:|---:|---:|---:|---:|---:|")
    for docx, count, here in sorted(per_doc, key=lambda x: -x[1]):
        out.append("| `%s` | %d | %d | %d | %d | %d | %d |"
                   % (os.path.basename(docx), count,
                      here.get("제목 번호", 0), here.get("본문 목록", 0),
                      here.get("번호 자리가 아니다", 0),
                      here.get("±1 창에 본문 목록", 0),
                      here.get("본문에 없다", 0)))
    for docx, why in broke:
        out.append("")
        out.append("- 읽지 못함: `%s` — %s" % (docx, why))
    return total, on_body


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--plain", nargs=2, action="append", default=[],
                    metavar=("DOCX", "TXT"))
    ap.add_argument("--native", nargs=2, action="append", default=[],
                    metavar=("DOCX", "NATIVE"))
    ap.add_argument("--toc", action="store_true")
    ap.add_argument("--paths")
    args = ap.parse_args(argv)

    out = ["# Q-77 · 오라클이 본문 목록 자리를 몇 덮는가"]
    for docx, truth in args.plain:
        plain(out, docx, truth)
    if args.native:
        out.append("")
        out.append("## ② pandoc `.native`")
        for docx, path in args.native:
            native(out, docx, path)
    if args.toc:
        paths = []
        if args.paths:
            with io.open(args.paths, encoding="utf-8") as handle:
                paths += [x.rstrip("\n") for x in handle if x.strip()]
        toc(out, paths)
    sys.stdout.write("\n".join(out) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
