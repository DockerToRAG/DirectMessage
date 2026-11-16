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
생기지 않았다. `D3` 이 `degenerate`·`grid`·`abstract` 셀의 문단을 본문으로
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
from . import captions as _captions
from . import groups as _groups
from . import headings as _headings
from . import sections as _sections
from . import stats as _stats
from . import tables as _tables
from .walk import Site, TableSite, paragraphs, tables as _walk_tables

# 패스 이름 → 먼저 돌아야 하는 패스들
DEPENDS: Mapping[str, Tuple[str, ...]] = {
    "D0": (),                 # 전역 통계
    "D1": (),                 # 표 분류
    "D3": ("D0",),            # 제목 판정·수준 추론·Title 판정
    "D7": (),                 # 캡션 귀속 (선언 경로)
    "D9": ("D3",),            # 절 계층 트리 — 제목 수준을 입력으로 받는다
    # 나머지 문단을 전부 태그한다. D3·D7 이 이미 붙인 자리를 건너뛰어야
    # 문단이 태그를 둘 받지 않는다 — 불변식("정확히 하나")이 그 의존이다.
    "DB": ("D3", "D7"),
    # 태그를 재귀 묶어 IR₁ 을 세운다. 네 패스의 라벨을 전부 먹는다.
    "DG": ("D1", "D3", "D7", "DB"),
}

# `DEPENDS` 를 만족하는 한 가지 선형화. 바꿔도 출력이 같아야 한다
ORDER: Tuple[str, ...] = ("D0", "D1", "D3", "D7", "D9", "DB", "DG")


@dataclasses.dataclass(frozen=True)
class Labels:
    """한 문서의 DLA 결과. 끈 패스의 자리는 `None` 또는 빈 튜플이다."""

    stats: Optional[_stats.Stats] = None
    tables: Tuple[_tables.TableLabel, ...] = ()
    headings: Tuple[_headings.Label, ...] = ()
    captions: Tuple[_captions.CaptionLabel, ...] = ()
    # D9 의 출력만 라벨이 아니라 **트리**다. 그래도 IR0 을 건드리지 않는다 —
    # 노드가 블록을 품지 않고 경로로 가리킨다.
    sections: Optional[_sections.Node] = None
    blocks: Tuple[_blocks.BlockLabel, ...] = ()
    # IR₁ — 태그를 재귀 묶은 트리. `sections` 를 포함한다 (DG 가 D9 를 흡수).
    groups: Optional[_groups.Group] = None


def _d0(doc, sites, tsites, out):
    return _stats.measure(sites, doc.default_size)


def _d1(doc, sites, tsites, out):
    return _tables.classify(tsites)


def _d3(doc, sites, tsites, out):
    return _headings.label(sites, out["D0"])


def _d7(doc, sites, tsites, out):
    return _captions.attribute(sites, tsites)


def _d9(doc, sites, tsites, out):
    return _sections.build(doc, out["D3"])


def _dg(doc, sites, tsites, out):
    return _groups.build(sites, tsites, out["D3"], out["D7"], out["D1"],
                         out["DB"])


def _db(doc, sites, tsites, out):
    taken = {item.path: "heading" for item in out["D3"]}
    taken.update({item.path: "caption" for item in out["D7"]})
    return _blocks.label(sites, taken)


_RUN = {"D0": _d0, "D1": _d1, "D3": _d3, "D7": _d7, "D9": _d9,
        "DB": _db, "DG": _dg}


def run(doc: ir0.Document, order: Sequence[str] = ORDER,
        skip: Sequence[str] = ()) -> Labels:
    """패스를 `order` 대로 돌린다. 의존을 어기면 예외를 낸다."""
    unknown = [name for name in order if name not in _RUN]
    if unknown:
        raise ValueError("모르는 패스: %s" % ", ".join(unknown))

    sites: Tuple[Site, ...] = paragraphs(doc)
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
                  tables=tuple(out.get("D1") or ()),
                  headings=tuple(out.get("D3") or ()),
                  captions=tuple(out.get("D7") or ()),
                  sections=out.get("D9"),
                  blocks=tuple(out.get("DB") or ()),
                  groups=out.get("DG"))


def dump(labels: Labels) -> str:
    """결정적 텍스트. 순서를 바꿔 돌린 결과를 바이트로 비교하기 위한 것이다."""
    lines = []
    stat = labels.stats
    if stat is not None:
        lines.append("D0 body_size=%s median_len=%d size_tiers=%s "
                     "space_tiers=%s" % (stat.body_size, stat.median_len,
                                         stat.size_tiers, stat.space_tiers))
    for item in labels.tables:
        lines.append("D1 %-24s %-16s %-11s %dx%d %s"
                     % (item.path, item.kind, item.source,
                        item.rows, item.cols, item.evidence))
    for item in labels.headings:
        lines.append("D3 %-24s h%-3d %-9s %-18s %s"
                     % (item.path, item.level, item.source,
                        item.evidence, item.text))
    if labels.sections is not None:
        for node in labels.sections.walk():
            if not node.heading and not node.blocks:
                continue
            lines.append("D9 %-24s h%-3s %-5s %s%s"
                         % (node.heading or "(루트)", node.level or "-",
                            "블록%d" % len(node.blocks),
                            "  " * node.level + node.text,
                            "   « 수준 건너뜀" if node.skipped else ""))
    for item in labels.captions:
        lines.append("D7 %-24s %-24s %-7s %-9s %-14s %s"
                     % (item.path, item.target or "-", item.kind or "-",
                        item.source, item.evidence, item.text))
    if labels.groups is not None:
        def _emit(node, depth):
            for member in node.members:
                if isinstance(member, _groups.Group):
                    lines.append("DG %-24s %s%s %s"
                                 % (member.head, "  " * depth, member.kind,
                                    "h%d" % member.level if member.level
                                    else member.detail or ""))
                    _emit(member, depth + 1)
                else:
                    lines.append("DG %-24s %s·" % (member, "  " * depth))
        _emit(labels.groups, 0)
    for item in labels.blocks:
        lines.append("DB %-24s %-12s %-9s %-5s %s"
                     % (item.path, item.kind, item.detail or "-",
                        "글자" if item.with_text else "-", item.evidence))
    return "\n".join(lines) + "\n"
