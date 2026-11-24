# -*- coding: utf-8 -*-
"""불변식과 진단 — **정답지 없이 성립해야 한다.**

명세: `02_docs/spec/invariants.md`. I5′(선형 확장 불변)은 `04_check/order.py`
가 이미 한다.

**I1·I2·I4 는 IR₁ 트리의 잎을 본다.** 정제 열이 아니다 — 트리는 정제 열에서
만들어지므로 정제 열이 잃은 것은 트리도 잃지만 그 반대는 아니고, 묶는 과정이
노드를 떨어뜨리거나 **순서를 바꾸는** 것을 정제 열만 보면 못 본다.

## 두 채널

**Invariant** — 게이트다. 위반하면 종료코드 1. 파이프라인이 지켜야 하는 성질.

**Diagnostic** — 보고다. 종료코드에 영향을 주지 않는다. **입력 품질의 문제**는
파이프라인 불변식이 아니므로 여기로 간다.

둘을 섞으면 입력이 나쁜 문서 하나가 게이트를 영구히 막는다.

패스별 TDD 는 하지 않는다. 합격 판정은 이 불변식과 정답지 채점뿐이다.

사용법:

    PYTHONPATH=03_src python3 04_check/invariants.py
"""

from __future__ import annotations

import collections
import glob
import re
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import ir0, materialize, numbering, parse  # noqa: E402
from word2md.dla import pipeline, stats
from word2md.dla import tables as _tables, walk                 # noqa: E402
from word2md.ir1 import tree                           # noqa: E402

_DECLARED = ("schema", "style")

# 진단이 원본 파일 경로를 알아야 한다. `Document.source` 는 파일명뿐이다.
_SRC = {}


def _all_sites(doc: ir0.Document):
    """본문 + 파트. **DLA 가 덮는 범위 전부**다 (명세 §4 컨테이너 9종)."""
    return walk.paragraphs(doc) + walk.parts(doc)


def _ir0_text(doc: ir0.Document) -> str:
    """IR₀ 의 글자를 문서 순서로 이어 붙인다. 공백을 깎지 않는다."""
    return "".join(site.text for site in _all_sites(doc))


def _done(doc, out):
    """**Materialize 를 거친 평면 열과 그 기록.**

    여기서부터가 구조를 바꾸는 층이다. 불변식은 전부 이 결과를 본다 — DLA 의
    정제 열만 보면 Materialize 가 한 일이 검사 바깥에 있게 된다.
    """
    return materialize.apply(out.refined, out.tables, walk.tables(doc))


def _leaves(doc, out):
    """**IR₁ 트리의 잎**을 문서 순서로. I1′·I2·I4 의 비교 대상이다.

    정제 열이 아니라 **Materialize 를 거친 뒤의 트리**를 본다. 트리는 그
    열에서 만들어지므로 열이 잃은 것은 트리도 잃지만 **그 반대는 아니다.**
    묶는 과정이 노드를 떨어뜨릴 수 있고 실제로 떨어뜨렸다 — 파트가 통째로
    빠졌는데 정제 열만 보던 I1·I2·I4 가 전부 통과했다.

    끝단을 봐야 그 구멍이 닫힌다.
    """
    return tuple(tree.build(_done(doc, out).nodes).nodes())


def _i1(doc, out) -> str:
    """I1′ — `text(IR₁) = σ(text(IR₀))`. 세 조각으로 나눠 본다.

    ```
    (a)  IR₀  ↔  정제 열          글자가 순서까지 같다 (DLA 는 구조를 안 바꾼다)
    (b)  정제 열 --σ--> 최종 열    기록이 실제 순서를 설명한다
    (c)  최종 열  ↔  트리 잎       묶음은 순서를 바꾸지 않는다
    ```

    셋을 이으면 `text(IR₁) = σ(text(IR₀))` 가 된다. 나눠 보는 이유는 **어디서
    깨졌는지** 가 바로 나오기 때문이다 — 한 덩어리로 비교하면 "글자가 다르다"
    까지만 알고 DLA·Materialize·묶음 중 어디인지 모른다.

    σ 가 항등이면 (b)가 순서 동일을 강제하므로 **I1 과 같은 것을 본다.**
    Materialize 를 끄면 현재 검사로 되돌아간다.
    """
    done = _done(doc, out)

    # (b) 기록이 순서를 설명하는가
    note = materialize.check(out.refined, done)
    if note:
        return "(b) σ ↔ 최종 열 — %s" % note

    # (c) 묶음이 순서를 바꾸지 않았는가
    left = [node.path for node in done.nodes]
    right = [node.path for node in tree.build(done.nodes).nodes()]
    if left != right:
        cut = next((i for i in range(min(len(left), len(right)))
                    if left[i] != right[i]), min(len(left), len(right)))
        return ("(c) 최종 열 ↔ 트리 잎 — %d개 → %d개, 처음 어긋난 자리 %d: "
                "%r vs %r" % (len(left), len(right), cut,
                              left[cut:cut + 3], right[cut:cut + 3]))

    # (a) DLA 가 글자를 순서까지 보존했는가
    def group(items, key):
        found = collections.defaultdict(list)
        for item in items:
            found[key(item)].append(item)
        return found

    want = group(_all_sites(doc),
                 lambda s: "body" if s.container in ("body", "cell")
                 else s.container)
    got = group(out.refined,
                lambda n: "body" if n.container in ("body", "cell")
                else n.container)
    for name in sorted(set(want) | set(got)):
        left = "".join("".join(s.text.split()) for s in want.get(name, ()))
        right = "".join("".join(n.text.split()) for n in got.get(name, ()))
        if left == right:
            continue
        cut = next((i for i in range(min(len(left), len(right)))
                    if left[i] != right[i]), min(len(left), len(right)))
        return ("(a) IR₀ ↔ 정제 열 — %s 글자 %d → %d, 처음 어긋난 자리 %d: "
                "원본 %r vs 정제 %r"
                % (name, len(left), len(right), cut, left[cut:cut + 24],
                   right[cut:cut + 24]))
    return ""


def _i2(doc, out) -> str:
    """라벨 하나. 모든 문단과 표가 **IR₁ 트리에** 정확히 한 번.

    `라벨 둘 이상` 은 묶음이 노드를 두 자리에 넣었다는 뜻이기도 하다.
    `IR₀ 에 없는 경로` 는 묶음이 없는 노드를 만들었다는 뜻이다.
    """
    seen = collections.Counter(node.path for node in _leaves(doc, out))
    want = ([s.path for s in _all_sites(doc)]
            + [t.path for t in walk.tables(doc)])
    missing = [p for p in want if seen[p] == 0]
    double = [p for p, n in sorted(seen.items()) if n > 1]
    stray = [p for p in sorted(seen) if p not in set(want)]
    bits = []
    if missing:
        bits.append("라벨 없음 %d개 %s" % (len(missing), missing[:3]))
    if double:
        bits.append("라벨 둘 이상 %d개 %s" % (len(double), double[:3]))
    if stray:
        bits.append("IR₀ 에 없는 경로 %d개 %s" % (len(stray), stray[:3]))
    return " · ".join(bits)


def _i3(doc, out) -> str:
    """선언을 추론이 덮지 않는다.

    `refined` 의 병합이 `heuristic` 라벨로 `schema`·`style` 라벨을 덮었다면
    위반이다. 확인하는 방법: 각 패스가 그 자리에 무엇을 붙였는지 세고, 선언
    라벨이 있는 자리의 최종 `provenance` 가 `heuristic` 이면 잡는다.
    """
    declared = set()
    for item in out.headings:
        if item.source != "inferred":
            declared.add(item.path)
    for item in out.captions:
        if item.source == "declared":        # D7a 만. D7b 는 추론이다
            declared.add(item.path)
    for item in out.tables:
        if item.source == "structural":
            declared.add(item.path)
    bad = [n.path for n in out.refined
           if n.path in declared and n.provenance not in _DECLARED]
    return ("선언이 추론에 덮임 %d개 %s" % (len(bad), bad[:3])) if bad else ""


def _i4(doc, out) -> str:
    """추적성. 모든 IR₀ 블록이 **IR₁ 트리** 노드의 `src` 에 있다.

    DLA 단계에서는 `src = [path]` 로 1:1 이라 I2 와 겹친다. Materialize 의
    splice(1:N)·merge(N:1)가 들어오면 독립 검사가 된다.

    묶음이 노드를 떨어뜨리면 여기서 `추적 안 되는 블록` 으로 나온다 — 옛 I7 의
    `트리에 없음` 이 이 자리로 들어왔다.
    """
    covered = {node.path for node in _leaves(doc, out)}
    want = ([s.path for s in _all_sites(doc)]
            + [t.path for t in walk.tables(doc)])
    lost = [p for p in want if p not in covered]
    return ("추적 안 되는 블록 %d개 %s" % (len(lost), lost[:3])) if lost else ""


def _i6(doc, out) -> str:
    """트리 적형성 — `ℓ(parent(h)) < ℓ(h)`.

    **건너뜀은 위반이 아니다.** `1 → 3` 도 `1 < 3` 이므로 적형이다. 수준
    건너뜀은 입력 품질의 문제이고 파이프라인 불변식이 아니다 — 진단으로 간다.

    여기서 잡는 것은 **트리가 깨진 경우**다: 자식의 수준이 부모보다 작거나
    같으면 스택 알고리즘이 틀린 것이다.
    """
    root = tree.build(out.refined)
    bad = []

    def visit(node, parent_level):
        for member in node.members:
            if not isinstance(member, tree.Group):
                continue
            if member.kind == "section":
                if member.level <= parent_level:
                    bad.append((member.head, parent_level, member.level))
                visit(member, member.level)
            else:
                visit(member, parent_level)

    visit(root, 0)
    if not bad:
        return ""
    return "적형성 깨짐 %d건 %s" % (len(bad),
                                   ["%s 부모%d ≥ 자식%d" % x for x in bad[:3]])


# ── 진단 — 게이트가 아니다 ──────────────────────────────────────────────

_CAPTION = re.compile(r"^\s*(표|그림|Table|Figure)\s*\d")


def _d_skip(doc, out) -> str:
    """수준 건너뜀. 입력 품질의 문제이므로 보고만 한다."""
    root = tree.build(out.refined)
    skips = []

    def visit(node, parent_level):
        for member in node.members:
            if not isinstance(member, tree.Group):
                continue
            if member.kind == "section":
                if member.level > parent_level + 1:
                    skips.append((member.head, parent_level, member.level))
                visit(member, member.level)
            else:
                visit(member, parent_level)

    visit(root, 0)
    if not skips:
        return ""
    return "수준 건너뜀 %d건 %s" % (len(skips),
                                   ["%s %d→%d" % s for s in skips[:3]])


def _d_mislabel(doc, out) -> str:
    """제목 스타일인데 캡션 패턴인 문단. **선언과 실제의 어긋남.**

    보정하지 않는다 — 수준이 아니라 **라벨이 틀린 것**이므로 수준을 올리면
    가짜 절이 생긴다. 실측: `sample body[10]` 의 `Figure 1. …` 가
    `style='heading 3'` 이다.
    """
    bad = []
    for node in out.refined:
        if node.tag != "heading":
            continue
        if _CAPTION.match(node.text or ""):
            bad.append("%s %r" % (node.path, (node.text or "")[:26]))
    return ("제목 스타일 + 캡션 패턴 %d건 %s" % (len(bad), bad[:3])
            if bad else "")


def _d_fields(doc, out) -> str:
    """필드 코드. **`PAGE`·`NUMPAGES` 외가 나오면 보고한다.**

    명세(`recursion_contract.md` §7): `PAGE`·`NUMPAGES` 는 꼬리말에 있고 제거
    대상이다. 그 밖의 필드(`SEQ`·`REF`·`HYPERLINK`·`TOC`·`FORM*`)는 코퍼스에
    **0 건**이라 구현하지 않고 `Unsupported` 로 둔다.

    이 진단이 그 0 건을 **보이게** 한다 — 필드를 쓰는 문서가 들어오면 조용히
    지나가지 않는다.
    """
    import zipfile
    import xml.etree.ElementTree as ET
    W = parse.W
    known = {"PAGE", "NUMPAGES"}
    found = collections.Counter()
    path = _SRC.get(id(doc), "")
    if not path or not zipfile.is_zipfile(path):
        return ""
    with zipfile.ZipFile(path) as z:
        for name in z.namelist():
            if not name.startswith("word/") or not name.endswith(".xml"):
                continue
            try:
                root = ET.fromstring(z.read(name))
            except Exception:
                continue
            for node in root.iter(W + "instrText"):
                code = (node.text or "").strip().split()
                if code and code[0].upper() not in known:
                    found[code[0].upper()] += 1
    if not found:
        return ""
    return "미지원 필드 %s" % dict(found)


# I7(트리 잎 보존)은 **I1·I2·I4 에 흡수되어 사라졌다.** 셋이 IR₁ 트리를 보게
# 된 뒤로 I7 이 잡던 것을 전부 잡는다 — `트리에 없음` 은 I4 의 `추적 안 되는
# 블록`, `두 번` 은 I2 의 `라벨 둘 이상`, `정제 열에 없는 경로` 는 I2 의
# `IR₀ 에 없는 경로` 다. 변이 실험으로 확인했다: `tree.build` 가 파트를
# 버리게 바꾸니 I1·I2·I4 가 3 문서에서 동시에 걸렸다.
def _fake(rows, bold=()):
    """합성 표. `rows` 는 행마다 `(셀 수, gridSpan 합)` 이다.

    **왜 합성이 필요한가**: `r1_line` 의 τ 조건과 `carry`(머리 물려받기)는
    `00_test` 11문서에서 **발화하지 않는다** (외부 `c3bc6a14 body[39]` 에
    위반 증인이 3건 있으나 그 문서는 저장소에 없다). 실패를 확인하지 못한
    검사는 유효하지 않으므로 (AGENTS.md §6-1) 증인을 여기서 만든다.
    """
    made = []
    for place, (count, total) in enumerate(rows):
        span = [1] * count
        span[-1] += total - count
        cells = []
        for index, width in enumerate(span):
            mark = {"rPr/b": ir0.Prop(attrs=(("val", "1"),))} \
                if place in bold else {}
            runs = (ir0.Run(text="r%dc%d" % (place, index), props=mark),)
            cells.append(ir0.Cell(
                blocks=(ir0.Paragraph(inlines=runs),), grid_span=width))
        made.append(ir0.Row(cells=tuple(cells)))
    return ir0.Table(rows=tuple(made))


def probe() -> List[str]:
    """합성 증인 둘. `_r1_line` 과 `carry` 가 **실제로 발화하는지** 본다."""
    bad = []

    def plan(table):
        roles = _tables.roles(table)
        return _tables, roles, materialize._plan(
            table, roles, [stats.heady_row(r) for r in table.rows])

    # ① carry — 앞 조각에 머리가 있고 뒤 조각의 τ 가 같다
    table = _fake([(2, 2), (2, 2), (1, 2), (2, 2)], bold={0})
    _, roles, got = plan(table)
    if roles != ("body", "body", "full", "body"):
        bad.append("합성① 역할이 %s 다" % (roles,))
    heads = got.get("r1_head", "").split("|")
    if len(heads) < 2 or not heads[1]:
        bad.append("합성① `carry` 가 발화하지 않는다 — r1_head=%r"
                   % got.get("r1_head", ""))
    if "1" in got.get("r1_line", "").split(","):
        bad.append("합성① τ 가 같은데 조각1 이 한 줄이다 (A-3 위반)")

    # ② thin — τ 가 다르면 한 줄이 맞다
    table = _fake([(2, 2), (2, 2), (1, 2), (1, 1)], bold={0})
    _, _, got = plan(table)
    if "1" not in got.get("r1_line", "").split(","):
        bad.append("합성② τ 가 다른 1행 조각이 한 줄이 아니다 — r1_line=%r"
                   % got.get("r1_line", ""))
    return bad


def _r1_line(doc, out) -> str:
    """**앞 조각과 셀 구조(τ)가 같은 행은 표 밖 줄로 풀지 않는다** (D-42 A-3).

    `r1_line` 이 붙은 조각의 τ 가 **앞 조각의 τ 와 같으면 실패**다. A-3 의
    보정이 노린 것이 그것이고, 조건을 되돌리면 이 검사가 먼저 깨진다.

    τ 는 Materialize 의 것을 쓰지 않고 **여기서 다시 센다** — 제품 코드에서
    기댓값을 유도하면 상수를 바꿔도 기대가 같이 바뀐다 (AGENTS.md §6.5).
    """
    sites = {site.path: site.table for site in walk.tables(doc)}
    roles = {label.path: tuple(label.roles or ()) for label in out.tables}
    done = materialize.apply(out.refined, out.tables, walk.tables(doc))
    bad = []
    for node in done.nodes:
        if node.tag != "table":
            continue
        plan = {key: value for key, value in node.attrs
                if key.startswith("r1_")}
        want = {int(x) for x in plan.get("r1_line", "").split(",") if x}
        if not want:
            continue
        table = sites.get(node.path)
        role = roles.get(node.path, ())
        if table is None or len(role) != len(table.rows):
            continue
        stop = set()
        for key in ("r1_cut", "r1_drop"):
            stop |= {int(x) for x in plan.get(key, "").split(",") if x}
        groups, run = [], []
        for index in range(len(table.rows)):
            if index in stop:
                if run:
                    groups.append(run)
                run = []
            else:
                run.append(index)
        if run:
            groups.append(run)

        def tau(rows):
            got = [len(table.rows[i].cells) for i in rows
                   if role[i] == "body"]
            if not got:
                return None
            best = max(collections.Counter(got).values())
            for value in got:
                if got.count(value) == best:
                    return value
            return None

        for place, rows in enumerate(groups):
            if place not in want or place == 0:
                continue
            here, prev = tau(rows), tau(groups[place - 1])
            if here is not None and here == prev:
                bad.append("%s 조각%d τ=%s 가 앞 조각과 같은데 한 줄이다"
                           % (node.path, place, here))
    return " · ".join(bad[:3])


_INVARIANTS = (("I1\u2032 텍스트 보존 + σ", _i1), ("I2 라벨 하나", _i2),
               ("I3 선언 불변", _i3), ("I4 추적성", _i4),
               ("I6 트리 적형성", _i6), ("R1 줄 조건", _r1_line))

def _d_list_boundary(doc, out) -> str:
    """목록 런 안의 `numId` 변경 + `abstractNumId` 공유.

    **현행 규칙과 대안 규칙의 판정이 갈리는 유일한 조건**이다
    (`recursion_contract.md` §5-1).

        현행    numId 가 바뀌면 다른 목록          → 끊는다
        대안    추상 정의가 같고 재시작이 없으면    → 잇는다

    두 조건이 함께 성립하는 자리가 없으면 어느 규칙을 골라도 출력이 같다.
    **현재 코퍼스에서 0 건이고, 그것이 정상이다.** 1 건이라도 나오면 Word 의
    번호 카운터가 인스턴스별로 독립인지를 사람이 정해야 한다 — 우리는 그것을
    재볼 수단이 없어 미확정으로 남겼다.

    런의 경계는 `tree._runs` 와 같게 본다 — 목록이 아닌 노드가 끊고,
    컨테이너가 다르면 잇지 않는다.
    """
    import zipfile
    path = _SRC.get(id(doc), "")
    data = None
    if path and zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as archive:
            if "word/numbering.xml" in archive.namelist():
                data = archive.read("word/numbering.xml")
    book = numbering.Numbering(data)

    found = []
    prev = None                     # (num_id, parent)
    for node in out.refined:
        if node.tag != "list":
            prev = None
            continue
        num_id = dict(node.attrs).get("num_id", "")
        if prev is not None and prev[1] == node.parent and prev[0] != num_id:
            before, after = book.abstract(prev[0]), book.abstract(num_id)
            if before and before == after:
                found.append("%s numId %s→%s abstractNumId=%s"
                             % (node.path, prev[0], num_id, before))
        prev = (num_id, node.parent)
    if not found:
        return ""
    return "목록 경계가 갈리는 자리 %d건 %s" % (len(found), found[:3])


def _d_caption_edge(doc, out) -> str:
    """D7b 가 간선을 만들지 못한 캡션. **추측으로 메우지 않은 자리**다.

    명세: 접두어 종류가 맞는 인접 블록이 **정확히 하나**일 때만 잇는다. 앞뒤
    양쪽이 후보이거나 후보가 없으면 잇지 않고 여기로 보낸다. 거리 기준을 쓰지
    않으므로 "조금 더 멀리 보면 찾을 수 있었다" 는 경우가 여기에 모인다.

    라벨은 그대로 `Caption` 이다 — 간선만 비어 있다 (D7a 와 같은 처리).
    """
    bad = ["%s %r %s" % (item.path, item.text[:22], item.evidence)
           for item in out.captions
           if item.source == "pattern" and not item.target]
    return ("D7b 미귀속 %d건 %s" % (len(bad), bad[:3])) if bad else ""


def _d_caption_convention(doc, out) -> str:
    """관례로 방향을 정한 캡션. **눈에 보이게 둔다.**

    앞뒤 양쪽에 같은 종류의 후보가 있어 구조만으로는 갈리지 않은 자리다. 같은
    문서 안의 방향 관례로 골랐으므로 **문서 밖의 추측은 아니지만**, 구조가
    직접 말해 준 간선보다는 약하다. 조용히 지나가면 그 약함이 사라진다.
    """
    bad = ["%s %r %s" % (item.path, item.text[:22], item.evidence)
           for item in out.captions
           if item.source == "pattern" and "관례" in item.evidence
           and item.target]
    return ("관례 기반 결정 %d건 %s" % (len(bad), bad[:3])) if bad else ""


def _d_materialize(doc, out) -> str:
    """Materialize 가 자리를 찾지 못한 곳. **추측으로 메우지 않은 자리**다.

    실측 대상: 중첩 표 바로 앞에 문단이 없어 `ref_to` 를 걸 자리가 없는 경우.
    현재 0 건이다 — `L2_complex body[75].r2c1[0]` 이 앞에 있다.
    """
    notes = _done(doc, out).notes
    return ("Materialize 미해결 %d건 %s" % (len(notes), list(notes[:3]))
            if notes else "")


_DIAGNOSTICS = (("수준 건너뜀", _d_skip),
                ("제목 스타일 + 캡션 패턴", _d_mislabel),
                ("미지원 필드 코드", _d_fields),
                ("목록 경계 — numId 변경 + 추상 정의 공유", _d_list_boundary),
                ("D7b 캡션 미귀속", _d_caption_edge),
                ("D7b 관례 기반 결정", _d_caption_convention),
                ("Materialize 미해결", _d_materialize))


def main() -> int:
    docs = sorted(p for p in glob.glob(
        os.path.join(ROOT, "00_test", "**", "*.docx"), recursive=True)
        if not os.path.basename(p).startswith("~$"))
    results = []
    for path in docs:
        doc = parse.parse(path)
        _SRC[id(doc)] = path
        out = pipeline.run(doc)
        results.append((path,
                        [(n, f(doc, out)) for n, f in _INVARIANTS],
                        [(n, f(doc, out)) for n, f in _DIAGNOSTICS]))

    width = "  %-26s " + " ".join(["%-6s"] * len(_INVARIANTS))
    print("── Invariant — 게이트 ──")
    print(width % (("문서",) + tuple(n.split()[0] for n, _ in _INVARIANTS)))
    bad = collections.Counter()
    for path, inv, _ in results:
        marks = []
        for name, note in inv:
            marks.append("OK" if not note else "**")
            if note:
                bad[name] += 1
        print(width % ((os.path.basename(path)[:26],) + tuple(marks)))
    for path, inv, _ in results:
        for name, note in inv:
            if note:
                print("     %s · %s — %s"
                      % (os.path.basename(path)[:22], name, note))
    print()
    if bad:
        print("**위반**: %s" % ", ".join("%s %d문서" % kv
                                        for kv in bad.items()))
    else:
        print("%s — 전부 만족 (%d문서)"
              % (" · ".join(n.split()[0] for n, _ in _INVARIANTS),
                 len(docs)))
    print("I5′(선형 확장 불변)은 04_check/order.py 가 확인한다")
    note = probe()
    if note:
        print()
        print("── 합성 증인 — 어긋남 ──")
        for line in note:
            print("   %s" % line)
        return 1
    print("합성 증인 2건 통과 — `carry` 발화 · τ 같은 1행 조각은 줄로 안 낸다")

    print()
    print("── Diagnostic — 보고. 종료코드에 영향 없음 ──")
    seen = 0
    for path, _, diag in results:
        for name, note in diag:
            if note:
                seen += 1
                print("  %-26s %s — %s"
                      % (os.path.basename(path)[:26], name, note))
    if not seen:
        print("  없음")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
