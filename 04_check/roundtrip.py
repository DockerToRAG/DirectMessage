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

import atexit
import collections
import glob
import os
import re
import shutil
import sys
import tempfile
import unicodedata
import xml.etree.ElementTree as ET
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import ir0, parse          # noqa: E402


def _scratch() -> str:
    """증인 `.docx` 를 쓸 임시 디렉터리. **부를 때마다 새로** 만들고 실행이
    끝나면 지운다 — 고정 자리(`w2m_*`)에 쓰면 검사 모음 두 벌을 함께 돌릴 때
    서로의 파일을 덮어 거짓 빨간불이 난다 (Q-59a C1)."""
    where = tempfile.mkdtemp(prefix="w2m_roundtrip_")
    atexit.register(shutil.rmtree, where, True)
    return where


W = parse.W
M = parse.M
A = parse.A
C = parse.C
# **`MC` 가 빠져 있었다.** `source()` 의 `mc:Fallback` 분기(D-53)가 이것을
# 쓰는데 정의가 없어서, 그 분기에 닿는 순간 `NameError` 로 터졌다. 우리
# 코퍼스에 `mc:AlternateContent` 를 담은 문서가 **하나도 없어서** 닿은 적이
# 없었고(D-53 측정: "우리 11문서는 상자 0개"), `textbox_sample.docx` 가
# 처음 닿았다. 이름공간 URI 는 OOXML 이 정한 외부 상수이므로 위 넷과 같이
# `parse` 에서 받는다 — 두 벌로 적으면 어긋났을 때 대조가 무의미해진다
MC = parse.MC

# 원문과 대조하는 key. 순서대로 출력한다
CHECK = ("문단", "표", "셀", "글자", "Drawing", "Chart", "계열", "차트점",
         "Math", "Sdt", "Hyperlink", "Break", "FootnoteRef", "EndnoteRef",
         "PageMark",
         "Embed", "표스타일", "표스타일조건부",
         "Field", "BookStart", "BookEnd", "NoteId", "NoteIdSum",
         "절", "절-붙은곳", "절-단", "절-단간격", "상자글자",
         "기본표스타일", "문서기본간격")

# **알려진 실패** (D-61 과 같은 꼴). `(문서, key, 손실 폭, F 번호)` 이고
# **그 폭까지만** 봐준다 — 폭을 넘으면 빨간불이다. 수치를 빼면 손실이
# 4 에서 400 으로 늘어도 통과한다.
#
# 목록에 **없는** 손실만 빨간불이 되게 하는 것이 이 장치의 뜻이다.
# 고친 뒤 지우는 것을 잊으면 `stale` 이 드러낸다.
KNOWN = (
    # `w:pict` 는 안에 무엇이 들었든 `ir0.Math` 로 담긴다 — 원문 쪽은
    # `m:oMath` 만 세므로 그만큼 IR₀ 가 많다 (건별 원인 Q-20 · F-121)
    ("tdf81345", "Math", -10, "F-121"),
    ("tdf164065", "Math", -1, "F-121"),
    ("자동번호_시험문서", "Math", -1, "F-121"),
)


def known_as(stem: str, key: str, gap: int) -> str:
    """그 손실이 **알려진 실패**인가. 맞으면 F 번호, 아니면 빈 글자.

    `gap` 은 `원문 − IR₀` 다. 부호까지 본다 — `Math` 는 IR₀ 가 **더**
    세므로 음수이고, 그 방향이 뒤집히면 다른 결함이다.
    """
    for want_stem, want_key, want_gap, code in KNOWN:
        if stem == want_stem and key == want_key and gap == want_gap:
            return code
    return ""


def stale_known(seen) -> list:
    """발화하지 않은 `KNOWN` 항목 — **낡은 항목**.

    결함을 고친 뒤 지우는 것을 잊으면 그 항목이 조용히 남아, 뒤에 같은
    자리가 **다른 원인**으로 깨질 때 알려진 실패로 숨긴다 (D-61).
    """
    return [one for one in KNOWN if one[:3] not in seen]


# 대조하지 않는 key. **사유 없이 넣지 않는다.**
ALLOW = {
    "Run": "`_run` 이 한 `w:r` 을 여러 인라인으로 쪼갠다 (글자·그림·탭·br)"
           " — 원문 `w:r` 수와 분모가 다르다. 글자는 `글자` 가 센다",
    "속성": "`_props` 의 `pPr/rPr` 평탄화 규칙을 원문 쪽에서 복제해야"
            " 한다. 선언 수는 `속성` 으로 출력만 한다",
    "스타일서식": "문단 스타일의 `basedOn` 사슬과 기본 문단 스타일 대체를 원문"
               " 쪽에서 복제해야 한다 (D-157 — `space_before` 처럼 합성한"
               " 값이다). 합성 규칙은 `probe_format` 증인이 글자로 지킨다",
    "번호들여쓰기": "`numId` 마다 `lvlOverride` · `numStyleLink` 를 풀어 수준을"
                 " 합성한다 — 원문 쪽에서 그 합성을 복제해야 한다 (D-157)."
                 " `probe_format` 증인이 글자로 지킨다",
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


def _deep_text(block) -> int:
    """블록 하나가 담은 **모든** 글자 수. 상자 안 표의 셀까지 센다."""
    if isinstance(block, ir0.Paragraph):
        return len(block.text)
    if isinstance(block, ir0.Table):
        return sum(_deep_text(b) for r in block.rows for c in r.cells
                   for b in c.blocks)
    if isinstance(block, ir0.Sdt):
        return sum(_deep_text(b) for b in block.blocks)
    return 0


def _note_key(ident) -> int:
    """`w:id` 를 더할 수 있는 수로. 숫자가 아니면 0 이다.

    합을 세는 이유는 **개수만으로는 id 가 바뀌어도 통과**하기 때문이다.
    id 를 버리고 0,1,2… 로 다시 매기면 개수는 같고 합이 달라진다.
    """
    try:
        return int(ident)
    except (TypeError, ValueError):
        return 0


def tally(doc):
    out = collections.Counter()
    # 붙일 문단이 없던 책갈피 (F8-1). 빼면 원문보다 적게 세어진다
    for mark in doc.bookmarks:
        out["BookStart" if mark.kind == "start" else "BookEnd"] += 1
    # **각주 묶음의 `w:id`** (D-62 · F-1). 래퍼를 펴면서 버리던 값이고,
    # 세지 않으면 다시 버려져도 이 검사가 통과한다
    for part in doc.parts:
        for note in part.notes:
            out["NoteId"] += 1
            out["NoteIdSum"] += _note_key(note.ident)
    for part in (doc.body,) + tuple(p.blocks for p in doc.parts):
        for block in walk(part):
            if isinstance(block, ir0.Paragraph):
                out["문단"] += 1
                # **출처 속성으로 센다** (D-53) — 펼친 뒤에는 원문 자리를
                # 알 수 없으므로 블록에 적힌 출처가 유일한 근거다
                if getattr(block, "origin", "") == "textbox":
                    out["상자글자"] += len(block.text)
                # **속성이라 `type().__name__` 으로 자동 생성되지 않는다.**
                # 명시적으로 세지 않으면 전사가 틀려도 이 검사가 통과한다
                out["PageMark"] += sum(len(p.page_marks)
                                       for p in with_marks(block))
                # **필드와 책갈피도 속성이다** (F8-1). 필드는 조각이 여러
                # 문단에 걸리므로 **`opens` 로 센다** — 필드 하나가 정확히
                # 한 번 열린다. `ident` 로 세면 루트마다 번호가 1 부터
                # 다시 시작해 본문과 파트가 겹친다
                for one in with_marks(block):
                    out["Field"] += sum(1 for f in one.fields if f.opens)
                    for mark in one.bookmarks:
                        out["BookStart" if mark.kind == "start"
                            else "BookEnd"] += 1
                for item in inlines(block):
                    # 미주 참조는 `FootnoteRef` 와 같은 노드이고 종류가
                    # 가른다 (D-140) — 원문 `w:endnoteReference` 와 맞댄다
                    if (isinstance(item, ir0.FootnoteRef)
                            and item.kind == "endnote"):
                        out["EndnoteRef"] += 1
                    else:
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
                out["스타일서식"] += _format_count(block.style.format)
            elif isinstance(block, ir0.Table):
                out["표"] += 1
                if getattr(block, "origin", "") == "textbox":
                    # **상자 안 표의 글자는 셀에 있다.** 셀 문단에는 출처가
                    # 붙지 않으므로(최상위 블록만 붙는다) 통째로 센다
                    out["상자글자"] += _deep_text(block)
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
    # **표 스타일의 테두리 선언** (D-90). 조건부는 **합으로** 센다 —
    # 있는지만 보면 종류 하나가 빠져도 통과한다
    for one in doc.table_styles:
        out["표스타일"] += 1
        out["표스타일조건부"] += len(one.cond)
        # **기본 표 스타일 표시** (D-157) — 표 스타일이 없는 표가 쓴다
        out["기본표스타일"] += 1 if one.default else 0
    # **문단 서식 선언** (D-157). 문서 기본값은 원문에서 독립으로 센다 ·
    # 번호 수준은 합성이라 출력만 한다
    out["문서기본간격"] += _format_count(doc.para_defaults)
    for one in doc.numbering_defs:
        for level in one.levels:
            out["번호들여쓰기"] += _format_count(level.ind)
    return out


def _format_count(form) -> int:
    """`ParaFormat` 이 담은 선언 수 (D-157). `line_rule` 은 빈 글자가 없음이다."""
    return (sum(1 for value in (form.before, form.after, form.line, form.left,
                                form.right, form.first_line, form.hanging)
                if value is not None)
            + (1 if form.line_rule else 0))


def _is_int(text) -> bool:
    """정수로 읽히는가. 읽히지 않는 선언은 IR₀ 가 담지 않는다 (D-157)."""
    try:
        int(text)
    except (TypeError, ValueError):
        return False
    return True


def _declared(ppr) -> int:
    """`w:pPr` 하나가 선언한 간격 · 들여쓰기 수 — **원문에서 센다** (D-157).

    `lineRule` 은 `line` 과 한 짝이라 `line` 이 읽힐 때만 센다. `left` 와
    `start`(판마다 다른 이름)는 하나로, `right` 와 `end` 도 하나로 센다.
    """
    if ppr is None:
        return 0
    count = 0
    spacing = ppr.find(W + "spacing")
    if spacing is not None:
        count += sum(1 for name in ("before", "after", "line")
                     if _is_int(spacing.get(W + name)))
        if (_is_int(spacing.get(W + "line"))
                and spacing.get(W + "lineRule")):
            count += 1
    ind = ppr.find(W + "ind")
    if ind is not None:
        for names in (("left", "start"), ("right", "end"), ("firstLine",),
                      ("hanging",)):
            count += 1 if any(_is_int(ind.get(W + name))
                              for name in names) else 0
    return count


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
            # **각주 묶음의 `w:id`** (D-62 · F-1). 개수와 **합**을 함께
            # 센다 — 개수만 보면 id 를 0,1,2… 로 다시 매겨도 통과한다
            for tag in ("footnote", "endnote", "comment"):
                for node in root.findall(W + tag):
                    out["NoteId"] += 1
                    out["NoteIdSum"] += _note_key(node.get(W + "id"))
            body = root.find(W + "body") if name.endswith("document.xml") else root
            if body is None:
                continue

            # **`mc:Fallback` 안은 집계에서 전부 뺀다** (D-53).
            #
            # `mc:AlternateContent` 는 같은 상자를 `Choice`(DrawingML)와
            # `Fallback`(VML) 로 **두 벌** 적고, `parse` 는 `Choice` 만
            # 읽는다. 그래서 원문 쪽도 `Fallback` 을 빼야 분모가 같다.
            #
            # 전에는 `상자글자` 하나만 뺐고 나머지 집계는 두 벌을 셌다.
            # 그 결함이 **우리 코퍼스에 `mc:AlternateContent` 가 0건**
            # 이어서 드러나지 않았다. `textbox_sample.docx` 가 처음
            # 드러냈다 — 문단 `38 → 23` · 표 `2 → 1` · 셀 `12 → 6` ·
            # 글자 `452 → 381` 이 전부 "손실" 로 나왔고, `Fallback` 안
            # (문단 15 · 표 1 · 셀 6 · 글자 71)을 빼면 **전부 일치**한다.
            blocked = set()
            for shadow in body.iter(MC + "Fallback"):
                for node in shadow.iter():
                    blocked.add(id(node))

            def scan(tag, _body=body, _blocked=blocked):
                """`mc:Fallback` 밖의 요소만 낸다."""
                return [node for node in _body.iter(tag)
                        if id(node) not in _blocked]

            # **상자 글자** — `w:txbxContent` 의 글자 수 (D-53). 본문
            # 파트만 센다 — 머리말·꼬리말의 상자는 전사하지 않는 정책이다
            if name.endswith("document.xml"):
                for box in scan(W + "txbxContent"):
                    # **탭도 글자다** — `_run` 이 `w:tab` 을 `"\t"` 로
                    # 전사하므로 `w:t` 만 세면 IR₀ 쪽이 더 많아진다
                    out["상자글자"] += sum(len(t.text or "")
                                        for t in box.iter(W + "t"))
                    out["상자글자"] += len(list(box.iter(W + "tab")))
            out["문단"] += len(list(scan(W + "p")))
            out["표"] += len(list(scan(W + "tbl")))
            out["셀"] += len(list(scan(W + "tc")))
            # 차트도 `w:drawing` 안에 있다. 가르지 않으면 `Chart` 가 늘고
            # `Drawing` 이 줄어 **양쪽이 동시에 틀린다.**
            for node in scan(W + "drawing"):
                out["Chart" if node.find(".//" + C + "chart") is not None
                    else "Drawing"] += 1
            # `oMath` 가 `oMathPara` 안에 중첩된다. 둘 다 세면 두 번 센다.
            para = list(scan(M + "oMathPara"))
            nested = sum(len(list(x.iter(M + "oMath"))) for x in para)
            out["Math"] += (len(para) + len(list(scan(M + "oMath")))
                            - nested)
            out["Hyperlink"] += len(list(scan(W + "hyperlink")))
            out["Sdt"] += len(list(scan(W + "sdt")))
            # `w:br` 은 종류를 가리지 않고 센다 — IR0 의 `Break` 가 그렇다
            out["Break"] += len(list(scan(W + "br")))
            out["FootnoteRef"] += len(scan(W + "footnoteReference"))
            # 미주 참조 (D-140 · Q-97). 각주와 `w:id` 공간이 따로다
            out["EndnoteRef"] += len(scan(W + "endnoteReference"))
            # **`o:OLEObject` 가 있는 `w:object` 만 개체다** (D-83).
            # VML 도형만 든 `w:object` 는 개체가 아니고 그 경로는 F-4 다
            out["Embed"] += sum(
                1 for node in scan(W + "object")
                if node.find("{urn:schemas-microsoft-com:office:office}"
                             "OLEObject") is not None)
            out["PageMark"] += len(scan(W + "lastRenderedPageBreak"))
            # 복합 필드는 `begin` 하나가 필드 하나다. 간단 필드는 그 원소가
            # 필드 하나다
            out["Field"] += sum(1 for node in scan(W + "fldChar")
                                if node.get(W + "fldCharType") == "begin")
            out["Field"] += len(list(scan(W + "fldSimple")))
            out["BookStart"] += len(list(scan(W + "bookmarkStart")))
            out["BookEnd"] += len(list(scan(W + "bookmarkEnd")))
            for t in scan(W + "t"):
                out["글자"] += len(t.text or "")
            if name.endswith("document.xml"):
                # 절은 본문에만 있다. 머리말·꼬리말 파트에서 세면 두 번 센다
                for node in scan(W + "sectPr"):
                    out["절"] += 1
                    found = node.find(W + "type")
                    out["절-%s" % (found.get(W + "val", "nextPage")
                                   if found is not None else "nextPage")] += 1
                for node in scan(W + "sectPr"):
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
                for para in scan(W + "p"):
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
    # **표 스타일** — `w:tblPr` 나 `w:tblStylePr` 를 든 `w:style` 만 센다.
    # IR₀ 쪽(`parse._table_styles`)이 그 조건으로 모은다
    try:
        with zipfile.ZipFile(path) as box:
            if "word/styles.xml" in box.namelist():
                root = ET.fromstring(box.read("word/styles.xml"))
                # 기본 표 스타일 — `w:type="table"` 이고 `w:default` 가 켜진
                # **첫** 스타일 (D-157). 켬/끔은 글자로 적는다 (§6.5)
                default = next(
                    (node.get(W + "styleId") or "" for node in
                     root.findall(W + "style")
                     if node.get(W + "type") == "table"
                     and node.get(W + "default") not in (None, "0", "false",
                                                         "off")), "")
                for node in root.findall(W + "style"):
                    if (node.find(W + "tblPr") is None
                            and node.find(W + "tblStylePr") is None):
                        continue
                    out["표스타일"] += 1
                    out["표스타일조건부"] += sum(
                        1 for part in node.findall(W + "tblStylePr")
                        if part.get(W + "type"))
                    if default and node.get(W + "styleId") == default:
                        out["기본표스타일"] += 1
                out["문서기본간격"] += _declared(root.find(
                    W + "docDefaults/" + W + "pPrDefault/" + W + "pPr"))
    except (zipfile.BadZipFile, KeyError, OSError, ET.ParseError):
        pass
    return out


def probe() -> list:
    """합성 증인 — **`mc:Choice` 만 읽고 `Fallback` 은 안 읽는가** (D-53).

    기댓값을 글자로 적는다 (§6.5). `mc:AlternateContent` 는 같은 상자를
    두 벌 적으므로 둘 다 읽으면 글자가 **두 벌**이 된다.

        <w:p>
          <w:r><mc:AlternateContent>
            <mc:Choice>  …<w:txbxContent><w:p>CHOICE</w:p></w:txbxContent>
            <mc:Fallback>…<w:txbxContent><w:p>FALLBACK</w:p></w:txbxContent>
          </mc:AlternateContent></w:r>
          <w:r><w:t>본문</w:t></w:r>
        </w:p>

    기대 — 상자 블록 **1개** · 글자 `"CHOICE"` · 앵커 `"0"`(바로 앞 문단).
    """
    xml = (
        '<w:p xmlns:w="%s" xmlns:mc="%s">'
        '<w:r><mc:AlternateContent>'
        '<mc:Choice Requires="wps"><w:drawing><w:txbxContent>'
        '<w:p><w:r><w:t>CHOICE</w:t></w:r></w:p>'
        '</w:txbxContent></w:drawing></mc:Choice>'
        '<mc:Fallback><w:pict><w:txbxContent>'
        '<w:p><w:r><w:t>FALLBACK</w:t></w:r></w:p>'
        '</w:txbxContent></w:pict></mc:Fallback>'
        '</mc:AlternateContent></w:r>'
        '<w:r><w:t>본문</w:t></w:r></w:p>'
        % (W[1:-1], parse.MC[1:-1]))
    holder = ET.fromstring('<w:body xmlns:w="%s">%s</w:body>'
                           % (W[1:-1], xml.split("?>")[-1]))
    got = parse._blocks(holder, True)
    bad = []
    boxed = [b for b in got if getattr(b, "origin", "") == "textbox"]
    if len(boxed) != 1:
        bad.append("증인 — 상자 블록이 %d개다 (기대 1). **`Fallback` 을 함께"
                   " 읽으면 2개가 된다**" % len(boxed))
        return bad
    if boxed[0].text != "CHOICE":
        bad.append("증인 — 상자 글자가 %r 다 (기대 'CHOICE')" % boxed[0].text)
    if boxed[0].anchor != "0":
        bad.append("증인 — 앵커가 %r 다 (기대 '0' — 바로 앞 문단)"
                   % boxed[0].anchor)
    if len(got) != 2 or got[0].text != "본문":
        bad.append("증인 — 블록 열이 %s 다 (기대 [앵커 문단, 상자])"
                   % [getattr(b, "text", "?")[:8] for b in got])
    return bad


# ── 상자 번호 증인의 기댓값. **글자로 적는다** (§6.5) ─────────────────
#
# 앵커 문단 하나가 상자 **둘**을 담고, 둘째 상자의 문단이 다시 상자 하나를
# 담는다 (중첩). `box` 는 앵커 문단의 상자 가운데 몇 번째인가다 (D-138).
# 안쪽 상자의 블록은 **바깥 상자의 번호**를 받는다 — `anchor` 가 바깥
# 앵커로 덮이는 것과 같은 접힘이다.
#
#     글자   box
#     본문   ""     앵커 문단 — 펼친 블록이 아니다
#     A      "0"    첫째 상자
#     B      "1"    둘째 상자
#     IN     "1"    둘째 상자 안의 상자 — 자기 색인 "0" 이 아니다
BOX_WITNESS = (("본문", ""), ("A", "0"), ("B", "1"), ("IN", "1"))


def probe_box() -> list:
    """합성 증인 — **펼친 블록이 몇 번째 상자에서 왔는가** (D-138).

    `probe()` 의 증인은 상자가 하나라 번호를 가르지 못한다. 상자 둘과
    중첩 하나를 둔다.
    """
    box = '<w:r><w:drawing><w:txbxContent>%s</w:txbxContent></w:drawing></w:r>'
    para = '<w:p><w:r><w:t>%s</w:t></w:r>%s</w:p>'
    nested = box % (para % ("IN", ""))
    anchor = para % ("본문", box % (para % ("A", ""))
                     + box % (para % ("B", nested)))
    holder = ET.fromstring('<w:body xmlns:w="%s">%s</w:body>'
                           % (W[1:-1], anchor))
    got = tuple((getattr(b, "text", "?"), getattr(b, "box", "?"))
                for b in parse._blocks(holder, True))
    if got != BOX_WITNESS:
        return ["증인 — (글자, box) 가 %s 다 (기대 %s)" % (got, BOX_WITNESS)]
    return []


# ── 원문 집계 쪽 증인의 기댓값. **글자로 적는다** (§6.5) ─────────────
#
# 합성 문서는 `probe()` 와 같은 꼴이다 — 앵커 문단 하나가 `mc:Choice`
# (`CHOICE`)와 `mc:Fallback`(`FALLBACK`)을 두 벌 담고 본문 글자 `본문` 을
# 가진다. D-53 이 `Fallback` 을 읽지 않으므로 **원문 집계에서도 빼야**
# 양쪽 분모가 같다.
#
#     문단   앵커 1 + Choice 안 1            = 2
#     글자   "CHOICE"(6) + "본문"(2)         = 8
#     상자글자 "CHOICE"                      = 6
#
# `Fallback` 을 함께 세면 문단 **3** · 글자 **16** 이 된다.
#
# **`Drawing` 은 보지 않는다.** 처음에 `1` 로 적었다가 IR₀ 가 `0` 을 내는
# 것을 봤다. 합성한 `<w:drawing>` 에 그림 구조(`a:graphic`·`r:embed`)가
# 없어서 `parse` 가 미디어로 담지 않는 것이고 **그쪽이 옳다** — 텍스트
# 상자를 감싼 `w:drawing` 은 그림이 아니다. 실제 문서에서는 맞는다
# (`textbox_sample.docx` 가 `Drawing 11 = 11`). 이 증인의 질문은
# "원문 집계가 `Fallback` 을 빼는가" 하나이고 `Drawing` 은 그와 무관하다.
SOURCE_WITNESS = (("문단", 2), ("글자", 8), ("상자글자", 6))


def _witness_docx() -> str:
    """`mc:AlternateContent` 를 담은 최소 문서. 원문 집계용이라 **파일**이
    필요하다 — `source()` 가 경로를 받아 zip 을 연다.
    """
    inner = (
        '<w:r><mc:AlternateContent>'
        '<mc:Choice Requires="wps"><w:drawing><w:txbxContent>'
        '<w:p><w:r><w:t>CHOICE</w:t></w:r></w:p>'
        '</w:txbxContent></w:drawing></mc:Choice>'
        '<mc:Fallback><w:pict><w:txbxContent>'
        '<w:p><w:r><w:t>FALLBACK</w:t></w:r></w:p>'
        '</w:txbxContent></w:pict></mc:Fallback>'
        '</mc:AlternateContent></w:r>'
        '<w:r><w:t>\ubcf8\ubb38</w:t></w:r>')
    head = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<w:document xmlns:w="%s" xmlns:mc="%s"><w:body>'
            % (W[1:-1], parse.MC[1:-1]))
    types = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
             '<Types xmlns="http://schemas.openxmlformats.org/package/2006/'
             'content-types"><Default Extension="xml" ContentType='
             '"application/xml"/><Override PartName="/word/document.xml" '
             'ContentType="application/vnd.openxmlformats-officedocument.'
             'wordprocessingml.document.main+xml"/></Types>')
    rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/'
            '2006/relationships"><Relationship Id="rId1" Type="http://schemas.'
            'openxmlformats.org/officeDocument/2006/relationships/'
            'officeDocument" Target="word/document.xml"/></Relationships>')
    where = _scratch()
    path = os.path.join(where, "alt_content.docx")
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("[Content_Types].xml", types)
        zf.writestr("_rels/.rels", rels)
        zf.writestr("word/document.xml",
                    head + "<w:p>" + inner + "</w:p></w:body></w:document>")
    return path


def probe_source() -> list:
    """**원문 집계도 `mc:Fallback` 을 빼는가** (D-53).

    `probe()` 는 `parse._blocks` 만 불러 **IR₀ 쪽**을 본다. 그래서 원문
    집계가 `Fallback` 을 함께 세는 결함을 볼 수 없었다 — 대조의 한쪽에만
    증인이 있었던 것이다. 실측으로 겪었다: `textbox_sample.docx` 가 문단
    `38 → 23` 으로 "손실" 로 나왔고, `Fallback` 안 15개를 빼면 `23 = 23`
    이다.

    여기서는 `source()` 와 `tally()` 를 **둘 다** 부르고 양쪽을 기댓값과
    견준다.
    """
    path = _witness_docx()
    want = dict(SOURCE_WITNESS)
    got_src = source(path)
    got_ir0 = tally(parse.parse(path))
    bad = []
    print()
    print("## 증인 — 원문 집계가 `mc:Fallback` 을 빼는가 (D-53)")
    print("   %-10s %6s %6s %6s" % ("항목", "기대", "원문", "IR0"))
    for key, want_n in SOURCE_WITNESS:
        print("   %-10s %6d %6d %6d"
              % (key, want_n, got_src.get(key, 0), got_ir0.get(key, 0)))
    for key, want_n in SOURCE_WITNESS:
        if got_src.get(key, 0) != want_n:
            bad.append("증인 — 원문 집계 %s 가 %d 다 (기대 %d). "
                       "**`mc:Fallback` 을 함께 세고 있다**"
                       % (key, got_src.get(key, 0), want_n))
        if got_ir0.get(key, 0) != want_n:
            bad.append("증인 — IR₀ 집계 %s 가 %d 다 (기대 %d)"
                       % (key, got_ir0.get(key, 0), want_n))
    return bad


# ── 미주 참조 증인의 기댓값. **글자로 적는다** (§6.5) ───────────────
#
# 각주와 미주는 `w:id` 공간이 따로다 — 같은 `w:id="1"` 이 각주에도 미주에도
# 있다 (`notes.docx` 가 그렇다). 본문 문단 하나가 각주 1 · 미주 1 · 미주 3 을
# 차례로 쓴다. 파트에는 글자 없는 래퍼(−1 · 0)도 둔다.
#
#     원문   footnoteReference 1 · endnoteReference 2
#     IR₀    FootnoteRef 셋 — 종류와 id 가 (각주 1) (미주 1) (미주 3)
#
# 미주 참조를 버리면 IR₀ 의 `EndnoteRef` 가 0 이고, 종류를 잃으면(미주를 각주로
# 담으면) `FootnoteRef` 가 3 이다.
NOTE_COUNTS = (("FootnoteRef", 1), ("EndnoteRef", 2))
NOTE_KINDS = (("footnote", "1"), ("endnote", "1"), ("endnote", "3"))


def _notes_docx() -> str:
    """각주 · 미주를 담은 최소 문서. 원문 집계용이라 **파일**이 필요하다."""
    head = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    rel = ("http://schemas.openxmlformats.org/officeDocument/2006/"
           "relationships/")

    def run(body):
        return '<w:r><w:t xml:space="preserve">%s</w:t></w:r>' % body

    def notes(tag, items):
        out = ""
        for ident, body in items:
            inner = run(body) if body else "<w:r><w:%s/></w:r>" % (
                "separator" if ident == "-1" else "continuationSeparator")
            out += '<w:%s w:id="%s"><w:p>%s</w:p></w:%s>' % (tag, ident,
                                                              inner, tag)
        return out

    body = ("<w:p>" + run("본문 가")
            + '<w:r><w:footnoteReference w:id="1"/></w:r>' + run(" 나")
            + '<w:r><w:endnoteReference w:id="1"/></w:r>' + run(" 다")
            + '<w:r><w:endnoteReference w:id="3"/></w:r>' + run(".")
            + "</w:p>")
    files = (
        ("[Content_Types].xml",
         head + '<Types xmlns="http://schemas.openxmlformats.org/package/'
         '2006/content-types"><Default Extension="xml" ContentType='
         '"application/xml"/></Types>'),
        ("_rels/.rels",
         head + '<Relationships xmlns="http://schemas.openxmlformats.org/'
         'package/2006/relationships"><Relationship Id="rId1" Type="%s'
         'officeDocument" Target="word/document.xml"/></Relationships>'
         % rel),
        ("word/_rels/document.xml.rels",
         head + '<Relationships xmlns="http://schemas.openxmlformats.org/'
         'package/2006/relationships"><Relationship Id="rId1" Type="%s'
         'footnotes" Target="footnotes.xml"/><Relationship Id="rId2" '
         'Type="%sendnotes" Target="endnotes.xml"/></Relationships>'
         % (rel, rel)),
        ("word/document.xml",
         head + '<w:document xmlns:w="%s"><w:body>%s</w:body></w:document>'
         % (W[1:-1], body)),
        ("word/footnotes.xml",
         head + '<w:footnotes xmlns:w="%s">%s</w:footnotes>'
         % (W[1:-1], notes("footnote", (("-1", ""), ("0", ""),
                                        ("1", "각주 글"))))),
        ("word/endnotes.xml",
         head + '<w:endnotes xmlns:w="%s">%s</w:endnotes>'
         % (W[1:-1], notes("endnote", (("-1", ""), ("0", ""),
                                       ("1", "미주 글"), ("3", "미주 셋"))))),
    )
    where = _scratch()
    path = os.path.join(where, "notes.docx")
    with zipfile.ZipFile(path, "w") as zf:
        for name, data in files:
            zf.writestr(name, data)
    return path


def probe_notes() -> list:
    """합성 증인 — **미주 참조를 각주와 갈라 옮기는가** (D-140 · Q-97)."""
    path = _notes_docx()
    doc = parse.parse(path)
    got_src, got_ir0 = source(path), tally(doc)
    bad = []
    for key, want in NOTE_COUNTS:
        if got_src.get(key, 0) != want:
            bad.append("증인 — 원문 집계 %s 가 %d 다 (기대 %d)"
                       % (key, got_src.get(key, 0), want))
        if got_ir0.get(key, 0) != want:
            bad.append("증인 — IR₀ 집계 %s 가 %d 다 (기대 %d)"
                       % (key, got_ir0.get(key, 0), want))
    if bad:
        return bad
    kinds = tuple((item.kind, item.ident) for block in walk(doc.body)
                  if isinstance(block, ir0.Paragraph)
                  for item in inlines(block)
                  if isinstance(item, ir0.FootnoteRef))
    if kinds != NOTE_KINDS:
        bad.append("증인 — IR₀ 참조의 (종류, id) 가 %s 다 (기대 %s)"
                   % (kinds, NOTE_KINDS))
    return bad


# ── 문단 서식 증인의 기댓값. **글자로 적는다** (§6.5) ───────────────
#
# 스타일 넷과 문서 기본값 · 번호 정의 하나를 둔 문서다 (D-157).
#
#     docDefaults   after 160 · line 259 auto · ind start 11
#     Normal        기본 문단 스타일 · after 120
#     Base          before 240 · line 360 exact · ind left 720 hanging 360
#     Child         basedOn Base · line 300(lineRule 없음) · ind end 100
#     TableNormal   기본 표 스타일 · Grid 는 basedOn TableNormal
#
# 문단 넷 — pStyle 없음 · Child · 없는 스타일 · Normal. `Child` 의 줄 간격은
# **`line` 을 선언한 층의 `lineRule`** 을 쓴다 — 부모의 `exact` 를 물려받으면
# `"exact"` 가 된다. `after` 는 Child 사슬에 없다 — 기본 문단 스타일의 120 을
# 가져오면 안 된다(사슬의 뿌리는 docDefaults 이고 Normal 이 아니다).
# pStyle 없는 문단의 `space_before` 는 **비어 있다**(D0 · 제목 판정이 읽는다).
#
#     (ident, default, space_before,
#      (before, after, line, line_rule, left, right, first_line, hanging))
FORMAT_PARAS = (
    ("", True, None, (None, 120, None, "", None, None, None, None)),
    ("Child", False, 240, (240, None, 300, "", 720, 100, None, 360)),
    ("Missing", True, None, (None, 120, None, "", None, None, None, None)),
    ("Normal", True, None, (None, 120, None, "", None, None, None, None)))
FORMAT_DEFAULTS = (None, 160, 259, "auto", 11, None, None, None)
FORMAT_TABLES = (("TableNormal", True), ("Grid", False))
# 번호 — numId 1 은 abstractNum 그대로 · numId 2 는 0 수준을 `lvlOverride/w:lvl`
# 로 덮는다(그 정의가 수준을 **통째로** 대신한다 — `hanging` 도 없다).
# 1 수준은 `w:start` 로 적었다
FORMAT_LEVELS = (("1", 0, (720, None, None, 360)), ("1", 1, (1440, None, None,
                                                              None)),
                 ("2", 0, (999, None, None, None)), ("2", 1, (1440, None,
                                                              None, None)))


def _format_docx() -> str:
    """문단 서식 선언을 담은 최소 문서 (D-157)."""
    head = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    ns = 'xmlns:w="%s"' % W[1:-1]

    def para(style, text):
        pr = ('<w:pPr><w:pStyle w:val="%s"/></w:pPr>' % style) if style else ""
        return "<w:p>%s<w:r><w:t>%s</w:t></w:r></w:p>" % (pr, text)

    styles = (
        '<w:docDefaults><w:pPrDefault><w:pPr>'
        '<w:spacing w:after="160" w:line="259" w:lineRule="auto"/>'
        '<w:ind w:start="11"/></w:pPr></w:pPrDefault></w:docDefaults>'
        '<w:style w:type="paragraph" w:default="1" w:styleId="Normal">'
        '<w:name w:val="Normal"/><w:pPr><w:spacing w:after="120"/></w:pPr>'
        '</w:style>'
        '<w:style w:type="paragraph" w:styleId="Base"><w:name w:val="Base"/>'
        '<w:pPr><w:spacing w:before="240" w:line="360" w:lineRule="exact"/>'
        '<w:ind w:left="720" w:hanging="360"/></w:pPr></w:style>'
        '<w:style w:type="paragraph" w:styleId="Child"><w:name w:val="Child"/>'
        '<w:basedOn w:val="Base"/><w:pPr><w:spacing w:line="300"/>'
        '<w:ind w:end="100"/></w:pPr></w:style>'
        '<w:style w:type="table" w:default="1" w:styleId="TableNormal">'
        '<w:name w:val="Normal Table"/><w:tblPr><w:tblCellMar>'
        '<w:left w:w="108" w:type="dxa"/></w:tblCellMar></w:tblPr></w:style>'
        '<w:style w:type="table" w:styleId="Grid"><w:name w:val="Grid"/>'
        '<w:basedOn w:val="TableNormal"/><w:tblPr/></w:style>')

    def lvl(index, text, ind):
        return ('<w:lvl w:ilvl="%d"><w:numFmt w:val="decimal"/>'
                '<w:lvlText w:val="%s"/><w:pPr><w:ind %s/></w:pPr></w:lvl>'
                % (index, text, ind))

    numbering = (
        '<w:abstractNum w:abstractNumId="1">'
        + lvl(0, "%1.", 'w:left="720" w:hanging="360"')
        + lvl(1, "%2.", 'w:start="1440"') + '</w:abstractNum>'
        '<w:num w:numId="1"><w:abstractNumId w:val="1"/></w:num>'
        '<w:num w:numId="2"><w:abstractNumId w:val="1"/>'
        '<w:lvlOverride w:ilvl="0">' + lvl(0, "%1)", 'w:left="999"')
        + '</w:lvlOverride></w:num>')
    files = (
        ("[Content_Types].xml",
         head + '<Types xmlns="http://schemas.openxmlformats.org/package/'
         '2006/content-types"><Default Extension="xml" ContentType='
         '"application/xml"/></Types>'),
        ("_rels/.rels",
         head + '<Relationships xmlns="http://schemas.openxmlformats.org/'
         'package/2006/relationships"><Relationship Id="rId1" Type="http://'
         'schemas.openxmlformats.org/officeDocument/2006/relationships/'
         'officeDocument" Target="word/document.xml"/></Relationships>'),
        ("word/document.xml",
         head + '<w:document %s><w:body>%s</w:body></w:document>'
         % (ns, para("", "가") + para("Child", "나") + para("Missing", "다")
            + para("Normal", "라"))),
        ("word/styles.xml", head + "<w:styles %s>%s</w:styles>" % (ns, styles)),
        ("word/numbering.xml",
         head + "<w:numbering %s>%s</w:numbering>" % (ns, numbering)),
    )
    where = _scratch()
    path = os.path.join(where, "format.docx")
    with zipfile.ZipFile(path, "w") as zf:
        for name, data in files:
            zf.writestr(name, data)
    return path


def probe_format() -> list:
    """합성 증인 — **문단 서식 선언을 사슬째 옮기는가** (D-157 · Q-126).

    `스타일서식` · `번호들여쓰기` 는 합성이라 원문과 대조하지 않는다(`ALLOW`).
    그 합성 규칙 — 사슬 · 줄 간격 짝 · 기본 문단 스타일 대체 · 판의 다른 이름
    (`start` · `end`) · `lvlOverride` — 을 여기서 글자로 지킨다.
    """
    def row(form):
        return (form.before, form.after, form.line, form.line_rule, form.left,
                form.right, form.first_line, form.hanging)

    doc = parse.parse(_format_docx())
    bad = []
    got = tuple((p.style.ident, p.style.default, p.style.space_before,
                 row(p.style.format)) for p in doc.body)
    for index, (one, want) in enumerate(zip(got, FORMAT_PARAS)):
        if one != want:
            bad.append("증인 — 문단 %d 의 서식이 %s 다 (기대 %s)"
                       % (index, one, want))
    if len(got) != len(FORMAT_PARAS):
        bad.append("증인 — 문단이 %d개다 (기대 %d)" % (len(got),
                                                  len(FORMAT_PARAS)))
    if row(doc.para_defaults) != FORMAT_DEFAULTS:
        bad.append("증인 — 문서 기본값이 %s 다 (기대 %s)"
                   % (row(doc.para_defaults), FORMAT_DEFAULTS))
    tables = tuple((one.ident, one.default) for one in doc.table_styles)
    if tables != FORMAT_TABLES:
        bad.append("증인 — 표 스타일의 기본 표시가 %s 다 (기대 %s)"
                   % (tables, FORMAT_TABLES))
    levels = tuple((one.num_id, level.ilvl,
                    (level.ind.left, level.ind.right, level.ind.first_line,
                     level.ind.hanging))
                   for one in doc.numbering_defs for level in one.levels)
    if levels != FORMAT_LEVELS:
        bad.append("증인 — 번호 수준의 들여쓰기가 %s 다 (기대 %s)"
                   % (levels, FORMAT_LEVELS))
    return bad


def main():
    bad = 0
    loose = {}
    fired = set()
    broken = (list(probe()) + list(probe_box()) + list(probe_source())
              + list(probe_notes()) + list(probe_format()))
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
            code = "" if ok else known_as(stem, key,
                                          want[key] - got[key])
            if code:
                fired.add((stem, key, want[key] - got[key]))
            if not ok and not code:
                bad += 1
            print("%-22s %-12s %8d %8d  %s"
                  % (stem, key, want[key], got[key],
                     "" if ok else ("KNOWN %s" % code if code
                                    else "<<< 손실")))
        print("%-22s %-12s %8s %8d" % ("", "속성", "-", got["속성"]))

        # **처분하지 않은 key.** 비교 목록에도 없고 허용 목록에도 없으면
        # 전사가 조용히 검사 밖으로 나간다
        for key in got:
            if key in CHECK or key in ALLOW or key in dynamic:
                continue
            loose.setdefault(key, []).append(stem)

        broken.extend("%s — %s" % (stem, line) for line in offsets(doc))
        print()

    print("문서 %d개 · **목록 밖** 손실 %d건 · KNOWN 발화 %d건"
          % (len(found), bad, len(fired)))
    stale = stale_known(fired)
    if stale:
        print()
        print("── 낡은 KNOWN — 발화하지 않았다 ──")
        for want_stem, want_key, want_gap, code in stale:
            print("   %-22s %-12s 폭 %+d  %s" % (want_stem, want_key,
                                                 want_gap, code))
        print("**고친 뒤 지우는 것을 잊으면 다른 원인을 숨긴다** (D-61).")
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
    return 1 if (bad or loose or broken or stale) else 0


if __name__ == "__main__":
    sys.exit(main())
