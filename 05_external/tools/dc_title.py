# -*- coding: utf-8 -*-
"""`dc:title` 대체 신호를 **미리 적은 기준**으로 시험한다.

기준은 `05_external/DC_TITLE_CRITERION.md` 에 측정 전에 적었다. 여기서는
그 기준을 적용만 한다 — 비교 방법을 느슨하게 바꾸거나 기준을 고치지 않는다.

제품 코드를 고치지 않는다. 신호를 `is_candidate` 의 여섯째 인정 신호로
더한다는 가정으로 바깥에서 평가한다.

    글자(NFC, 양끝 공백만 깎음) == dc:title   →  제목 후보
"""

from __future__ import annotations

import collections
import json
import os
import re
import subprocess
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)

from d12_gates import CAPTION, NOT_TITLE, TITLE        # noqa: E402

WORKER = '''
import json, os, sys, unicodedata
sys.path.insert(0, os.path.join(__ROOT__, "03_src"))
from word2md import parse
from word2md.dla import headings, stats as _stats, walk

def norm(t):
    return unicodedata.normalize("NFC", t or "").strip()

src = sys.argv[1]
out = {"src": os.path.basename(src)}
try:
    doc = parse.parse(src)
    title = norm((doc.props.get("core/title") or {}).get("value", ""))
    out["dc_title"] = title
    sites = walk.paragraphs(doc)
    body = tuple(s for s in sites if not s.in_table)
    stat = _stats.measure(body, doc.default_size)
    # dc:title 과 글자가 같은 문단 (본문·표 셀 모두)
    hits = []
    for s in sites:
        if title and norm(s.text) == title:
            hits.append({
                "path": s.path,
                "text": norm(s.text)[:90],
                # 지금 규칙으로 이미 제목인가 (그렇다면 신호가 더할 것이 없다)
                "already": (headings.declared_tier(s) is not None
                            or headings.is_candidate(s, stat)),
            })
    out["hits"] = hits
    out["first"] = norm(body[0].text)[:90] if body else ""
except BaseException as exc:
    out["error"] = "%s: %s" % (type(exc).__name__, str(exc)[:110])
print(json.dumps(out, ensure_ascii=False))
'''.replace("__ROOT__", repr(ROOT))

# 찌꺼기 꼴. **낱말 목록이 아니다** — 변환기가 남기는 정형 접두어다
JUNK = re.compile(r"^(Microsoft Word|Microsoft PowerPoint|untitled|제목 없음)",
                  re.I)


def norm_eq(a: str, b: str) -> bool:
    return (unicodedata.normalize("NFC", a or "").strip()
            == unicodedata.normalize("NFC", b or "").strip())


def label(text: str) -> str:
    flat = unicodedata.normalize("NFC", text)
    for group, name in ((TITLE, "제목"), (NOT_TITLE, "아님"),
                        (CAPTION, "캡션")):
        for key in group:
            if flat.startswith(unicodedata.normalize("NFC", key)):
                return name
    return "-"


def main(argv) -> int:
    paths = [l.strip() for l in open(argv[0], encoding="utf-8") if l.strip()]
    with open(os.path.join(ROOT, "05_external", "results",
                           "ALL_decide.json"), encoding="utf-8") as handle:
        lost = {r["src"] for r in json.load(handle) if r.get("d12")}

    rows = []
    for src in paths:
        proc = subprocess.run([sys.executable, "-I", "-c", WORKER, src],
                              capture_output=True, timeout=90, cwd=ROOT)
        text = proc.stdout.decode("utf-8", "replace").strip()
        if not text:
            continue
        row = json.loads(text.splitlines()[-1])
        if "error" in row:
            continue
        row["lost"] = row["src"] in lost
        row["label"] = label(row["first"])
        rows.append(row)

    have = [r for r in rows if r["dc_title"]]
    junk = [r for r in have if JUNK.match(r["dc_title"])]
    matched = [r for r in have if r["hits"]]
    print("문서 %d개" % len(rows))
    print("   `dc:title` 보유            %3d  (%.1f%%)"
          % (len(have), 100.0 * len(have) / len(rows)))
    print("   그중 찌꺼기 꼴              %3d" % len(junk))
    print("   본문에 같은 글자가 있다        %3d" % len(matched))
    print("   (속성에만 있고 본문에 없다)     %3d" % (len(have) - len(matched)))
    print()

    # C2 — 제목을 잃은 문서에 한정
    lost_rows = [r for r in rows if r["lost"]]
    lost_have = [r for r in lost_rows if r["dc_title"]]
    recovered = [r for r in lost_have
                 if any(not h["already"] for h in r["hits"])]
    print("D-30 으로 제목을 잃은 문서 %d개" % len(lost_rows))
    print("   그중 `dc:title` 보유        %3d   ← C2 의 분모" % len(lost_have))
    print("   신호로 되살아나는 문서        %3d" % len(recovered))
    if lost_have:
        print("   조건부 회수율               %.1f%%  (기준 33.3%% 이상)"
              % (100.0 * len(recovered) / len(lost_have)))
    print()

    # C3 — 오탐. **문서 라벨이 아니라 되살아나는 문단 자체를 본다.**
    #
    # 앞선 판에서 문서의 *첫 문단* 라벨로 판정해 1건을 오탐으로 적었다.
    # 그 문서(`20b336afb741a720`)에서 되살아나는 것은 첫 문단이 아니라
    # `body[1].r0c1[0]` = `창조경영과 지속가능성` 이고, 표 셀에 든 **진짜
    # 기사 제목**이다. 라벨은 그 문단에 붙은 것이 아니었다.
    #
    # 라벨이 붙은 31건은 **첫 문단**에 대한 것이므로, 되살아나는 문단이
    # 그 첫 문단일 때만 라벨로 판정할 수 있다. 그 밖은 `판정 보류` 로
    # 세고 글자를 함께 적는다 — 읽어서 정해야 한다.
    seen = collections.Counter()
    bad, hold = [], []
    for r in lost_rows:
        seen[r["label"]] += 1
        for h in r["hits"]:
            if h["already"]:
                continue
            same_first = norm_eq(h["text"], r["first"])
            if same_first and r["label"] in ("아님", "캡션"):
                bad.append((r["src"][:16], r["label"], h["text"][:44]))
            elif not same_first:
                hold.append((r["src"][:16], h["path"], h["text"][:44]))
    print("평가 집합 라벨 분포 (첫 문단 기준):", dict(seen))
    print("   C3 오탐 (라벨이 비제목·캡션인 첫 문단이 되살아남) %d건" % len(bad))
    for item in bad:
        print("      ", item)
    print("   판정 보류 (첫 문단이 아닌 문단이 되살아남) %d건" % len(hold))
    for item in hold:
        print("      ", item)
    print()
    print("── 되살아나는 문서 ──")
    for r in recovered:
        print("   %-18s [%s] dc:title=%r" % (r["src"][:18], r["label"],
                                             r["dc_title"][:46]))
    with open(os.path.join(ROOT, "05_external", "results",
                           "dc_title.json"), "w", encoding="utf-8") as out:
        json.dump(rows, out, ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
