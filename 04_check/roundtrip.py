# -*- coding: utf-8 -*-
"""IR0 이 원문을 잃지 않는지 확인한다.

단위 테스트가 아니라 **왕복 검사**다. 파서는 전사만 하므로, 원문에 있는
글자·그림·수식·속성이 IR0 에도 그대로 있어야 한다. 하나라도 줄면 전사가
아니라 해석을 한 것이다.

## 비교 목록에 없는 key 가 있으면 실패한다

`tally()` 는 IR0 를 돌며 `out[type(item).__name__] += 1` 로 key 를
**자동 생성한다.** 그런데 비교 목록이 고정 tuple 이어서, 목록에 없는 key 는
**조용히 무시됐다.** 실측으로 `Run`·`Break`·`FootnoteRef`·`Hyperlink`·
`속성` 다섯이 그 상태였다 — 그중 `Hyperlink` 는 양쪽이 이미 세고 값도
맞는데 목록에만 없었다.

그래서 두 집합으로 가른다.

    CHECK   원문과 대조한다
    ALLOW   대조하지 않는다 — key 마다 **사유를 적는다**

`set(tally) - CHECK - ALLOW` 가 비지 않으면 실패한다. 새 전사가 들어올
때 **처분을 미룰 수 없게** 하는 것이 목적이다.
"""

from __future__ import annotations

import collections
import glob
import os
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import ir0, parse          # noqa: E402

W = parse.W
M = parse.M
A = parse.A
C = parse.C

# 원문과 대조하는 key. 순서대로 출력한다
CHECK = ("문단", "표", "셀", "글자", "Drawing", "Chart", "계열", "차트점",
         "Math", "Sdt", "Hyperlink", "Break", "FootnoteRef", "PageMark",
         "절", "절-붙은곳", "절-단", "절-단간격")

# 대조하지 않는 key. **사유 없이 넣지 않는다.**
ALLOW = {
    "Run": "`_run` 이 한 `w:r` 을 여러 인라인으로 쪼갠다 (글자·그림·탭·br)"
           " — 원문 `w:r` 수와 분모가 다르다. 글자는 `글자` 가 센다",
    "속성": "`_props` 의 `pPr/rPr` 평탄화 규칙을 원문 쪽에서 복제해야"
            " 한다. 선언 수는 `속성` 으로 출력만 한다",
}

def _docs():
    """`00_test/` 전체에서 **자동으로** 찾는다. 다른 검사기와 같은 규칙이다.

    **손으로 적는 목록이었다.** 그 목록은 사람이 기억해야만 자라고, 기억하지
    못하면 **새 문서의 전사 손실을 아무도 보지 않는다.**

    그 위험이 실측으로 드러난 적이 있다 — 차트 픽스처를 목록에 넣지 않았을
    때 **27 개 차트가 빈 `Drawing` 이 돼도 `Drawing` 개수는 맞아서** 이 검사가
    통과했다. 그때는 목록에 더해 막았지만, 막은 것은 그 문서 하나였고 다음
    문서는 다시 기억에 달려 있었다.

    **자동 발견이 그 기억을 대신한다.** 투입 절차에서 사람이 할 일이 하나
    줄고, 줄어든 그 자리가 빠질 수 있는 자리였다.
    """
    found = glob.glob(os.path.join(ROOT, "00_test", "**", "*.docx"),
                      recursive=True)
    return sorted(p for p in found
                  if not os.path.basename(p).startswith("~$"))


def walk(blocks):
    for block in blocks:
        yield block
        if isinstance(block, ir0.Table):
            for row in block.rows:
                for cell in row.cells:
                    yield from walk(cell.blocks)
        elif isinstance(block, ir0.Sdt):
            yield from walk(block.blocks)


def inlines(para):
    """인라인을 평평하게. **`Sdt` 와 `Hyperlink` 안쪽도 센다.**

    둘 다 인라인을 품는 컨테이너다. 안쪽을 세지 않으면 손실이 없는데도
    손실로 보인다 — 실제로 한 번 그렇게 읽었다.
    """
    for item in para.inlines:
        yield item
        if isinstance(item, ir0.Hyperlink):
            yield from item.children
        elif isinstance(item, ir0.Sdt):
            for block in walk(item.blocks):
                if isinstance(block, ir0.Paragraph):
                    yield from inlines(block)


def with_marks(para):
    """문단과 **그 안의 인라인 `Sdt` 가 감싼 문단**들.

    `_sdt_inline` 이 인라인 `w:sdt` 의 내용을 문단 하나로 감싸므로, 그
    문단은 `doc.body` 의 block 이 **아니다.** `walk()` 로는 닿지 않아
    `page_marks` 가 집계에서 빠진다 — 그러면 파서가 제대로 담았는데도
    이 검사가 손실로 읽는다 (실측 합성 입력에서 원문 1 / IR0 0).

    `D-33` 비용 2 가 "인라인 `w:sdt` 안의 캐시는 그 안쪽 문단에 담는다" 고
    정했으므로, 집계도 거기까지 내려가야 설계와 맞는다.
    """
    yield para
    for item in para.inlines:
        if isinstance(item, ir0.Sdt):
            for block in walk(item.blocks):
                if isinstance(block, ir0.Paragraph):
                    yield from with_marks(block)


def tally_blocks(blocks):
    return collections.Counter()


def tally(doc):
    out = collections.Counter()
    for part in (doc.body,) + tuple(p.blocks for p in doc.parts):
        for block in walk(part):
            if isinstance(block, ir0.Paragraph):
                out["문단"] += 1
                # **속성이라 `type().__name__` 으로 자동 생성되지 않는다.**
                # 명시적으로 세지 않으면 전사가 틀려도 이 검사가 통과한다
                out["PageMark"] += sum(len(p.page_marks)
                                       for p in with_marks(block))
                for item in inlines(block):
                    out[type(item).__name__] += 1
                    if isinstance(item, ir0.Sdt):
                        out["Sdt"] += 0   # 위 줄이 이미 셌다
                    if isinstance(item, ir0.Run):
                        out["글자"] += len(item.text.replace("\t", ""))
                    if isinstance(item, ir0.Chart):
                        # 차트 개수만 세면 **빈 차트가 통과한다.** 계열과 점을
                        # 함께 세야 캐시를 흘렸는지 보인다.
                        out["계열"] += len(item.series)
                        for ser in item.series:
                            for cache in (ser.cat, ser.val, ser.x, ser.y,
                                          ser.size):
                                for level in cache.levels:
                                    out["차트점"] += len(level)
                out["속성"] += len(block.props)
            elif isinstance(block, ir0.Table):
                out["표"] += 1
                out["속성"] += len(block.props)
                for row in block.rows:
                    out["속성"] += len(row.props)
                    out["Sdt"] += len(row.binding)
                    for cell in row.cells:
                        out["셀"] += 1
                        out["Sdt"] += len(cell.binding)
                        out["속성"] += len(cell.props)
            elif isinstance(block, ir0.Sdt):
                out["Sdt"] += 1
                out.update(tally_blocks(block.blocks))

    # 절. `kind` 는 **쪽을 나누는지**를 가르는 값이다 — `continuous` 는
    # 나누지 않는다. `at` 은 그 절이 어느 block 에서 끝나는가다
    for section in doc.sections:
        out["절"] += 1
        out["절-%s" % section.kind] += 1
        if section.at != -1:
            out["절-붙은곳"] += 1
        # **합으로 센다.** 있는지만 보면 값이 틀려도 통과한다
        out["절-단"] += section.columns
        out["절-단간격"] += section.gutter
    return out


def offsets(doc):
    """`page_marks` 의 불변식 — `0 ≤ off ≤ len(para.text)` · 단조 증가.

    속성으로 담는 대신 치르는 값이 이것이다 (`DECISIONS.md` D-33 비용 3).
    글자를 세는 경로가 둘이 되면 어긋나는데, 어긋나면 여기서 잡힌다.
    """
    bad = []
    for part in (doc.body,) + tuple(p.blocks for p in doc.parts):
        for block in walk(part):
            if not isinstance(block, ir0.Paragraph):
                continue
            for para in with_marks(block):
                marks = para.page_marks
                if not marks:
                    continue
                limit = len(para.text)
                for index, off in enumerate(marks):
                    if not 0 <= off <= limit:
                        bad.append("off=%d 가 [0, %d] 밖이다 (%r)"
                                   % (off, limit, para.text[:24]))
                    if index and off < marks[index - 1]:
                        bad.append("off 가 줄어든다 %s (%r)"
                                   % (list(marks), para.text[:24]))
    return bad


def source(path):
    out = collections.Counter()
    with zipfile.ZipFile(path) as z:
        # 파트를 관계로 찾는다 — 이름 정규식은 없앴다 (RQ 1-1).
        wanted = {p.name for p in parse.parse(path).parts}
        names = [n for n in z.namelist()
                 if n == "word/document.xml" or n in wanted]
        for name in names:
            root = ET.fromstring(z.read(name))
            body = root.find(W + "body") if name.endswith("document.xml") else root
            if body is None:
                continue
            out["문단"] += len(list(body.iter(W + "p")))
            out["표"] += len(list(body.iter(W + "tbl")))
            out["셀"] += len(list(body.iter(W + "tc")))
            # 차트도 `w:drawing` 안에 있다. 가르지 않으면 `Chart` 가 늘고
            # `Drawing` 이 줄어 **양쪽이 동시에 틀린다.**
            for node in body.iter(W + "drawing"):
                out["Chart" if node.find(".//" + C + "chart") is not None
                    else "Drawing"] += 1
            # `oMath` 가 `oMathPara` 안에 중첩된다. 둘 다 세면 두 번 센다.
            para = list(body.iter(M + "oMathPara"))
            nested = sum(len(list(x.iter(M + "oMath"))) for x in para)
            out["Math"] += (len(para) + len(list(body.iter(M + "oMath")))
                            - nested)
            out["Hyperlink"] += len(list(body.iter(W + "hyperlink")))
            out["Sdt"] += len(list(body.iter(W + "sdt")))
            # `w:br` 은 종류를 가리지 않고 센다 — IR0 의 `Break` 가 그렇다
            out["Break"] += len(list(body.iter(W + "br")))
            out["FootnoteRef"] += len(list(body.iter(W
                                                     + "footnoteReference")))
            out["PageMark"] += len(list(body.iter(W
                                                  + "lastRenderedPageBreak")))
            for t in body.iter(W + "t"):
                out["글자"] += len(t.text or "")
            if name.endswith("document.xml"):
                # 절은 본문에만 있다. 머리말·꼬리말 파트에서 세면 두 번 센다
                for node in body.iter(W + "sectPr"):
                    out["절"] += 1
                    found = node.find(W + "type")
                    out["절-%s" % (found.get(W + "val", "nextPage")
                                   if found is not None else "nextPage")] += 1
                for node in body.iter(W + "sectPr"):
                    cols = node.find(W + "cols")
                    if cols is None:
                        out["절-단"] += 1          # 선언 없으면 1 단
                        continue
                    try:
                        out["절-단"] += int(cols.get(W + "num", "1") or 1)
                    except ValueError:
                        out["절-단"] += 1
                    try:
                        out["절-단간격"] += int(cols.get(W + "space", "0")
                                             or 0)
                    except ValueError:
                        pass
                for para in body.iter(W + "p"):
                    props = para.find(W + "pPr")
                    if (props is not None
                            and props.find(W + "sectPr") is not None):
                        out["절-붙은곳"] += 1

        for name in sorted(z.namelist()):
            if not (name.startswith("word/charts/chart")
                    and name.endswith(".xml")):
                continue
            root = ET.fromstring(z.read(name))
            out["계열"] += len(list(root.iter(C + "ser")))
            # `c:pt` 는 캐시 안에만 있다. 계열 이름(`c:tx`)의 점은 빼야
            # IR0 쪽과 분모가 같다 — IR0 는 이름을 문자열로 꺼내 담는다.
            for ser in root.iter(C + "ser"):
                name_pts = 0
                tx = ser.find(C + "tx")
                if tx is not None:
                    name_pts = len(list(tx.iter(C + "pt")))
                out["차트점"] += len(list(ser.iter(C + "pt"))) - name_pts
    return out


def main():
    bad = 0
    loose = {}
    broken = []
    print("%-22s %-12s %8s %8s  %s" % ("문서", "항목", "원문", "IR0", ""))
    print("-" * 66)
    found = _docs()
    for path in found:
        doc = parse.parse(path)
        got, want = tally(doc), source(path)
        stem = unicodedata.normalize("NFC", os.path.basename(path))[:-5]

        # `절-<kind>` 는 문서마다 다르므로 고정 목록에 못 적는다. 양쪽에
        # 나타난 것을 전부 본다.
        #
        # **`CHECK` 에 이미 있는 것을 빼야 한다.** `절-붙은곳`·`절-단`·
        # `절-단간격` 이 같은 접두사를 쓰므로, 빼지 않으면 **한 줄이 두 번
        # 출력되고 손실도 두 번 세어진다** — 실측으로 겪었다
        dynamic = sorted(k for k in set(got) | set(want)
                         if k.startswith("절-") and k not in CHECK)
        for key in tuple(CHECK) + tuple(dynamic):
            # oMath 가 oMathPara 안에 중첩되면 원문 집계가 두 번 센다
            ok = got[key] == want[key]
            if not ok:
                bad += 1
            print("%-22s %-12s %8d %8d  %s"
                  % (stem, key, want[key], got[key], "" if ok else "<<< 손실"))
        print("%-22s %-12s %8s %8d" % ("", "속성", "-", got["속성"]))

        # **처분하지 않은 key.** 비교 목록에도 없고 허용 목록에도 없으면
        # 전사가 조용히 검사 밖으로 나간다
        for key in got:
            if key in CHECK or key in ALLOW or key in dynamic:
                continue
            loose.setdefault(key, []).append(stem)

        broken.extend("%s — %s" % (stem, line) for line in offsets(doc))
        print()

    print("문서 %d개 · 손실 %d건" % (len(found), bad))
    print()
    print("── 대조하지 않는 key (사유 있음) ──")
    for key in sorted(ALLOW):
        print("   %-8s %s" % (key, ALLOW[key]))
    if loose:
        print()
        print("── **처분하지 않은 key** ──")
        for key in sorted(loose):
            print("   %-14s %d문서 — `CHECK` 에 넣거나 `ALLOW` 에 사유를"
                  " 적어야 한다" % (key, len(loose[key])))
    if broken:
        print()
        print("── **`page_marks` 불변식 위반** ──")
        for line in broken[:12]:
            print("   %s" % line)
    return 1 if (bad or loose or broken) else 0


if __name__ == "__main__":
    sys.exit(main())
