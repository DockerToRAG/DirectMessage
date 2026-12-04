# -*- coding: utf-8 -*-
"""F8-4 — 목차의 **출력 방식 A·B 의 예상 출력**. 측정 전용. 구현 아님.

    PYTHONPATH=03_src python3 05_external/tools/toc_emit_plan.py <경로...>

F8-3 이 목차 문단을 제목에서 뺐고 **글자는 그대로** 둔다. 그 글자를 어떻게
낼지가 F8-4 의 결정이다.

    A  항목을 **들여쓴 목록**으로 낸다. 깊이는 같은 목차 안에서 가장 작은
       `toc N` 을 기준으로 한 **상대 깊이**다. 항목 안 `PAGEREF` 필드의
       **결과와 그 바로 앞의 탭만** 지운다 — **선언된 범위만** 지우고
       정규식을 쓰지 않는다. `L_toc` 가 미상이면 깊이 0
    B  목차 필드 결과 구역 **전체를 내지 않는다**

## 지우는 범위를 어디서 얻는가

`ir0.FieldMark` 의 `start`·`end` 다 (F8-1 · D-65). `kind == "PAGEREF"` ·
`part == "result"` 인 조각의 범위가 **Word 가 선언한** 결과 범위다. 그
앞에 탭이 붙어 있으면 그 한 칸만 더 지운다.

## 문서를 고르는 규칙 (적어 두면 다음에 같은 문서가 뽑힌다)

    ① 스위치가 `\\o \\h \\z \\u` 인 문서 가운데 **항목이 가장 적은 것**
    ② 스위치가 `\\t \\n \\w` 인 문서
    ③ **연결 수단 없는 항목의 비율이 가장 높은** 문서 (①②를 뺀다)
"""
from __future__ import annotations

import collections
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("W2M_ROOT") or os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import ir0, parse                                  # noqa: E402
from word2md.__main__ import convert                            # noqa: E402
from word2md.dla import pipeline, tocs as _tocs, walk           # noqa: E402

LIMIT = 14          # 보여 주는 줄 수


def flat(text):
    return " ".join((text or "").split())


def region(doc, labels):
    """목차 구역의 `(사이트, 라벨)` — 문서 순서. `toc_field ∨ toc_style`."""
    sign = {item.path: item for item in labels.tocs}
    out = []
    for site in walk.paragraphs(doc):
        item = sign.get(site.path)
        if item is None or (item.field < 0 and item.style is None):
            continue
        out.append((site, item))
    return out


def item_text(site):
    """A 의 글자 — `PAGEREF` 결과와 **바로 앞의 탭 한 칸**만 지운다."""
    body = site.para.text
    cuts = [(one.start, one.end) for one in site.para.fields
            if one.kind == "PAGEREF" and one.part == "result"]
    for start, end in sorted(cuts, reverse=True):
        head = start
        if head > 0 and body[head - 1] == "\t":
            head -= 1
        body = body[:head] + body[end:]
    return flat(body)


def plan_a(rows):
    """A 의 줄. 깊이는 **같은 목차 안에서** 가장 작은 `toc N` 기준이다."""
    base = {}
    for _site, item in rows:
        if item.style is None:
            continue
        key = item.field
        base[key] = min(base.get(key, item.style), item.style)
    out = []
    for site, item in rows:
        if item.style is None:
            depth = 0
        else:
            depth = max(0, item.style - base.get(item.field, item.style))
        body = item_text(site)
        if not body:
            out.append("")
            continue
        out.append("  " * depth + "- " + body)
    return out


def now_lines(text, rows):
    """지금 출력에서 그 구역에 해당하는 **줄 범위를 그대로** 낸다.

    두 판을 거쳐 이 꼴이 됐다.

        1판  첫 줄과 마지막 줄만 찾아 범위를 잘랐다 — **못 찾은 문단이
             보이지 않았다**
        2판  문단마다 한 줄씩 찾았다 — **한 항목이 여러 줄로 나가는 경우**
             (항목 안 `w:br`) 를 "못 찾음" 으로 냈다. 실측 `5089ba70` 의
             94항목이 전부 `1.1. ` / `제목` 두 줄이다

    그래서 **범위를 그대로** 낸다 — 출력이 실제로 어떤 모양인지가 보여야
    하고, 그것이 F8-4 가 묻는 것이다. 못 찾은 문단 수는 따로 적는다.
    """
    lines = text.split("\n")
    flats = [flat(line) for line in lines]
    first = last = None
    miss = 0
    cursor = 0
    for site, _item in rows:
        body = flat(site.text)
        if not body:
            continue
        head = body[:24]
        found = None
        for index in range(cursor, len(flats)):
            if head in flats[index]:
                found = index
                break
        if found is None:
            miss += 1
            continue
        first = found if first is None else first
        last = found
        cursor = found + 1
    if first is None:
        return [], miss
    return lines[first:last + 1], miss


def pick(argv):
    """세 문서를 규칙대로 고른다."""
    seen = []
    for src in argv:
        try:
            doc = parse.parse(src)
            labels = pipeline.run(doc)
        except BaseException:                                   # noqa: BLE001
            continue
        rows = region(doc, labels)
        if not rows:
            continue
        codes = {}
        for site, item in rows:
            for mark in site.para.fields:
                if mark.kind == "TOC" and mark.opens:
                    codes[mark.ident] = mark.code
        letters = " ".join(sorted(
            _tocs._SWITCH.findall(" ".join(codes.values()))))
        none = sum(1 for site, _i in rows
                   if not [m for m in site.para.fields
                           if m.kind == "PAGEREF"]
                   and not [i for i in site.para.inlines
                            if isinstance(i, ir0.Hyperlink) and i.anchor])
        seen.append({"src": src, "doc": doc, "labels": labels, "rows": rows,
                     "letters": letters, "items": len(rows),
                     "none": none / len(rows)})
    out = []
    first = sorted((s for s in seen if s["letters"] == "h o u z"),
                   key=lambda s: (s["items"], s["src"]))
    if first:
        out.append(("스위치 `\\o \\h \\z \\u`", first[0]))
    second = [s for s in seen if s["letters"] == "n t t w"]
    if second:
        out.append(("스위치 `\\t \\n \\w`", second[0]))
    taken = {one[1]["src"] for one in out}
    third = sorted((s for s in seen if s["src"] not in taken),
                   key=lambda s: (-s["none"], s["src"]))
    if third:
        out.append(("연결 수단 없는 항목의 비율이 가장 높은 문서", third[0]))
    return out, seen


def main(argv) -> int:
    chosen, seen = pick(argv)
    print("## 고른 문서")
    for why, one in chosen:
        print("   %-42s %-34s 항목 %4d · 스위치 %s · 연결 수단 없음 %.0f%%"
              % (why, os.path.basename(one["src"])[:34], one["items"],
                 one["letters"] or "(없음)", 100 * one["none"]))
    print()
    for why, one in chosen:
        name = os.path.basename(one["src"])
        rows = one["rows"]
        text, _blobs = convert(one["src"])
        now, miss = now_lines(text, rows)
        want = plan_a(rows)
        print("## `%s` — %s" % (name[:44], why))
        print("   구역 문단 %d개 · 출력에서 자리를 못 찾은 문단 %d개"
              % (len(rows), miss))
        print()
        print("   ### 지금 (F8-3 뒤) — **모양 보기**. 범위라 사이에 본문 줄이"
              " 섞일 수 있다")
        for line in now[:LIMIT]:
            print("   | %s" % line)
        if len(now) > LIMIT:
            print("   | … %d줄 더" % (len(now) - LIMIT))
        print()
        print("   ### A — 들여쓴 목록 · `PAGEREF` 결과와 앞 탭 제거")
        for line in want[:LIMIT]:
            print("   | %s" % line)
        if len(want) > LIMIT:
            print("   | … %d줄 더" % (len(want) - LIMIT))
        print()
        print("   ### B — 내지 않는다")
        print("   | (줄 없음)")
        print()
        # **셈은 범위 보기로 하지 않는다.** 범위에 본문 줄이 섞이면 수가
        # 부풀어 오른다 (실측 `5089ba70` 에서 183,173 자로 부풀었다).
        # 구역 **문단이 담은 글자**를 분모로 쓴다 — 정확하고 견줄 수 있다
        here = sum(len(flat(site.text)) for site, _item in rows)
        there = sum(len(line) for line in want)
        print("   글자 수 (구역 문단이 담은 글자 기준) — 지금 **%d** · "
              "A **%d** (%+d) · B **0** (%+d)"
              % (here, there, there - here, -here))
        print()
    print("## 목차 **자신의 제목** 문단 (`docPartGallery` 만 있는 것)")
    print("   %-30s %-20s %s" % ("문서", "경로", "글자"))
    count = 0
    for one in seen:
        for item in one["labels"].tocs:
            if item.gallery and item.field < 0 and item.style is None:
                site = next((s for s in walk.paragraphs(one["doc"])
                             if s.path == item.path), None)
                print("   %-30s %-20s %r"
                      % (os.path.basename(one["src"])[:30], item.path[:20],
                         flat(site.text)[:40] if site else ""))
                count += 1
    print("   **%d개**. 구역 밖이므로 A·B **어느 쪽에서도 바뀌지 않는다**"
          % count)
    print()
    print("## A 로 **쪽 번호가 지워지는 항목** (선언된 범위만 지운다)")
    cut = keep = 0
    rows_keep = []
    for one in seen:
        for site, _item in one["rows"]:
            page = [m for m in site.para.fields if m.kind == "PAGEREF"
                    and m.part == "result"]
            if page:
                cut += 1
            else:
                keep += 1
                if len(rows_keep) < 6 and flat(site.text):
                    rows_keep.append((os.path.basename(one["src"])[:26],
                                      site.path, flat(site.text)[:44]))
    print("   `PAGEREF` 결과가 있어 **지워진다** %d · 없어 **남는다** %d"
          % (cut, keep))
    print("   남는 항목의 예시 — 쪽 번호가 평문이면 A 가 지우지 못한다")
    for one in rows_keep:
        print("   %-26s %-20s %r" % (one[0], one[1][:20], one[2]))
    print()
    print("## 항목 **안의 줄바꿈** (`w:br`) — A 가 다뤄야 하는 자리")
    brk = docs_brk = 0
    rows_brk = []
    for one in seen:
        here = 0
        for site, _item in one["rows"]:
            if any(isinstance(i, ir0.Break) for i in site.para.inlines):
                brk += 1
                here += 1
                if len(rows_brk) < 5:
                    rows_brk.append((os.path.basename(one["src"])[:26],
                                     site.path, flat(site.text)[:44]))
        docs_brk += 1 if here else 0
    print("   항목 **%d개 · %d문서**. 목록 항목 안의 줄바꿈은 GFM 에서 항목을"
          " 끊는다" % (brk, docs_brk))
    for one in rows_brk:
        print("   %-26s %-20s %r" % (one[0], one[1][:20], one[2]))
    print()
    print("## A 의 들여쓰기 깊이 분포 (구역 문단 전체)")
    deep = collections.Counter()
    for one in seen:
        base = {}
        for _site, item in one["rows"]:
            if item.style is None:
                continue
            base[item.field] = min(base.get(item.field, item.style),
                                   item.style)
        for _site, item in one["rows"]:
            if item.style is None:
                deep[0] += 1
                continue
            deep[max(0, item.style - base.get(item.field, item.style))] += 1
    print("   %-8s %8s %s" % ("깊이", "문단", "들여쓰기"))
    for key in sorted(deep):
        print("   %-8d %8d %s" % (key, deep[key], "·" * (2 * key) or "(없음)"))
    print()
    print("## 캡션 목록 (`\\c`·`\\a`)")
    for one in seen:
        for site, item in one["rows"]:
            if not item.caption:
                continue
            print("   %-30s %-18s 지금 %r → A %r"
                  % (os.path.basename(one["src"])[:30], item.path[:18],
                     flat(site.text)[:34], item_text(site)[:34]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
