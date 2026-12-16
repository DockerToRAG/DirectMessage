# -*- coding: utf-8 -*-
"""PG-0 — 쪽 수 **선언값**과 작성 프로그램. 측정 전용.

    PYTHONPATH=03_src python3 05_external/tools/pg0.py <경로...>

## 읽는 자리 (값마다 적는다)

    App · AppVersion · P_app   IR₀ `doc.props['app/…']`
                               (`parse._doc_props` 가 `docProps/app.xml` 을
                               거둔다. 없으면 "없음")
    P_lrpb                     IR₀ `Paragraph.page_marks` 의 개수 + 1.
                               본문(`walk.paragraphs`)만 보고 **텍스트
                               상자에서 온 블록**(`origin == "textbox"`)을
                               뺀다
    P_ours                     `emit.render` 가 낸 Markdown 의 쪽 표지
                               가운데 가장 큰 쪽 (**출력에서 읽는다**).
                               표지는 두 꼴이다 — `[Page_n]` 은 n, 걸친
                               블록의 범위 표지 `[Page_a-b]`(D-108)는 끝 쪽 b
    B_page                     IR₀ — `ir0.Break(kind="page")` 수 ·
                               `doc.sections` 에서 `kind != "continuous"` 수

쪽을 넘기는 구역 나눔은 **두 벌로** 센다. 본문 끝 `sectPr`(`at == -1`)은
뒤에 내용이 없어 쪽을 더하지 않기 때문이다 (D-35). `sect` 가 전체이고
`sect*` 가 본문 끝을 뺀 것이다.

고정 수치 기준을 쓰지 않는다. 분포만 낸다.
"""
from __future__ import annotations

import collections
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("W2M_ROOT") or os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import emit, ir0, materialize, parse                # noqa: E402
from word2md.dla import pipeline, walk                           # noqa: E402

# 쪽 표지 두 꼴 — `[Page_n]` 과 걸친 블록의 범위 표지 `[Page_a-b]`(D-108)
PAGE = re.compile(r"^\[Page_(\d+)(?:-(\d+))?\]$", re.M)
OURS = os.path.join("00_test", "")


def prop(doc, key):
    item = doc.props.get(key)
    if item is None:
        return None
    for name, value in item.attrs:
        if name == "value":
            return value
    return None


def breaks(para):
    out = 0
    for item in para.inlines:
        if isinstance(item, ir0.Break) and item.kind == "page":
            out += 1
        elif isinstance(item, ir0.Hyperlink):
            out += sum(1 for kid in item.children
                       if isinstance(kid, ir0.Break) and kid.kind == "page")
    return out


def one(src):
    doc = parse.parse(src)
    body = walk.paragraphs(doc)
    inside = [s for s in body if s.para.origin == "textbox"]
    flow = [s for s in body if s.para.origin != "textbox"]
    labels = pipeline.run(doc)
    result = materialize.apply(labels.refined, labels.tables,
                               walk.tables(doc), pages=labels.pages1)
    text = emit.render(doc, labels, result).markdown
    seen = [int(last or first) for first, last in PAGE.findall(text)]
    got = prop(doc, "app/Pages")
    sect = sum(1 for s in doc.sections if s.kind != "continuous")
    sect_mid = sum(1 for s in doc.sections
                   if s.kind != "continuous" and s.at != -1)
    return {
        "app": prop(doc, "app/Application") or "없음",
        "ver": prop(doc, "app/AppVersion") or "",
        "p_app": int(got) if got and got.isdigit() else None,
        "p_lrpb": sum(len(s.para.page_marks) for s in flow) + 1,
        "p_ours": max(seen) if seen else None,
        "br": sum(breaks(s.para) for s in flow),
        "sect": sect,
        "sect_mid": sect_mid,
        "box_lrpb": sum(len(s.para.page_marks) for s in inside),
    }


def kind_of(row):
    """일치 유형. 셋 가운데 **다른 하나**를 가린다."""
    a, b, c = row["p_app"], row["p_lrpb"], row["p_ours"]
    if a is None and c is None:
        return "값 없음 (P_app · P_ours)"
    if a is None:
        return "값 없음 (P_app)"
    if c is None:
        return "값 없음 (P_ours)"
    if a == b == c:
        return "셋 모두 같음"
    if b == c:
        return "P_app 만 다름"
    if a == c:
        return "P_lrpb 만 다름"
    if a == b:
        return "P_ours 만 다름"
    return "모두 다름"


KINDS = ("셋 모두 같음", "P_app 만 다름", "P_lrpb 만 다름", "P_ours 만 다름",
         "모두 다름", "값 없음 (P_app)", "값 없음 (P_ours)",
         "값 없음 (P_app · P_ours)")
# 표가 한글 이름으로는 읽히지 않아 **짧은 기호**를 쓴다. 범례를 함께 낸다
CODE = {"셋 모두 같음": "=", "P_app 만 다름": "A!", "P_lrpb 만 다름": "L!",
        "P_ours 만 다름": "O!", "모두 다름": "!!!",
        "값 없음 (P_app)": "-A", "값 없음 (P_ours)": "-O",
        "값 없음 (P_app · P_ours)": "-AO"}


def main(argv) -> int:
    rows, bad = [], []
    for src in argv:
        mine = OURS in src or src.startswith("00_test")
        try:
            got = one(src)
        except BaseException as exc:                            # noqa: BLE001
            bad.append((os.path.basename(src),
                        "%s: %s" % (type(exc).__name__, str(exc)[:60])))
            continue
        got["src"] = os.path.basename(src)
        got["mine"] = mine
        rows.append(got)
    ours = [r for r in rows if r["mine"]]
    out = [r for r in rows if not r["mine"]]
    print("## 대상")
    print("   경로 **%d** (외부 %d · 우리 %d) · 잰 것 **%d** · 실패 **%d**"
          % (len(argv), len(argv) - sum(1 for s in argv
                                        if s.startswith("00_test")),
             sum(1 for s in argv if s.startswith("00_test")),
             len(rows), len(bad)))
    for name, why in bad:
        print("   실패 — %-34s %s" % (name, why))
    print()
    print("## 1. App 별 문서 수")
    tally = collections.Counter()
    for row in rows:
        tally[(row["app"], row["ver"])] += 1
    print("   %-34s %-10s %6s %6s %6s"
          % ("Application", "AppVersion", "외부", "우리", "계"))
    for key in sorted(tally, key=lambda k: (-tally[k], k)):
        app, ver = key
        here = [r for r in rows if (r["app"], r["ver"]) == key]
        print("   %-34s %-10s %6d %6d %6d"
              % (app[:34], ver or "—", sum(1 for r in here if not r["mine"]),
                 sum(1 for r in here if r["mine"]), len(here)))
    print()
    print("## 2. App 별 일치 유형 (P_app · P_lrpb · P_ours)")
    apps = sorted({r["app"] for r in rows},
                  key=lambda a: (-sum(1 for r in rows if r["app"] == a), a))
    print("   범례 — %s"
          % " · ".join("`%s` %s" % (CODE[k], k) for k in KINDS))
    print("   %-32s %s" % ("Application",
                           " ".join("%5s" % CODE[k] for k in KINDS)))
    for app in apps:
        here = [r for r in rows if r["app"] == app]
        line = collections.Counter(kind_of(r) for r in here)
        print("   %-32s %s"
              % (app[:32], " ".join("%5d" % line[k] for k in KINDS)))
    print("   %-32s %s"
          % ("계", " ".join("%5d" % sum(1 for r in rows if kind_of(r) == k)
                            for k in KINDS)))
    print()
    print("   우리 11문서만")
    line = collections.Counter(kind_of(r) for r in ours)
    for key in KINDS:
        if line[key]:
            print("   %-30s %6d" % (key, line[key]))
    print()
    print("## 3. 불일치 유형별 예시")
    print("   %-5s %-26s %6s %7s %7s %5s %5s %6s"
          % ("유형", "문서", "P_app", "P_lrpb", "P_ours", "br", "sect",
             "sect*"))
    for key in KINDS:
        if key == "셋 모두 같음":
            continue
        here = [r for r in rows if kind_of(r) == key]
        if not here:
            continue
        for row in here[:3]:
            print("   %-5s %-26s %6s %7d %7s %5d %5d %6d"
                  % (CODE[key], row["src"][:26],
                     row["p_app"] if row["p_app"] is not None else "-",
                     row["p_lrpb"],
                     row["p_ours"] if row["p_ours"] is not None else "-",
                     row["br"], row["sect"], row["sect_mid"]))
        print("   %-5s 유형 전체 **%d문서**" % ("", len(here)))
    print()
    print("## 4. LRPB 가 0 개인 문서")
    zero = [r for r in rows if r["p_lrpb"] == 1]
    print("   **%d문서** (외부 %d · 우리 %d)"
          % (len(zero), sum(1 for r in zero if not r["mine"]),
             sum(1 for r in zero if r["mine"])))
    print("   %-34s %6s %6s %s" % ("Application", "0개", "전체", "비율"))
    for app in apps:
        here = sum(1 for r in rows if r["app"] == app)
        none = sum(1 for r in zero if r["app"] == app)
        print("   %-34s %6d %6d %5.1f%%"
              % (app[:34], none, here, 100.0 * none / here if here else 0.0))
    print()
    print("## 5. 텍스트 상자 안의 LRPB (기록만)")
    box = [r for r in rows if r["box_lrpb"]]
    print("   **%d문서** · 캐시 %d개" % (len(box), sum(r["box_lrpb"]
                                                       for r in box)))
    for row in sorted(box, key=lambda r: -r["box_lrpb"])[:5]:
        print("   %-34s %4d개" % (row["src"][:34], row["box_lrpb"]))
    print()
    print("## 부록 — P_app 과 P_lrpb 의 차이 분포 (둘 다 있는 문서)")
    gap = collections.Counter(r["p_app"] - r["p_lrpb"] for r in rows
                              if r["p_app"] is not None)
    print("   %-10s %6s" % ("P_app − P_lrpb", "문서"))
    for key in sorted(gap):
        print("   %-10d %6d" % (key, gap[key]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
