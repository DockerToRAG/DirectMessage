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

import atexit
import collections
import glob
import importlib.util
import re
import os
import shutil
import sys
import tempfile
import unicodedata
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import canon as _canon                    # noqa: E402
from word2md import emit                               # noqa: E402
from word2md import ir0, ir2, lower                    # noqa: E402
from word2md import materialize, numbering, parse      # noqa: E402
from word2md.dla import pipeline, refined
from word2md.dla import tables as _tables, walk                 # noqa: E402
from word2md.ir1 import tree                           # noqa: E402


def _scratch() -> str:
    """증인 `.docx` 를 쓸 임시 디렉터리. **부를 때마다 새로** 만들고 실행이
    끝나면 지운다 — 고정 자리(`w2m_*`)에 쓰면 검사 모음 두 벌을 함께 돌릴 때
    서로의 파일을 덮어 거짓 빨간불이 난다 (Q-59a C1)."""
    where = tempfile.mkdtemp(prefix="w2m_invariants_")
    atexit.register(shutil.rmtree, where, True)
    return where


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
    return tuple(_done(doc, out).tree.nodes())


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
    right = [node.path for node in done.tree.nodes()]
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


# D-153 의 캡션 꼴 — **제품의 상수를 읽지 않고 따로 적는다** (AGENTS §6.5).
# 제품이 꼴을 넓히면 그 자리가 여기서 예외 밖으로 드러난다
_I3_CAPTION = re.compile(r"^\s*(그림|표|figure|table|рисунок|таблица)\s*\d",
                         re.IGNORECASE)
_I3_INDEX = re.compile(r"^(.*)\[(\d+)\]$")
_I3_CELL = re.compile(r"^(.*)\.r(\d+)c(\d+)$")


def _i3_near(doc, path: str, target: str) -> bool:
    """`target` 이 `path` 의 **인접 블록**인가 — 이 검사의 눈으로 본다.

    같은 컨테이너에서 사이가 **빈 문단(인라인 없음)뿐**이거나, 같은 표의
    같은 열 **바로 위 칸**이다. 제품의 짝짓기(`captions._neighbour` ·
    `_column_above`)를 부르지 않는다.
    """
    here, there = _I3_INDEX.match(path), _I3_INDEX.match(target)
    if not (here and there):
        return False
    if here.group(1) == there.group(1):
        low, high = sorted((int(here.group(2)), int(there.group(2))))
        paras = {site.path: site.para for site in _all_sites(doc)}
        between = ["%s[%d]" % (here.group(1), k) for k in range(low + 1, high)]
        return all(k in paras and not paras[k].inlines for k in between)
    cell, above = _I3_CELL.match(here.group(1)), _I3_CELL.match(there.group(1))
    return bool(cell and above and cell.group(1) == above.group(1)
                and cell.group(3) == above.group(3)
                and int(above.group(2)) + 1 == int(cell.group(2)))


def _i3_exempt(doc, node, claims) -> bool:
    """D-153 의 예외인가 — 선언 제목이 캡션이 된 자리가 셋을 **모두** 만족한다.

        꼴     `_I3_CAPTION` 에 맞는다 (따로 적은 여섯 낱말 + 숫자)
        짝     대상이 있고 인접하다 (`_i3_near`)
        다툼   출력 열에서 그 대상을 가리키는 캡션이 **이것 하나**다

    다툼은 출력 열의 캡션만 센다 — 제품은 제목에 덮인 패턴 캡션 라벨도
    다툼으로 세므로 이 눈이 더 느슨하다. 그 갈래는 증인이 지킨다
    (`04_check/captions.py` D-153).
    """
    return (node.tag == "caption" and bool(node.target)
            and bool(_I3_CAPTION.match(node.text or ""))
            and claims[node.target] == 1
            and _i3_near(doc, node.path, node.target))


def _i3(doc, out) -> str:
    """선언을 추론이 덮지 않는다. **예외 하나 — D-153** (`_i3_exempt`).

    `refined` 의 병합이 `heuristic` 라벨로 `schema`·`style` 라벨을 덮었다면
    위반이다. 확인하는 방법: 각 패스가 그 자리에 무엇을 붙였는지 세고, 선언
    라벨이 있는 자리의 최종 `provenance` 가 `heuristic` 이면 잡는다.

    선언 제목이 캡션이 된 자리는 D-153 의 셋을 이 검사가 **다시 확인한
    것만** 넘긴다. 예외 밖의 선언 변경은 그대로 위반이다.
    """
    declared = set()
    heads = set()
    for item in out.headings:
        if item.source != "inferred":
            declared.add(item.path)
            heads.add(item.path)
    for item in out.captions:
        if item.source == "declared":        # D7a 만. D7b 는 추론이다
            declared.add(item.path)
    for item in out.tables:
        if item.source == "structural":
            declared.add(item.path)
    claims = collections.Counter(n.target for n in out.refined
                                 if n.tag == "caption" and n.target)
    bad = [n.path for n in out.refined
           if n.path in declared and n.provenance not in _DECLARED
           and not (n.path in heads and _i3_exempt(doc, n, claims))]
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


def _grammar(root, media=frozenset()) -> List[str]:
    """문서 문법 — **절의 자리와 수준 · 빈 절**을 IR₁ 트리에서 본다 (회의록 §7-4).

        Doc        → Title? Block* Section*
        Section_k  → Heading_k (Block⁺ Section_{>k}* | Section_{>k}⁺)
        Cell       → (Block | CellHeading)*

    셋을 본다. 자리 · 수준은 한 절에 위반을 하나만 센다 — 자리가 먼저다. 빈
    절은 `_empty_sections` 가 따로 센다 (D-158). `media` 는 글자 밖 내용(그림 ·
    차트 · 수식 · 개체 · 각주 참조)을 가진 잎의 경로다.

        자리   절 묶음의 부모는 뿌리나 절이다. 절은 문서 본문(과 `w:sdt`
               흐름)에서만 열린다 — 표 · 행 · 목록 · 그림 묶음 · 파트
               안에는 절이 없다. 표로 남는 표의 칸 안 제목은 절을 열지
               않는 잎이다 (`CellHeading` · D-129). 풀리는 표(D-145)와
               꺼낸 가장자리 행(D-146)은 IR₁ 에서 표 밖이므로 그 안의 제목은
               본문 절이고 여기 걸리지 않는다
        수준   `ℓ(parent(h)) < ℓ(h)` — 절 수준이 부모 절보다 깊다. 뿌리는 0

    **건너뜀은 위반이 아니다.** `1 → 3` 도 `1 < 3` 이므로 맞는 꼴이다. 수준
    건너뜀은 입력 품질의 문제이고 파이프라인 불변식이 아니다 — 진단으로
    간다 (`_d_skip`).
    """
    bad = []

    def visit(group, holder, level):
        for member in group.members:
            if not isinstance(member, tree.Group):
                continue
            if member.kind != "section":
                visit(member, holder or member.kind, level)
                continue
            if holder:
                bad.append("%s — %s 안에서 절을 연다" % (member.head, holder))
            elif member.level <= level:
                bad.append("%s 부모%d ≥ 자식%d"
                           % (member.head, level, member.level))
            visit(member, holder, member.level)

    visit(root, "", 0)
    bad.extend("%s — 빈 절" % path for path in _empty_sections(root, media)[0])
    return bad


# 칸 안 문단의 경로 — `body[3].r0c1[0]`
_CELL_HEAD = re.compile(r"\.r\d+c\d+")


def _shown(inlines) -> bool:
    """글자 밖의 내용 — 꺼낼 미디어가 있는 그림 · 차트 · 수식 · 개체 · 각주 참조.
    하이퍼링크 · 인라인 `w:sdt` 안도 본다. **제품의 판정을 부르지 않는다**."""
    for item in inlines:
        if isinstance(item, ir0.Chart) or (isinstance(item, ir0.Drawing)
                                           and item.target):
            return True
        if isinstance(item, (ir0.Math, ir0.Embed, ir0.FootnoteRef)):
            return True
        if isinstance(item, ir0.Hyperlink) and _shown(item.children):
            return True
        if isinstance(item, ir0.Sdt) and any(
                isinstance(one, ir0.Paragraph) and _shown(one.inlines)
                for one in item.blocks):
            return True
    return False


def _media(doc) -> frozenset:
    """글자 밖 내용을 가진 IR₀ 문단의 경로."""
    return frozenset(site.path for site in _all_sites(doc)
                     if _shown(site.para.inlines))


def _empty_sections(root, media=frozenset()):
    """**빈 절** — 아무것도 담지 않은 절 (D-158 · HJ 지시문 1절의 문법).

    절은 블록이든 하위 절이든 하나 이상 담는다. 블록은 표(표 잎 · 표 묶음),
    그리고 글자나 글자 밖 내용이 있는 잎이다 — 빈 문단은 블록이 아니다. 절의
    머리 잎과 묶음의 뒤 문단(`join_prev`)은 글자가 제목 줄이므로 글자 밖
    내용만 센다 — 제목 문단 안의 그림은 그 줄 뒤에 나간다 (F-3).

    **선언 제목의 절은 선언 제목만 닫는다** (D-161 · 감독 2026-12-15). 트리
    모양으로 빈 절이어도 머리가 선언 제목(`provenance` schema · style)이고 그
    절을 닫은 다음 제목이 추론 제목이면 D-161 이 지킨 절이다 — 빈 절로 세지
    않고 따로 센다. 표 칸 안 문단이 연 절(풀리는 표 D-145 · 꺼낸 가장자리 행
    D-146)도 따로 센다 — 빈 절을 내리는 규칙의 대상이 아니다(지시문 2-3).

    돌려주는 것: (빈 절, D-161 이 지킨 절, 칸 안 제목의 빈 절) — 머리 경로 열.
    """
    heads = []                  # (머리 경로, 선언인가, 트리 모양으로 비었나)

    def leaf(node, head: bool = False) -> bool:
        if node.tag == "table":
            return True
        if head or dict(node.attrs).get("join_prev"):
            return node.path in media
        return bool(node.text.strip()) or node.path in media

    def held(member) -> bool:
        if isinstance(member, tree.Group):
            return any(leaf(node) for node in member.nodes())
        return leaf(member)

    def visit(group) -> None:
        for member in group.members:
            if not isinstance(member, tree.Group) or member.kind == "part":
                continue
            if member.kind == "section":
                head, rest = member.members[0], member.members[1:]
                filled = leaf(head, True) or any(
                    (isinstance(one, tree.Group) and one.kind == "section")
                    or held(one) for one in rest)
                heads.append((member.head, head.provenance in _DECLARED,
                              not filled))
            visit(member)

    visit(root)
    empty, kept, cells = [], [], []
    for pos, (path, mine, hollow) in enumerate(heads):
        if not hollow:
            continue
        if _CELL_HEAD.search(path):
            cells.append(path)
        elif mine and pos + 1 < len(heads) and not heads[pos + 1][1]:
            kept.append(path)
        else:
            empty.append(path)
    return empty, kept, cells


def _i6(doc, out) -> str:
    """I6 문서 문법 — **Materialize 를 거친 IR₁ 트리**(`done.tree`)를 본다.

    전에는 Materialize **이전** 태그 열로 트리를 따로 만들어 적형성만 봤고,
    표 칸 안 제목이 표 안에서 연 절(F-13)을 알려진 실패로 두었다. 이제 칸
    안 제목은 절을 열지 않으므로(D-129) 그 자리가 문법 위반이다.
    """
    bad = _grammar(_done(doc, out).tree, _media(doc))
    if not bad:
        return ""
    return "문법 위반 %d건 %s" % (len(bad), bad[:3])


# ── 진단 — 게이트가 아니다 ──────────────────────────────────────────────

_CAPTION = re.compile(r"^\s*(표|그림|Table|Figure)\s*\d")


def _d_skip(doc, out) -> str:
    """수준 건너뜀. 입력 품질의 문제이므로 보고만 한다.

    문서 제목(`title`)은 절을 열지 않는 잎이지만 수준은 맨 위다 (D-133 ·
    D-144). 그래서 뿌리의 수준을 문서 제목의 수준으로 둔다 — 그 바로 아래
    단의 절은 건너뜀이 아니다.

    I6 과 같은 트리(**IR₁** · `done.tree`)를 본다.
    """
    root = _done(doc, out).tree
    top = next((int(member.detail or 0) for member in root.members
                if not isinstance(member, tree.Group)
                and member.tag == "title"), 0)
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

    visit(root, top)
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
def _fake(rows):
    """합성 표. `rows` 는 행마다 `(셀 수, gridSpan 합)` 이다.

    **왜 합성인가**: "사이의 전폭 행을 자르지 않는다" 를 어기는 문서가
    `00_test` 에 **없다** (어겨야 생기는 일이므로 당연하다). 실패를 확인
    하지 못한 검사는 유효하지 않으므로 (AGENTS.md §6-1) 증인을 만든다.
    """
    made = []
    for place, (count, total) in enumerate(rows):
        span = [1] * count
        span[-1] += total - count
        cells = []
        for index, width in enumerate(span):
            runs = (ir0.Run(text="r%dc%d" % (place, index)),)
            cells.append(ir0.Cell(blocks=(ir0.Paragraph(inlines=runs),),
                                  grid_span=width))
        made.append(ir0.Row(cells=tuple(cells)))
    return ir0.Table(rows=tuple(made))


def probe() -> List[str]:
    """합성 증인. **사이의 전폭 행이 잘리지 않고, 양 끝은 잘리는가.**"""
    bad = []
    # 전폭(0) · 본문(1) · 전폭(2) · 본문(3) · 전폭(4)
    table = _fake([(1, 2), (2, 2), (1, 2), (2, 2), (1, 2)])
    shape = _canon.analyze(table)
    if list(shape.full) != [0, 2, 4] or list(shape.body) != [1, 3]:
        bad.append("합성 — 전폭 %s · 본문 %s (기대 [0,2,4] · [1,3])"
                   % (list(shape.full), list(shape.body)))
        return bad
    if list(shape.edge) != [0, 4]:
        bad.append("합성 — 가장자리 %s (기대 [0, 4])" % list(shape.edge))
    got = materialize._plan(table, set(shape.edge), set(shape.full))
    cut = {int(x) for x in got.get("r1_cut", "").split(",") if x}
    keep = {int(x) for x in got.get("r1_keep", "").split(",") if x}
    if cut != {0, 4}:
        bad.append("합성 — 맨 앞·맨 뒤가 안 잘린다. r1_cut=%s" % sorted(cut))
    if keep != {2}:
        bad.append("합성 — 사이의 전폭 행이 표 안에 남지 않는다. r1_keep=%s"
                   % sorted(keep))
    for key in ("r1_head", "r1_line"):
        if key in got:
            bad.append("합성 — 없애야 할 `%s` 가 아직 실린다 (D-48)" % key)
    return bad


# ── 합성 증인 ② — **글자가 출력에 몇 번 나오는가** ───────────────────────
#
# 증인 ① 은 `_plan` 의 계획만 본다. 계획이 맞아도 **내는 쪽**이 글자를
# 떨어뜨릴 수 있고 계획만 보는 검사는 그것을 못 본다. 그래서 같은 정책의
# 끝단 — 출력 글자 — 을 따로 본다 (D-48 규칙 3 · F-21).
#
# 전폭 행의 칸이 **0열에서 시작하지 않는** 모양을 쓴다. `gridBefore` 가
# 앞쪽 격자 칸을 행 밖(`·`)으로 비우는 꼴이고, 전폭 판정이 행 밖 칸을
# 고려하므로(D-50) 이 모양이 전폭 행으로 들어온다.
#
#     (가) 사이의 전폭 행 · 내용 있음 → 글자가 출력에 **정확히 한 번**
#     (나) 사이의 전폭 행 · 빈 행     → 아무 표시 없음 (표 안의 빈 행)
#     (다) 가장자리 전폭 행           → 문단으로 꺼낸다 (A-4). **지금 그대로**
#
# 기댓값은 **글자로 적는다** — 제품 코드의 상수에서 끌어오지 않는다
# (AGENTS.md §6-5).
EMIT_PLAN = {"r1_cut": "0,6", "r1_keep": "2"}
EMIT_MIDDLE = "사이-전폭-내용"
EMIT_MIDDLE_ROW = "|  | 사이-전폭-내용 |  |  |"
EMIT_BLANK_ROW = "|  |  |  |  |"
EMIT_BLANK_COUNT = 1
EMIT_EDGE = ("가장자리-전폭", "끝-전폭")
EMIT_TYPES = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
              '<Types xmlns="http://schemas.openxmlformats.org/package/'
              '2006/content-types"><Default Extension="xml" ContentType='
              '"application/xml"/><Override PartName="/word/document.xml" '
              'ContentType="application/vnd.openxmlformats-officedocument.'
              'wordprocessingml.document.main+xml"/></Types>')
EMIT_RELS = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
             '<Relationships xmlns="http://schemas.openxmlformats.org/'
             'package/2006/relationships"><Relationship Id="rId1" Type='
             '"http://schemas.openxmlformats.org/officeDocument/2006/'
             'relationships/officeDocument" Target="word/document.xml"/>'
             '</Relationships>')
EMIT_HEAD = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
             '<w:document xmlns:w="http://schemas.openxmlformats.org/'
             'wordprocessingml/2006/main"><w:body>')
EMIT_TAIL = "</w:body></w:document>"


def _emit_doc() -> str:
    """증인 ② 의 `.docx` 를 임시 자리에 쓴다. 저장소에 파일을 넣지 않는다.

    격자는 4열이고 전폭 행은 `gridBefore=1` + `gridSpan=3` 이라 **1열에서**
    시작한다. 본문 행이 1·3·5 이므로 가장자리는 0·6 이고 2·4 가 사이다.
    """
    def para(text):
        if not text:
            return "<w:p/>"
        return ('<w:p><w:r><w:t xml:space="preserve">%s</w:t></w:r></w:p>'
                % text)

    def cell(text, span=1):
        head = ('<w:tcPr><w:gridSpan w:val="%d"/></w:tcPr>' % span
                if span > 1 else "")
        return "<w:tc>%s%s</w:tc>" % (head, para(text))

    def full(text):
        return ('<w:tr><w:trPr><w:gridBefore w:val="1"/>'
                '<w:wBefore w:w="1000" w:type="dxa"/></w:trPr>%s</w:tr>'
                % cell(text, 3))

    def body(mark):
        return "<w:tr>%s</w:tr>" % "".join(
            cell("%s%d" % (mark, index)) for index in range(4))

    table = ("<w:tbl><w:tblPr/><w:tblGrid>"
             + '<w:gridCol w:w="1000"/>' * 4 + "</w:tblGrid>"
             + full(EMIT_EDGE[0]) + body("a")
             + full(EMIT_MIDDLE) + body("b")
             + full("") + body("c")
             + full(EMIT_EDGE[1]) + "</w:tbl>")
    where = _scratch()
    path = os.path.join(where, "fullrow.docx")
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("[Content_Types].xml", EMIT_TYPES)
        zf.writestr("_rels/.rels", EMIT_RELS)
        zf.writestr("word/document.xml",
                    EMIT_HEAD + para("머리") + table + para("꼬리")
                    + EMIT_TAIL)
    return path


def probe_emit() -> List[str]:
    """합성 증인 ②. **전폭 행의 글자가 출력에 정확히 한 번 나오는가.**"""
    bad = []
    doc = parse.parse(_emit_doc())
    out = pipeline.run(doc)
    done = materialize.apply(out.refined, out.tables, walk.tables(doc),
                             pages=out.pages1)
    plan = {}
    for node in done.nodes:
        if node.tag == "table":
            plan = {key: value for key, value in node.attrs
                    if key.startswith("r1_")}
    if plan != EMIT_PLAN:
        bad.append("합성② — 계획이 %s 다 (기대 %s)" % (plan, EMIT_PLAN))
        return bad
    text = emit.render(doc, out, done).markdown
    lines = text.split("\n")
    got = text.count(EMIT_MIDDLE)
    if got != 1:
        bad.append("합성② (가) — 사이의 전폭 행 글자 %r 가 출력에 %d번이다 "
                   "(기대 1번)" % (EMIT_MIDDLE, got))
    if EMIT_MIDDLE_ROW not in lines:
        bad.append("합성② (가) — 기대한 줄 %r 가 출력에 없다"
                   % EMIT_MIDDLE_ROW)
    blank = lines.count(EMIT_BLANK_ROW)
    if blank != EMIT_BLANK_COUNT:
        bad.append("합성② (나) — 빈 칸만 있는 표 줄 %r 가 %d줄이다 (기대 "
                   "%d줄)" % (EMIT_BLANK_ROW, blank, EMIT_BLANK_COUNT))
    for mark in EMIT_EDGE:
        if text.count(mark) != 1 or mark not in lines:
            bad.append("합성② (다) — 가장자리 전폭 행 %r 가 문단으로 "
                       "꺼내지지 않았다 (출력 %d번 · 단독 줄 %s)"
                       % (mark, text.count(mark), mark in lines))
    return bad


# ── 합성 증인 ③ — **줄 머리 표지를 막는 꼴** (F-81 · D-143) ─────────────
#
# 줄 머리가 블록 표지인 본문 문단은 표지를 막아 **본문으로** 낸다
# (`emit._lead_escape`). 막는 `\` 는 표지의 **문장부호 앞**에 둔다 —
# CommonMark 는 ASCII 문장부호만 이스케이프로 읽으므로, 숫자 앞에 두면
# `\` 가 렌더링에 글자로 남는다 (F-81). `N)` 도 순서 목록 표지라 막는다
# (D-143).
#
#     `1. x`  →  `1\. x`
#     `1) x`  →  `1\) x`
#     `* x`   →  `\* x`      문장부호 하나인 표지는 그 앞이 곧 표지 앞이다
#     `1.`    →  `1\.`       표지 뒤가 **줄 끝**이어도 표지다 — 글자 없이
#     `2)`    →  `2\)`       표지만 있는 줄을 CommonMark 는 빈 목록 항목 ·
#     `-`     →  `\-`        빈 제목으로 읽는다 (F-101)
#     `#`     →  `\#`
#     `1.` + 굵게 `x`  →  `1.**x**`   표지 바로 뒤가 글자 아닌 노드면 줄 끝이
#                                     아니고 표지도 아니다 — 막지 않는다
#
# 본문 문단에 `outlineLvl 9`(제목 아님)를 선언한다 — `1. x` 는 짧아서
# 번호 세그먼트 신호로 제목 후보가 되는데, 그 선언이 추론을 막는다 (D-87).
# 넣는 글자와 기댓값을 **따로 글자로 적는다** (AGENTS.md §6-5).
LEAD_IN = ("머리 문단이다. 이 문서는 줄 머리가 블록 표지인 본문 문단을 담는다.",
           "1. x", "1) x", "* x", "1.", "2)", "-", "#")
LEAD_RUNS = (("1.", False), ("x", True))      # (글자, 굵게) — 런 둘인 문단
LEAD_OUT = ("머리 문단이다. 이 문서는 줄 머리가 블록 표지인 본문 문단을 담는다.",
            "1\\. x", "1\\) x", "\\* x", "1\\.", "2\\)", "\\-", "\\#",
            "1.**x**")


def _lead_doc() -> str:
    """증인 ③ 의 `.docx` — 머리 문단 하나와 **제목 아님을 선언한** 본문 문단."""
    def para(text, ppr=""):
        return ('<w:p>%s<w:r><w:t xml:space="preserve">%s</w:t></w:r></w:p>'
                % (ppr, text))

    body = para(LEAD_IN[0]) + "".join(
        para(text, '<w:pPr><w:outlineLvl w:val="9"/></w:pPr>')
        for text in LEAD_IN[1:])
    body += ('<w:p><w:pPr><w:outlineLvl w:val="9"/></w:pPr>%s</w:p>'
             % "".join('<w:r>%s<w:t xml:space="preserve">%s</w:t></w:r>'
                       % ("<w:rPr><w:b/></w:rPr>" if bold else "", text)
                       for text, bold in LEAD_RUNS))
    where = _scratch()
    path = os.path.join(where, "lead.docx")
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("[Content_Types].xml", EMIT_TYPES)
        zf.writestr("_rels/.rels", EMIT_RELS)
        zf.writestr("word/document.xml", EMIT_HEAD + body + EMIT_TAIL)
    return path


def probe_lead() -> List[str]:
    """합성 증인 ③. **줄 머리 표지를 문장부호 앞의 `\\` 로 막는가.**"""
    doc = parse.parse(_lead_doc())
    out = pipeline.run(doc)
    done = materialize.apply(out.refined, out.tables, walk.tables(doc),
                             pages=out.pages1)
    text = emit.render(doc, out, done).markdown
    got = tuple(line for line in text.split("\n")
                if line.strip() and not line.startswith("[Page_"))
    if got != LEAD_OUT:
        return ["합성③ — 본문 줄이 %s 다 (기대 %s)"
                % (list(got), list(LEAD_OUT))]
    return []


# ── 합성 증인 ④ — **강조 벗기기는 글자 `*` 를 표지로 세지 않는다** (F-84) ──
#
# 인용 · 캡션 · 제목 · 머리행은 줄 전체를 감싼 강조를 벗긴다
# (`lower._unmark`). 벗기는 표지는 **감싼 노드**(기울임 `*` · 굵게 `**`)의
# 것뿐이다. 원문 글자의 `*` 는 표지가 아니다 — 그것을 닫는 표지로 세면
# 여는 표지 하나와 글자 `*` 하나가 함께 걷혀 **글자가 사라지고** 짝 없는
# 표지가 남는다.
#
#     기울임 `x` + 글자 `;*`   →  `> *x*;\*`  (벗기지 않는다 — 뒤가 글자다)
#     글자 `*` 를 세면          →  `> x\*;`    (글자 `*` 0번)
#
# 글자 `*` 는 자리와 상관없이 `\*` 로 나간다 (D-170) — 걷고 남은 표지도 글자다.
#
# 이 손실은 글자 보존 검사가 못 본다 — I8 은 `*` 를 벗기고 견준다 (F-82).
# 본문 문단에 Quote 스타일을 선언해 인용으로 만든다 (DQ — 인용은 선언만 ·
# D-169). 넣는 글자와 기댓값을 **따로 글자로 적는다** (AGENTS.md §6-5).
STARS_HEAD = "머리 문단이다. 이 문서는 기울임 뒤에 글자 별표가 오는 인용 줄을 담는다."
STARS_RUNS = (("x", True), (";*", False))      # (글자, 기울임)
STARS_OUT = ("머리 문단이다. 이 문서는 기울임 뒤에 글자 별표가 오는 인용 줄을 담는다.",
             "> *x*;\\*")


def _stars_doc() -> str:
    """증인 ④ 의 `.docx` — 머리 문단 하나와 **Quote 스타일** 문단 하나."""
    runs = "".join(
        '<w:r>%s<w:t xml:space="preserve">%s</w:t></w:r>'
        % ("<w:rPr><w:i/></w:rPr>" if italic else "", text)
        for text, italic in STARS_RUNS)
    body = ('<w:p><w:r><w:t xml:space="preserve">%s</w:t></w:r></w:p>'
            % STARS_HEAD
            + '<w:p><w:pPr><w:pStyle w:val="Quote"/></w:pPr>%s</w:p>' % runs)
    where = _scratch()
    path = os.path.join(where, "stars.docx")
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("[Content_Types].xml", EMIT_TYPES)
        zf.writestr("_rels/.rels", EMIT_RELS)
        zf.writestr("word/styles.xml", QUOTE_STYLES)
        zf.writestr("word/document.xml", EMIT_HEAD + body + EMIT_TAIL)
    return path


def probe_stars() -> List[str]:
    """합성 증인 ④. **인용 줄을 벗길 때 글자 `*` 가 남는가.**"""
    doc = parse.parse(_stars_doc())
    out = pipeline.run(doc)
    done = materialize.apply(out.refined, out.tables, walk.tables(doc),
                             pages=out.pages1)
    text = emit.render(doc, out, done).markdown
    got = tuple(line for line in text.split("\n")
                if line.strip() and not line.startswith("[Page_"))
    if got != STARS_OUT:
        return ["합성④ — 본문 줄이 %s 다 (기대 %s)"
                % (list(got), list(STARS_OUT))]
    return []


# ── 합성 증인 ⑤ — **글자 보존(I8)이 줄 머리 표지의 막음을 되돌리는가** (F-86) ──
#
# 증인 ③ 의 문서를 글자 보존 검사(`04_check/emitted.py`)의 셈으로 다시 본다.
# 막는 `\` 는 Emitter 가 더한 표기이므로 I8 은 견주기 전에 되돌린다 —
# 되돌리지 못하면 글자가 그대로 나갔는데도 **잃은 것으로** 센다. 막는 자리가
# 표지 앞(`\1.`)에서 문장부호 앞(`1\.`)으로 옮겨 간 뒤(F-81) 되돌리기가 그
# 꼴을 몰랐다 (F-86).
#
# 출력 꼴(`1\. x`)은 증인 ③ 이 먼저 못 박는다. 여기서는 I8 의 셈만 본다 —
# 잎(비교용 정규형)과 잃은 잎의 수다. `emitted` 는 상시 집합에서 이미
# 빨간불이라 그 안의 증인은 종료 코드를 바꾸지 못한다 (F-82). 그래서 초록
# 검사기인 여기에 둔다. 기댓값을 **글자로 적는다** (AGENTS.md §6-5).
LEAD_LEAVES = ("머리문단이다.이문서는줄머리가블록표지인본문문단을담는다.",
               "1.x", "1)x", "x", "1.", "2)", "-", "#", "1.x")
LEAD_LOST = 0


def _load_check(name: str):
    """`04_check/<name>.py` 를 **그 파일에서** 읽는다 (`robust._load` 와 같은 꼴)."""
    spec = importlib.util.spec_from_file_location(
        name, os.path.join(ROOT, "04_check", name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def probe_i8_lead() -> List[str]:
    """합성 증인 ⑤. **증인 ③ 의 문서에서 I8 이 잃은 잎이 없는가.**"""
    emitted = _load_check("emitted")
    path = _lead_doc()
    leaves = tuple(body for _, _, body
                   in emitted._leaves(parse.parse(path))[3])
    if leaves != LEAD_LEAVES:
        return ["합성⑤ — I8 의 잎이 %s 다 (기대 %s)"
                % (list(leaves), list(LEAD_LEAVES))]
    markdown, _ = emitted.convert(path)
    seen, lost = emitted._check("합성⑤", path, markdown)
    if lost != LEAD_LOST:
        return ["합성⑤ — 잎 %d개 중 %d개를 잃은 것으로 센다 (기대 %d)"
                % (seen, lost, LEAD_LOST)]
    return []


# ── 합성 증인 ⑥⑦⑧ — **출력 줄을 글자로 못 박는다** (F-82 · Q-109) ─────────
#
# 셋 다 `emitted` 에 있었다. 그 검사는 상시 집합에서 이미 빨간불이라(F-75)
# 그 안의 증인이 어긋나도 **종료 코드가 바뀌지 않았다** (F-82). 그래서
# 초록 검사기인 여기로 옮겼다. 넣는 글자와 기댓값은 옮기기 전과 **같은
# 글자**다 (AGENTS.md §6-5).
#
# 줄은 쪽 표식을 뺀 뒤의 **빈 줄 아닌 줄** 전부다 — 출력에 머리글은 없다
# (D-151).


def _w_para(body: str) -> str:
    return ('<w:p><w:r><w:t xml:space="preserve">%s</w:t></w:r></w:p>'
            % body)


def _w_cell(*paras: str) -> str:
    return "<w:tc>" + "".join(paras) + "</w:tc>"


def _w_styled(body: str, style: str) -> str:
    return ('<w:p><w:pPr><w:pStyle w:val="%s"/></w:pPr><w:r>' % style
            + '<w:t xml:space="preserve">%s</w:t></w:r></w:p>' % body)


def _w_span(span: int, *paras: str) -> str:
    return ('<w:tc><w:tcPr><w:gridSpan w:val="%d"/></w:tcPr>' % span
            + "".join(paras) + "</w:tc>")


def _w_quote(body: str, bold: bool) -> str:
    rpr = "<w:rPr><w:b/></w:rPr>" if bold else ""
    return ('<w:p><w:pPr><w:pStyle w:val="Quote"/></w:pPr><w:r>' + rpr
            + '<w:t xml:space="preserve">%s</w:t></w:r></w:p>' % body)


def _witness_zip(name: str, body: str, styles: str = "",
                 num_xml: str = "") -> str:
    """합성 `.docx` 를 임시 자리에 쓴다. 저장소에 파일을 넣지 않는다."""
    where = _scratch()
    path = os.path.join(where, name)
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("[Content_Types].xml", EMIT_TYPES)
        zf.writestr("_rels/.rels", EMIT_RELS)
        if styles:
            zf.writestr("word/styles.xml", styles)
        if num_xml:
            zf.writestr("word/numbering.xml", num_xml)
        zf.writestr("word/document.xml", EMIT_HEAD + body + EMIT_TAIL)
    return path


def _body_lines(path: str):
    """변환 출력에서 쪽 표식을 뺀 **빈 줄 아닌 줄**."""
    doc = parse.parse(path)
    out = pipeline.run(doc)
    done = materialize.apply(out.refined, out.tables, walk.tables(doc),
                             pages=out.pages1)
    text = emit.render(doc, out, done).markdown
    return tuple(line for line in text.split("\n")
                 if line.strip() and not line.startswith("[Page_"))


# ── 합성 증인 ⑥ — **U-2 규칙 ②** (퇴화 표의 행 이음 · D-73) ──────────────
#
# 퇴화 표의 한 행은 **칸마다 블록이 하나뿐일 때만** `' | '` 로 잇는다.
# I8 은 글자가 **있는지**만 보므로 한 줄로 이었는지 칸마다 끊었는지는
# 보지 못한다. 두 표는 **칸마다의 블록 수**만 다르다.
#
#     표 ①  1행 × 3칸 · 칸마다 블록 **하나**   → `One | Row | Table`
#     표 ②  1행 × 2칸 · 칸마다 블록 **셋**     → **안 잇는다** (칸 순서대로)
#
# ② 는 "퇴화 표면 무조건 잇는다" 를 잡는다 — 여섯 블록이 한 줄로 뭉친다.
# ① 은 잇기를 없애는 쪽을 잡는다.
RULE2 = (
    "머리 문단이다. 이 문서는 퇴화 표 둘을 담는다.",
    "One | Row | Table",
    "사이 문단.",
    "가1", "가2", "가3", "나1", "나2", "나3",
)


def probe_rule2() -> List[str]:
    """합성 증인 ⑥. **칸마다 블록이 하나뿐일 때만 `' | '` 로 잇는가.**"""
    body = "".join((
        _w_para("머리 문단이다. 이 문서는 퇴화 표 둘을 담는다."),
        "<w:tbl><w:tr>" + _w_cell(_w_para("One"))
        + _w_cell(_w_para("Row")) + _w_cell(_w_para("Table"))
        + "</w:tr></w:tbl>",
        _w_para("사이 문단."),
        "<w:tbl><w:tr>"
        + _w_cell(_w_para("가1"), _w_para("가2"), _w_para("가3"))
        + _w_cell(_w_para("나1"), _w_para("나2"), _w_para("나3"))
        + "</w:tr></w:tbl>",
    ))
    got = _body_lines(_witness_zip("u2_rule2.docx", body))
    if got != RULE2:
        return ["합성⑥ — 본문 줄이 %s 다 (기대 %s)"
                % (list(got), list(RULE2))]
    return []


# ── 합성 증인 ⑦ — **F-30** (꺼낸 전폭 행의 선언 제목 · D-74) ─────────────
#
# 데이터 표의 맨 앞 전폭 행은 표 밖으로 꺼낸다 (D-48 · A-4). 그 행이
# **선언한** 제목은 제목으로 나가야 한다 — 평문으로 내면 표 안에서 선언한
# 제목이 출력에서 사라지고, I8 은 글자만 보므로 그것을 못 본다.
#
#     표  3행 × 2열 `data` · 맨 앞 행이 **선언된 전폭 행**(`heading 3`)
#         → `### Standard B – 선언된 전폭 제목`
#
# **`#` 개수가 절 깊이인 것을 함께 못 박는다** (D-132) — 문서에 `heading 1`
# 을 하나 두어 그 절(깊이 1 · `##`) 안의 표에서 꺼낸 행이 깊이 2 · `###`
# 이 되게 했다. 문서 제목(Title 스타일)이 없으므로 `#` 줄은 없다 (D-133).
# `#` 을 하드코딩하면 깨진다.
F30 = (
    "## 문서 제목",
    "머리 문단이다. 이 문서는 데이터 표 하나를 담는다.",
    "### Standard B – 선언된 전폭 제목",
    "| A | B |",
    "| --- | --- |",
    "| C | D |",
)
HEAD_STYLES = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
               '<w:styles xmlns:w="http://schemas.openxmlformats.org/'
               'wordprocessingml/2006/main">'
               '<w:style w:styleId="Heading1"><w:name w:val="heading 1"/>'
               '</w:style>'
               '<w:style w:styleId="Heading3"><w:name w:val="heading 3"/>'
               '</w:style></w:styles>')


def probe_f30() -> List[str]:
    """합성 증인 ⑦. **꺼낸 전폭 행의 선언 제목이 `#` 으로 나가는가.**"""
    grid = ('<w:tblGrid><w:gridCol w:w="2000"/><w:gridCol w:w="2000"/>'
            "</w:tblGrid>")
    body = "".join((
        _w_styled("문서 제목", "Heading1"),
        _w_para("머리 문단이다. 이 문서는 데이터 표 하나를 담는다."),
        "<w:tbl>" + grid
        + "<w:tr>" + _w_span(2, _w_styled("Standard B – 선언된 전폭 제목",
                                          "Heading3")) + "</w:tr>"
        + "<w:tr>" + _w_cell(_w_para("A")) + _w_cell(_w_para("B"))
        + "</w:tr>"
        + "<w:tr>" + _w_cell(_w_para("C")) + _w_cell(_w_para("D"))
        + "</w:tr></w:tbl>",
    ))
    got = _body_lines(_witness_zip("f30.docx", body, HEAD_STYLES))
    if got != F30:
        return ["합성⑦ — 본문 줄이 %s 다 (기대 %s)"
                % (list(got), list(F30))]
    return []


# ── 합성 증인 ⑧ — **F-79** (줄 머리 이스케이프가 빠졌던 두 자리) ──────────
#
# 줄 머리가 블록 표지(`1.` · `*` · `-` · `+` · `#` · `>`)인 글자는 표지의
# 문장부호 앞에 `\` 를 붙여 **본문으로** 낸다. 안 붙이면 GFM 이 목록 항목이나
# 제목으로 읽는다. 그 피하기를 거치지 못한 자리가 둘이었다.
#
#     표    3행 × 2열 `data` · 맨 앞 행이 **선언 없는** 전폭 행 `1. …`
#           → `1\. 꺼낸 전폭 행`      꺼낸 행은 평문으로 나간다
#     인용  줄 전체가 굵은 `* 굵은 인용`
#           → `> \* 굵은 인용`        강조를 벗기면 줄 머리가 새로 드러난다
#     인용  굵지 않은 `* * * *`
#           → `> \* \* \* \*`         벗긴 **뒤** 피한다. 순서만 뒤집으면
#                                     (벗기기 → 피하기) 이 줄이 강조로
#                                     읽혀 벗겨지고 `*` 둘이 사라진다.
#                                     글자 `*` 는 자리와 상관없이 막는다
#                                     (D-170)
F79 = (
    "머리 문단이다. 이 문서는 데이터 표 하나와 인용 둘을 담는다.",
    "1\\. 꺼낸 전폭 행",
    "| A | B |",
    "| --- | --- |",
    "| C | D |",
    "> \\* 굵은 인용",
    "> \\* \\* \\* \\*",
)
QUOTE_STYLES = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<w:styles xmlns:w="http://schemas.openxmlformats.org/'
                'wordprocessingml/2006/main">'
                '<w:style w:styleId="Quote"><w:name w:val="Quote"/></w:style>'
                '</w:styles>')


def probe_f79() -> List[str]:
    """합성 증인 ⑧. **줄 머리가 블록 표지인 글자가 본문으로 나가는가.**"""
    grid = ('<w:tblGrid><w:gridCol w:w="2000"/><w:gridCol w:w="2000"/>'
            "</w:tblGrid>")
    body = "".join((
        _w_para("머리 문단이다. 이 문서는 데이터 표 하나와 인용 둘을 담는다."),
        "<w:tbl>" + grid
        + "<w:tr>" + _w_span(2, _w_para("1. 꺼낸 전폭 행")) + "</w:tr>"
        + "<w:tr>" + _w_cell(_w_para("A")) + _w_cell(_w_para("B"))
        + "</w:tr>"
        + "<w:tr>" + _w_cell(_w_para("C")) + _w_cell(_w_para("D"))
        + "</w:tr></w:tbl>",
        _w_quote("* 굵은 인용", bold=True),
        _w_quote("* * * *", bold=False),
    ))
    got = _body_lines(_witness_zip("f79.docx", body, QUOTE_STYLES))
    if got != F79:
        return ["합성⑧ — 본문 줄이 %s 다 (기대 %s)"
                % (list(got), list(F79))]
    return []


# ── 합성 증인 ⑨ — **문서 문법의 눈** (D-129 · D-145 · 회의록 §7-4) ──────────
#
# 문법 검사(`_grammar`)가 위반을 내는 꼴이 상시 집합에 없을 수 있다. 그러면
# 그 눈이 감겨 있어도 초록이다. 그래서 손으로 만든 IR₁ 트리 셋을 넣고, 낸
# 위반을 **글자로 적은** 기댓값과 견준다 (AGENTS.md §6-5).
#
#     (가) 데이터 표 칸 안에서 열린 절   → 자리 위반
#     (나) 부모와 수준이 같은 자식 절     → 수준 위반
#     (다) 칸 안 제목은 잎 · 수준 1 → 3   → 위반 없음 (건너뜀은 진단이다)
def _leaf(path: str, tag: str = "text", parent: str = "body"):
    return refined.Node(path=path, tag=tag, parent=parent, text=path)


def _grammar_trees():
    group, cell = tree.Group, "body[1].r0c0"
    opened = group(kind="table", head="body[1]", members=(
        _leaf("body[1]", "table"),
        group(kind="section", head=cell + "[0]", level=2,
              members=(_leaf(cell + "[0]", "heading", cell),))))
    kept = group(kind="table", head="body[1]", members=(
        _leaf("body[1]", "table"), _leaf(cell + "[0]", "heading", cell)))
    return (
        ("(가) 칸 안 절", group(kind="root", members=(
            group(kind="section", head="body[0]", level=1,
                  members=(_leaf("body[0]", "heading"), opened)),)),
         ["body[1].r0c0[0] — table 안에서 절을 연다"]),
        ("(나) 같은 수준", group(kind="root", members=(
            group(kind="section", head="body[0]", level=2, members=(
                _leaf("body[0]", "heading"),
                group(kind="section", head="body[2]", level=2,
                      members=(_leaf("body[2]", "heading"),
                               _leaf("body[3]"))))),)),
         ["body[2] 부모2 ≥ 자식2"]),
        ("(다) 맞는 꼴", group(kind="root", members=(
            group(kind="section", head="body[0]", level=1, members=(
                _leaf("body[0]", "heading"), kept,
                group(kind="section", head="body[2]", level=3,
                      members=(_leaf("body[2]", "heading"),
                               _leaf("body[3]"))))),)),
         []),
    )


# ── 합성 증인 ⑨ 빈 절 — **절은 블록이든 하위 절이든 하나 이상 담는다** (D-158) ──
#
# 손으로 만든 IR₁ 트리마다 (빈 절, D-161 이 지킨 절, 칸 안 제목의 빈 절)을
# **글자로 적는다**. 잎의 글자는 경로이고 `""` 면 빈 문단이다. `media` 는 글자
# 밖 내용을 가진 잎이다.
#
#     (라) 같은 수준 둘 — 앞 절이 비었다
#     (마) 선언 제목 바로 뒤의 같은 수준 추론 제목 → D-161 이 지킨 절 (빈 절 아님)
#     (바) 하위 절만 담은 절 → 빈 절 아님
#     (사) 묶음의 뒤 문단(`join_prev`)은 블록이 아니다 → 앞 절이 비었다
#     (아) 묶음의 뒤 문단의 그림은 블록이다 → 빈 절 아님
#     (자) 제목 문단 안의 그림은 그 뒤의 블록이다 → 빈 절 아님
#     (차) 빈 문단은 블록이 아니고 표 잎은 블록이다
#     (카) 선언 제목 → 문서 끝 → 빈 절 (D-161 은 추론 제목이 닫을 때만)
#     (타) 추론 제목 → 같은 수준 선언 제목 → 빈 절
#     (파) 칸 안 제목이 연 절 → 따로 센다 (빈 절 아님)
def _hj_node(path: str, tag: str = "text", text=None, prov: str = "",
             attrs=()):
    return refined.Node(path=path, tag=tag, parent="body",
                        text=path if text is None else text,
                        provenance=prov, attrs=attrs)


def _hj_section(head, level: int, *members):
    return tree.Group(kind="section", head=head.path, level=level,
                      members=(head,) + members)


def _empty_trees():
    def root(*members):
        return tree.Group(kind="root", members=members)

    def head(path, prov="", attrs=()):
        return _hj_node(path, "heading", prov=prov, attrs=attrs)

    body = _hj_node
    joined = (head("body[0]", attrs=(("join_next", "body[1]"),)),
              body("body[1]", attrs=(("join_prev", "body[0]"),)))
    none = frozenset()
    return (
        ("(라) 같은 수준 둘", root(
            _hj_section(head("body[0]"), 2),
            _hj_section(head("body[1]"), 2, body("body[2]"))),
         none, (["body[0]"], [], [])),
        ("(마) D-161", root(
            _hj_section(head("body[0]", "style"), 2),
            _hj_section(head("body[1]"), 2, body("body[2]"))),
         none, ([], ["body[0]"], [])),
        ("(바) 하위 절만", root(
            _hj_section(head("body[0]"), 1,
                        _hj_section(head("body[1]"), 2, body("body[2]")))),
         none, ([], [], [])),
        ("(사) 묶음의 뒤 문단", root(
            _hj_section(joined[0], 2, joined[1]),
            _hj_section(head("body[2]"), 2, body("body[3]"))),
         none, (["body[0]"], [], [])),
        ("(아) 뒤 문단의 그림", root(
            _hj_section(joined[0], 2, joined[1]),
            _hj_section(head("body[2]"), 2, body("body[3]"))),
         frozenset({"body[1]"}), ([], [], [])),
        ("(자) 제목 안 그림", root(
            _hj_section(head("body[0]"), 2),
            _hj_section(head("body[1]"), 2, body("body[2]"))),
         frozenset({"body[0]"}), ([], [], [])),
        ("(차) 빈 문단 · 표 잎", root(
            _hj_section(head("body[0]"), 2, body("body[1]", text="")),
            _hj_section(head("body[2]"), 2,
                        body("body[3]", tag="table", text=""))),
         none, (["body[0]"], [], [])),
        ("(카) 선언 → 문서 끝", root(
            _hj_section(head("body[0]", "style"), 2)),
         none, (["body[0]"], [], [])),
        ("(타) 추론 → 선언", root(
            _hj_section(head("body[0]"), 2),
            _hj_section(head("body[1]", "style"), 2, body("body[2]"))),
         none, (["body[0]"], [], [])),
        ("(파) 칸 안 제목의 절", root(
            _hj_section(head("body[0].r0c0[0]", "style"), 2),
            _hj_section(head("body[1]"), 2, body("body[2]"))),
         none, ([], [], ["body[0].r0c0[0]"])),
    )


def probe_grammar() -> List[str]:
    """합성 증인 ⑨. **문법 검사가 칸 안 절 · 수준 역전 · 빈 절을 잡는가.**"""
    bad = []
    for name, root, want in _grammar_trees():
        got = _grammar(root)
        if got != want:
            bad.append("합성⑨ %s — 위반이 %s 다 (기대 %s)"
                       % (name, got, want))
    for name, root, media, want in _empty_trees():
        got = _empty_sections(root, media)
        if got != want:
            bad.append("합성⑨ %s — (빈 절, D-161 이 지킨 절, 칸 안 제목의 "
                       "빈 절)이 %s 다 (기대 %s)" % (name, got, want))
        got = _grammar(root, media)
        if got != ["%s — 빈 절" % path for path in want[0]]:
            bad.append("합성⑨ %s — 문법 위반이 %s 다 (기대 빈 절 %s)"
                       % (name, got, want[0]))
    return bad


# ── 합성 증인 ⑩ — **칸 안 제목은 절을 열지 않고 칸 안에서 굵게** (D-129) ─────
#
# 표로 남는 데이터 표의 칸에 제목(`outlineLvl`)을 둔다. 제품 전체로 돌려
# 셋을 본다. 넣는 글자와 기댓값을 **따로 글자로 적는다** (AGENTS.md §6-5).
#
#     태그   칸 안 제목의 태그는 그대로다 — 추론을 잃지 않는다
#     IR₁    문법 위반이 없다 — 칸 안에 절이 없다
#     출력   칸 안 제목이 `**…**` 로 나간다. 같은 칸의 설명 문단과 이웃
#            칸은 그대로다
#
# 맨 앞 행은 **꺼내는 가장자리 전폭 행**이고 제목과 문단을 함께 담는다.
# 꺼낸 행은 표 밖이라 칸 안 제목 규칙이 걸리지 않고(D-146), 문단이 둘이라
# 본문 제목도 아니다 — 평문 문단 둘이다 (F-30 · D-74 · D-152). 문단 사이가
# 빈 줄인지는 증인 ⑱ 이 본다 — 이 증인은 빈 줄 아닌 줄만 견준다.
#
# 넷째 행은 **제목 표식이 `_plain` 의 판정에 섞이지 않는가**를 가른다 —
# 이웃 칸이 원문에서 굵다. 표식을 판정 앞에 넣으면 행 전체가 굵은 행으로
# 보여 둘 다 벗겨진다 (`| 둘째 제목 | 굵은 값 |`).
#
# 되돌림 변이 넷 — 칸마다 절을 다시 세움 · 굵게를 뺌 · 표식을 판정 앞에 넣음 ·
# 꺼낸 행에도 표식 — 이 여기서 빨간불이다.
CELL_HEAD_IN = ("문서 절", "머리 문단이다. 이 문서는 칸 안에 제목이 든 표 하나를 담는다.",
                "꺼낸 행 제목", "꺼낸 행 설명", "머리 A", "머리 B",
                "칸 제목", "설명 문단", "값", "둘째 제목", "굵은 값",
                "꼬리 문단이다.")
CELL_HEAD_PATH = "body[2].r2c0[0]"
CELL_HEAD_LABEL = ("heading", "2")
CELL_HEAD_OUT = (
    "## 문서 절",
    "머리 문단이다. 이 문서는 칸 안에 제목이 든 표 하나를 담는다.",
    "꺼낸 행 제목",
    "꺼낸 행 설명",
    "| 머리 A | 머리 B |",
    "| --- | --- |",
    "| **칸 제목**<br>설명 문단 | 값 |",
    "| **둘째 제목** | **굵은 값** |",
    "꼬리 문단이다.",
)


def _cell_head_doc() -> str:
    """증인 ⑩ 의 `.docx` — 제목 · 문단 · 4×2 데이터 표 · 문단."""
    def para(text, level=None, bold=False):
        ppr = ('<w:pPr><w:outlineLvl w:val="%d"/></w:pPr>' % level
               if level is not None else "")
        rpr = "<w:rPr><w:b/></w:rPr>" if bold else ""
        return ('<w:p>%s<w:r>%s<w:t xml:space="preserve">%s</w:t></w:r></w:p>'
                % (ppr, rpr, text))

    (title, head, cut, cut_note, a, b, name, note, value, second, strong,
     tail) = CELL_HEAD_IN
    table = ("<w:tbl><w:tblPr/><w:tblGrid>"
             + '<w:gridCol w:w="2000"/>' * 2 + "</w:tblGrid>"
             + "<w:tr>" + _w_span(2, para(cut, 1), para(cut_note)) + "</w:tr>"
             + "<w:tr>" + _w_cell(para(a)) + _w_cell(para(b)) + "</w:tr>"
             + "<w:tr>" + _w_cell(para(name, 1), para(note))
             + _w_cell(para(value)) + "</w:tr>"
             + "<w:tr>" + _w_cell(para(second, 1))
             + _w_cell(para(strong, bold=True)) + "</w:tr></w:tbl>")
    body = para(title, 0) + para(head) + table + para(tail)
    return _witness_zip("cellhead.docx", body)


def probe_cell_head() -> List[str]:
    """합성 증인 ⑩. **칸 안 제목이 절을 열지 않고 `**…**` 로 나가는가.**"""
    bad = []
    path = _cell_head_doc()
    doc = parse.parse(path)
    out = pipeline.run(doc)
    done = materialize.apply(out.refined, out.tables, walk.tables(doc),
                             pages=out.pages1)
    label = next(((node.tag, node.detail) for node in done.nodes
                  if node.path == CELL_HEAD_PATH), None)
    if label != CELL_HEAD_LABEL:
        bad.append("합성⑩ 태그 — %s 가 %s 다 (기대 %s)"
                   % (CELL_HEAD_PATH, label, CELL_HEAD_LABEL))
    got = _grammar(done.tree)
    if got:
        bad.append("합성⑩ IR₁ — 문법 위반 %s (기대 없음)" % got)
    lines = _body_lines(path)
    if lines != CELL_HEAD_OUT:
        bad.append("합성⑩ 출력 — 줄이 %s 다 (기대 %s)"
                   % (list(lines), list(CELL_HEAD_OUT)))
    return bad


# ── 합성 증인 ⑪ — **칸 안의 캡션 문단은 칸에서 한 번만 나간다** (F-87 · Q-110) ──
#
# 표로 남는 데이터 표의 머리 행 칸마다 캡션 스타일 문단을 하나씩 둔다. 그
# 문단은 **칸 글자**다 — 표 캡션으로 표 앞뒤에 한 번 더 내면 같은 글자가
# 두 번 나간다 (AGENTS.md §6.6 의 "2번 이상 = 중복"). 표 앞의 캡션 문단은
# **표 자신의 캡션**(칸 밖에서 표를 가리키는 것)이고 그대로 표 앞에 나간다.
#
#     표 앞 캡션 문단          → `**…**` 한 줄 — 표 자신의 캡션
#     머리 행 칸의 캡션 문단 둘  → 표 칸 안에만 — 출력에 **한 번**
#
# 칸 캡션을 다시 표 캡션으로 내는 변이와 표 자신의 캡션까지 빼는 변이를
# 함께 가른다. 넣는 글자와 기댓값을 **따로 글자로 적는다** (AGENTS.md §6-5).
CELL_CAP_IN = ("머리 문단이다. 이 문서는 칸 안에 캡션 문단이 든 표 하나를 담는다.",
               "표 1. 칸 안 캡션 표", "칸 캡션 A", "칸 캡션 B", "값 1", "값 2",
               "꼬리 문단이다.")
CELL_CAP_ONCE = ("칸 캡션 A", "칸 캡션 B")
CELL_CAP_OUT = (
    "머리 문단이다. 이 문서는 칸 안에 캡션 문단이 든 표 하나를 담는다.",
    "**표 1. 칸 안 캡션 표**",
    "| 칸 캡션 A | 칸 캡션 B |",
    "| --- | --- |",
    "| 값 1 | 값 2 |",
    "꼬리 문단이다.",
)
CAPTION_STYLES = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                  '<w:styles xmlns:w="http://schemas.openxmlformats.org/'
                  'wordprocessingml/2006/main">'
                  '<w:style w:styleId="Caption"><w:name w:val="caption"/>'
                  '</w:style></w:styles>')


def probe_cell_caption() -> List[str]:
    """합성 증인 ⑪. **칸 안의 캡션 문단이 출력에 한 번만 나가는가.**"""
    head, caption, left, right, one, two, tail = CELL_CAP_IN
    table = ("<w:tbl><w:tblPr/><w:tblGrid>"
             + '<w:gridCol w:w="2000"/>' * 2 + "</w:tblGrid>"
             + "<w:tr>" + _w_cell(_w_styled(left, "Caption"))
             + _w_cell(_w_styled(right, "Caption")) + "</w:tr>"
             + "<w:tr>" + _w_cell(_w_para(one)) + _w_cell(_w_para(two))
             + "</w:tr></w:tbl>")
    body = (_w_para(head) + _w_styled(caption, "Caption") + table
            + _w_para(tail))
    lines = _body_lines(_witness_zip("cellcap.docx", body, CAPTION_STYLES))
    bad = []
    text = "\n".join(lines)
    for mark in CELL_CAP_ONCE:
        if text.count(mark) != 1:
            bad.append("합성⑪ — 칸 캡션 %r 가 출력에 %d번이다 (기대 1번)"
                       % (mark, text.count(mark)))
    if lines != CELL_CAP_OUT:
        bad.append("합성⑪ — 본문 줄이 %s 다 (기대 %s)"
                   % (list(lines), list(CELL_CAP_OUT)))
    return bad


# ── 합성 증인 ⑫ — **이웃한 글머리 목록은 표지를 번갈아 쓴다** (D-147) ─────────
#
# CommonMark 는 빈 줄로 떨어진 두 목록이라도 글머리 글자가 같으면 **한
# 목록**으로 읽는다. 그래서 출력에서 바로 앞이 글머리 목록인 글머리 목록은
# 앞 목록과 다른 글자를 쓴다 — `-` 다음 `*`, `*` 다음 `-`. 넣는 글자와
# 기댓값을 **따로 글자로 적는다** (AGENTS.md §6-5).
#
#     (가) 문서 본문 — 글머리 목록 셋이 붙는다. 첫째와 둘째는 `numId` 가
#          달라 IR₁ 이 가르고, 둘째와 셋째 사이에는 **빈 문단**이 있다 —
#          찍히지 않으므로 사이로 치지 않는다. 그 뒤에 글자 있는 문단이
#          끼면 다음 목록은 다시 `-` 다
#     (나) 항목 안 — 한 항목에 하위 목록 둘이 붙는다. IR₁ 이 이 꼴을 만들지
#          않으므로 IR₂ 를 손으로 만들어 ℓ 의 그 자리(`lower._alternate`)에
#          넣고 E 로 찍는다
#
# 셋째가 `-` 인 것이 "`*` 다음은 `-`" 를, 넷째가 `-` 인 것이 "문단이 끼면
# 이웃이 아니다" 를 가른다 — 앞 목록이 `-` 로 끝나므로 문단을 건너 이웃으로
# 보면 넷째가 `*` 가 된다.
BULLETS_IN = ("머리 문단이다. 이 문서는 이웃한 글머리 목록을 담는다.",
              "가 목록", "나 목록", "다 목록", "사이 문단이다.", "라 목록")
BULLETS_OUT = (
    "머리 문단이다. 이 문서는 이웃한 글머리 목록을 담는다.",
    "- 가 목록",
    "* 나 목록",
    "- 다 목록",
    "사이 문단이다.",
    "- 라 목록",
)
BULLETS_ITEM_OUT = "- 항목\n  - 하위 가\n  * 하위 나"
BULLET_NUMBERING = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<w:numbering xmlns:w="http://schemas.openxmlformats.org/'
    'wordprocessingml/2006/main">'
    '<w:abstractNum w:abstractNumId="0"><w:lvl w:ilvl="0">'
    '<w:start w:val="1"/><w:numFmt w:val="bullet"/>'
    '<w:lvlText w:val="\u2022"/></w:lvl></w:abstractNum>'
    '<w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num>'
    '<w:num w:numId="2"><w:abstractNumId w:val="0"/></w:num>'
    '</w:numbering>')


def _w_item(num_id: int, body: str) -> str:
    return ('<w:p><w:pPr><w:numPr><w:ilvl w:val="0"/>'
            '<w:numId w:val="%d"/></w:numPr></w:pPr>' % num_id
            + '<w:r><w:t xml:space="preserve">%s</w:t></w:r></w:p>' % body)


def probe_bullets() -> List[str]:
    """합성 증인 ⑫. **바로 앞이 글머리 목록이면 다른 글머리 글자를 쓰는가.**"""
    head, first, second, third, between, fourth = BULLETS_IN
    body = (_w_para(head) + _w_item(1, first) + _w_item(2, second)
            + "<w:p/>" + _w_item(2, third) + _w_para(between)
            + _w_item(1, fourth))
    lines = _body_lines(_witness_zip("bullets.docx", body,
                                     num_xml=BULLET_NUMBERING))
    if lines != BULLETS_OUT:
        return ["합성⑫ (가) — 본문 줄이 %s 다 (기대 %s)"
                % (list(lines), list(BULLETS_OUT))]

    def item(marker, text, *rest):
        return ir2.ListItem(marker=marker, blocks=(
            ir2.Paragraph(inlines=(ir2.Text(text=text),)),) + rest)

    nested = ir2.List(items=(item(
        "-", "항목",
        ir2.List(items=(item("-", "하위 가"),)),
        ir2.List(items=(item("-", "하위 나"),))),))
    got = emit._BLOCK[ir2.List](lower._alternate([nested])[0])
    if got != BULLETS_ITEM_OUT:
        return ["합성⑫ (나) — 항목 안 하위 목록이 %r 다 (기대 %r)"
                % (got, BULLETS_ITEM_OUT)]
    return []


# ── 합성 증인 ⑬ — **번호 글자 꼴에 따라 표지를 고른다** (D-137) ─────────────
#
# 번호 글자가 GFM 순서 표지로 쓸 수 있는 꼴(아라비아 숫자 + `.` 또는 `)`)이면
# 그대로 표지다. 그 밖의 꼴은 표지를 `-` 로 하고 번호 글자를 항목 내용 맨
# 앞에 둔다 — 표지로 두면 GFM 이 목록으로 읽지 못해 평문이 된다. 넣는 글자와
# 기댓값을 **따로 글자로 적는다** (AGENTS.md §6-5).
#
#     `ganada` · `%1.`           → `- 가. 점검한다`
#     `decimal` · `%1)` · 3 부터  → `3) 기록한다`     값이 보존되는 순서 표지
NUMBERED_IN = ("머리 문단이다. 이 문서는 번호 꼴이 다른 목록 둘을 담는다.",
               "점검한다", "사이 문단이다.", "기록한다")
NUMBERED_OUT = (
    "머리 문단이다. 이 문서는 번호 꼴이 다른 목록 둘을 담는다.",
    "- 가. 점검한다",
    "사이 문단이다.",
    "3) 기록한다",
)
NUMBERED_NUMBERING = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<w:numbering xmlns:w="http://schemas.openxmlformats.org/'
    'wordprocessingml/2006/main">'
    '<w:abstractNum w:abstractNumId="0"><w:lvl w:ilvl="0">'
    '<w:start w:val="1"/><w:numFmt w:val="ganada"/>'
    '<w:lvlText w:val="%1."/></w:lvl></w:abstractNum>'
    '<w:abstractNum w:abstractNumId="1"><w:lvl w:ilvl="0">'
    '<w:start w:val="3"/><w:numFmt w:val="decimal"/>'
    '<w:lvlText w:val="%1)"/></w:lvl></w:abstractNum>'
    '<w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num>'
    '<w:num w:numId="2"><w:abstractNumId w:val="1"/></w:num>'
    '</w:numbering>')


def probe_numbered() -> List[str]:
    """합성 증인 ⑬. **GFM 표지가 아닌 번호 글자는 `-` 뒤 내용 앞에 두는가.**"""
    head, first, between, second = NUMBERED_IN
    body = (_w_para(head) + _w_item(1, first) + _w_para(between)
            + _w_item(2, second))
    lines = _body_lines(_witness_zip("numbered.docx", body,
                                     num_xml=NUMBERED_NUMBERING))
    if lines != NUMBERED_OUT:
        return ["합성⑬ — 본문 줄이 %s 다 (기대 %s)"
                % (list(lines), list(NUMBERED_OUT))]
    return []


# ── 합성 증인 ⑭ — **나뉜 표는 조각마다 표 하나다** (D-130) ─────────────────
#
# 열 경계가 서로 포함 관계가 아닌 두 구획(위 `[1, 3]` · 아래 `[3, 1]`)을 가운데
# 전폭 행 하나가 가른다. 나누면 조각마다 **그 조각의 행만으로** 논리 열을 잡은
# 표 하나가 나가고, 나누는 행은 그 사이의 문단이다. 나누지 않으면 논리 열 셋의
# 표 하나에 칸 글자가 되풀이된다 — `| 가 | 1 | 1 |`. 조각이 자기 행만 내지
# 않으면 글자가 두 번 나간다. 넣는 글자와 기댓값을 **따로 글자로 적는다**
# (AGENTS.md §6-5).
SPLIT_IN = ("머리 문단이다. 이 문서는 구획 둘을 이어 붙인 표 하나를 담는다.",
            "이름", "값", "가", "1", "둘째 구획", "항목", "수", "나", "2",
            "꼬리 문단이다.")
SPLIT_OUT = (
    "머리 문단이다. 이 문서는 구획 둘을 이어 붙인 표 하나를 담는다.",
    "| 이름 | 값 |",
    "| --- | --- |",
    "| 가 | 1 |",
    "둘째 구획",
    "| 항목 | 수 |",
    "| --- | --- |",
    "| 나 | 2 |",
    "꼬리 문단이다.",
)


def probe_split() -> List[str]:
    """합성 증인 ⑭. **나뉜 표가 조각마다 표 하나 · 사이 문단으로 나가는가.**"""
    head, a, b, c, d, band, e, f, g, h, tail = SPLIT_IN
    table = ("<w:tbl><w:tblPr/><w:tblGrid>"
             + '<w:gridCol w:w="1000"/>' * 4 + "</w:tblGrid>"
             + "<w:tr>" + _w_cell(_w_para(a)) + _w_span(3, _w_para(b))
             + "</w:tr><w:tr>" + _w_cell(_w_para(c))
             + _w_span(3, _w_para(d)) + "</w:tr>"
             + "<w:tr>" + _w_span(4, _w_para(band)) + "</w:tr>"
             + "<w:tr>" + _w_span(3, _w_para(e)) + _w_cell(_w_para(f))
             + "</w:tr><w:tr>" + _w_span(3, _w_para(g))
             + _w_cell(_w_para(h)) + "</w:tr></w:tbl>")
    lines = _body_lines(_witness_zip("split.docx",
                                     _w_para(head) + table + _w_para(tail)))
    if lines != SPLIT_OUT:
        return ["합성⑭ — 본문 줄이 %s 다 (기대 %s)"
                % (list(lines), list(SPLIT_OUT))]
    return []


# ── 합성 증인 ⑮ — **글상자 묶음** (D-138 · D-149) ──────────────────────────
#
# 닻 문단 하나에 상자가 **둘 이상**이면 글머리 목록 하나이고 상자 하나가 항목
# 하나다. 상자 안 블록이 둘 이상이면 둘째 블록부터 앞에 빈 줄을 두고 표지
# 폭만큼 들여 쓴다 (D-149) — 표도 항목 안에 든다. 상자의 첫 블록이 표면 표의
# 둘째 줄부터 들여 쓴다 (D-149 보강). 상자가 **하나**면 지금처럼 문단이다.
# 닻이 **표 칸 안**이면 그 표가 풀려도 칸 규칙이 이긴다 (㉢ — 지금처럼 문단).
# 빈 줄도 정준형의 일부라 **본문 글 전부**를 견준다. 넣는 글자와 기댓값을
# **따로 글자로 적는다** (AGENTS.md §6-5).
#
#     닻 가 · 상자 둘    ① 문단 둘 · ② 문단 + 표     → 목록 · 항목 둘
#     닻 나 · 상자 하나   문단 하나                   → 문단
#     닻 라 · 상자 둘    ① 표 하나 · ② 문단          → 목록 · 첫 항목이 표
#     1×1 표 칸의 닻 다 · 상자 둘 (표가 풀린다)        → 문단 셋
BOXES_IN = ("머리 문단이다. 이 문서는 글상자 묶음 넷을 담는다.",
            "닻 가", "상자 가 첫째", "상자 가 둘째", "둘째 상자 머리",
            "머리", "값", "하나", "둘", "사이 문단이다.",
            "닻 나", "상자 홀로", "사이 문단 둘이다.",
            "닻 라", "열", "수", "셋", "넷", "표 뒤 상자",
            "칸 닻", "칸 상자 하나", "칸 상자 둘", "끝 문단이다.")
BOXES_OUT = (
    "머리 문단이다. 이 문서는 글상자 묶음 넷을 담는다.\n"
    "\n"
    "닻 가\n"
    "\n"
    "- 상자 가 첫째\n"
    "\n"
    "  상자 가 둘째\n"
    "- 둘째 상자 머리\n"
    "\n"
    "  | 머리 | 값 |\n"
    "  | --- | --- |\n"
    "  | 하나 | 둘 |\n"
    "\n"
    "사이 문단이다.\n"
    "\n"
    "닻 나\n"
    "\n"
    "상자 홀로\n"
    "\n"
    "사이 문단 둘이다.\n"
    "\n"
    "닻 라\n"
    "\n"
    "- | 열 | 수 |\n"
    "  | --- | --- |\n"
    "  | 셋 | 넷 |\n"
    "- 표 뒤 상자\n"
    "\n"
    "칸 닻\n"
    "\n"
    "칸 상자 하나\n"
    "\n"
    "칸 상자 둘\n"
    "\n"
    "끝 문단이다.")


def _w_box(*blocks: str) -> str:
    """글상자 하나 — 문단 안의 그림 런이 담은 `w:txbxContent`."""
    return ("<w:r><w:drawing><w:txbxContent>" + "".join(blocks)
            + "</w:txbxContent></w:drawing></w:r>")


def _w_anchor(body: str, *boxes: str) -> str:
    """글자와 글상자를 담은 닻 문단."""
    return ('<w:p><w:r><w:t xml:space="preserve">%s</w:t></w:r>' % body
            + "".join(boxes) + "</w:p>")


def _body_text(path: str) -> str:
    """변환 출력의 본문 글 전부 — 쪽 표식 블록(표식 줄과 그 뒤 빈 줄)만
    뺀다. **빈 줄을 남긴다.**"""
    doc = parse.parse(path)
    out = pipeline.run(doc)
    done = materialize.apply(out.refined, out.tables, walk.tables(doc),
                             pages=out.pages1)
    lines = emit.render(doc, out, done).markdown.strip("\n").split("\n")
    kept = []
    skip = False
    for line in lines:
        if re.match(r"^\[Page_\d+(-\d+)?\]$", line):
            skip = True
            continue
        if skip and not line.strip():
            skip = False
            continue
        skip = False
        kept.append(line)
    return "\n".join(kept).strip("\n")


def probe_boxes() -> List[str]:
    """합성 증인 ⑮. **글상자 묶음이 상자 수와 자리대로 나가는가.**"""
    (head, a, a1, a2, b1, h1, h2, v1, v2, between, b, b0, between2,
     d, g1, g2, w1, w2, d2, c, c1, c2, tail) = BOXES_IN

    def grid(top_left, top_right, low_left, low_right):
        return ("<w:tbl><w:tblPr/><w:tblGrid>"
                + '<w:gridCol w:w="1000"/>' * 2 + "</w:tblGrid>"
                + "<w:tr>" + _w_cell(_w_para(top_left))
                + _w_cell(_w_para(top_right)) + "</w:tr><w:tr>"
                + _w_cell(_w_para(low_left)) + _w_cell(_w_para(low_right))
                + "</w:tr></w:tbl>")
    table = grid(h1, h2, v1, v2)
    cell = ("<w:tbl><w:tblPr/><w:tblGrid><w:gridCol w:w=\"2000\"/>"
            "</w:tblGrid><w:tr>"
            + _w_cell(_w_anchor(c, _w_box(_w_para(c1)), _w_box(_w_para(c2))))
            + "</w:tr></w:tbl>")
    body = (_w_para(head)
            + _w_anchor(a, _w_box(_w_para(a1), _w_para(a2)),
                        _w_box(_w_para(b1), table))
            + _w_para(between) + _w_anchor(b, _w_box(_w_para(b0)))
            + _w_para(between2)
            + _w_anchor(d, _w_box(grid(g1, g2, w1, w2)), _w_box(_w_para(d2)))
            + cell + _w_para(tail))
    text = _body_text(_witness_zip("boxes.docx", body))
    if text != BOXES_OUT:
        return ["합성⑮ — 본문 글이 %r 다 (기대 %r)" % (text, BOXES_OUT)]
    return []


# ── 합성 증인 ⑯ — **미주는 `[^e<w:id>]` 로 나간다** (D-140 · Q-97) ─────────
#
# 각주와 미주는 `w:id` 공간이 따로다 — `notes.docx` 처럼 같은 `w:id="1"` 이
# 둘 다에 있다. 본문 문단 하나가 각주 1 · 미주 1 · 미주 3 을 차례로 쓴다
# (미주 2 는 없다 — 지운 뒤 번호). 정의는 각주와 같은 자리(쓴 절의 끝, 절
# 밖이면 문서 끝)에 **쓰인 순서로** 나간다. 넣는 글자와 기댓값을 **따로
# 글자로 적는다** (AGENTS.md §6-5).
#
#     각주 1 "각주 글"        → `[^1]`   보이는 번호는 각주의 차례 (D-62)
#     미주 1 "미주 글"        → `[^e1]`  `e` + `w:id`
#     미주 3 "미주 셋"        → `[^e3]`  차례(2)가 아니라 `w:id`
NOTES_IN = ("본문 가", " 나", " 다", ".", "각주 글", "미주 글", "미주 셋")
NOTES_OUT = ("본문 가[^1] 나[^e1] 다[^e3].\n"
             "\n"
             "[^1]: 각주 글\n"
             "\n"
             "[^e1]: 미주 글\n"
             "\n"
             "[^e3]: 미주 셋")
_NOTE_REL = ("http://schemas.openxmlformats.org/officeDocument/2006/"
             "relationships/")


def _notes_doc() -> str:
    """증인 ⑯ 의 `.docx` — 각주 파트 · 미주 파트와 그 관계를 둔다."""
    a, b, c, d, foot, end1, end3 = NOTES_IN
    head = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    w = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'

    def run(body):
        return '<w:r><w:t xml:space="preserve">%s</w:t></w:r>' % body

    def note(tag, ident, body):
        return '<w:%s w:id="%s"><w:p>%s</w:p></w:%s>' % (tag, ident, body,
                                                          tag)

    body = ("<w:p>" + run(a) + '<w:r><w:footnoteReference w:id="1"/></w:r>'
            + run(b) + '<w:r><w:endnoteReference w:id="1"/></w:r>'
            + run(c) + '<w:r><w:endnoteReference w:id="3"/></w:r>'
            + run(d) + "</w:p>")
    rels = ('<Relationships xmlns="http://schemas.openxmlformats.org/package/'
            '2006/relationships"><Relationship Id="rId1" Type="%sfootnotes" '
            'Target="footnotes.xml"/><Relationship Id="rId2" Type="%sendnotes" '
            'Target="endnotes.xml"/></Relationships>' % (_NOTE_REL, _NOTE_REL))
    where = _scratch()
    path = os.path.join(where, "notes.docx")
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("[Content_Types].xml", EMIT_TYPES)
        zf.writestr("_rels/.rels", EMIT_RELS)
        zf.writestr("word/_rels/document.xml.rels", head + rels)
        zf.writestr("word/document.xml", EMIT_HEAD + body + EMIT_TAIL)
        zf.writestr("word/footnotes.xml",
                    head + "<w:footnotes %s>%s%s</w:footnotes>"
                    % (w, note("footnote", "0", "<w:r><w:separator/></w:r>"),
                       note("footnote", "1", run(foot))))
        zf.writestr("word/endnotes.xml",
                    head + "<w:endnotes %s>%s%s%s</w:endnotes>"
                    % (w, note("endnote", "0", "<w:r><w:separator/></w:r>"),
                       note("endnote", "1", run(end1)),
                       note("endnote", "3", run(end3))))
    return path


def probe_notes() -> List[str]:
    """합성 증인 ⑯. **각주와 같은 `w:id` 의 미주가 제 글자로 나가는가.**"""
    text = _body_text(_notes_doc())
    if text != NOTES_OUT:
        return ["합성⑯ — 본문 글이 %r 다 (기대 %r)" % (text, NOTES_OUT)]
    return []


# ── 합성 증인 ⑰ — **I3 의 예외는 D-153 하나다** ─────────────────────────
#
# 선언 제목이 캡션이 되는 자리는 캡션 꼴 · 짝 · 다툼 없음을 모두 만족할
# 때뿐이다. 넣은 선언 제목 여섯 가운데 **하나만** 셋을 만족한다.
#
#     body[2]  `Figure 1. …` · 그림 바로 뒤            → 예외 (캡션이 된다)
#     body[4]  `Table 2. …` · 앞뒤가 글               → 짝이 없다
#     body[7]  `개요` · 그림 바로 뒤                   → 꼴이 아니다
#     body[9]  `Table 3. …` · 표 앞 · 표 뒤에 선언 캡션 → 다툰다 (이미 캡션)
#     body[13] `Table 4. …` · 표 앞                   → 다툰다 (같은 규칙의
#     body[15] `Table 5. …` · 같은 표 뒤                  다른 후보)
#
# 제품이 예외 밖의 선언을 바꾸면 `_i3` 가 그 자리를 위반으로 낸다. 예외가
# 실제로 쓰였는지도 본다 — 쓰이지 않으면 `_i3` 의 초록이 공짜다.
I3_EXEMPT = "body[2]"
I3_STYLES = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
             '<w:styles xmlns:w="http://schemas.openxmlformats.org/'
             'wordprocessingml/2006/main">'
             '<w:style w:styleId="Heading2"><w:name w:val="heading 2"/>'
             '</w:style>'
             '<w:style w:styleId="Caption"><w:name w:val="caption"/>'
             '</w:style></w:styles>')
I3_IMAGE = ('<w:p><w:r><w:drawing><wp:inline xmlns:wp="http://schemas.'
            'openxmlformats.org/drawingml/2006/wordprocessingDrawing">'
            '<wp:extent cx="9525" cy="9525"/><wp:docPr id="1" name="그림 1"/>'
            "</wp:inline></w:drawing></w:r></w:p>")


def _i3_table(*texts: str) -> str:
    return ("<w:tbl><w:tr>" + _w_cell(_w_para(texts[0]))
            + _w_cell(_w_para(texts[1])) + "</w:tr><w:tr>"
            + _w_cell(_w_para(texts[2])) + _w_cell(_w_para(texts[3]))
            + "</w:tr></w:tbl>")


def probe_i3() -> List[str]:
    """합성 증인 ⑰. **선언 제목이 캡션이 되는 자리가 D-153 의 예외뿐인가.**"""
    body = "".join((
        _w_para("머리 문단이다."),                              # body[0]
        I3_IMAGE,                                              # body[1]
        _w_styled("Figure 1. 예외 그림", "Heading2"),           # body[2]
        _w_para("사이 문단 하나."),                             # body[3]
        _w_styled("Table 2. 짝 없는 제목", "Heading2"),         # body[4]
        _w_para("사이 문단 둘."),                               # body[5]
        I3_IMAGE,                                              # body[6]
        _w_styled("개요", "Heading2"),                         # body[7]
        _w_para("사이 문단 셋."),                               # body[8]
        _w_styled("Table 3. 다투는 제목", "Heading2"),          # body[9]
        _i3_table("가", "나", "다", "라"),                       # body[10]
        _w_styled("표 9. 이미 캡션", "Caption"),                 # body[11]
        _w_para("사이 문단 넷."),                               # body[12]
        _w_styled("Table 4. 앞 제목", "Heading2"),              # body[13]
        _i3_table("마", "바", "사", "아"),                       # body[14]
        _w_styled("Table 5. 뒤 제목", "Heading2"),              # body[15]
        _w_para("꼬리 문단이다."),                              # body[16]
    ))
    doc = parse.parse(_witness_zip("i3_d153.docx", body, I3_STYLES))
    out = pipeline.run(doc)
    tags = {node.path: node.tag for node in out.refined}
    bad = []
    if tags.get(I3_EXEMPT) != "caption":
        bad.append("예외 자리 %s 가 %r 다 (기대 'caption') — 예외가 쓰이지 "
                   "않으면 `_i3` 의 초록이 공짜다"
                   % (I3_EXEMPT, tags.get(I3_EXEMPT)))
    note = _i3(doc, out)
    if note:
        bad.append("I3 — %s" % note)
    return bad


# ── 합성 증인 ⑱ — **표 밖으로 나온 칸 글은 문단마다 따로** (D-152) ─────────
#
# 칸 글이 표 밖에 놓이는 세 자리에 문단을 **둘씩** 둔다. 표 밖이면 칸 안
# 문단을 `<br>` 로 잇지 않고 문단마다 따로(빈 줄로 나뉜 본문 문단) 낸다.
# 표로 남는 칸은 인라인만 담으므로 `<br>` 로 잇는다 — 그대로다. 빈 줄도
# 꼴의 일부라 **본문 글 전부**를 견준다 — 한 문단 안 줄바꿈과 가른다.
#
#     꺼낸 행 (D-146)   맨 앞 전폭 행 · 선언 제목 + 설명   → 문단 둘 · `#` 없음
#     표 칸             표로 남는 칸 · 문단 둘              → `칸 첫째<br>칸 둘째`
#     사이 행 (D-130)   나누는 전폭 행 · 문단 둘            → 문단 둘
#     풀린 표 (D-145)   1×1 표 · 칸에 문단 둘              → 문단 둘
#
# 꺼낸 행의 설명 문단은 **문단 안 줄바꿈**(`w:br`)을 하나 담는다. 표 밖이므로
# 본문 문단의 줄바꿈 규칙을 따른다 — 줄바꿈 글자이고 `<br>` 가 아니다
# (D-152 보충). 문단 사이의 빈 줄과 문단 안의 줄바꿈이 한 자리에서 갈린다.
#
# 꺼낸 행의 제목은 **문단이 여럿인 행 안**이라 절을 열지 않는다 (F-30 ·
# D-74 — 칸에 문단이 하나일 때만 제목). 태그가 제목 그대로인지(아니면 이
# 증인이 제목 자리를 지나지 않는다), IR₁ 에 그 절이 없는지, 출력에 `#` 이
# 없는지를 함께 본다. 넣는 글자와 기댓값을 **따로 글자로 적는다**
# (AGENTS.md §6-5).
OUTSIDE_IN = ("머리 문단이다. 이 문서는 칸 글이 표 밖으로 나오는 세 자리를 담는다.",
              "꺼낸 행 제목", "꺼낸 행 설명", "설명 둘째 줄", "머리 A", "머리 B",
              "칸 첫째", "칸 둘째", "값", "둘째 값", "셋째 값",
              "사이 문단이다.",
              "이름", "값 열", "가", "1", "사이 행 첫째", "사이 행 둘째",
              "항목", "수", "나", "2",
              "둘째 사이 문단이다.",
              "풀린 칸 첫째", "풀린 칸 둘째",
              "꼬리 문단이다.")
OUTSIDE_HEAD = "body[1].r0c0[0]"
OUTSIDE_OUT = (
    "머리 문단이다. 이 문서는 칸 글이 표 밖으로 나오는 세 자리를 담는다.\n"
    "\n"
    "꺼낸 행 제목\n"
    "\n"
    "꺼낸 행 설명\n"
    "설명 둘째 줄\n"
    "\n"
    "| 머리 A | 머리 B |\n"
    "| --- | --- |\n"
    "| 칸 첫째<br>칸 둘째 | 값 |\n"
    "| 둘째 값 | 셋째 값 |\n"
    "\n"
    "사이 문단이다.\n"
    "\n"
    "| 이름 | 값 열 |\n"
    "| --- | --- |\n"
    "| 가 | 1 |\n"
    "\n"
    "사이 행 첫째\n"
    "\n"
    "사이 행 둘째\n"
    "\n"
    "| 항목 | 수 |\n"
    "| --- | --- |\n"
    "| 나 | 2 |\n"
    "\n"
    "둘째 사이 문단이다.\n"
    "\n"
    "풀린 칸 첫째\n"
    "\n"
    "풀린 칸 둘째\n"
    "\n"
    "꼬리 문단이다.")


def _section_heads(root) -> List[str]:
    """IR₁ 트리의 절 머리 경로 — 문서 순서."""
    heads: List[str] = []

    def visit(group) -> None:
        for member in group.members:
            if isinstance(member, tree.Group):
                if member.kind == "section":
                    heads.append(member.head)
                visit(member)

    visit(root)
    return heads


def probe_outside() -> List[str]:
    """합성 증인 ⑱. **표 밖으로 나온 칸 글이 문단마다 따로 나가는가.**"""
    (head, cut, cut_note, cut_more, a, b, first, second, value, low_a,
     low_b, between, s_a, s_b, s_c, s_d, band, band_note, s_e, s_f, s_g,
     s_h, between2, loose, loose_note, tail) = OUTSIDE_IN
    heading = ('<w:p><w:pPr><w:outlineLvl w:val="1"/></w:pPr><w:r>'
               '<w:t xml:space="preserve">%s</w:t></w:r></w:p>' % cut)
    # 문단 안 줄바꿈 — 한 런 안의 `w:br`
    broken = ('<w:p><w:r><w:t xml:space="preserve">%s</w:t><w:br/>'
              '<w:t xml:space="preserve">%s</w:t></w:r></w:p>'
              % (cut_note, cut_more))
    data = ("<w:tbl><w:tblPr/><w:tblGrid>"
            + '<w:gridCol w:w="2000"/>' * 2 + "</w:tblGrid>"
            + "<w:tr>" + _w_span(2, heading, broken) + "</w:tr>"
            + "<w:tr>" + _w_cell(_w_para(a)) + _w_cell(_w_para(b))
            + "</w:tr><w:tr>" + _w_cell(_w_para(first), _w_para(second))
            + _w_cell(_w_para(value)) + "</w:tr><w:tr>"
            + _w_cell(_w_para(low_a)) + _w_cell(_w_para(low_b))
            + "</w:tr></w:tbl>")
    split = ("<w:tbl><w:tblPr/><w:tblGrid>"
             + '<w:gridCol w:w="1000"/>' * 4 + "</w:tblGrid>"
             + "<w:tr>" + _w_cell(_w_para(s_a)) + _w_span(3, _w_para(s_b))
             + "</w:tr><w:tr>" + _w_cell(_w_para(s_c))
             + _w_span(3, _w_para(s_d)) + "</w:tr>"
             + "<w:tr>" + _w_span(4, _w_para(band), _w_para(band_note))
             + "</w:tr>"
             + "<w:tr>" + _w_span(3, _w_para(s_e)) + _w_cell(_w_para(s_f))
             + "</w:tr><w:tr>" + _w_span(3, _w_para(s_g))
             + _w_cell(_w_para(s_h)) + "</w:tr></w:tbl>")
    single = ('<w:tbl><w:tblPr/><w:tblGrid><w:gridCol w:w="4000"/>'
              "</w:tblGrid><w:tr>"
              + _w_cell(_w_para(loose), _w_para(loose_note))
              + "</w:tr></w:tbl>")
    path = _witness_zip("outside.docx", "".join((
        _w_para(head), data, _w_para(between), split, _w_para(between2),
        single, _w_para(tail))))
    doc = parse.parse(path)
    out = pipeline.run(doc)
    done = materialize.apply(out.refined, out.tables, walk.tables(doc),
                             pages=out.pages1)
    bad = []
    tag = next((node.tag for node in done.nodes
                if node.path == OUTSIDE_HEAD), None)
    if tag != "heading":
        bad.append("합성⑱ 태그 — %s 가 %r 다 (기대 'heading') — 제목이 "
                   "아니면 이 증인이 제목 자리를 지나지 않는다"
                   % (OUTSIDE_HEAD, tag))
    if OUTSIDE_HEAD in _section_heads(done.tree):
        bad.append("합성⑱ IR₁ — 문단이 여럿인 꺼낸 행의 제목 %s 가 절을 "
                   "연다 (기대: 열지 않는다)" % OUTSIDE_HEAD)
    got = _body_text(path)
    if got != OUTSIDE_OUT:
        bad.append("합성⑱ 출력 — 본문 글이 %r 다 (기대 %r)"
                   % (got, OUTSIDE_OUT))
    return bad



# ── 합성 증인 ⑲ — **제목 · 캡션 문단 안의 그림은 그 줄 바로 뒤 그림 문단** (F-3) ──
#
# 제목 줄과 캡션 줄에는 그림 문법을 넣지 않는다 — 그 문단 안의 그림은 그
# 줄 **바로 뒤에** 그림 문단으로 나간다(원문에서 그림이 글 앞에 있어도).
# 글자 없는 제목 · 캡션 문단은 줄이 없으므로 그 자리에 그림 문단만 나간다.
# 그림 이름은 내보낸 순서라 뒤 그림 문단의 이름도 그 차례를 따른다. 그림을
# 품은 문단 사이마다 글 문단을 둔다 — 캡션 짝(형제 ±1 의 그림 문단)이 생기면
# 캡션이 옮겨질 수 있어 이 증인이 묻는 자리가 흐려진다. 빈 줄도 꼴의 일부라
# **본문 글 전부**를 견준다 — 그림이 캡션 문단 안의 다음 줄로 붙으면 같은
# 문단으로 읽힌다. 넣는 글자와 기댓값을 **따로 글자로 적는다** (AGENTS.md §6-5).
#
#     body[1]  제목 · 그림이 글 앞     → `## 개요` · 그 뒤 그림 문단
#     body[3]  캡션 · 그림이 글 뒤     → `*그림 1. 구성도*` · 그 뒤 그림 문단
#     body[5]  글자 없는 제목 · 그림   → 그림 문단 (절을 열지 않는다 · D-132)
#     body[7]  글자 없는 캡션 · 그림   → 그림 문단
#     body[9]  그림만 있는 본문 문단   → 그림 문단 — 이름이 다섯째다
FIG_IN = ("머리 문단이다. 이 문서는 그림을 품은 제목 · 캡션 문단을 담는다.",
          "개요", "본문 하나.", "그림 1. 구성도", "본문 둘.", "본문 셋.",
          "본문 넷.", "꼬리 문단이다.")
FIG_TAGS = (("body[1]", "heading"), ("body[3]", "caption"),
            ("body[5]", "heading"), ("body[7]", "caption"))
FIG_SECTION = "body[1]"
FIG_MEDIA = (("word/media/image1.png", "media/img001.png"),
             ("word/media/image2.png", "media/img002.png"),
             ("word/media/image3.png", "media/img003.png"),
             ("word/media/image4.png", "media/img004.png"),
             ("word/media/image5.png", "media/img005.png"))
FIG_OUT = (
    "머리 문단이다. 이 문서는 그림을 품은 제목 · 캡션 문단을 담는다.\n"
    "\n"
    "## 개요\n"
    "\n"
    "![](media/img001.png)\n"
    "\n"
    "본문 하나.\n"
    "\n"
    "*그림 1. 구성도*\n"
    "\n"
    "![](media/img002.png)\n"
    "\n"
    "본문 둘.\n"
    "\n"
    "![](media/img003.png)\n"
    "\n"
    "본문 셋.\n"
    "\n"
    "![](media/img004.png)\n"
    "\n"
    "본문 넷.\n"
    "\n"
    "![](media/img005.png)\n"
    "\n"
    "꼬리 문단이다.")
_FIG_NS = ('xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/'
           'wordprocessingDrawing" '
           'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
           'xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/'
           'picture" '
           'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/'
           'relationships"')


def _w_pic(index: int) -> str:
    """그림 런 하나 — 관계 `rFig<index>` 의 `media/image<index>.png`."""
    return ('<w:r><w:drawing><wp:inline %s><wp:extent cx="9525" cy="9525"/>'
            '<wp:docPr id="%d" name="그림 %d"/><a:graphic><a:graphicData '
            'uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
            '<pic:pic><pic:blipFill><a:blip r:embed="rFig%d"/>'
            "</pic:blipFill></pic:pic></a:graphicData></a:graphic>"
            "</wp:inline></w:drawing></w:r>" % (_FIG_NS, index, index, index))


def _w_fig_para(style: str, runs: str) -> str:
    ppr = ('<w:pPr><w:pStyle w:val="%s"/></w:pPr>' % style) if style else ""
    return "<w:p>" + ppr + runs + "</w:p>"


def _w_run(body: str) -> str:
    return '<w:r><w:t xml:space="preserve">%s</w:t></w:r>' % body


def _figures_doc() -> str:
    """증인 ⑲ 의 `.docx` — 그림 관계 다섯과 그 미디어 파트를 둔다."""
    head, title, one, caption, two, three, four, tail = FIG_IN
    body = "".join((
        _w_para(head),                                          # body[0]
        _w_fig_para("Heading2", _w_pic(1) + _w_run(title)),     # body[1]
        _w_para(one),                                           # body[2]
        _w_fig_para("Caption", _w_run(caption) + _w_pic(2)),    # body[3]
        _w_para(two),                                           # body[4]
        _w_fig_para("Heading2", _w_pic(3)),                     # body[5]
        _w_para(three),                                         # body[6]
        _w_fig_para("Caption", _w_pic(4)),                      # body[7]
        _w_para(four),                                          # body[8]
        _w_fig_para("", _w_pic(5)),                             # body[9]
        _w_para(tail),                                          # body[10]
    ))
    rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/'
            'package/2006/relationships">' + "".join(
                '<Relationship Id="rFig%d" Type="%simage" '
                'Target="media/image%d.png"/>' % (index, _NOTE_REL, index)
                for index in range(1, 6)) + "</Relationships>")
    path = os.path.join(_scratch(), "figures.docx")
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("[Content_Types].xml", EMIT_TYPES)
        zf.writestr("_rels/.rels", EMIT_RELS)
        zf.writestr("word/_rels/document.xml.rels", rels)
        zf.writestr("word/styles.xml", I3_STYLES)
        zf.writestr("word/document.xml", EMIT_HEAD + body + EMIT_TAIL)
        for index in range(1, 6):
            zf.writestr("word/media/image%d.png" % index,
                        b"\x89PNG\r\n\x1a\n" + bytes([index]))
    return path


def probe_figures() -> List[str]:
    """합성 증인 ⑲. **제목 · 캡션 문단의 그림이 그 줄 바로 뒤에 나가는가.**"""
    path = _figures_doc()
    doc = parse.parse(path)
    out = pipeline.run(doc)
    done = materialize.apply(out.refined, out.tables, walk.tables(doc),
                             pages=out.pages1)
    nodes = {node.path: node for node in done.nodes}
    bad = []
    for where, want in FIG_TAGS:
        node = nodes.get(where)
        got = (node.tag, node.target) if node is not None else (None, None)
        if got != (want, ""):
            bad.append("합성⑲ 태그 — %s 가 (태그 %r · 짝 %r) 다 (기대 %r · "
                       "짝 없음) — 아니면 이 증인이 그 자리를 지나지 않는다"
                       % (where, got[0], got[1], want))
    heads = _section_heads(done.tree)
    if FIG_SECTION not in heads or "body[5]" in heads:
        bad.append("합성⑲ IR₁ — 절 머리가 %s 다 (기대: %s 는 절을 열고 "
                   "글자 없는 body[5] 는 열지 않는다)" % (heads, FIG_SECTION))
    media = emit.render(doc, out, done).media
    if media != FIG_MEDIA:
        bad.append("합성⑲ 이름 — 그림 이름이 %s 다 (기대 %s)"
                   % (list(media), list(FIG_MEDIA)))
    got = _body_text(path)
    if got != FIG_OUT:
        bad.append("합성⑲ 출력 — 본문 글이 %r 다 (기대 %r)" % (got, FIG_OUT))
    return bad

# ── 합성 증인 ⑳ — **제목 · 묶음 문단 안의 그림은 절의 내용이다** (D-158 · F-3) ──
#
# 빈 절을 내리는 규칙(Λ)과 문서 문법의 빈 절 조항(이 검사)이 그림을 같은 눈으로
# 보는가를 제품 전체로 돌려 본다. 그림은 제목 줄 바로 뒤에 나가므로(F-3) 그림을
# 품은 제목의 절은 비지 않았다. 넣는 글자와 기댓값을 **따로 글자로 적는다**.
#
#     body[1]  선언 h2 `그림 든 제목` + 그림  → 남는다 — 바로 뒤가 같은 수준 제목이어도
#              그림이 절의 내용이다
#     body[2]  선언 h2 `다음 제목`             → 남는다
#     body[4]  선언 h2 `앞 줄`                ┐ 묶음 — 뒤 문단 안의 그림 때문에 셋째 제목과
#     body[5]  선언 h2 `뒤 줄` + 그림         ┘ 붙지 않아 연속이 둘이다. 그림이 절의 내용이라
#              남는다 — 제목 줄 한 줄 · 그 뒤 그림 문단
#     body[6]  선언 h2 `셋째 제목`             → 남는다
#     body[8]  선언 h2 `외톨이 제목`           → 내린다 — 바로 뒤가 같은 수준 선언 제목
#              (번호로 시작해 묶지 않는다)이라 절이 비었다. 내리지 않으면 이 검사의 빈 절
#              조항이 그 절을 잡는다
#     body[9]  선언 h2 `2. 번호 제목`          → 남는다
HJ_IN = ("머리 문단이다. 이 문서는 그림을 품은 제목과 묶음을 담는다.",
         "그림 든 제목", "다음 제목", "본문 하나.", "앞 줄", "뒤 줄",
         "셋째 제목", "본문 둘.", "외톨이 제목", "2. 번호 제목", "본문 셋.")
HJ_OUT = (
    "머리 문단이다. 이 문서는 그림을 품은 제목과 묶음을 담는다.\n"
    "\n"
    "## 그림 든 제목\n"
    "\n"
    "![](media/img001.png)\n"
    "\n"
    "## 다음 제목\n"
    "\n"
    "본문 하나.\n"
    "\n"
    "## 앞 줄 뒤 줄\n"
    "\n"
    "![](media/img002.png)\n"
    "\n"
    "## 셋째 제목\n"
    "\n"
    "본문 둘.\n"
    "\n"
    "**외톨이 제목**\n"
    "\n"
    "## 2. 번호 제목\n"
    "\n"
    "본문 셋.")
HJ_SECTIONS = ["body[1]", "body[2]", "body[4]", "body[6]", "body[9]"]


def _hj_doc() -> str:
    """증인 ⑳ 의 `.docx` — 그림 관계 둘과 그 미디어 파트를 둔다."""
    (head, pictured, after, one, front, back, third, two, lone, numbered,
     tail) = HJ_IN
    body = "".join((
        _w_para(head),                                          # body[0]
        _w_fig_para("Heading2", _w_run(pictured) + _w_pic(1)),  # body[1]
        _w_fig_para("Heading2", _w_run(after)),                 # body[2]
        _w_para(one),                                           # body[3]
        _w_fig_para("Heading2", _w_run(front)),                 # body[4]
        _w_fig_para("Heading2", _w_run(back) + _w_pic(2)),      # body[5]
        _w_fig_para("Heading2", _w_run(third)),                 # body[6]
        _w_para(two),                                           # body[7]
        _w_fig_para("Heading2", _w_run(lone)),                  # body[8]
        _w_fig_para("Heading2", _w_run(numbered)),              # body[9]
        _w_para(tail),                                          # body[10]
    ))
    rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/'
            'package/2006/relationships">' + "".join(
                '<Relationship Id="rFig%d" Type="%simage" '
                'Target="media/image%d.png"/>' % (index, _NOTE_REL, index)
                for index in range(1, 3)) + "</Relationships>")
    path = os.path.join(_scratch(), "hj.docx")
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("[Content_Types].xml", EMIT_TYPES)
        zf.writestr("_rels/.rels", EMIT_RELS)
        zf.writestr("word/_rels/document.xml.rels", rels)
        zf.writestr("word/styles.xml", I3_STYLES)
        zf.writestr("word/document.xml", EMIT_HEAD + body + EMIT_TAIL)
        for index in range(1, 3):
            zf.writestr("word/media/image%d.png" % index,
                        b"\x89PNG\r\n\x1a\n" + bytes([index]))
    return path


def probe_hj() -> List[str]:
    """합성 증인 ⑳. **그림을 품은 제목 · 묶음의 절은 빈 절이 아니다.**"""
    path = _hj_doc()
    doc = parse.parse(path)
    out = pipeline.run(doc)
    done = materialize.apply(out.refined, out.tables, walk.tables(doc),
                             pages=out.pages1)
    bad = []
    heads = _section_heads(done.tree)
    if heads != HJ_SECTIONS:
        bad.append("합성⑳ IR₁ — 절 머리가 %s 다 (기대 %s)"
                   % (heads, HJ_SECTIONS))
    got = _empty_sections(done.tree, _media(doc))
    if got != ([], [], []):
        bad.append("합성⑳ IR₁ — 빈 절 셈이 %s 다 (기대 없음)" % (got,))
    got = _body_text(path)
    if got != HJ_OUT:
        bad.append("합성⑳ 출력 — 본문 글이 %r 다 (기대 %r)" % (got, HJ_OUT))
    return bad


# ── 합성 증인 ㉑ — **강조 런 안 글자의 머리 · 꼬리 `*` 를 E 가 막는다** (F-110 · F-120) ──
#
# 강조 런 안 글자가 `*` 로 시작하거나 끝나면 그 `*` 가 표지와 한 구분자 열이 되어
# (`*** x**`) CommonMark 가 표지를 짝짓지 못한다. 그 `*` 마다 앞에 `\` 를 둔다 —
# 문장부호 앞의 `\` 가 정준 꼴이다 (D-143 · F-84). 머리 · 꼬리의 `*` 열 전부를
# 막는다 — 하나만 막으면 남은 `*` 가 새 구분자 열이 된다. 막는 것은 E 다 —
# IR₂ 글자 노드는 원문 글자 그대로다 (D-122 · D-158 ③). 줄 전체를 감싼 강조를
# 벗기는 자리(인용 · 제목 · 캡션)는 벗긴 뒤 줄 머리 표지로 막으므로 인용 줄은
# **일부만 굵은** 꼴로 둔다. 넣는 글자와 기댓값을 **따로 글자로 적는다**.
#
#     body[1]  굵게 `* 굵게 머리`                 → `**\* 굵게 머리**`
#     body[2]  기울임 `* 기울임 머리`             → `*\* 기울임 머리*`
#     body[3]  굵은 기울임 `* 굵은 기울임 머리`   → `***\* 굵은 기울임 머리***`
#     body[4]  굵게 `굵게 꼬리*`                 → `**굵게 꼬리\***`
#     body[5]  기울임 `기울임 꼬리*`             → `*기울임 꼬리\**`
#     body[6]  굵은 기울임 `굵은 기울임 꼬리*`   → `***굵은 기울임 꼬리\****`
#     body[7]  굵게 `** 두 별 머리` + ` 뒤 글자`  → `**\*\* 두 별 머리** 뒤 글자`
#     body[8]  표 3×2 — 칸 굵게 `* 칸 머리` · `칸 꼬리*` → `**\* 칸 머리**` · `**칸 꼬리\***`
#     body[9]  인용 — 굵게 `** 두 별 인용` + ` 뒤 글자` → `> **\*\* 두 별 인용** 뒤 글자`
STAR_HEAD = "머리 문단이다. 이 문서는 강조 안 글자의 머리 · 꼬리가 별표인 줄을 담는다."
# 문단마다 (글자, 굵게, 기울임) 런의 열
STAR_RUNS = (
    (("* 굵게 머리", True, False),),
    (("* 기울임 머리", False, True),),
    (("* 굵은 기울임 머리", True, True),),
    (("굵게 꼬리*", True, False),),
    (("기울임 꼬리*", False, True),),
    (("굵은 기울임 꼬리*", True, True),),
    (("** 두 별 머리", True, False), (" 뒤 글자", False, False)),
)
STAR_CELLS = (("머리 가", "머리 나"), ("본문 가", "* 칸 머리"),
              ("본문 나", "칸 꼬리*"))  # 둘째 열의 본문 칸만 굵게
STAR_QUOTE = (("** 두 별 인용", True, False), (" 뒤 글자", False, False))
STAR_OUT = (
    "머리 문단이다. 이 문서는 강조 안 글자의 머리 · 꼬리가 별표인 줄을 담는다.",
    "**\\* 굵게 머리**",
    "*\\* 기울임 머리*",
    "***\\* 굵은 기울임 머리***",
    "**굵게 꼬리\\***",
    "*기울임 꼬리\\**",
    "***굵은 기울임 꼬리\\****",
    "**\\*\\* 두 별 머리** 뒤 글자",
    "| 머리 가 | 머리 나 |",
    "| --- | --- |",
    "| 본문 가 | **\\* 칸 머리** |",
    "| 본문 나 | **칸 꼬리\\*** |",
    "> **\\*\\* 두 별 인용** 뒤 글자",
)


def _w_runs(runs) -> str:
    """(글자, 굵게, 기울임) 런의 열 → 런 XML."""
    return "".join(
        '<w:r>%s<w:t xml:space="preserve">%s</w:t></w:r>'
        % ("<w:rPr>%s%s</w:rPr>" % ("<w:b/>" if bold else "",
                                    "<w:i/>" if italic else "")
           if bold or italic else "", text)
        for text, bold, italic in runs)


def probe_star() -> List[str]:
    """합성 증인 ㉑. **강조 안 글자의 머리 · 꼬리 `*` 를 막아 내는가.**"""
    rows = "".join(
        "<w:tr>" + _w_cell(_w_para(left)) + _w_cell(
            "<w:p>%s</w:p>" % _w_runs(((right, index > 0, False),)))
        + "</w:tr>" for index, (left, right) in enumerate(STAR_CELLS))
    table = ("<w:tbl><w:tblPr/><w:tblGrid>" + '<w:gridCol w:w="2000"/>' * 2
             + "</w:tblGrid>" + rows + "</w:tbl>")
    body = (_w_para(STAR_HEAD)
            + "".join("<w:p>%s</w:p>" % _w_runs(runs) for runs in STAR_RUNS)
            + table
            + '<w:p><w:pPr><w:pStyle w:val="Quote"/></w:pPr>%s</w:p>'
            % _w_runs(STAR_QUOTE))
    got = _body_lines(_witness_zip("star.docx", body, QUOTE_STYLES))
    if got != STAR_OUT:
        return ["합성㉑ — 본문 줄이 %s 다 (기대 %s)"
                % (list(got), list(STAR_OUT))]
    return []


# ── 합성 증인 ㉒ — **일부만 굵은 표 캡션은 굵게 한 번으로 감싼다** (F-119) ──────
#
# 표 캡션은 줄 전체를 `**…**` 로 감싼다. 글자 안에 일부만 굵은 런이 있으면 그
# 굵게를 먼저 푼다 — 그대로 두면 `****Table 2**: …**` 처럼 굵게가 겹친다. 푸는
# 자리는 내린 제목과 같은 `lower._strong` 이다 (D-158). 넣는 글자와 기댓값을
# **따로 글자로 적는다** (AGENTS.md §6-5).
#
#     body[1]  캡션 — 굵게 `Table 2` + `: 앞만 굵은 캡션`   → `**Table 2: 앞만 굵은 캡션**`
#     body[4]  캡션 — `Table 3. ` + 굵게 `뒤만 굵은 캡션`   → `**Table 3. 뒤만 굵은 캡션**`
CAP_BOLD_HEAD = "머리 문단이다. 이 문서는 일부만 굵은 표 캡션 둘을 담는다."
CAP_BOLD_RUNS = ((("Table 2", True, False), (": 앞만 굵은 캡션", False, False)),
                 (("Table 3. ", False, False), ("뒤만 굵은 캡션", True, False)))
CAP_BOLD_OUT = (
    "머리 문단이다. 이 문서는 일부만 굵은 표 캡션 둘을 담는다.",
    "**Table 2: 앞만 굵은 캡션**",
    "| A | B |",
    "| --- | --- |",
    "| C | D |",
    "사이 문단이다.",
    "**Table 3. 뒤만 굵은 캡션**",
    "| A | B |",
    "| --- | --- |",
    "| C | D |",
)


def probe_caption_bold() -> List[str]:
    """합성 증인 ㉒. **일부만 굵은 표 캡션이 굵게 한 번으로 나가는가.**"""
    table = ("<w:tbl><w:tblPr/><w:tblGrid>" + '<w:gridCol w:w="2000"/>' * 2
             + "</w:tblGrid><w:tr>" + _w_cell(_w_para("A"))
             + _w_cell(_w_para("B")) + "</w:tr><w:tr>"
             + _w_cell(_w_para("C")) + _w_cell(_w_para("D"))
             + "</w:tr></w:tbl>")
    caption = '<w:p><w:pPr><w:pStyle w:val="Caption"/></w:pPr>%s</w:p>'
    first, second = CAP_BOLD_RUNS
    body = (_w_para(CAP_BOLD_HEAD) + caption % _w_runs(first) + table
            + _w_para("사이 문단이다.") + caption % _w_runs(second) + table)
    got = _body_lines(_witness_zip("capbold.docx", body, CAPTION_STYLES))
    if got != CAP_BOLD_OUT:
        return ["합성㉒ — 본문 줄이 %s 다 (기대 %s)"
                % (list(got), list(CAP_BOLD_OUT))]
    return []


# ── 합성 증인 ㉓ — **울타리 수식의 칸 사이는 구분 글자다** (F-127) ──────────────
#
# 울타리 수식(`m:d`)의 칸(`m:e`)이 둘 이상이면 그 사이에 `m:dPr/m:sepChr` 의
# 글자를 두고, 선언이 없으면 `|` 를 둔다 (ECMA-376). `\\` 로 이으면 괄호 안에서
# 줄이 바뀌고 인자를 가르는 글자를 잃는다. 넣는 글자와 기댓값을 **따로 글자로
# 적는다** (AGENTS.md §6-5).
#
#     body[1]  `m:d` + `sepChr ","` + 칸 `a` · `b`    → `$\left( a , b \right)$`
#     body[2]  `m:d` + `dPr` 없음 + 칸 `a` · `b`      → `$\left( a | b \right)$`
SEP_HEAD = "머리 문단이다. 이 문서는 칸이 둘인 울타리 수식 둘을 담는다."
SEP_OUT = (
    "머리 문단이다. 이 문서는 칸이 둘인 울타리 수식 둘을 담는다.",
    "쉼표 선언 $\\left( a , b \\right)$ 뒤 글자.",
    "선언 없음 $\\left( a | b \\right)$ 뒤 글자.",
)
_MATH_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"


def _w_fence(sep: str) -> str:
    """칸 `a` · `b` 의 울타리 수식. `sep` 가 있을 때만 `sepChr` 를 선언한다."""
    prop = '<m:dPr><m:sepChr m:val="%s"/></m:dPr>' % sep if sep else ""
    cells = "".join("<m:e><m:r><m:t>%s</m:t></m:r></m:e>" % x
                    for x in ("a", "b"))
    return ('<m:oMath xmlns:m="%s"><m:d>%s%s</m:d></m:oMath>'
            % (_MATH_NS, prop, cells))


def probe_fence_sep() -> List[str]:
    """합성 증인 ㉓. **울타리 수식의 칸 사이를 구분 글자로 잇는가.**"""
    body = (_w_para(SEP_HEAD)
            + "<w:p>%s%s%s</w:p>" % (_w_run("쉼표 선언 "), _w_fence(","),
                                     _w_run("뒤 글자."))
            + "<w:p>%s%s%s</w:p>" % (_w_run("선언 없음 "), _w_fence(""),
                                     _w_run("뒤 글자.")))
    got = _body_lines(_witness_zip("fence_sep.docx", body))
    if got != SEP_OUT:
        return ["합성㉓ — 본문 줄이 %s 다 (기대 %s)"
                % (list(got), list(SEP_OUT))]
    return []


# ── 합성 증인 ㉔ — **표 칸 안 수식의 `|` 는 `\vert` · `\Vert` 다** (F-131) ─────────
#
# GFM 은 수식을 모르므로 칸 안 수식의 막지 않은 `|` 를 칸 경계로 읽는다 — 수식이
# 쪼개지고 뒤 칸이 밀린다. 표 칸 안에서만 `\|` 를 `\Vert` 로, 그 밖의 `|` 를
# `\vert` 로 찍는다 — LaTeX 에서 같은 기호다. 명령 뒤에 글자가 바로 오면 공백
# 하나를 둔다(`A\vert B`). `\text{…}` 안은 글 모드라 `\vert` 가 오류다 — 그대로
# 둔다(그 `|` 가 칸을 가르는 것은 이번 범위 밖 · F-131 처분). 표 밖 수식은
# 그대로다. 넣는 글자와 기댓값을 **따로 글자로 적는다** (AGENTS.md §6-5).
#
#     칸  `m:d` 울타리 `|` `|` + 칸 `x`        → `$\left\vert x \right\vert$`
#     칸  `m:t` `A|B`                          → `$A\vert B$`
#     칸  `m:d` `dPr` 없음 + 칸 `a` · `b`      → `$\left( a \vert b \right)$`
#     칸  `m:d` 울타리 `‖` `‖` + 칸 `x`        → `$\left\Vert x \right\Vert$`
#     칸  `m:r` 정체(`m:nor`) `가|나`          → `$\text{가|나}$` (그대로)
#     밖  `m:d` 울타리 `|` `|` + 칸 `x`        → `$\left| x \right|$` (그대로)
#
# 앞 두 본문 행의 칸 수는 원문 열 수 2 와 같다. 셋째 본문 행은 글 모드의 `|`
# 하나만큼 칸이 하나 많다 — 위의 범위 밖이다.
MBAR_HEAD = "머리 문단이다. 이 문서는 표 칸 안 수식과 표 밖 수식을 담는다."
MBAR_OUT = (
    "머리 문단이다. 이 문서는 표 칸 안 수식과 표 밖 수식을 담는다.",
    "| 칸 가 | 칸 나 |",
    "| --- | --- |",
    "| $\\left\\vert x \\right\\vert$ | $A\\vert B$ |",
    "| $\\left( a \\vert b \\right)$ | $\\left\\Vert x \\right\\Vert$ |",
    "| $\\text{가|나}$ | 글 모드 |",
    "표 밖 $\\left| x \\right|$ 뒤 글자.",
)


def _w_math(inner: str) -> str:
    return '<m:oMath xmlns:m="%s">%s</m:oMath>' % (_MATH_NS, inner)


def _w_bars(mark: str) -> str:
    """울타리 `mark` · `mark` 안에 칸 `x` 하나인 수식."""
    return _w_math('<m:d><m:dPr><m:begChr m:val="%s"/><m:endChr m:val="%s"/>'
                   "</m:dPr><m:e><m:r><m:t>x</m:t></m:r></m:e></m:d>"
                   % (mark, mark))


def probe_cell_bars() -> List[str]:
    """합성 증인 ㉔. **표 칸 안 수식의 `|` 를 `\\vert` · `\\Vert` 로 찍는가.**"""
    rows = (
        (_w_para("칸 가"), _w_para("칸 나")),
        ("<w:p>%s</w:p>" % _w_bars("|"),
         "<w:p>%s</w:p>" % _w_math("<m:r><m:t>A|B</m:t></m:r>")),
        ("<w:p>%s</w:p>" % _w_fence(""), "<w:p>%s</w:p>" % _w_bars("‖")),
        ("<w:p>%s</w:p>" % _w_math("<m:r><m:rPr><m:nor/></m:rPr>"
                                   "<m:t>가|나</m:t></m:r>"),
         _w_para("글 모드")),
    )
    table = ("<w:tbl><w:tblPr/><w:tblGrid>" + '<w:gridCol w:w="2000"/>' * 2
             + "</w:tblGrid>"
             + "".join("<w:tr>%s%s</w:tr>" % (_w_cell(left), _w_cell(right))
                       for left, right in rows)
             + "</w:tbl>")
    body = (_w_para(MBAR_HEAD) + table
            + "<w:p>%s%s%s</w:p>" % (_w_run("표 밖 "), _w_bars("|"),
                                     _w_run("뒤 글자.")))
    got = _body_lines(_witness_zip("cell_bars.docx", body))
    if got != MBAR_OUT:
        return ["합성㉔ — 본문 줄이 %s 다 (기대 %s)"
                % (list(got), list(MBAR_OUT))]
    return []


# ── 합성 증인 ㉕ — **떠 있는 그림은 화면 차례대로** (D-166) ────────────────────
#
# 떠 있는 그림(`wp:anchor`)이 든 글자 문단은 글자 줄과 그림 문단으로 나뉜다.
# 첫 글자(공백 아닌 글자)보다 앞에 놓인 그림은 글자 줄 **앞**, 그 밖의 그림은
# 글자 줄 **뒤**다 — 그림마다 가르고 글자 줄은 끊지 않는다. 글 흐름 안 그림만
# 든 문단은 이 규칙 밖이다 — 그림과 글자가 한 줄이고 그림이 먼저다. 떠 있는
# 것이 미디어 없는 도형뿐이어도 그 문단은 나뉘고, 그 안의 글 흐름 안 그림도
# 이 규칙을 따른다. 그림을 품은 문단 사이마다 글 문단을 둔다. 빈 줄도 꼴의
# 일부라 **본문 글 전부**를 견준다. 넣는 글자와 기댓값을 **따로 글자로
# 적는다** (AGENTS.md §6-5).
#
#     body[1]  ㈎ 공백 · 떠 있는 그림 · 글자     → 그림 문단 · 글자 줄
#     body[3]  ㈏ 글자 · 떠 있는 그림            → 글자 줄 · 그림 문단
#     body[5]  ㈐ 떠 있는 그림 A · 글자 · B      → A · 글자 줄 · B
#     body[7]  ㈑ 글자 · 글 흐름 안 그림          → 그림과 글자가 한 줄
#     body[9]  ㈒ 미디어 없는 떠 있는 도형 · 글 흐름 안 그림 · 글자
#                                               → 그림 문단 · 글자 줄
FLOAT_IN = ("머리 문단이다. 이 문서는 떠 있는 그림이 든 글자 문단을 담는다.",
            "앞에 그림이 놓인 문단이다.", "본문 하나.",
            "뒤에 그림이 놓인 문단이다.", "본문 둘.",
            "앞뒤에 그림이 놓인 문단이다.", "본문 셋.",
            "글 흐름 안 그림이 뒤에 놓인 문단이다.", "본문 넷.",
            "글 흐름 안 그림이 떠 있는 도형 뒤에 놓인 문단이다.",
            "꼬리 문단이다.")
# M3 가 싣는 표시 — 없으면 이 증인이 그 자리를 지나지 않는다
FLOAT_ANCHOR = (("body[1]", "after_text"), ("body[3]", "after_text"),
                ("body[5]", "after_text"), ("body[7]", ""),
                ("body[9]", "after_text"))
FLOAT_OUT = (
    "머리 문단이다. 이 문서는 떠 있는 그림이 든 글자 문단을 담는다.\n"
    "\n"
    "![](media/img001.png)\n"
    "\n"
    "앞에 그림이 놓인 문단이다.\n"
    "\n"
    "본문 하나.\n"
    "\n"
    "뒤에 그림이 놓인 문단이다.\n"
    "\n"
    "![](media/img002.png)\n"
    "\n"
    "본문 둘.\n"
    "\n"
    "![](media/img003.png)\n"
    "\n"
    "앞뒤에 그림이 놓인 문단이다.\n"
    "\n"
    "![](media/img004.png)\n"
    "\n"
    "본문 셋.\n"
    "\n"
    "![](media/img005.png) 글 흐름 안 그림이 뒤에 놓인 문단이다.\n"
    "\n"
    "본문 넷.\n"
    "\n"
    "![](media/img006.png)\n"
    "\n"
    "글 흐름 안 그림이 떠 있는 도형 뒤에 놓인 문단이다.\n"
    "\n"
    "꼬리 문단이다.")


def _w_float(index: int) -> str:
    """떠 있는 그림 런 하나 — `_w_pic` 의 `wp:inline` 을 `wp:anchor` 로."""
    return _w_pic(index).replace("wp:inline", "wp:anchor")


def _w_shape(index: int) -> str:
    """떠 있는 도형 런 하나 — `a:blip` 이 없어 미디어가 아니다(선 · 화살표)."""
    return ('<w:r><w:drawing><wp:anchor %s><wp:extent cx="9525" cy="9525"/>'
            '<wp:docPr id="%d" name="도형 %d"/><a:graphic><a:graphicData '
            'uri="http://schemas.microsoft.com/office/word/2010/'
            'wordprocessingShape"/></a:graphic></wp:anchor></w:drawing></w:r>'
            % (_FIG_NS, index, index))


def _float_doc() -> str:
    """증인 ㉕ 의 `.docx` — 그림 관계 여섯과 그 미디어 파트를 둔다."""
    (head, front, one, back, two, both, three, inline, four, shaped,
     tail) = FLOAT_IN
    body = "".join((
        _w_para(head),                                             # body[0]
        _w_fig_para("", _w_run(" ") + _w_float(1) + _w_run(front)),  # [1]
        _w_para(one),                                              # body[2]
        _w_fig_para("", _w_run(back) + _w_float(2)),               # body[3]
        _w_para(two),                                              # body[4]
        _w_fig_para("", _w_float(3) + _w_run(both) + _w_float(4)),   # [5]
        _w_para(three),                                            # body[6]
        _w_fig_para("", _w_run(inline) + _w_pic(5)),               # body[7]
        _w_para(four),                                             # body[8]
        _w_fig_para("", _w_shape(7) + _w_pic(6) + _w_run(shaped)),   # [9]
        _w_para(tail),                                             # body[10]
    ))
    rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/'
            'package/2006/relationships">' + "".join(
                '<Relationship Id="rFig%d" Type="%simage" '
                'Target="media/image%d.png"/>' % (index, _NOTE_REL, index)
                for index in range(1, 7)) + "</Relationships>")
    path = os.path.join(_scratch(), "float.docx")
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("[Content_Types].xml", EMIT_TYPES)
        zf.writestr("_rels/.rels", EMIT_RELS)
        zf.writestr("word/_rels/document.xml.rels", rels)
        zf.writestr("word/document.xml", EMIT_HEAD + body + EMIT_TAIL)
        for index in range(1, 7):
            zf.writestr("word/media/image%d.png" % index,
                        b"\x89PNG\r\n\x1a\n" + bytes([index]))
    return path


def probe_float() -> List[str]:
    """합성 증인 ㉕. **떠 있는 그림이 화면 차례대로 나가는가** (D-166)."""
    path = _float_doc()
    doc = parse.parse(path)
    out = pipeline.run(doc)
    done = materialize.apply(out.refined, out.tables, walk.tables(doc),
                             pages=out.pages1)
    nodes = {node.path: node for node in done.nodes}
    bad = []
    for where, want in FLOAT_ANCHOR:
        node = nodes.get(where)
        got = dict(node.attrs).get("anchor", "") if node is not None else None
        if got != want:
            bad.append("합성㉕ 표시 — %s 의 anchor 가 %r 다 (기대 %r) — 아니면 "
                       "이 증인이 그 자리를 지나지 않는다" % (where, got, want))
    got = _body_text(path)
    if got != FLOAT_OUT:
        bad.append("합성㉕ 출력 — 본문 글이 %r 다 (기대 %r)" % (got, FLOAT_OUT))
    return bad


# ── 합성 증인 ㉖ — **번호가 1씩 늘지 않는 순서 목록은 D-137 꼴** (D-167) ──────
#
# CommonMark 는 순서 목록의 첫 번호만 시작값으로 읽고 뒤 항목을 1씩 다시
# 매긴다. 그래서 번호가 첫 값에서 1씩 늘지 않는 목록(틈 · 되풀이 ·
# 줄어듦)은 **모든 항목**을 `-` 표지로 내고 번호 글자를 내용 맨 앞에 둔다
# (D-137 꼴). 내용 머리의 `1. ` 은 순서 표지로 읽히므로 E 가 문장부호 앞에
# `\` 를 넣는다 (F-81). 1씩 느는 목록은 시작값이 1 이 아니어도 지금처럼
# 순서 표지다. 넣는 글자와 기댓값을 **따로 글자로 적는다** (AGENTS.md §6-5).
#
#     목록 ㈎ `%1.` · 1 부터 — 글자 · 글자 · **글자 없는 문단** · 글자
#             글자 없는 문단이 3 을 센다 (D-163) → 번호 `1.` `2.` `4.`
#             → `- 1\. …` `- 2\. …` `- 4\. …`
#     목록 ㈏ `%1.` · 3 부터 — 글자 셋 → 번호 `3.` `4.` `5.` → 그대로 표지
GAPPED_IN = ("머리 문단이다. 이 문서는 번호에 틈이 있는 목록과 없는 목록을 "
             "담는다.",
             "첫째 항목이다", "둘째 항목이다", "넷째 항목이다",
             "사이 문단이다.",
             "셋째부터 센다", "넷째 항목이다", "다섯째 항목이다")
GAPPED_OUT = (
    "머리 문단이다. 이 문서는 번호에 틈이 있는 목록과 없는 목록을 담는다.",
    "- 1\\. 첫째 항목이다",
    "- 2\\. 둘째 항목이다",
    "- 4\\. 넷째 항목이다",
    "사이 문단이다.",
    "3. 셋째부터 센다",
    "4. 넷째 항목이다",
    "5. 다섯째 항목이다",
)
GAPPED_NUMBERING = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<w:numbering xmlns:w="http://schemas.openxmlformats.org/'
    'wordprocessingml/2006/main">'
    '<w:abstractNum w:abstractNumId="0"><w:lvl w:ilvl="0">'
    '<w:start w:val="1"/><w:numFmt w:val="decimal"/>'
    '<w:lvlText w:val="%1."/></w:lvl></w:abstractNum>'
    '<w:abstractNum w:abstractNumId="1"><w:lvl w:ilvl="0">'
    '<w:start w:val="3"/><w:numFmt w:val="decimal"/>'
    '<w:lvlText w:val="%1."/></w:lvl></w:abstractNum>'
    '<w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num>'
    '<w:num w:numId="2"><w:abstractNumId w:val="1"/></w:num>'
    '</w:numbering>')


def probe_gapped() -> List[str]:
    """합성 증인 ㉖. **번호가 1씩 늘지 않는 목록은 모든 항목이 D-137 꼴인가**
    (D-167) — 1씩 느는 목록은 시작값이 3 이어도 순서 표지인가."""
    head, first, second, fourth, between, third, four, five = GAPPED_IN
    body = (_w_para(head) + _w_item(1, first) + _w_item(1, second)
            + _w_item(1, "") + _w_item(1, fourth) + _w_para(between)
            + _w_item(2, third) + _w_item(2, four) + _w_item(2, five))
    lines = _body_lines(_witness_zip("gapped.docx", body,
                                     num_xml=GAPPED_NUMBERING))
    if lines != GAPPED_OUT:
        return ["합성㉖ — 본문 줄이 %s 다 (기대 %s)"
                % (list(lines), list(GAPPED_OUT))]
    return []


# ── 합성 증인 ㉗ — **라벨이 빈 번호 항목에 순서 표지를 지어내지 않는다** (D-164) ─
#
# 번호 없음(`numFmt="none"`) 수준의 `%n` 은 빈 글자이고 `lvlText` 의 나머지
# 글자는 남는다 (`%1.%2.` → `.1.`). 라벨 글자가 빈 번호 항목(그 수준 자신이
# `none` · `lvlText ""`)은 ℓ 이 순서 표지를 세어 지어내지 않는다 — 표지는
# 글머리표 `-` 이고 내용은 그대로다. 목록 묶음과 하위 항목의 부모는
# 그대로다. 번호는 Word 가 시험 문서 N34 에 찍은 글자다
# (`05_external/results/Q148_word_numbers.tsv`). `.1.` 은 GFM 순서 표지가
# 아니므로 D-137 꼴이다. 넣는 글자와 기댓값을 **따로 글자로 적는다**
# (AGENTS.md §6-5).
#
#     수준 0 `none` · `""` / 수준 1 `%1.%2.` / 수준 2 `%2.%3`
#     수준 차례 0 1 2 1 0 1 → 번호 (없음) `.1.` `1.1` `.2.` (없음) `.1.`
#
# ℓ 이 표지를 세어 지어내면(D-164 앞) 수준 0 이 `1.` · `2.` 로 나가고,
# `%n` 을 십진수로 쓰면 수준 1 이 `1.1.` · `1.2.` · `2.1.` 로 나간다.
UNLABELED_IN = ("머리 문단이다. 이 문서는 수준 0 이 번호 없음인 목록을 담는다.",
                "첫째 묶음이다", "첫째 하위 항목이다", "깊은 항목이다",
                "둘째 하위 항목이다", "둘째 묶음이다", "다시 하위 항목이다")
UNLABELED_OUT = (
    "머리 문단이다. 이 문서는 수준 0 이 번호 없음인 목록을 담는다.",
    "- 첫째 묶음이다",
    "  - .1. 첫째 하위 항목이다",
    "    - 1.1 깊은 항목이다",
    "  - .2. 둘째 하위 항목이다",
    "- 둘째 묶음이다",
    "  - .1. 다시 하위 항목이다",
)
UNLABELED_NUMBERING = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<w:numbering xmlns:w="http://schemas.openxmlformats.org/'
    'wordprocessingml/2006/main">'
    '<w:abstractNum w:abstractNumId="0">'
    '<w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="none"/>'
    '<w:lvlText w:val=""/></w:lvl>'
    '<w:lvl w:ilvl="1"><w:start w:val="1"/><w:numFmt w:val="decimal"/>'
    '<w:lvlText w:val="%1.%2."/></w:lvl>'
    '<w:lvl w:ilvl="2"><w:start w:val="1"/><w:numFmt w:val="decimal"/>'
    '<w:lvlText w:val="%2.%3"/></w:lvl></w:abstractNum>'
    '<w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num>'
    '</w:numbering>')


def _w_level(ilvl: int, body: str) -> str:
    """`numId` 1 의 `ilvl` 수준 번호 문단."""
    return ('<w:p><w:pPr><w:numPr><w:ilvl w:val="%d"/>'
            '<w:numId w:val="1"/></w:numPr></w:pPr>' % ilvl
            + '<w:r><w:t xml:space="preserve">%s</w:t></w:r></w:p>' % body)


def probe_unlabeled() -> List[str]:
    """합성 증인 ㉗. **라벨이 빈 번호 항목은 `-` 표지인가** (D-164) —
    `none` 수준을 가리키는 `%n` 은 빈 글자인가 · 하위 항목은 그 아래인가."""
    head, top1, sub1, deep, sub2, top2, sub3 = UNLABELED_IN
    body = (_w_para(head) + _w_level(0, top1) + _w_level(1, sub1)
            + _w_level(2, deep) + _w_level(1, sub2) + _w_level(0, top2)
            + _w_level(1, sub3))
    lines = _body_lines(_witness_zip("unlabeled.docx", body,
                                     num_xml=UNLABELED_NUMBERING))
    if lines != UNLABELED_OUT:
        return ["합성㉗ — 본문 줄이 %s 다 (기대 %s)"
                % (list(lines), list(UNLABELED_OUT))]
    return []


# ── 합성 증인 ㉘ — **`\text{}` 안에는 수식 명령을 넣지 않는다** (F-142 · D-171) ──
#
# 정체 런(`m:nor` · `m:sty=p`)의 글이 `\text{…}` 로 나가면 그 안은 글 모드다.
# `\times` 같은 기호 명령은 수식 모드에만 있어 글 모드 안에서 KaTeX 가 오류를
# 낸다(F-142). `×` 를 그대로 두는 것도 틀렸다 — 글 모드에 없는 글자라 KaTeX
# 엄격 모드 · pdflatex 에서 깨진다(D-171). 기호 표의 글자는 `\text{}` 를 닫고 그
# 명령으로 낸 뒤 남은 글자로 다시 연다. 특수 글자는 글 모드로 막는다(`\%`).
# `\mathrm{…}` 갈래와 맨 런(선언 없는 런 — 수식 모드)은 그대로다. 넣는 글자와
# 기댓값을 **따로 글자로 적는다** (AGENTS.md §6-5).
#
#     정체(`m:nor`) `검사 수 × 단가`   → `$\text{검사 수} \times \text{단가}$`
#     정체(`m:nor`) `비율 %`           → `$\text{비율 \%}$` (막음은 그대로)
#     정체(`m:nor`) `eq`               → `$\mathrm{eq}$` (그대로)
#     맨 런 `a×b`                      → `$a\times b$` (그대로)
PLAIN_HEAD = "머리 문단이다. 이 문서는 보통 텍스트 런과 맨 런의 수식을 담는다."
PLAIN_IN = (("글 ", True, "검사 수 × 단가"),
            ("막음 ", True, "비율 %"),
            ("기호 ", True, "eq"),
            ("맨 런 ", False, "a×b"))
PLAIN_OUT = (
    "머리 문단이다. 이 문서는 보통 텍스트 런과 맨 런의 수식을 담는다.",
    "글 $\\text{검사 수} \\times \\text{단가}$ 뒤 글자.",
    "막음 $\\text{비율 \\%}$ 뒤 글자.",
    "기호 $\\mathrm{eq}$ 뒤 글자.",
    "맨 런 $a\\times b$ 뒤 글자.",
)


def probe_plain_text() -> List[str]:
    """합성 증인 ㉘. **정체 런의 `×` 가 `\\text{…}` 밖의 `\\times` 인가**
    (F-142 · D-171) — 막음은 그대로인가 · `\\mathrm{…}` 갈래와 맨 런은
    그대로인가."""
    body = _w_para(PLAIN_HEAD) + "".join(
        "<w:p>%s%s%s</w:p>" % (
            _w_run(lead),
            _w_math("<m:r>%s<m:t>%s</m:t></m:r>"
                    % ("<m:rPr><m:nor/></m:rPr>" if plain else "", text)),
            _w_run("뒤 글자."))
        for lead, plain, text in PLAIN_IN)
    got = _body_lines(_witness_zip("plain_text.docx", body))
    if got != PLAIN_OUT:
        return ["합성㉘ — 본문 줄이 %s 다 (기대 %s)"
                % (list(got), list(PLAIN_OUT))]
    return []


# ── 합성 증인 ㉙ — **공백으로만 떨어진 글 낱말은 `\text{}` 하나로** (F-143) ───────
#
# 선언이 없는 런(맨 런 — 수식 모드)의 대소 없는 글자(`Lo`) 덩어리는
# `\text{…}` 로 싼다 (D-21). 덩어리 사이에 **공백만** 있으면 그 공백까지 한
# `\text{…}` 에 넣는다 — 수식 모드에서는 `\text{}` 밖의 공백이 찍히지 않아
# `\text{불량} \text{수}` 가 '불량수' 로 보인다. 앞 · 뒤 끝의 공백은 밖에 둔다.
# 공백 말고 다른 글자(연산자 · 숫자 · 라틴)가 끼면 끊는다. 넣는 글자와
# 기댓값을 **따로 글자로 적는다** (AGENTS.md §6-5).
#
#     맨 런 `불량 수`               → `$\text{불량 수}$`
#     맨 런 `검사 수×단가`          → `$\text{검사 수}\times \text{단가}$`
#     맨 런 `가동 시간 - 정지 시간` → `$\text{가동 시간} - \text{정지 시간}$`
#     맨 런 `최대`                  → `$\text{최대}$` (그대로)
BARE_HEAD = "머리 문단이다. 이 문서는 맨 런의 한글 낱말을 담는다."
BARE_IN = (("합침 ", "불량 수"),
           ("끊음 ", "검사 수×단가"),
           ("둘 ", "가동 시간 - 정지 시간"),
           ("한 낱말 ", "최대"))
BARE_OUT = (
    "머리 문단이다. 이 문서는 맨 런의 한글 낱말을 담는다.",
    "합침 $\\text{불량 수}$ 뒤 글자.",
    "끊음 $\\text{검사 수}\\times \\text{단가}$ 뒤 글자.",
    "둘 $\\text{가동 시간} - \\text{정지 시간}$ 뒤 글자.",
    "한 낱말 $\\text{최대}$ 뒤 글자.",
)


def probe_bare_words() -> List[str]:
    """합성 증인 ㉙. **맨 런의 글 낱말 사이가 공백뿐이면 `\\text{…}` 하나인가**
    (F-143) — 다른 글자가 끼면 끊는가 · 끝의 공백은 밖인가."""
    body = _w_para(BARE_HEAD) + "".join(
        "<w:p>%s%s%s</w:p>" % (
            _w_run(lead), _w_math("<m:r><m:t>%s</m:t></m:r>" % text),
            _w_run("뒤 글자."))
        for lead, text in BARE_IN)
    got = _body_lines(_witness_zip("bare_words.docx", body))
    if got != BARE_OUT:
        return ["합성㉙ — 본문 줄이 %s 다 (기대 %s)"
                % (list(got), list(BARE_OUT))]
    return []


# ── 합성 증인 ㉚ — **인용은 선언만** (D-169) ──────────────────────────────────
#
# DQ 는 문단 스타일이 Quote 인 문단에만 인용 라벨을 단다. 왼쪽 들여쓰기가 본문
# 최빈값보다 큰 문단을 인용으로 보던 갈래는 없앴다 — 들여쓰기는 인용이라는
# 뜻을 말하지 않으므로 그 문단은 보통 문단이다. 머리 문단과 Quote 문단은
# 들여쓰지 않아 본문 최빈값이 0 이고, 가운데 문단만 그보다 크게 들여 쓴다.
# 넣는 글자와 기댓값을 **따로 글자로 적는다** (AGENTS.md §6-5).
#
#     들여쓰기 없음                  → 그대로
#     왼쪽 들여쓰기 800 · 스타일 없음 → 그대로 (`>` 없음)
#     Quote 스타일                   → `> …`
INDENT_IN = ("머리 문단이다. 이 문서는 들여 쓴 문단과 Quote 스타일 문단을 담는다.",
             "들여 쓴 문단이다.",
             "Quote 스타일 문단이다.")
INDENT_OUT = (
    "머리 문단이다. 이 문서는 들여 쓴 문단과 Quote 스타일 문단을 담는다.",
    "들여 쓴 문단이다.",
    "> Quote 스타일 문단이다.",
)


def probe_indent() -> List[str]:
    """합성 증인 ㉚. **들여 쓴 문단은 보통 문단이고 Quote 스타일 문단만
    인용인가** (D-169)."""
    head, indented, quoted = INDENT_IN
    body = (_w_para(head)
            + '<w:p><w:pPr><w:ind w:left="800"/></w:pPr><w:r>'
            + '<w:t xml:space="preserve">%s</w:t></w:r></w:p>' % indented
            + _w_styled(quoted, "Quote"))
    got = _body_lines(_witness_zip("indent.docx", body, QUOTE_STYLES))
    if got != INDENT_OUT:
        return ["합성㉚ — 본문 줄이 %s 다 (기대 %s)"
                % (list(got), list(INDENT_OUT))]
    return []


# ── 합성 증인 ㉛ — **`\text{}` 안에는 글 모드 글자만** (D-171) ───────────────────
#
# 정체 런의 글은 글자를 차례로 보며 낸다. 기호 표(`omml.SYMBOL`)의 글자를 만나면
# `\text{}` 를 닫고 그 명령으로 낸 뒤 남은 글자로 다시 연다. 기호 바로 앞뒤의
# 공백은 `\text{}` 밖이고(수식 모드가 간격을 준다) 비게 된 `\text{}` 는 내지
# 않는다 — 조각 사이는 공백 하나다. LaTeX 특수 글자는 글 모드로 막는다(`\` ·
# `&` · `~` · `^` 는 `\textbackslash{}` · `\&` · `\textasciitilde{}` ·
# `\textasciicircum{}`). 표에도 없고 글 모드에도 없는 글자(`※`)는 규칙을 정하지
# 않았다 — 그대로 안에 둔다. 두 정체 선언(`m:nor` · `m:sty=p`)이 같다. 넣는
# 글자와 기댓값을 **따로 글자로 적는다** (AGENTS.md §6-5).
#
#     `m:nor` `불량률 ≤ 기준`  → `$\text{불량률} \leq \text{기준}$`
#     `m:nor` `반지름 ρ`       → `$\text{반지름} \rho$`
#     `m:nor` `섭씨 30°`       → `$\text{섭씨 30} ^{\circ}$`
#     `m:nor` `특수 \ % $ & # _ { } ~ ^`
#         → `$\text{특수 \textbackslash{} \% \$ \& \# \_ \{ \} \textasciitilde{} \textasciicircum{}}$`
#     `m:nor` `× 단가 ×`       → `$\times \text{단가} \times$`
#     `m:nor` `※ 비고`         → `$\text{※ 비고}$`
#     `m:sty=p` `값 ± 오차`    → `$\text{값} \pm \text{오차}$`
#
# 상시 조항 D-171(`_d171`)이 쓰는 셈(`_text_commands`)도 글자로 준 수식에 대고
# 본다 — 잡아야 하는 것 하나와 잡지 말아야 하는 것 하나다.
#
#     `\text{검사 수 \times 단가}`                → `\times`
#     `\text{특수 \textbackslash{} \%} \times x`  → 없음 (막음 꼴 · `\text` 밖)
TMODE_HEAD = "머리 문단이다. 이 문서는 보통 텍스트 런에 글 모드 밖 글자를 담는다."
TMODE_IN = (("작거나 같음 ", "nor", "불량률 ≤ 기준"),
            ("그리스 ", "nor", "반지름 ρ"),
            ("도 ", "nor", "섭씨 30°"),
            ("특수 ", "nor", "특수 \\ % $ & # _ { } ~ ^"),
            ("앞뒤 ", "nor", "× 단가 ×"),
            ("표에 없음 ", "nor", "※ 비고"),
            ("바로 선 ", "p", "값 ± 오차"))
TMODE_OUT = (
    "머리 문단이다. 이 문서는 보통 텍스트 런에 글 모드 밖 글자를 담는다.",
    "작거나 같음 $\\text{불량률} \\leq \\text{기준}$ 뒤 글자.",
    "그리스 $\\text{반지름} \\rho$ 뒤 글자.",
    "도 $\\text{섭씨 30} ^{\\circ}$ 뒤 글자.",
    "특수 $\\text{특수 \\textbackslash{} \\% \\$ \\& \\# \\_ \\{ \\} "
    "\\textasciitilde{} \\textasciicircum{}}$ 뒤 글자.",
    "앞뒤 $\\times \\text{단가} \\times$ 뒤 글자.",
    "표에 없음 $\\text{※ 비고}$ 뒤 글자.",
    "바로 선 $\\text{값} \\pm \\text{오차}$ 뒤 글자.",
)
TMODE_SCAN = (("\\text{검사 수 \\times 단가}", ("\\times",)),
              ("\\text{특수 \\textbackslash{} \\%} \\times x", ()))
_PLAIN_RPR = {"nor": "<m:rPr><m:nor/></m:rPr>",
              "p": '<m:rPr><m:sty m:val="p"/></m:rPr>'}


def _xml(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def probe_text_mode() -> List[str]:
    """합성 증인 ㉛. **정체 런의 `\\text{…}` 안에 글 모드 글자만 두는가**
    (D-171) — 기호는 닫고 명령으로 · 특수 글자 열은 막음 · 끝 공백은 밖 · 빈
    묶음 없음 · `※` 는 그대로 · 상시 조항의 셈."""
    bad = []
    for tex, want in TMODE_SCAN:
        got = tuple(_text_commands(tex))
        if got != want:
            bad.append("합성㉛ — `%s` 의 글 모드 수식 명령이 %s 다 (기대 %s)"
                       % (tex, list(got), list(want)))
    body = _w_para(TMODE_HEAD) + "".join(
        "<w:p>%s%s%s</w:p>" % (
            _w_run(lead),
            _w_math("<m:r>%s<m:t>%s</m:t></m:r>"
                    % (_PLAIN_RPR[kind], _xml(text))),
            _w_run("뒤 글자."))
        for lead, kind, text in TMODE_IN)
    got = _body_lines(_witness_zip("text_mode.docx", body))
    if got != TMODE_OUT:
        bad.append("합성㉛ — 본문 줄이 %s 다 (기대 %s)"
                   % (list(got), list(TMODE_OUT)))
    return bad


# ── 증인 ㉜ — **본문 글자의 `$` · `*` · `_` 는 늘 막는다** (D-170 · F-129) ───────
#
# 시험 문서 `00_test/수식혼합_시험문서.docx` 의 줄을 글자로 못 박는다. 본문 글자의
# `$` 를 막지 않으면 수식 표지와 짝을 지어 수식으로 읽히고(`$120 에 할인율 $r`),
# `*…*` · `_…_` 는 강조로 읽힌다. E 는 수식 밖 글자의 세 글자를 자리와 상관없이
# `\` 로 막는다 — 문단 · 표 칸(칸의 `\|` 와 함께). 수식 안은 수식 변환의 글자
# 그대로다(`$r=5\%$` · `$x_{1}$` · `$x\_y$`). 원문의 `\` 는 막지 않는다(D-170 의
# 열린 물음 — `C:\data\x\_1.csv` 의 `\d` · `\x` 는 글자다). 링크 주소 안은 막지
# 않는다 — `emitted` 의 링크 주소 증인(`#_1단계\)_절차`)이 그 줄을 글자로 본다.
# 기댓값을 **글자로 적는다** (AGENTS.md §6-5).
MIX_DOC = "수식혼합_시험문서.docx"
MIX_LINES = (
    "단가 \\$120 에 할인율 $r=5\\%$ 를 적용하면 금액은 "
    "$120\\times \\left( 1-r \\right)$ 달러이고, 세금 \\$12 는 따로 붙는다.",
    "변수명 var\\_1 과 수식의 $x_{1}$ 은 다르고, 파일 경로 "
    "C:\\data\\x\\_1.csv 도 글자다.",
    "\\*별표\\*와 \\_밑줄\\_ 은 강조가 아니라 글자이고, 합성곱 $f∗g$ 와 "
    "점곱 $a\\cdot b$ 는 수식이다.",
    "| 첫 줄 $a=1$<br>$b=2$ 둘째 줄 | 칸 안 두 문단 | $a+b=3$ | "
    "\\$5 와 $x\\_y$ 표기 |",
)


def probe_body_marks() -> List[str]:
    """증인 ㉜. **시험 문서의 본문 `$` · `*` · `_` 가 `\\` 로 막혀 나가는가**
    (D-170) — 수식 안은 그대로인가."""
    found = [path for path in glob.glob(os.path.join(ROOT, "00_test",
                                                     "*.docx"))
             if unicodedata.normalize("NFC", os.path.basename(path))
             == MIX_DOC]
    if len(found) != 1:
        return ["증인㉜ — 시험 문서 `%s` 가 %d개다 (기대 1)"
                % (MIX_DOC, len(found))]
    lines = set(_body_lines(found[0]))
    return ["증인㉜ — 출력에 이 줄이 없다: %s" % line
            for line in MIX_LINES if line not in lines]


# ── D-171 — **출력 수식의 `\text{…}` 안에 수식 명령이 없다** ─────────────────────
#
# 글 모드 안의 수식 명령(`\times` …)은 KaTeX 가 오류를 내고 MathJax 는 글자로
# 찍는다 (F-142). E 가 낸 수식의 자리만 본다 — 수식 규칙 둘에 표 글자를 달고
# 다시 찍어 그 사이를 읽는다(`emitted._marked` 와 같은 꼴). 표를 지운 글이
# 출력과 다르면 그것도 위반이다. 글 모드 막음 꼴(`\textbackslash` ·
# `\textasciitilde` · `\textasciicircum`)은 명령으로 세지 않는다. 막음
# `\%` · `\{` … 는 명령이 아니다.
_TEX_OPEN, _TEX_CLOSE = chr(0xFDD1), chr(0xFDD2)
_TEX_SPAN = re.compile("%s(.*?)%s" % (_TEX_OPEN, _TEX_CLOSE), re.S)
_TEXT_GROUP = re.compile(r"\\text(?![A-Za-z])\{")
_TEXT_WORD = re.compile(r"\\([A-Za-z]+)")
_TEXT_SAFE = ("textbackslash", "textasciitilde", "textasciicircum")


def _text_commands(tex: str) -> List[str]:
    """`tex` 의 `\\text{…}` 안 수식 명령 — 글 모드 막음 꼴은 뺀다."""
    out = []
    end = -1
    for found in _TEXT_GROUP.finditer(tex):
        if found.start() < end:
            continue                    # 앞 묶음 안 — 앞 묶음이 센다
        depth, k = 1, found.end()
        while k < len(tex) and depth:
            word = _TEXT_WORD.match(tex, k)
            if word:
                if word.group(1) not in _TEXT_SAFE:
                    out.append(word.group(0))
                k = word.end()
            elif tex[k] == "\\":
                k += 2                  # 막음 `\%` · `\{` …
            else:
                depth += {"{": 1, "}": -1}.get(tex[k], 0)
                k += 1
        end = k
    return out


def _render(doc, out) -> str:
    done = materialize.apply(out.refined, out.tables, walk.tables(doc),
                             pages=out.pages1)
    return emit.render(doc, out, done).markdown


def _d171(doc, out) -> str:
    """D-171 — 출력 수식의 `\\text{…}` 안에 수식 명령이 없다 (F-142)."""
    plain = _render(doc, out)
    inline = emit._INLINE[ir2.MathInline]
    block = emit._BLOCK[ir2.MathBlock]
    emit._INLINE[ir2.MathInline] = (
        lambda node, cell: _TEX_OPEN + inline(node, cell) + _TEX_CLOSE)
    emit._BLOCK[ir2.MathBlock] = (
        lambda node: _TEX_OPEN + block(node) + _TEX_CLOSE)
    try:
        marked = _render(doc, out)
    finally:
        emit._INLINE[ir2.MathInline] = inline
        emit._BLOCK[ir2.MathBlock] = block
    if marked.replace(_TEX_OPEN, "").replace(_TEX_CLOSE, "") != plain:
        return "수식에 표를 단 출력이 출력과 다르다"
    bad = [command for tex in _TEX_SPAN.findall(marked)
           for command in _text_commands(tex)]
    if not bad:
        return ""
    return "`\\text{…}` 안 수식 명령 %d개 %s" % (len(bad), bad[:3])


def _r1_middle(doc, out) -> str:
    """**사이의 전폭 행은 꺼내지도 버리지도 않는다** (D-48). 사이에서 표를
    나누는 것은 `r1_split` 뿐이다 (D-130) — 이 검사는 그것을 보지 않는다.

    `r1_cut`·`r1_drop` 에 **본문 행 사이의** 행이 들어 있으면 실패다.
    `r1_head`·`r1_line` 이 실려 있으면 그것도 실패다 — A-4 가 없앤 것이다.

    ## 전임 검사를 무엇이 대신하는가

    A-3 의 `R1 줄 조건`(한 줄 조각의 τ 가 앞 조각과 같으면 실패)을 지운
    자리다. 그 검사가 지킨 대상(`r1_line`)이 **사라졌으므로** 흡수가 아니라
    **대상의 소멸**이다. 대신 이 검사가 더 센 것을 지킨다 — 사이에서 아예
    자르지 않으므로 "한 줄 조각" 이 생기지 않는다.
    """
    roles = {label.path: tuple(label.roles or ()) for label in out.tables}
    done = materialize.apply(out.refined, out.tables, walk.tables(doc))
    bad = []
    for node in done.nodes:
        if node.tag != "table":
            continue
        plan = {key: value for key, value in node.attrs
                if key.startswith("r1_")}
        if not plan:
            continue
        for key in ("r1_head", "r1_line"):
            if key in plan:
                bad.append("%s 에 `%s` 가 실렸다 (D-48 이 없앴다)"
                           % (node.path, key))
        # **꺼낸 행은 맨 앞의 토막 ∪ 맨 뒤의 토막이어야 한다** (D-48 규칙 1).
        #
        # 전에는 `roles` 로 "사이" 를 셌는데, **제품은 `canon.edge` 로 읽는다**
        # (D-50 이 가장자리 판정을 격자로 옮겼다). 그때는 전폭 행의 정의가 두
        # 벌이어서 거짓 빨간불이 났다 — `roles` 는 **선언이 격자 폭을 덮는 행**
        # 만 전폭으로 봤고 `canon` 은 **행 밖(`·`)이 아닌 칸 전부를 원점 하나가
        # 덮는 행**을 전폭으로 봤다. **Q-45 가 `roles` 를 `canon.is_full` 로
        # 모았으므로(D-98) 그 갈림은 없다** — 그래도 아래 셈은 `roles` 의 분류를
        # 쓰지 않는다. 까닭이 갈림이 아니라 §6.5 로 바뀌었을 뿐이다.
        #
        # `canon.edge` 를 그대로 읽으면 `_plan` 이 `edge` 를 그대로 자르므로
        # **자명하게 통과한다** (§6.5 가 금지하는 꼴이다). 그래서 기하만으로
        # 센다 — 꺼낸 자리가 앞 토막과 뒤 토막뿐인가. 사이에서 자르면
        # 토막이 셋이 되어 걸린다
        rows = len(roles.get(node.path, ())) or 0
        cut = set()
        for key in ("r1_cut", "r1_drop"):
            cut |= {int(x) for x in plan.get(key, "").split(",") if x}
        if not cut or not rows:
            continue
        head = 0
        while head in cut:
            head += 1
        tail = rows - 1
        while tail in cut:
            tail -= 1
        middle = sorted(x for x in cut if head <= x <= tail)
        if middle:
            bad.append("%s 의 꺼낸 행이 앞·뒤 토막이 아니다 — 사이 r%s 가 "
                       "`r1_cut`·`r1_drop` 에 있다 (꺼낸 행 %s · %d행)"
                       % (node.path, middle[:3], sorted(cut), rows))
    return " · ".join(bad[:3])


_INVARIANTS = (("I1\u2032 텍스트 보존 + σ", _i1), ("I2 라벨 하나", _i2),
               ("I3 선언 불변", _i3), ("I4 추적성", _i4),
               ("I6 문서 문법", _i6),
               ("R1 사이에서 표를 나누는 것은 r1_split 뿐", _r1_middle),
               ("D-171 출력 수식의 `\\text{…}` 안에 수식 명령이 없다", _d171))

# ── 알려진 실패 ─────────────────────────────────────────────────────
#
# `05_external/DEFECTS.md` §4 가 가진 **불변식 위반 목록**이다. 목록에 있는
# 위반은 `알려진` 으로 표시하고 **종료코드에 넣지 않는다.** 목록 밖 위반만
# 빨간불이다.
#
# **왜 필요한가**: 외부 문서에서 `invariants.py` 가 상시 빨간불이라 **새
# 위반이 가려졌다** (DEFECTS.md §4 머리글이 적은 그 문제다). F-29 가 그렇게
# 가려져 있었다 — `I1′ (c)` 가 그것을 잡고 있었는데 아무도 못 봤다.
#
# 우리 11문서는 위반이 **0건**이므로 이 목록은 외부 문서를 겨눌 때만 발화한다
# (`invariants.py <경로...>`). 표시 논리 자체는 **합성 증인**이 지킨다.
#
#     (불변식 이름의 앞 조각, 글 조각) → F 번호
#
# 글 조각으로 좁히는 이유: 같은 불변식이 **다른 원인**으로 깨질 수 있다.
# `I1′` 은 F-14(파트 안 표의 칸)와 F-16(σ 어긋남)이 함께 쓰므로, 원인을
# 가리는 글 조각이 없으면 새 원인이 알려진 실패로 숨는다.
KNOWN = (
    ("I1′", "word/", "F-14"),    # 파트 안 표의 칸이 트리에 없다
    ("I2", "word/", "F-14"),
    ("I4", "word/", "F-14"),
    ("I1′", "(b) σ", "F-16"),    # σ 가 실제 재배치를 적지 못한다
)


def known_as(name: str, note: str) -> str:
    """그 위반이 **알려진 실패**인가. 맞으면 F 번호, 아니면 빈 글자."""
    head = name.split()[0]
    for want, piece, code in KNOWN:
        if head == want and piece in note:
            return code
    return ""


def stale_of(seen) -> list:
    """어느 위반과도 맞지 않은 `KNOWN` 항목 — **낡은 항목**.

    결함을 고친 뒤 목록에서 지우는 것을 잊으면 그 항목이 조용히 남아, 뒤에
    같은 불변식이 **다른 원인**으로 깨질 때 알려진 실패로 숨긴다. 그것을
    드러낸다.

    `seen` 은 실제로 발화한 `(불변식 앞 조각, 글 조각)` 모음이다. 전수에
    문서가 몇 개뿐일 때도 "낡았다" 고 말하게 되므로 **경고 수준**으로만 내고
    종료코드에 넣지 않는다.
    """
    return [(want, piece, code) for want, piece, code in KNOWN
            if (want, piece) not in seen]


def witness_known() -> list:
    """합성 증인 — **표시 논리**를 글자로 못 박는다.

    우리 코퍼스는 위반이 0건이라 전수로는 이 논리가 한 번도 실행되지 않는다.
    기댓값을 글자로 적는다 (AGENTS.md §6.5).

        ("I6 문서 문법", "부모2 ≥ 자식2")                   → **빈 글자**
        ("I1′ 텍스트 보존 + σ", "word/header1.xml[0]…")     → F-14
        ("I1′ 텍스트 보존 + σ", "(b) σ ↔ 최종 열 — …")       → F-16
        ("I1′ 텍스트 보존 + σ", "(c) 최종 열 ↔ 트리 잎 — …")  → **빈 글자**
        ("I3 선언 불변", "무엇이든")                         → **빈 글자**

    넷째가 핵심이다 — `F-29` 를 잡은 것이 `I1′ (c)` 이고, 그것이 알려진
    실패로 숨으면 안 된다. 첫째도 같다 — F-13 을 닫았으므로(D-129) I6
    위반은 이제 어느 것도 알려진 실패가 아니다.
    """
    bad = _witness_marks()
    bad.extend(_witness_stale())
    return bad


def _witness_marks() -> list:
    want = (("I6 문서 문법", "부모2 ≥ 자식2", ""),
            ("I1′ 텍스트 보존 + σ",
             "word/header1.xml[0].r0c0[0] 에 라벨이 없다", "F-14"),
            ("I1′ 텍스트 보존 + σ", "(b) σ ↔ 최종 열 — 어긋났다",
             "F-16"),
            ("I1′ 텍스트 보존 + σ",
             "(c) 최종 열 ↔ 트리 잎 — 5개 → 0개", ""),
            ("I3 선언 불변", "선언이 바뀌었다", ""))
    bad = []
    for name, note, code in want:
        got = known_as(name, note)
        if got != code:
            bad.append("알려진 실패 표시 — (%s, %r) 가 %r 다 (기대 %r)"
                       % (name.split()[0], note[:34], got, code))
    return bad


def _witness_stale() -> list:
    """합성 증인 — **낡은 항목** 셈. 기댓값을 글자로 적는다.

        발화한 것 = { ("I1′","word/") }
        기대 낡은 항목 = 3개  — ("I2","word/") · ("I4","word/") ·
                               ("I1′","(b) σ")
        발화한 것 = KNOWN 전부  → 낡은 항목 0개
    """
    bad = []
    seen = {("I1\u2032", "word/")}
    got = stale_of(seen)
    if len(got) != 3:
        bad.append("낡은 항목 셈 — %d개 다 (기대 3개) %s"
                   % (len(got), [(a, b) for a, b, _ in got]))
    got = stale_of({(a, b) for a, b, _ in KNOWN})
    if got:
        bad.append("낡은 항목 셈 — 전부 발화했는데 %d개를 낡았다고 한다"
                   % len(got))
    return bad

def _d_list_boundary(doc, out) -> str:
    """목록 런 안의 `numId` 변경 + `abstractNumId` 공유.

    **현행 규칙과 대안 규칙의 판정이 갈리는 유일한 조건**이다
    (`recursion_contract.md` §5-1).

        현행    numId 가 바뀌면 다른 목록          → 끊는다
        대안    추상 정의가 같고 재시작이 없으면    → 잇는다

    두 조건이 함께 성립하는 자리가 없으면 어느 규칙을 골라도 출력이 같다.
    그런 자리가 나오면 사람이 정한다 (`recursion_contract.md` §5-1). 자리는
    이 진단이 실행마다 찍는다 — 수를 여기 적지 않는다 (주석은 측정보다 오래
    남는다). 그때 미확정으로 남긴 물음 가운데 **카운터**는 D-105 가 정했다 —
    같은 `abstractNumId` 의 `numId` 는 카운터를 공유한다. 이 진단이 가르는
    것은 **목록 경계**다.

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
        if node.tag != "list_item":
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


def _d_empty_kept(doc, out) -> str:
    """트리 모양으로는 빈 절인데 빈 절로 세지 않는 자리 (D-158). 보고만 한다.

    D-161 이 지킨 선언 절(바로 뒤가 같거나 위 수준의 추론 제목)과 표 칸 안
    문단이 연 절이다. 출력 `#` 계층에서는 여전히 내용 없는 절이다 — 앞의 것은
    선언 · 추론 눈금을 섞는 문제(F-116 (나))의 몫이고 뒤의 것은 빈 절을 내리는
    규칙의 대상 밖이다 (지시문 2-3).
    """
    _, kept, cells = _empty_sections(_done(doc, out).tree, _media(doc))
    parts = []
    if kept:
        parts.append("D-161 이 지킨 선언 절 %d건 %s" % (len(kept), kept[:3]))
    if cells:
        parts.append("칸 안 제목의 빈 절 %d건 %s" % (len(cells), cells[:3]))
    return " · ".join(parts)


_DIAGNOSTICS = (("수준 건너뜀", _d_skip),
                ("제목 스타일 + 캡션 패턴", _d_mislabel),
                ("미지원 필드 코드", _d_fields),
                ("목록 경계 — numId 변경 + 추상 정의 공유", _d_list_boundary),
                ("D7b 캡션 미귀속", _d_caption_edge),
                ("D7b 관례 기반 결정", _d_caption_convention),
                ("Materialize 미해결", _d_materialize),
                ("트리 모양의 빈 절 (D-161 · 칸 안)", _d_empty_kept))


def main(argv=()) -> int:
    # 경로를 주면 **그 문서들**을 본다. 외부 문서를 겨눌 때 쓴다 —
    # 알려진 실패 표시가 거기서 뜻을 갖는다
    docs = (sorted(argv) if argv else sorted(p for p in glob.glob(
        os.path.join(ROOT, "00_test", "**", "*.docx"), recursive=True)
        if not os.path.basename(p).startswith("~$")))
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
    old = collections.Counter()
    fired = set()
    for path, inv, _ in results:
        marks = []
        for name, note in inv:
            if not note:
                marks.append("OK")
                continue
            code = known_as(name, note)
            # **알려진 실패는 종료코드에 넣지 않는다.** 그래야 목록 밖의
            # 새 위반이 빨간불로 보인다 (DEFECTS.md §4)
            marks.append(code if code else "**")
            (old if code else bad)[name if not code else code] += 1
            if code:
                head = name.split()[0]
                for want, piece, got in KNOWN:
                    if head == want and piece in note:
                        fired.add((want, piece))
        print(width % ((os.path.basename(path)[:26],) + tuple(marks)))
    for path, inv, _ in results:
        for name, note in inv:
            if not note:
                continue
            code = known_as(name, note)
            print("     %s %s · %s — %s"
                  % ("알려진" if code else "   새   ",
                     os.path.basename(path)[:22], name, note))
    print()
    # 셈의 단위는 **문서가 아니라 (문서 × 불변식) 건**이다. F-14 하나가
    # `I1′`·`I2`·`I4` 셋을 쓰므로 한 문서가 3건을 낸다
    if old:
        print("알려진 실패: %s" % ", ".join("%s %d건" % kv
                                            for kv in sorted(old.items())))
    if bad:
        print("**목록 밖 위반**: %s" % ", ".join("%s %d건" % kv
                                                 for kv in bad.items()))
    # **목록이 실제로 발화한 실행에서만 낸다.** 우리 11문서는 위반이 0건이라
    # 모든 항목이 "낡았다" 고 나와 소음이 된다 — 그때는 코퍼스가 그 경우를
    # 담지 않은 것이고 항목이 낡은 것이 아니다
    stale = stale_of(fired) if old else []
    if stale:
        # **경고 수준이다** — 전수에 문서가 몇 개뿐이면 발화하지 않는 항목이
        # 당연히 생긴다. 종료코드에 넣지 않는다
        print("낡은 항목 %d개 (경고 — 종료코드에 넣지 않는다): %s"
              % (len(stale), ", ".join("%s %s/%r" % (c, a, b)
                                       for a, b, c in stale)))
    elif old:
        print("목록 밖 위반 **없음** (%d문서)" % len(docs))
    else:
        print("%s — 전부 만족 (%d문서)"
              % (" · ".join(n.split()[0] for n, _ in _INVARIANTS),
                 len(docs)))
    print("I5′(선형 확장 불변)은 04_check/order.py 가 확인한다")
    note = witness_known()
    if note:
        print()
        print("── 합성 증인 (알려진 실패 표시) — 어긋남 ──")
        for line in note:
            print("   %s" % line)
        return 1
    print("합성 증인 통과 — 목록에 있는 위반만 알려진 실패로 표시한다")
    note = probe()
    if note:
        print()
        print("── 합성 증인 — 어긋남 ──")
        for line in note:
            print("   %s" % line)
        return 1
    print("합성 증인 통과 — 사이의 전폭 행은 표 안에 남고 양 끝만 꺼낸다")
    note = probe_emit()
    if note:
        print()
        print("── 합성 증인 ② (출력 글자) — 어긋남 ──")
        for line in note:
            print("   %s" % line)
        return 1
    print("합성 증인 ② 통과 — 사이의 전폭 행 글자가 출력에 정확히 한 번")
    note = probe_lead()
    if note:
        print()
        print("── 합성 증인 ③ (줄 머리 표지) — 어긋남 ──")
        for line in note:
            print("   %s" % line)
        return 1
    print("합성 증인 ③ 통과 — 줄 머리 표지를 문장부호 앞의 `\\` 로 막는다 "
          "(표지만 있는 줄도)")
    note = probe_stars()
    if note:
        print()
        print("── 합성 증인 ④ (강조 벗기기 · 글자 `*`) — 어긋남 ──")
        for line in note:
            print("   %s" % line)
        return 1
    print("합성 증인 ④ 통과 — 강조 벗기기가 글자 `*` 를 표지로 세지 않는다")
    note = probe_i8_lead()
    if note:
        print()
        print("── 합성 증인 ⑤ (I8 · 줄 머리 표지의 막음) — 어긋남 ──")
        for line in note:
            print("   %s" % line)
        return 1
    print("합성 증인 ⑤ 통과 — 글자 보존(I8)이 `1\\.` · `1\\)` 의 막음을 되돌린다 "
          "(줄 끝 표지도)")
    note = probe_rule2()
    if note:
        print()
        print("── 합성 증인 ⑥ (U-2 규칙 ② · 퇴화 표의 행 이음) — 어긋남 ──")
        for line in note:
            print("   %s" % line)
        return 1
    print("합성 증인 ⑥ 통과 — 퇴화 표의 행은 칸마다 블록이 하나뿐일 때만 "
          "` | ` 로 잇는다")
    note = probe_f30()
    if note:
        print()
        print("── 합성 증인 ⑦ (F-30 · 꺼낸 전폭 행의 선언 제목) — 어긋남 ──")
        for line in note:
            print("   %s" % line)
        return 1
    print("합성 증인 ⑦ 통과 — 꺼낸 전폭 행의 선언 제목이 절 깊이만큼의 `#` "
          "으로 나간다")
    note = probe_f79()
    if note:
        print()
        print("── 합성 증인 ⑧ (F-79 · 줄 머리 이스케이프) — 어긋남 ──")
        for line in note:
            print("   %s" % line)
        return 1
    print("합성 증인 ⑧ 통과 — 줄 머리가 블록 표지인 꺼낸 행 · 인용 줄을 "
          "본문으로 낸다")

    note = probe_grammar()
    if note:
        print()
        print("── 합성 증인 ⑨ (문서 문법의 눈) — 어긋남 ──")
        for line in note:
            print("   %s" % line)
        return 1
    print("합성 증인 ⑨ 통과 — 문법 검사가 칸 안 절 · 수준 역전 · 빈 절(D-158 · "
          "D-161 의 눈 — 선언 절은 선언 제목만 닫는다)을 잡는다")
    note = probe_cell_head()
    if note:
        print()
        print("── 합성 증인 ⑩ (칸 안 제목) — 어긋남 ──")
        for line in note:
            print("   %s" % line)
        return 1
    print("합성 증인 ⑩ 통과 — 칸 안 제목은 태그를 지킨 채 절을 열지 않고 "
          "`**…**` 로 나간다")
    note = probe_cell_caption()
    if note:
        print()
        print("── 합성 증인 ⑪ (칸 안 캡션 · F-87) — 어긋남 ──")
        for line in note:
            print("   %s" % line)
        return 1
    print("합성 증인 ⑪ 통과 — 칸 안의 캡션 문단은 칸에서 한 번만 나가고 "
          "표 자신의 캡션은 표 앞에 나간다")
    note = probe_bullets()
    if note:
        print()
        print("── 합성 증인 ⑫ (이웃한 글머리 목록 · D-147) — 어긋남 ──")
        for line in note:
            print("   %s" % line)
        return 1
    print("합성 증인 ⑫ 통과 — 바로 앞이 글머리 목록인 글머리 목록은 `-` · `*` "
          "를 번갈아 쓴다 (본문 · 항목 안)")
    note = probe_numbered()
    if note:
        print()
        print("── 합성 증인 ⑬ (번호 글자 꼴과 표지 · D-137) — 어긋남 ──")
        for line in note:
            print("   %s" % line)
        return 1
    print("합성 증인 ⑬ 통과 — `가.` 은 `- 가. …` 로, `3)` 은 그대로 표지로 나간다")
    note = probe_split()
    if note:
        print()
        print("── 합성 증인 ⑭ (나뉜 표 · D-130) — 어긋남 ──")
        for line in note:
            print("   %s" % line)
        return 1
    print("합성 증인 ⑭ 통과 — 나뉜 표는 조각마다 표 하나이고 나누는 행은 "
          "그 사이 문단이다")
    note = probe_boxes()
    if note:
        print()
        print("── 합성 증인 ⑮ (글상자 묶음 · D-138) — 어긋남 ──")
        for line in note:
            print("   %s" % line)
        return 1
    print("합성 증인 ⑮ 통과 — 상자 둘 이상은 목록(상자 하나 = 항목 하나 · 둘째 "
          "블록부터 빈 줄 · 들여쓰기 · 첫 블록의 표는 둘째 줄부터 들여쓰기) · "
          "하나는 문단 · 표 칸 안은 지금 꼴")
    note = probe_notes()
    if note:
        print()
        print("── 합성 증인 ⑯ (미주 · D-140) — 어긋남 ──")
        for line in note:
            print("   %s" % line)
        return 1
    print("합성 증인 ⑯ 통과 — 각주와 같은 `w:id` 의 미주가 `[^e<w:id>]` 로 "
          "제 글자와 함께 나간다")
    note = probe_i3()
    if note:
        print()
        print("── 합성 증인 ⑰ (I3 의 예외 · D-153) — 어긋남 ──")
        for line in note:
            print("   %s" % line)
        return 1
    print("합성 증인 ⑰ 통과 — 선언 제목이 캡션이 되는 자리는 D-153 의 예외"
          "(캡션 꼴 · 짝 · 다툼 없음)뿐이다")
    note = probe_outside()
    if note:
        print()
        print("── 합성 증인 ⑱ (표 밖으로 나온 칸 글 · D-152) — 어긋남 ──")
        for line in note:
            print("   %s" % line)
        return 1
    print("합성 증인 ⑱ 통과 — 꺼낸 행 · 사이 행 · 풀린 표의 칸 글은 문단마다 "
          "따로(문단이 여럿인 꺼낸 행의 제목은 `#` 없이) · 꺼낸 행 문단 안 "
          "줄바꿈은 본문 꼴 · 표 칸은 `<br>` 그대로")
    note = probe_figures()
    if note:
        print()
        print("── 합성 증인 ⑲ (제목 · 캡션 안의 그림 · F-3) — 어긋남 ──")
        for line in note:
            print("   %s" % line)
        return 1
    print("합성 증인 ⑲ 통과 — 제목 · 캡션 문단 안의 그림은 그 줄 바로 뒤 그림 "
          "문단 · 글자 없는 제목 · 캡션은 그림 문단만 · 뒤 그림 이름은 차례대로")
    note = probe_hj()
    if note:
        print()
        print("── 합성 증인 ⑳ (제목 · 묶음 안의 그림 · D-158) — 어긋남 ──")
        for line in note:
            print("   %s" % line)
        return 1
    print("합성 증인 ⑳ 통과 — 그림을 품은 제목 · 묶음의 절은 빈 절이 아니다 "
          "(묶음은 한 줄 · 그 뒤 그림 문단) · 빈 절의 제목은 굵은 문단으로 "
          "내려 문법의 빈 절이 없다")
    note = probe_star()
    if note:
        print()
        print("── 합성 증인 ㉑ (강조 안 머리 · 꼬리 `*` · F-120) — 어긋남 ──")
        for line in note:
            print("   %s" % line)
        return 1
    print("합성 증인 ㉑ 통과 — 강조 런 안 글자의 머리 · 꼬리 `*` 열을 E 가 `\\*` "
          "로 막는다 (굵게 · 기울임 · 굵은 기울임 · 표 칸 · 인용)")
    note = probe_caption_bold()
    if note:
        print()
        print("── 합성 증인 ㉒ (일부만 굵은 표 캡션 · F-119) — 어긋남 ──")
        for line in note:
            print("   %s" % line)
        return 1
    print("합성 증인 ㉒ 통과 — 일부만 굵은 표 캡션은 안의 굵게를 풀고 `**…**` 한 "
          "번으로 감싼다")
    note = probe_fence_sep()
    if note:
        print()
        print("── 합성 증인 ㉓ (울타리 수식의 칸 사이 · F-127) — 어긋남 ──")
        for line in note:
            print("   %s" % line)
        return 1
    print("합성 증인 ㉓ 통과 — 울타리 수식의 칸 사이는 `sepChr` 글자 · 선언이 "
          "없으면 `|` 다")
    note = probe_cell_bars()
    if note:
        print()
        print("── 합성 증인 ㉔ (표 칸 안 수식의 `|` · F-131) — 어긋남 ──")
        for line in note:
            print("   %s" % line)
        return 1
    print("합성 증인 ㉔ 통과 — 표 칸 안 수식의 `|` 는 `\\vert` · `\\|` 는 "
          "`\\Vert`(뒤에 글자면 공백 하나) · `\\text{…}` 안과 표 밖은 그대로")
    note = probe_float()
    if note:
        print()
        print("── 합성 증인 ㉕ (떠 있는 그림의 자리 · D-166) — 어긋남 ──")
        for line in note:
            print("   %s" % line)
        return 1
    print("합성 증인 ㉕ 통과 — 떠 있는 그림은 첫 글자보다 앞이면 글자 줄 앞 · "
          "그 밖은 뒤(그림마다) · 글 흐름 안 그림은 글자와 한 줄 · 떠 있는 "
          "도형이 든 문단의 글 흐름 안 그림도 화면 차례")
    note = probe_gapped()
    if note:
        print()
        print("── 합성 증인 ㉖ (번호가 1씩 늘지 않는 순서 목록 · D-167) — 어긋남 ──")
        for line in note:
            print("   %s" % line)
        return 1
    print("합성 증인 ㉖ 통과 — 번호가 1씩 늘지 않는 목록은 모든 항목이 "
          "`- 4\\. …` 꼴 · 1씩 느는 목록은 시작값이 3 이어도 순서 표지")
    note = probe_unlabeled()
    if note:
        print()
        print("── 합성 증인 ㉗ (라벨이 빈 번호 항목 · D-164) — 어긋남 ──")
        for line in note:
            print("   %s" % line)
        return 1
    print("합성 증인 ㉗ 통과 — 라벨이 빈 번호 항목은 `-` 표지 · 번호 없음 "
          "수준의 `%n` 은 빈 글자(`.1.`) · 하위 항목은 그 아래")
    note = probe_plain_text()
    if note:
        print()
        print("── 합성 증인 ㉘ (정체 런의 `\\text{…}` 안 글자 · F-142) — 어긋남 ──")
        for line in note:
            print("   %s" % line)
        return 1
    print("합성 증인 ㉘ 통과 — 정체 런의 `×` 는 `\\text{…}` 를 닫고 `\\times` · "
          "막음 `\\%` · `\\mathrm{…}` 갈래와 맨 런의 `\\times` 는 그대로")
    note = probe_bare_words()
    if note:
        print()
        print("── 합성 증인 ㉙ (맨 런의 글 낱말 · F-143) — 어긋남 ──")
        for line in note:
            print("   %s" % line)
        return 1
    print("합성 증인 ㉙ 통과 — 맨 런의 글 낱말 사이가 공백뿐이면 "
          "`\\text{불량 수}` 하나 · 연산자가 끼면 끊음 · 끝의 공백은 밖 · "
          "한 낱말은 그대로")
    note = probe_indent()
    if note:
        print()
        print("── 합성 증인 ㉚ (인용은 선언만 · D-169) — 어긋남 ──")
        for line in note:
            print("   %s" % line)
        return 1
    print("합성 증인 ㉚ 통과 — 본문 최빈값보다 크게 들여 쓴 문단은 보통 문단 · "
          "Quote 스타일 문단만 인용")
    note = probe_text_mode()
    if note:
        print()
        print("── 합성 증인 ㉛ (`\\text{…}` 안은 글 모드 글자만 · D-171) — 어긋남 ──")
        for line in note:
            print("   %s" % line)
        return 1
    print("합성 증인 ㉛ 통과 — 정체 런의 기호 표 글자는 `\\text{}` 를 닫고 그 "
          "명령(`\\leq` · `\\rho` · `^{\\circ}` · `\\times` · `\\pm`) · 특수 "
          "글자 열은 글 모드 막음 · 끝 공백은 밖 · 빈 묶음 없음 · `※` 그대로 · "
          "상시 조항의 셈")
    note = probe_body_marks()
    if note:
        print()
        print("── 증인 ㉜ (본문 `$` · `*` · `_` 의 막음 · D-170) — 어긋남 ──")
        for line in note:
            print("   %s" % line)
        return 1
    print("증인 ㉜ 통과 — 시험 문서의 본문 `\\$` · `\\*` · `\\_`(표 칸 포함) · "
          "수식 안은 그대로 · 원문 `\\` 는 그대로")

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
    raise SystemExit(main(sys.argv[1:]))
