# -*- coding: utf-8 -*-
"""DLA 패스의 실행 순서를 **한곳에 고정한다** (AGENTS.md §4).

## 전순서가 아니라 의존 그래프를 적는다

패스를 일렬로 적으면 "왜 이 순서인가" 가 사라지고, 바꿔도 되는 자리와 바꾸면
깨지는 자리가 구별되지 않는다. 그래서 적는 것은 **제약**이고, `ORDER` 는 그
제약을 만족하는 한 가지 선형화일 뿐이다.

제약을 어기면 `run` 이 예외를 낸다 — 순서 실수가 조용히 지나가지 않는다.

## 현재 제약은 하나뿐이다

    D0 ≺ D3        `headings.label` 이 `Stats` 를 인자로 받는다

`D1` 과 `D7` 은 아무것과도 의존이 없다. `D1` 의 실측 근거: 정답지 네 문서에서
**표 셀 안의 정답 제목이 0개**이고, `D3` 이 `D1` 의 라벨을 읽지 않는다.
`D7` 의 근거: 캡션 귀속은 선언(`style.key`)과 형제 경로만 보고, 인접한 표가
`data` 인지 `grid` 인지를 **묻지 않는다** — D1 의 라벨을 읽지 않는다. 그래서
둘은 어디에 놓아도 출력이 같다 — `04_check/order.py` 가 순열 전부를 돌려
확인한다.

명세가 `D1 ≺ D3` 을 둔 이유("레이아웃 표를 풀어야 안에 숨은 제목이 보인다")는
**구조를 바꾸는 D1** 을 전제한다. 우리 D1 은 라벨만 내므로 그 의존이 아직
생기지 않았다. `D3` 이 `degenerate`·`grid` 셀의 문단을 본문으로
취급하기 시작하면 그때 `DEPENDS` 에 적는다.

## 끄고 켤 수 있다

`skip` 으로 패스를 개별로 끈다. `D0` 을 끄면 `D3` 이 제약 위반으로 예외를
낸다 — 끌 수 있다는 것이 의존을 무시해도 된다는 뜻은 아니다.
"""

from __future__ import annotations

import dataclasses
from typing import Dict, Mapping, Optional, Sequence, Tuple

from .. import ir0
from . import blocks as _blocks
from . import heights as _heights
from . import pages as _pages
from . import refined as _refined
from . import captions as _captions
from . import headings as _headings
from . import numbers as _numbers
from . import quotes as _quotes
from . import stats as _stats
from . import tables as _tables
from . import tocs as _tocs
from .walk import (Site, TableSite, paragraphs,
                   parts as part_paragraphs, tables as _walk_tables)

# 패스 이름 → 먼저 돌아야 하는 패스들
DEPENDS: Mapping[str, Tuple[str, ...]] = {
    "D0": (),                 # 전역 통계
    "D1": (),                 # 표 분류
    # 제목 판정·수준 추론·Title 판정.
    #
    # **`D1 ≺ D3` 가 진짜 의존이 됐다.** 해체 대상 표의 셀 안에서도 제목을
    # 판정하므로(B-01 재개) 어느 표가 해체 대상인지 알아야 한다. 명세
    # `recursion_contract.md` §2-2 가 적어 두고 "대상 0 건이라 구현하지
    # 않는다" 고 했던 그 의존이다 — 그 측정이 틀렸다 (`DECISIONS.md` D-15).
    "D3": ("D0", "D1"),
    "D7": (),                 # 캡션 귀속 (선언 경로)
    # 글자 패턴으로 캡션을 찾는다. **D3 에는 의존하지 않는다** — 대상 제외
    # 조건이 `headings.declared_tier`(IR₀ 의 outlineLvl·w:name) 이고 D3 의
    # 라벨이 아니다. 거짓 제약을 적으면 I5′ 의 선형 확장 수가 줄어 검증력이
    # 떨어진다.
    #
    # **D1·D7 에는 의존한다.** 격자 안의 캡션은 같은 열 바로 위 셀까지 보므로
    # 어느 표가 `table/grid` 인지 알아야 하고, 앞뒤 양쪽이 후보일 때는 같은
    # 문서의 **방향 관례**로 고르는데 그 근거에 D7a 의 선언 간선이 들어간다.
    #
    # **D-153 의 짝도 여기서 낸다** (`captions.over_heading`). 같은 짝짓기와
    # 같은 관례를 쓰므로 같은 패스다 — 제목을 이기는지는 DR 이 정한다.
    "D7b": ("D1", "D7"),
    # 나머지 문단을 전부 태그한다. D3·D7 이 이미 붙인 자리를 건너뛰어야
    # 문단이 태그를 둘 받지 않는다 — 불변식("정확히 하나")이 그 의존이다.
    "DB": ("D3", "D7", "D7b"),
    # 인용 문단. **제목과 목록·artifact 를 대상에서 빼야** 하므로 그 라벨이
    # 먼저 나와야 한다 — 목록 항목은 DB 의 라벨이 먼저이고, 제목은 자기
    # 서식이 있다. 인용은 선언만 본다 (D-169).
    "DQ": ("D3", "DB"),
    # 태그를 **한 열로 합친다.** IR₁ 파서가 경로로 조인하지 않게 하는 것이
    # 목적이고, 묶는 것은 IR₁ 층(`word2md.ir1.tree`)의 일이다.
    "DR": ("D1", "D3", "D7", "D7b", "DB", "DQ"),
    # 쪽 영역. **IR₀ 만 본다** — 다른 DLA 라벨을 읽지 않는다 (D-35).
    # 쪽은 원본 렌더링에 관한 사실이므로 변환 결과(표 해체·제목 판정)에
    # 의존하면 안 된다.
    #
    # **`DR` 은 이 둘을 읽지 않는다.** 쪽 라벨은 Materialize 가 노드
    # 속성으로 싣는다. 그래서 간선이 늘지 않고 I5′ 의 검증력이 유지된다 —
    # `04_check/order.py` 가 이 전제를 `DEPENDS` 로 확인한다 (D-37).
    # 번호 글자 (S-1). IR₀ 만 읽는다 — `numbering_defs` 와 문단의
    # 실효 `numPr` 뿐이다. 다른 패스가 이 라벨을 읽지 않으므로 간선이
    # 늘지 않는다
    "DN": (),
    "P0": (),
    # 추론. `P₀` 의 경계를 입력으로 받고(`I3-P` 가 **더하기만** 하도록
    # 묶는다), `D0` 에서 글자 크기의 폴백(`body_size`)을 받는다.
    #
    # `DR` 도 이 둘을 읽지 않는다 — `order.py` 가 그 전제를 확인한다 (D-37).
    "P1": ("P0", "D0"),
}

# `DEPENDS` 를 만족하는 한 가지 선형화. 바꿔도 출력이 같아야 한다
ORDER: Tuple[str, ...] = ("D0", "DN", "P0", "P1", "D1", "D3", "D7", "D7b",
                          "DB", "DQ", "DR")


@dataclasses.dataclass(frozen=True)
class Labels:
    """한 문서의 DLA 결과. 끈 패스의 자리는 `None` 또는 빈 튜플이다."""

    stats: Optional[_stats.Stats] = None
    tables: Tuple[_tables.TableLabel, ...] = ()
    # 목차 신호 (F8-2). `D1` 이 표와 함께 낸다 — 합치지 않고 다른 축의
    # 라벨 열로 둔다 (I2 는 **블록 태그**의 유일성이고 이것은 다른 축이다)
    tocs: Tuple[_tocs.TocLabel, ...] = ()
    headings: Tuple[_headings.Label, ...] = ()
    # 제목 후보 신호와 등급 (D-155 · 꼴 단위 D-159). `D3` 이 제목 라벨과 함께
    # 낸다 — 판정 범위(`_outside_box`)의 문단마다 하나다. 확정은 `headings`
    # 의 추론 라벨이고 약함은 `refined` 의 `heading_grade=weak` 이다
    grades: Tuple[_headings.Grade, ...] = ()
    # D7a(선언)와 D7b(패턴)를 한 열로 둔다. `source` 가 둘을 가른다 —
    # `declared` 는 I3 의 보호를 받고 `pattern` 은 받지 않는다.
    captions: Tuple[_captions.CaptionLabel, ...] = ()
    # D-153 — 캡션 꼴 문단의 짝 (`captions.over_heading`). 라벨이 아니라
    # **후보**다. 제목을 이기는지는 `refined.build` 가 정한다
    over: Tuple[_captions.CaptionLabel, ...] = ()
    blocks: Tuple[_blocks.BlockLabel, ...] = ()
    quotes: Tuple[_quotes.QuoteLabel, ...] = ()
    # 자동 번호의 글자 (S-1). `text` 가 비면 보이지 않는 번호다
    numbers: Tuple[_numbers.NumberLabel, ...] = ()
    # DLA 의 최종 산출물 — 문서 순서의 평면 태그 열. IR₁ 파서의 입력이다.
    refined: Tuple[_refined.Node, ...] = ()
    # 쪽. `pages0` 은 블록마다의 쪽, `bounds0` 은 경계 집합이다 —
    # `I3-P`(`B₀ ⊆ B₁`)가 `bounds` 로 비교한다 (D-36).
    pages0: Tuple[_pages.PageLabel, ...] = ()
    bounds0: Tuple[_pages.Boundary, ...] = ()
    # `P₁` — 추론을 더한 뒤. `I3-P`: `bounds0 ⊆ bounds1` (D-36)
    pages1: Tuple[_pages.PageLabel, ...] = ()
    bounds1: Tuple[_pages.Boundary, ...] = ()
    verdict: Optional[_pages.Verdict] = None


def _d0(doc, sites, tsites, out):
    return _stats.measure(_outside_box(sites), doc.default_size)


def _dn(doc, sites, tsites, out):
    """번호 글자 (S-1). **라벨만 낸다** — Emit 은 S-2 에서 읽는다."""
    return _numbers.label(doc, sites)


def _d1(doc, sites, tsites, out):
    """표 분류와 **목차 라벨**을 함께 낸다 (F8-2).

    `P0` 가 이미 같은 꼴이다 — 패스 하나가 튜플을 내고 `Labels` 가 푼다.

    **패스를 더하지 않는 이유**: 패스를 더하면 `ORDER` 와 선형 확장 수
    (656 · D-37)가 바뀌고 그것은 **아키텍처 변경**이라 사람의 승인이
    필요하다 (`AGENTS.md` §4). 사용자 지시가 "D1 이 문단마다 라벨을
    붙인다" 였으므로 그 자리에 둔다. 정책은 모듈로 갈라 둔다 —
    표는 `tables.py`, 목차는 `tocs.py` 다.
    """
    return _tables.classify(tsites, doc), _tocs.label(doc, sites)


def _p0(doc, sites, tsites, out):
    return _pages.label(doc)


def _p1(doc, sites, tsites, out):
    scale = _heights.Scale(stat=out["D0"], default_size=doc.default_size)
    return _pages.refine(doc, out["P0"][1], scale)


def _body(sites):
    return tuple(s for s in sites if s.container in ("body", "cell"))


def _outside_box(sites):
    """텍스트 상자에서 펼친 문단을 **뺀다** (D-53).

    `D0`(문서 통계)과 `D3`(제목 후보)에서만 뺀다. 상자 글자는 도형 라벨이
    섞여 있어 본문 기준값을 흔들고 — 실측 134상자 가운데 **5자 이하가
    42개** 다 — 제목으로 승격될 이유도 없다. 상자 블록은 **일반 문단으로만**
    나간다.

    캡션 귀속(`D7`)과 블록 라벨(`DB`)에서는 빼지 않는다. 상자 안에도 캡션이
    있을 수 있고, 라벨이 없으면 노드가 트리에서 사라진다 (I1′).
    """
    return tuple(s for s in _body(sites)
                 if getattr(s.para, "origin", "") != "textbox")


def _d3(doc, sites, tsites, out):
    # **D3 은 표의 종류를 보지 않는다** (U-2 규칙 ① · D-72). 전에는 해체
    # 대상 표(`_PROMOTE`)의 셀 경로를 모아 `layout` 으로 넘겼고 그 셀만
    # 추론 후보가 됐다. 그 예외를 없앴으므로 집합도 사라졌다 — IR₁ 의 셀
    # 승격(D-15)은 그대로이고 `spec/ir1_schema.md` 가 갖는다.
    #
    # **목차 구역의 문단은 제목이 되지 않는다** (F8-3 · D-67).
    # `toc_field ∨ toc_style` 이고 `toc_gallery` 는 쓰지 않는다 — gallery 만
    # 있는 문단은 목차 **자신의 제목**이다 (실측 3문단: `목차`·`Оглавление`)
    blocked = frozenset(item.path for item in out["D1"][1]
                        if item.field >= 0 or item.style is not None)
    # **추론 제목은 등급의 확정이다** (D-155). 선언 라벨로 후보 집합을 세워
    # 등급을 한 번 매기고, 그 등급으로 라벨을 낸다 — `_d1` 처럼 튜플이다
    scope = _outside_box(sites)
    first = _headings.label(scope, out["D0"], blocked=blocked, inferred=False)
    graded = _headings.grade(doc, scope, sites, tsites, out["D0"], first,
                             blocked=blocked)
    return (_headings.label(scope, out["D0"], blocked=blocked, graded=graded),
            graded)


def _weak(out):
    """약함 등급의 문단 (D-155). 제목 라벨이 아니라 문단에 붙는 등급이다."""
    return tuple(item.path for item in out["D3"][1]
                 if item.grade == _headings.WEAK)


def _joins(out):
    """묶음 (D-158) — (앞 문단 경로, 뒤 문단 경로). 등급이 있는 묶음만 있다."""
    return tuple((item.path, item.joins) for item in out["D3"][1]
                 if item.joins)


def _emptied(out):
    """빈 절이라 내린 제목의 문단 (D-158). 약함 등급이고 사유가 `EMPTY` 다."""
    return tuple(item.path for item in out["D3"][1]
                 if item.why == _headings.EMPTY)


def _d7(doc, sites, tsites, out):
    return _captions.attribute(_body(sites), tsites)


def _d7b(doc, sites, tsites, out):
    """패턴 캡션과 **D-153 의 짝**을 함께 낸다 — `_d1` 과 같은 꼴이다."""
    body = _body(sites)
    return (_captions.pattern(body, tsites, out["D1"][0], out["D7"]),
            _captions.over_heading(body, tsites, out["D1"][0], out["D7"]))


def _dq(doc, sites, tsites, out):
    taken = {item.path: "heading" for item in out["D3"][0]}
    # **약함도 뺀다** — 제목 후보이고 ℓ 이 굵은 문단으로 낸다 (D-155).
    # **묶음의 뒤 문단도 뺀다** — 글자가 앞 문단의 제목 줄에 든다 (D-158)
    taken.update({path: "weak" for path in _weak(out)})
    taken.update({tail: "joined" for _, tail in _joins(out)})
    taken.update({item.path: item.kind for item in out["DB"]
                  if item.kind in ("list_item", "artifact")})
    return _quotes.label(_body(sites), taken)


def _dr(doc, sites, tsites, out):
    return _refined.build(sites, tsites, out["D3"][0],
                          tuple(out["D7"]) + tuple(out["D7b"][0]),
                          out["D1"][0], out["DB"], out["DQ"],
                          over=out["D7b"][1], weak=_weak(out),
                          joins=_joins(out), emptied=_emptied(out))


def _db(doc, sites, tsites, out):
    taken = {item.path: "heading" for item in out["D3"][0]}
    taken.update({item.path: "caption" for item in out["D7"]})
    taken.update({item.path: "caption" for item in out["D7b"][0]})
    return _blocks.label(sites, taken, doc)


_RUN = {"D0": _d0, "D1": _d1, "D3": _d3, "D7": _d7, "D7b": _d7b,
        "DB": _db, "DQ": _dq, "DR": _dr, "DN": _dn,
        "P0": _p0, "P1": _p1}


def run(doc: ir0.Document, order: Sequence[str] = ORDER,
        skip: Sequence[str] = ()) -> Labels:
    """패스를 `order` 대로 돌린다. 의존을 어기면 예외를 낸다."""
    unknown = [name for name in order if name not in _RUN]
    if unknown:
        raise ValueError("모르는 패스: %s" % ", ".join(unknown))

    # 본문과 파트를 합쳐 넘긴다. 제목·캡션·표 패스는 본문만 보지만, 태그
    # 패스(DB)와 합침(DR)은 **모든 컨테이너**를 덮어야 I2 가 성립한다.
    sites: Tuple[Site, ...] = paragraphs(doc) + part_paragraphs(doc)
    tsites: Tuple[TableSite, ...] = _walk_tables(doc)
    out: Dict[str, object] = {}
    for name in order:
        if name in skip:
            continue
        late = [dep for dep in DEPENDS[name] if dep not in out]
        if late:
            raise ValueError(
                "%s 는 %s 뒤에 와야 한다 (order=%s, skip=%s)"
                % (name, ", ".join(late), ", ".join(order), ", ".join(skip)))
        out[name] = _RUN[name](doc, sites, tsites, out)

    return Labels(stats=out.get("D0"),
                  tables=tuple((out.get("D1") or ((), ()))[0]),
                  tocs=tuple((out.get("D1") or ((), ()))[1]),
                  headings=tuple((out.get("D3") or ((), ()))[0]),
                  grades=tuple((out.get("D3") or ((), ()))[1]),
                  captions=(tuple(out.get("D7") or ())
                            + tuple((out.get("D7b") or ((), ()))[0])),
                  over=tuple((out.get("D7b") or ((), ()))[1]),
                  blocks=tuple(out.get("DB") or ()),
                  numbers=tuple(out.get("DN") or ()),
                  quotes=tuple(out.get("DQ") or ()),
                  refined=tuple(out.get("DR") or ()),
                  pages0=tuple((out.get("P0") or ((), ()))[0]),
                  bounds0=tuple((out.get("P0") or ((), ()))[1]),
                  pages1=tuple((out.get("P1") or ((), (), None))[0]),
                  bounds1=tuple((out.get("P1") or ((), (), None))[1]),
                  verdict=(out.get("P1") or ((), (), None))[2])


def dump(labels: Labels) -> str:
    """결정적 텍스트. 순서를 바꿔 돌린 결과를 바이트로 비교하기 위한 것이다."""
    lines = []
    stat = labels.stats
    for item in labels.numbers:
        lines.append("DN %s %r depth=%d %s %s/%d%s"
                     % (item.path, item.text, item.depth, item.source,
                        item.num_id, item.ilvl,
                        " 모르는꼴" if item.unknown_fmt else ""))
    if stat is not None:
        lines.append("D0 body_size=%s median_len=%d size_tiers=%s "
                     "space_tiers=%s" % (stat.body_size, stat.median_len,
                                         stat.size_tiers, stat.space_tiers))
    for item in labels.tables:
        lines.append("D1 %-24s %-16s %-11s %dx%d %-24s %-11s c%-4s r%-5s "
                     "e%-12s L%-3d %s"
                     % (item.path, item.kind, item.source,
                        item.rows, item.cols,
                        # **행 역할과 정규형 판별을 dump 에 적는다.** 적지
                        # 않으면 I5′ 가 (`order.py` 가 dump 바이트를 견준다)
                        # 이 라벨의 순서 무관성을 **검사하지 않는다** (D-37)
                        ",".join(item.roles), item.canon,
                        item.cprime if item.cprime is not None else "-",
                        item.repeat if item.repeat is not None else "-",
                        ",".join(str(x) for x in item.edge) or "-",
                        item.logical, item.evidence))
        lines.append("D1f %-23s %s"
                     % (item.path,
                        ",".join(str(x) for x in item.full) or "-"))
        # **DC 를 dump 에 적는다.** 적지 않으면 `order.py` 가 dump 바이트를
        # 견주는 자리에서 이 라벨의 **순서 무관성이 검사되지 않는다** (D-37)
        lines.append("D1s %-23s %-26s %-26s %s"
                     % (item.path,
                        " ".join("-".join(str(x) for x in one)
                                 for one in item.bands) or "-",
                        " ".join("-".join(str(x) for x in one)
                                 for one in item.segs) or "-",
                        ",".join(str(x) for x in item.titles) or "-"))
    # **목차 라벨을 dump 에 적는다** (F8-2). 적지 않으면 `order.py` 가 dump
    # 바이트를 견주는 자리에서 이 라벨의 **순서 무관성이 검사되지 않는다**
    # (D-37). 필드·책갈피(IR₀ **사실**)는 패스 순서에 따라 바뀌지 않으므로
    # 여기 적지 않고 `snapshot` 이 바이트로 동결한다 (D-65)
    for item in labels.tocs:
        lines.append("D1t %-26s f%-5d c%d s%-3s g%d"
                     % (item.path, item.field, 1 if item.caption else 0,
                        "-" if item.style is None else item.style,
                        1 if item.gallery else 0))
    for item in labels.headings:
        lines.append("D3 %-24s h%-3d %-9s %-18s %s"
                     % (item.path, item.level, item.source,
                        item.evidence, item.text))
    # **제목 후보 신호와 등급 · 꼴 키를 적는다** (D-155 · D-159). 적지 않으면
    # `order.py` 가 dump 바이트를 견주는 자리에서 이 등급의 **순서 무관성이
    # 검사되지 않는다** (D-37)
    # 묶음(D-158)은 앞 문단에 `+뒤 경로`, 뒤 문단에 `<앞 경로` 를 붙이고, 빈
    # 절이라 내린 제목은 `=사유` 를 붙인다
    for item in labels.grades:
        lines.append("D3c %-23s %-9s %s t%-3s %s %s%s"
                     % (item.path, item.grade or "-",
                        "d" if item.declared else "-",
                        "-" if item.tier is None else item.tier,
                        ",".join(item.signals) or "-", item.cls or "-",
                        (" +" + item.joins if item.joins else "")
                        + (" <" + item.joined if item.joined else "")
                        + (" =" + item.why if item.why else "")))
    for item in sorted(labels.captions, key=lambda x: (x.source, x.path)):
        lines.append("D7 %-24s %-24s %-7s %-9s %-24s %s"
                     % (item.path, item.target or "-", item.kind or "-",
                        item.source, item.evidence, item.text))
    # **D-153 의 짝을 적는다.** 적지 않으면 `order.py` 가 dump 바이트를
    # 견주는 자리에서 이 후보의 **순서 무관성이 검사되지 않는다** (D-37)
    for item in labels.over:
        lines.append("D7h %-23s %-24s %-7s %s"
                     % (item.path, item.target, item.kind, item.evidence))
    for item in labels.blocks:
        lines.append("DB %-24s %-12s %-9s %s"
                     % (item.path, item.kind, item.detail or "-",
                        item.evidence))
    for item in labels.quotes:
        lines.append("DQ %-24s %-9s %s"
                     % (item.path, item.source, item.evidence))
    # **`order.py` 가 이 글자를 견준다.** 적지 않으면 쪽 패스의 순서
    # 무관성이 검사되지 않는다 (D-37)
    for item in labels.pages0:
        lines.append("P0 %-24s p%-4d span=%d-%d %s"
                     % (item.path, item.page, item.span[0], item.span[1],
                        item.source))
    for item in labels.bounds0:
        lines.append("P0b %-24s in%-3d p%-4d %-7s %s"
                     % (item.block, item.inside, item.page, item.source,
                        item.evidence))
    told = labels.verdict
    if told is not None:
        lines.append("P1 %-10s ce=%.4f tau=%.4f rate=%.4f cached=%d "
                     "added=%d pages=%d"
                     % (told.provenance, told.ce, told.tau, told.rate,
                        told.cached, told.added, told.pages))
    for item in labels.bounds1:
        lines.append("P1b %-24s in%-3d p%-4d %-9s %s"
                     % (item.block, item.inside, item.page, item.source,
                        item.evidence))
    for node in labels.refined:
        lines.append("DR %-24s %-10s %-7s d%-2d %-20s %-26s %s"
                     % (node.path, node.tag, node.detail or "-", node.depth,
                        ",".join("%s=%s" % kv for kv in node.attrs) or "-",
                        node.parent, node.text[:40]))
    return "\n".join(lines) + "\n"
