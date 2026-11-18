# -*- coding: utf-8 -*-
"""`word/charts/chart*.xml` 조회.

**조회만 한다. 판단하지 않는다.** 계열과 값을 그대로 옮길 뿐, 차트를 표로 낼지
이미지로 낼지는 뒤 단계가 정한다.

**출력 정책은 정해져 있지 않다.** `features.md` 의 그 줄은 **난이도 표**다 —
머리글이 `| Layer 2 (심화) | Layer 3 (도전) |` 이고, 차트 행은

    | 네이티브 Word 차트 객체 (OOXML chart part) | 차트 + 데이터 시트 동시 추출 |

즉 왼쪽이 L2 항목, 오른쪽이 L3 항목이다. **무엇을 출력하라는 지시가 아니다.**
게다가 `04_layer_plan.md` 는 차트를 L3 에 평평하게 두어 그 L2 배치와 어긋나고,
`01_requirements.md` 는 네이티브 차트를 범위 밖으로 둔다. 세 문서를 맞추는 것은
사람의 결정이다 (AGENTS.md §5).

그래도 전사는 한다 — **무손실 전사는 레이어와 무관**하고, 담지 않으면 어느
결정을 내리든 데이터가 이미 없다.

## 왜 필요한가

`document.xml` 은 차트를 참조로만 적는다.

    <w:drawing><wp:inline>…<c:chart r:id="rId9"/>…

`_drawing` 이 `a:blip/@r:embed` 만 찾으므로 차트는 **빈 `Drawing`** 이 되고
이름과 크기만 남는다. 실측 `00_test/Chart/` 다섯 문서에 차트 27개 · 계열
54개가 있고 전부 사라진다. `roundtrip.py` 도 못 잡는다 — `Drawing` 개수는
맞다.

## 끼워 넣은 통합문서를 읽지 않는다

`word/charts/_rels/chart1.xml.rels` 가 `../embeddings/*.xlsx` 를 가리키지만
**캐시에 데이터가 전부 있다.** 실측: 27개 차트에서 `strCache` 100개 ·
`numCache` 62개가 채워져 있고, 제목·축 제목·계열명·범주·값이 모두 들어 있다.
`.xlsx` 를 열려면 또 하나의 패키지 파서가 필요하므로 캐시로 충분한 한 열지
않는다.

## 종류가 9가지이고 모양이 2가지다

실측: `barChart` 12 · `lineChart` 4 · `pieChart` 4 · `areaChart` 2 ·
`doughnutChart` · `scatterChart` · `radarChart` · `bubbleChart` ·
`bar3DChart` 각 1.

데이터 모양은 둘이다 — 범주/값(`c:cat`·`c:val`)과 좌표(`c:xVal`·`c:yVal`·
`c:bubbleSize`). `scatterChart`·`bubbleChart` 는 `cat`·`val` 이 비어 있다.

## 범주의 캐시는 글자일 수도 숫자일 수도 있다

`c:cat` 아래가 `c:strCache`(`'1월'`) 이거나 `c:numCache`(`2026`) 다. 둘 다
받는다. 한쪽만 보면 숫자 범주를 가진 차트에서 범주가 사라진다.
"""

from __future__ import annotations

import dataclasses
import xml.etree.ElementTree as ET
from typing import Dict, List, Mapping, Optional

from . import ir0

C = "{http://schemas.openxmlformats.org/drawingml/2006/chart}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"

_AXES = (C + "catAx", C + "valAx", C + "dateAx", C + "serAx")
# 계열이 들고 있는 데이터 자리 → `ir0.Series` 의 필드 이름
_SLOTS = (("cat", "cat"), ("val", "val"), ("xVal", "x"), ("yVal", "y"),
          ("bubbleSize", "size"))


def _text(node: Optional[ET.Element]) -> str:
    """`a:t` 를 모두 이어 붙인다. 서식 때문에 런이 쪼개져 있다."""
    if node is None:
        return ""
    return "".join(item.text or "" for item in node.iter(A + "t")).strip()


def _int(text: Optional[str]) -> int:
    try:
        return int(text)
    except (TypeError, ValueError):
        return 0


def _points(owner: ET.Element) -> ir0.Point:
    out = []
    for item in owner.findall(C + "pt"):
        value = item.find(C + "v")
        out.append(ir0.Point(idx=_int(item.get("idx")),
                             value=(value.text or "")
                             if value is not None else ""))
    return tuple(out)


def _cache(owner: Optional[ET.Element]) -> ir0.Cache:
    """`c:cat` 같은 자리 안의 캐시를 읽는다. **세 종류를 다 받는다.**

    `strCache`·`numCache` 는 한 수준이고 `multiLvlStrCache` 는 여러 수준이다.
    앞의 둘만 보면 다수준 범주가 사라진다 — 실측 `04/chart4` 에서 33점을
    잃었고 왕복 검사가 잡았다.
    """
    if owner is None:
        return ir0.Cache()
    for name in ("multiLvlStrCache", "strCache", "numCache"):
        node = owner.find(".//" + C + name)
        if node is None:
            continue
        count = node.find(C + "ptCount")
        fmt = node.find(C + "formatCode")
        if name == "multiLvlStrCache":
            levels = tuple(_points(lvl) for lvl in node.findall(C + "lvl"))
        else:
            levels = (_points(node),)
        return ir0.Cache(
            count=_int(count.get("val")) if count is not None else 0,
            format=(fmt.text or "") if fmt is not None else "",
            levels=levels)
    return ir0.Cache()


def _series(node: ET.Element) -> ir0.Series:
    name = _cache(node.find(C + "tx"))
    slots = {field: _cache(node.find(C + tag)) for tag, field in _SLOTS}
    return ir0.Series(name=name.points[0].value if name.points else "",
                      **slots)


def _parse(blob: bytes) -> Optional[ir0.Chart]:
    """차트 파트 하나를 읽는다. 프레임(크기·이름)은 `w:drawing` 쪽이 채운다."""
    try:
        root = ET.fromstring(blob)
    except ET.ParseError:
        return None
    chart = root.find(C + "chart")
    if chart is None:
        return None
    plot = chart.find(C + "plotArea")
    kinds: List[str] = []
    axes: List[ir0.Axis] = []
    series: List[ir0.Series] = []
    if plot is not None:
        for child in plot:
            tag = child.tag[len(C):] if child.tag.startswith(C) else child.tag
            if tag.endswith("Chart"):
                kinds.append(tag)
                series.extend(_series(item)
                              for item in child.findall(C + "ser"))
            elif child.tag in _AXES:
                pos = child.find(C + "axPos")
                axes.append(ir0.Axis(
                    pos=pos.get("val", "") if pos is not None else "",
                    kind=tag, title=_text(child.find(C + "title"))))
    return ir0.Chart(kinds=tuple(kinds),
                     # `c:chart/c:title` 로 좁힌다. `.//` 로 찾으면 제목이 없는
                     # 차트에서 **축 제목을 차트 제목으로** 집는다
                     title=_text(chart.find(C + "title")),
                     axes=tuple(axes), series=tuple(series))


class Charts:
    """패키지의 차트 파트를 담고 파트 경로로 조회한다."""

    def __init__(self, data: Optional[Mapping[str, bytes]] = None) -> None:
        self._by_part: Dict[str, ir0.Chart] = {}
        for name, blob in sorted((data or {}).items()):
            found = _parse(blob)
            if found is not None:
                self._by_part[name] = found

    def chart(self, part: str) -> Optional[ir0.Chart]:
        return self._by_part.get(part)
