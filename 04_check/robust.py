# -*- coding: utf-8 -*-
"""견고성 점검 — **정답지 없는 문서**에 파이프라인 전체를 돌린다.

정답지가 있는 문서는 `04_check/golden.py` 가 본다. 이 검사는 **채점할 수 없는
문서**에서 파이프라인이 무너지지 않는지, 그리고 **보류해 둔 현상이 새로
나타나지 않는지**를 본다.

## 왜 따로 두는가

정답지 없는 문서로는 "맞았다" 를 말할 수 없다. 말할 수 있는 것은 셋이다.

```text
무너지지 않았다      충돌 없음
스스로 모순이 없다    I1′ · I2 · I3 · I4 · I6 · I8 · 순서 무관성
보류의 전제가 그대로다  재개 조건이 충족되지 않았다
```

세 번째가 이 검사의 핵심이다. 보류는 "지지 픽스처가 N 건이라 미룬다" 였고,
새 문서에서 그 현상이 관측되면 **미룰 근거가 사라진다.** 조용히 지나가면
보류가 영구가 된다.

사용법:

    PYTHONPATH=03_src python3 04_check/robust.py
"""

from __future__ import annotations

import collections
import glob
import importlib.util
import os
import re
import sys
import time
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import emit, ir0, materialize, parse           # noqa: E402
from word2md.dla import pipeline, walk                      # noqa: E402

# D-153 의 캡션 꼴과 **같은 글자를 따로 적는다** — 제품의 상수를 읽지
# 않는다. B-10 탐침이 세는 것이 D-153 이 하지 않은 자리와 같아야 한다
_CAPTION = re.compile(r"^\s*(그림|표|figure|table|рисунок|таблица)\s*\d",
                      re.IGNORECASE)

_MANUAL = re.compile(
    r"^\s*([-•·▪◦*]\s|[0-9]{1,2}[.)]\s|[가-힣][.)]\s|[①-⑮]|[ivx]{1,4}[.)]\s)")


def _load(name):
    spec = importlib.util.spec_from_file_location(
        name, os.path.join(ROOT, "04_check", name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _docs():
    """정답지가 **없는** docx."""
    found = glob.glob(os.path.join(ROOT, "00_test", "**", "*.docx"),
                      recursive=True)
    out = []
    for path in sorted(found):
        if os.path.basename(path).startswith("~$"):
            continue
        case = unicodedata.normalize("NFC",
                                     os.path.basename(path))[:-len(".docx")]
        if os.path.exists(os.path.join(ROOT, "00_test",
                                       case + ".golden.md")):
            continue
        out.append((case, path))
    return out


def _unsupported(src: str):
    """§7 의 미지원 요소. **라벨이 아니라 원소를 센다** — 라벨은 아직 없다."""
    import xml.etree.ElementTree as ET
    import zipfile
    W = parse.W
    want = {
        W + "txbxContent": "w:txbxContent (텍스트 상자)",
        W + "altChunk": "altChunk",
        W + "commentRangeStart": "w:comment (주석)",
        "{http://schemas.microsoft.com/office/drawing/2014/chartex}chart":
            "cx:chart (chartex)",
        "{http://schemas.openxmlformats.org/drawingml/2006/diagram}"
        "relIds": "SmartArt",
    }
    found = collections.Counter()
    names = []
    if os.path.isdir(src):
        for base, _, files in os.walk(src):
            for name in files:
                if name.endswith(".xml"):
                    names.append(os.path.join(base, name))
        for path in names:
            try:
                root = ET.parse(path).getroot()
            except Exception:
                continue
            for node in root.iter():
                if node.tag in want:
                    found[want[node.tag]] += 1
        return found
    if not zipfile.is_zipfile(src):
        return found
    with zipfile.ZipFile(src) as archive:
        for name in archive.namelist():
            if not name.endswith(".xml"):
                continue
            try:
                root = ET.fromstring(archive.read(name))
            except Exception:
                continue
            for node in root.iter():
                if node.tag in want:
                    found[want[node.tag]] += 1
            for node in root.iter(W + "instrText"):
                code = (node.text or "").strip().split()
                if code and code[0].upper() not in ("PAGE", "NUMPAGES"):
                    found["fldChar %s" % code[0].upper()] += 1
    return found


# 보류 기록이 **이미 인용한** 지지 픽스처. 여기서 같은 현상이 보이는 것은
# 새 관측이 아니다 — 재개 조건은 "**새 문서**에서 같은 현상이 관측될 때" 다.
# 가르지 않으면 보류 기록 자신이 재개 조건을 충족시킨다.
CITED = {
    # 증인 8문서 투입에서 더했다 (D-93). 다음 투입에서 같은 문서가
    # "새" 로 다시 뜨지 않게 한다 — D-41 이 쓴 방식이다.
    # `수식혼합_시험문서` 는 D-41 보강(Q-143)이 적은 관측이다.
    # `자동번호_시험문서` 는 D-41 · D-93 의 2026-12-16 보강(Q-59c)이 적은 관측이다
    "레코드 단위 출력": {"sample", "이력서_작성본", "tdf81345",
                   "수식혼합_시험문서", "자동번호_시험문서"},
    "D6b 수동 목록": {"sample", "textbox_sample", "자동번호_시험문서"},
    "I3 선언 제목 + 캡션 패턴": {"sample"},
    "Q6 글 안의 첨자": {"sample", "tdf81345"},
    "D8b 구분선": {"L1_naive_spec", "L1_spec02"},
    "Fragment": set(),
    "아이콘": {"L1_naive_spec", "L1_spec02"},
}


def _resume(case, doc, out, done):
    """보류 항목의 **재개 조건**이 충족됐는가."""
    hits = []
    # **D3 확장 탐침을 지웠다.** B-01 이 재개되어 구현됐으므로(D-15) 레이아웃
    # 표 셀 안의 제목은 더 이상 "보류의 재개 조건" 이 아니라 **의도한
    # 산출물**이다. 그대로 두면 산출물이 재개 조건으로 보고된다.
    #
    # 범위 이전처: 그 제목들의 라벨은 `04_check/labels.py` 의 Λ 전문이
    # 지키고(`sample body[1].r0c0[0] | heading | 1`), 정답지 대조는
    # `04_check/headings.py` 가 한다.

    # I3 조건부 해제(B-10) — **선언 제목인데 캡션 꼴**인 문단.
    #
    # **B-10 은 D-153 이 닫았다.** 캡션 꼴 · 짝 · 다툼 없음인 선언 제목은
    # 이제 캡션이므로 여기 걸리지 않는다. 걸리는 것은 **D-153 이 하지 않은
    # 자리**(짝이 없거나 다툼이 있다 — 모호하면 하지 않는다)뿐이고, 새
    # 문서에서 그것이 보이면 그 규칙을 다시 볼 근거가 된다 (invariants.md I3)
    clash = [n for n in out.refined
             if n.tag == "heading" and n.provenance in ("style", "schema")
             and _CAPTION.match(n.text or "")]
    if clash:
        hits.append(("I3 선언 제목 + 캡션 패턴",
                     "충돌 %d건 %s" % (len(clash), clash[0].path)))

    # Q6 아래첨자·위첨자 — 글 안의 `vertAlign` 선언. 관례가 없어 버리고 있다
    marks = [s.path for s in walk.paragraphs(doc)
             for i in s.para.inlines
             if isinstance(i, ir0.Run) and "rPr/vertAlign" in i.props]
    if marks:
        hits.append(("Q6 글 안의 첨자",
                     "vertAlign 선언 %d건 %s" % (len(marks), marks[0])))

    # D6b — numPr 없는 수동 목록 표지. 제목·꼬리말은 뺀다
    manual = [n for n in out.refined
              if n.tag == "text" and n.container == "body"
              and _MANUAL.match(n.text or "")]
    if manual:
        hits.append(("D6b 수동 목록", "본문 평문 %d건" % len(manual)))

    # D8b — 구분선: pBdr 만 있고 글자 없는 문단, 또는 가로세로 비 10 이상
    thin = 0
    for site in walk.paragraphs(doc):
        if "pPr/pBdr" in site.para.props and not site.para.text.strip():
            thin += 1
        for item in site.para.inlines:
            if isinstance(item, ir0.Drawing) and item.width and item.height:
                w, h = item.width.to("px"), item.height.to("px")
                if w and h and max(w, h) / min(w, h) >= 10:
                    thin += 1
    if thin:
        hits.append(("D8b 구분선", "후보 %d건" % thin))

    # 레코드 단위 출력 — data 표 안의 블록 셀
    children = collections.defaultdict(list)
    for node in out.refined:
        children[node.parent].append(node)
    blocky = 0
    for item in out.tables:
        if item.kind != "data" or item.rows < 2 or item.cols < 2:
            continue
        for cell, kids in children.items():
            if not cell.startswith(item.path + "."):
                continue
            filled = [n for n in kids if n.tag not in ("artifact", "table")
                      and (n.text or "").strip()]
            if len(filled) >= 2 or any(n.tag == "list_item" for n in kids):
                blocky += 1
    if blocky:
        hits.append(("레코드 단위 출력", "블록 셀 %d개" % blocky))

    # Fragment — 사이에 블록이 없는 인접 표
    tops = [t.path for t in out.tables if ".r" not in t.path]
    order = [n.path for n in out.refined]
    for left, right in zip(tops, tops[1:]):
        try:
            gap = order.index(right) - order.index(left)
        except ValueError:
            continue
        inner = [p for p in order[order.index(left) + 1:order.index(right)]
                 if not p.startswith(left + ".")]
        if gap > 0 and not inner:
            hits.append(("Fragment", "사이가 빈 인접 표 %s·%s" % (left, right)))
            break

    # 다중 대상 캡션 — 제품은 알 수 없다. 진단으로만 남는다
    # 아이콘 — 가를 선언 신호가 생겼는가
    for site in walk.paragraphs(doc):
        for item in site.para.inlines:
            if not isinstance(item, ir0.Drawing):
                continue
            if item.name and ("descr" in item.props
                              or "title" in item.props):
                hits.append(("아이콘", "docPr 에 descr/title 이 있다"))
                break
    return hits


def main(argv=()) -> int:
    inv = _load("invariants")
    order = _load("order")
    emitted = _load("emitted")

    docs = _docs()
    if not docs:
        print("정답지 없는 문서가 없다")
        return 0

    print("%-26s %-6s %-30s %s"
          % ("문서", "충돌", "불변식 I1′·I2·I3·I4·I6", "순서"))
    unsupported = collections.Counter()
    diagnosed = collections.Counter()
    resume = collections.defaultdict(list)
    broken = 0

    for case, path in docs:
        began = time.time()
        try:
            doc = parse.parse(path)
            inv._SRC[id(doc)] = path
            out = pipeline.run(doc)
            # 트리 구성도 이 호출 안에서 일어난다 (`Result.tree`) — 그
            # 충돌도 이 `try` 가 잡는다
            done = materialize.apply(out.refined, out.tables,
                                     walk.tables(doc))
            page = emit.render(doc, out, done)
        except Exception as blow:              # noqa: BLE001
            print("%-26s **충돌**  %s" % (case[:26], blow))
            broken += 1
            continue
        spent = time.time() - began

        marks = []
        for name, check in inv._INVARIANTS:
            note = check(doc, out)
            marks.append("OK" if not note else "**")
            if note:
                broken += 1
                print("     %s · %s — %s" % (case[:20], name, note[:70]))
        same = order.same(doc)
        for name, check in inv._DIAGNOSTICS:
            note = check(doc, out)
            if note:
                diagnosed[name] += 1
        unsupported.update(_unsupported(path))
        for what, why in _resume(case, doc, out, done):
            fresh = case not in CITED.get(what, set())
            resume[what].append((fresh, "%s — %s" % (case, why)))

        # I8 — 출력이 글자를 잃지 않았는가. 그 자리에서 낸 MD 로 본다.
        # 잎을 고르고 찾는 것은 `emitted` 의 함수 그대로다 — 머리말 ·
        # 꼬리말 · 메모는 **파트 종류**로 뺀다 (D-140). 전에는 여기서
        # `container` 로 따로 걸러 파트 안 표 칸이 빠져나갔다 (F-75 와 같은 함정)
        # 견주는 글도 `emitted` 가 만든다 — 같은 출력을 E 의 수식 · 인용 규칙에
        # 표를 달고 다시 찍어 E 가 낸 자리만 걷어낸다 (`_page` · Q-50)
        marked = emitted._marked(lambda: emit.render(doc, out, done))
        lost = len(emitted._lost(emitted._leaves_of(doc, done),
                                 emitted._page(page.markdown,
                                               marked.markdown)))
        marks.append("OK" if not lost else "**%d" % lost)
        if lost:
            broken += 1
        if not same:
            broken += 1
        print("%-26s %-6s %-30s %s"
              % (case[:26], "없음", "  ".join(marks),
                 "OK" if same else "**"))
        # 걸린 시간은 **표준오류**로 — 표준출력을 실행마다 바이트로 견줄 수
        # 있게 한다 (Q-59a C2)
        print("%-26s %.2fs" % (case[:26], spent), file=sys.stderr)

    print()
    print("── Unsupported 요소 (§7) ──")
    if unsupported:
        for name, count in sorted(unsupported.items()):
            print("   %-34s %d" % (name, count))
    else:
        print("   없음")

    print()
    print("── 진단 항목 ──")
    if diagnosed:
        for name, count in sorted(diagnosed.items()):
            print("   %-34s %d문서" % (name, count))
    else:
        print("   없음")

    print()
    print("── 보류 항목 — **재개 조건 충족** ──")
    if resume:
        news = sum(1 for w in resume for fresh, _ in resume[w] if fresh)
        for what in sorted(resume):
            fresh = any(f for f, _ in resume[what])
            print("   %s%s" % ("**%s** — 새 관측" % what if fresh
                               else "%s — 이미 인용된 픽스처" % what, ""))
            for f, line in resume[what]:
                print("      %s %s" % ("**새**" if f else "(기존)", line))
        print()
        print("   **새 관측 %d건.** 0 이면 보류의 전제가 그대로다" % news)
    else:
        print("   없음 — 보류의 전제가 그대로다")

    print()
    print("정답지 없는 문서 %d개 · 무너진 자리 %d" % (len(docs), broken))
    return 1 if broken else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
