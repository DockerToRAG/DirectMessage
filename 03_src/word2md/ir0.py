# -*- coding: utf-8 -*-
"""IR0 — 물리 중간 표현.

**판정하지 않는다.** 문서가 선언한 것을 그대로 옮기는 것이 전부다. 어떤 문단이
제목인지 캡션인지는 뒤 단계(DLA Pass)가 정하고, 여기서는 그 판단의 재료만
모은다.

노드 이름은 **OOXML 이 선언한 것**에서만 온다. `Paragraph`·`Run`·`Table` 은
문서에 그렇게 적혀 있고, `Title`·`Caption`·`Heading` 은 적혀 있지 않다. 뒤의
것을 노드로 만들면 "선언에서 온 라벨"과 "추론한 라벨"이 같은 모양이 되어,
틀렸을 때 어디를 고칠지 알 수 없다. 실측 근거: `sample.docx` 의 그림 캡션에
`heading 3` 스타일이 붙어 있다 — 선언과 실제가 어긋나는데, 노드로 굳히면 그
사실 자체가 사라진다.

## 담는 것과 타입을 만드는 것을 가른다

다섯 문서에서 서로 다른 서식 속성 키가 **57종 (본문 · 파트 · 섹션 전체)** 나온다. 전부 1급 필드로
만들면 설계가 비대해지고, 버리면 증거가 사라진다. 그래서

  - `props` 가 **57종 전부** 담는다 (손실 0)
  - 1급 필드는 **소비하는 단계가 확정된 것만** 둔다

**승격 규칙**: 쓰는 단계가 생길 때 `props` 에서 1급 필드로 올린다. 미리
올리지 않는다 — 그것이 규칙이 쌓이는 경로다.

## 불변

전부 frozen 데이터클래스이고 자식을 튜플로 담는다. 깊은 비교와 해시가 공짜로
따라오므로 멱등성과 결정성 확인이 `a == b` 한 줄로 끝난다.
"""

from __future__ import annotations

import dataclasses
from typing import Mapping, Optional, Tuple, Union

# ── 값 타입 ──────────────────────────────────────────────────────────────


@dataclasses.dataclass(frozen=True)
class Prop:
    """서식 속성 하나. **원문을 잃지 않는다.** 자식은 재귀로 담는다.

    ## 왜 원문 문자열이 아닌가

    전에는 `xml: str` 에 `ET.tostring` 결과를 담았다. 측정해 보니:

        읽는 코드            0 곳
        무게                 `attrs` 의 4.5 ~ 5.3 배
        그중 namespace 반복   57 ~ 79 %

    `xmlns:ns0="…/wordprocessingml/2006/main"` 가 속성마다 되풀이됐다. 그리고
    **자식 원소를 실제로 가진 키는 7 종뿐**이다:

        tcPr/tcMar       88    tcPr/tcBorders   33    tblPr/tblBorders 12
        pPr/numPr        53    pPr/sectPr        2    pPr/tabs          2
        tblPr/tblCellMar  1

    나머지 41 종은 자식이 없어 문자열이 순수 중복이었다. `numPr` 은 이미
    `NumRef` 로 파싱되므로 실질적으로 `xml` 이 유일한 보관 수단인 것은
    **테두리·여백 계열 136 건**이고, 그것이 AGENTS.md §4 가 레이아웃 표 판별의
    주 근거로 지목한 **실효 테두리**다. 버릴 수 없고, 문자열로 둘 이유도 없다.

    ## children 은 문서 순서를 지킨다

    `attrs` 는 결정성을 위해 정렬하지만 `children` 은 **정렬하지 않는다** —
    `w:tabs` 처럼 순서가 뜻을 가지는 속성이 있다. XML 순서가 이미 결정적이다.
    """

    attrs: Tuple[Tuple[str, str], ...] = ()        # 정렬된 (이름, 값)
    children: Tuple[Tuple[str, "Prop"], ...] = ()  # 문서 순서의 (이름, Prop)

    def get(self, name: str, default: str = "") -> str:
        for key, value in self.attrs:
            if key == name:
                return value
        return default

    @property
    def val(self) -> str:
        """`w:val` 하나만 쓰는 흔한 경우의 지름길."""
        return self.get("val")

    def child(self, name: str) -> Optional["Prop"]:
        """자식 하나를 이름으로. 같은 이름이 여럿이면 **첫 번째**를 준다."""
        for key, prop in self.children:
            if key == name:
                return prop
        return None


Props = Mapping[str, Prop]        # "pPr/spacing" → Prop


@dataclasses.dataclass(frozen=True)
class Length:
    """길이. OOXML 은 자리마다 단위가 다르므로 **원본 단위로** 담는다.

    환산을 리더에서 하면 반올림 손실이 생긴다. 읽는 쪽이 필요한 단위로 꺼낸다.
    """

    value: int = 0
    unit: str = "emu"             # emu | twip | pt | px | eighth_pt

    EMU_PER_INCH = 914400
    PER_INCH = {"emu": 914400, "twip": 1440, "pt": 72, "px": 96,
                "eighth_pt": 576}

    def to(self, unit: str) -> float:
        return self.value / self.PER_INCH[self.unit] * self.PER_INCH[unit]


# ── 참조 ────────────────────────────────────────────────────────────────


@dataclasses.dataclass(frozen=True)
class StyleRef:
    """문단·런·표가 가리키는 스타일.

    `document.xml` 에는 **`styleId` 밖에 없다.** 그 ID 가 무슨 뜻인지는
    `styles.xml` 을 봐야 안다. 그런데 ID 는 문서마다 흩어진다 — 실측:

        w:name 'heading 1'  →  styleId  '1' · '10' · 'Heading1'
        w:name 'heading 2'  →  styleId  '11' · '2' · 'Heading2'

    반대 방향(같은 ID 가 다른 뜻)은 **0건**이다. 그래서 판정에는 `name` 만
    쓰고 `ident` 는 되짚기용으로만 남긴다.
    """

    ident: str = ""               # pStyle/@w:val 원문
    name: str = ""                # styles.xml 의 w:name 원문 (대소문자 보존)
    outline: Optional[int] = None  # 스타일이 준 w:outlineLvl
    # **실효 글자 크기** (half-point). 스타일 선언이 없으면 `docDefaults` 다.
    # 문단·런이 직접 선언한 `rPr/sz` 가 더 가까우므로 그쪽이 이긴다.
    size: Optional[int] = None
    keep_next: bool = False       # 스타일이 준 w:keepNext
    broken: bool = False          # basedOn 체인이 끊겼다

    @property
    def key(self) -> str:
        """비교용 정규형. 실측상 `heading 2` 와 `Heading 2` 가 섞여 온다."""
        return "".join(self.name.lower().split())


@dataclasses.dataclass(frozen=True)
class NumRef:
    """목록 소속. **번호 글자는 본문에 없다** — 워드가 생성한다.

    실측: 다섯 문서의 목록 문단 전부 `w:t` 에 번호가 없다. 그래서 본문에 적힌
    `1.` 과 목록의 `1.` 을 가르는 유일한 근거가 이 참조다.
    """

    num_id: str = ""
    level: int = 0
    # 아래 둘은 `numbering.xml` 조회 결과다. **선언을 옮긴 것이고 판정이
    # 아니다.** 조회에 실패하면 빈 문자열이므로 호출자가 모름을 구별한다.
    fmt: str = ""                 # w:numFmt    bullet | decimal | ganada …
    lvl_text: str = ""            # w:lvlText   '%1.' | '●' | '[%1]'


# ── 인라인 ───────────────────────────────────────────────────────────────


@dataclasses.dataclass(frozen=True)
class Run:
    """글자 조각. 서식은 `props` 에 있고 여기서 해석하지 않는다."""

    text: str = ""
    style: StyleRef = StyleRef()
    props: Props = dataclasses.field(default_factory=dict)


@dataclasses.dataclass(frozen=True)
class Drawing:
    """그림. `anchored` 는 **선언**이다 — `wp:anchor` 와 `wp:inline` 을 문서가
    구별해 적는다. 어디에 놓을지는 뒤 단계가 정한다."""

    rid: str = ""
    # `rels` 조회 결과. 패키지 기준 경로다 (`word/media/fig1.png`).
    # **`rid` 를 남겨 둔다** — `rid` 는 선언, `target` 은 조회 결과이고, 둘을
    # 구별해야 조회 실패를 알 수 있다 (`StyleRef.broken` 과 같은 논리).
    # 실측: `sample` 의 앵커 선 도형은 `rid` 자체가 없어 미디어가 아니다.
    target: str = ""
    width: Length = Length()
    height: Length = Length()
    anchored: bool = False
    name: str = ""                # wp:docPr/@name
    props: Props = dataclasses.field(default_factory=dict)


@dataclasses.dataclass(frozen=True)
class Math:
    """수식. **번역 전 원문을 그대로** 들고 있는다.

    LaTeX 변환은 정규화 단계 소관이다. 여기서 번역하면 원문을 잃어 되짚을 수
    없다.
    """

    xml: str = ""
    display: bool = False         # m:oMathPara 면 참


@dataclasses.dataclass(frozen=True)
class Hyperlink:
    rid: str = ""
    anchor: str = ""
    # `rels` 조회 결과. **글자에서 복원할 수 없다** — 실측 `L1_spec02` 의 링크
    # 글자는 `사내 표준 포털` 이고 URL 은
    # `https://standards.example.co.kr/GR-HS-0311` 이다. 정답지가 그 URL 을
    # 요구하므로 이 필드 없이는 출력이 불가능하다.
    url: str = ""
    children: Tuple["Inline", ...] = ()


@dataclasses.dataclass(frozen=True)
class Break:
    kind: str = "textWrapping"    # textWrapping | page | column


@dataclasses.dataclass(frozen=True)
class Tab:
    pass


@dataclasses.dataclass(frozen=True)
class FootnoteRef:
    ident: str = ""


# `Sdt` 가 들어 있는 이유: `w:sdt` 는 블록 자리에도, **런 자리에도** 온다.
# 실측 `sample.docx` 에 인라인 `w:sdt` 가 2 건이고 둘 다 `docProps` 결속이다
# (`제목` · `회사`). 선언에서 빼면 파서가 넣는 값과 타입이 어긋난다.
Inline = Union[Run, Drawing, Math, Hyperlink, Break, Tab, FootnoteRef, "Sdt"]


# ── 블록 ────────────────────────────────────────────────────────────────


@dataclasses.dataclass(frozen=True)
class Paragraph:
    inlines: Tuple[Inline, ...] = ()
    style: StyleRef = StyleRef()
    outline: Optional[int] = None  # 문단이 **직접** 쓴 w:outlineLvl
    numbering: Optional[NumRef] = None
    props: Props = dataclasses.field(default_factory=dict)

    @property
    def text(self) -> str:
        """런 글자만 이어 붙인 평문. 공백을 깎지 않는다.

        **인라인 `Sdt` 안도 본다.** 실측: `sample.docx` 의 `body[3].r2c2[0]`
        은 글자가 전부 결속된 `w:sdt` 안에 있어서, 꺼내지 않으면 `.text` 가
        빈 문자열이 되고 **문서 제목이 사라진다**
        (`차세대 크루아상 모델 개발(2026년)`).
        """
        out = []
        for item in self.inlines:
            if isinstance(item, Run):
                out.append(item.text)
            elif isinstance(item, Hyperlink):
                out.extend(r.text for r in item.children
                           if isinstance(r, Run))
            elif isinstance(item, Sdt):
                out.extend(block.text for block in item.blocks
                           if isinstance(block, Paragraph))
        return "".join(out)


@dataclasses.dataclass(frozen=True)
class Cell:
    blocks: Tuple["Block", ...] = ()
    grid_span: int = 1            # w:gridSpan
    v_merge: str = ""             # "" | restart | continue
    binding: Tuple[Tuple[str, str], ...] = ()   # 감싼 sdt 의 (alias, xpath)
    props: Props = dataclasses.field(default_factory=dict)


@dataclasses.dataclass(frozen=True)
class Row:
    """표의 행. **노드로 둔다.**

    튜플로 두면 `w:trPr` 을 담을 자리가 없다 — 실측상 `trHeight` 12건 ·
    `tblHeader` 14건 · `jc` 5건이 그대로 사라졌다. 행을 감싼 `w:sdt` 의
    결속도 같은 이유로 잃었다 (sample 의 `주제`).
    """

    cells: Tuple[Cell, ...] = ()
    binding: Tuple[Tuple[str, str], ...] = ()   # 감싼 sdt 의 (alias, xpath)
    props: "Props" = dataclasses.field(default_factory=dict)


@dataclasses.dataclass(frozen=True)
class Table:
    rows: Tuple[Row, ...] = ()
    grid: Tuple[Length, ...] = ()  # w:tblGrid/w:gridCol 선언 너비
    style: StyleRef = StyleRef()
    props: Props = dataclasses.field(default_factory=dict)


@dataclasses.dataclass(frozen=True)
class Sdt:
    """콘텐츠 컨트롤. `xpath` 가 `docProps` 필드를 직접 가리킨다.

    실측: `sample.docx` 에서 **결속된 3개 필드는 전부 정확하고, 결속 없는
    docProps 6개는 전부 틀렸다** (생성 2020년, 인쇄 2017년, 제목이 원본 템플릿
    것). 결속 유무가 신뢰도 신호다.
    """

    alias: str = ""
    xpath: str = ""
    blocks: Tuple["Block", ...] = ()


Block = Union[Paragraph, Table, Sdt]


# ── 문서 ────────────────────────────────────────────────────────────────


@dataclasses.dataclass(frozen=True)
class Section:
    """`w:sectPr`. 쪽 크기·여백과 머리말/꼬리말 참조.

    IR0 가 담아야 뒤 단계가 묶음을 다시 열지 않는다. 옛 구현은 `meta.py` 가
    IR 을 건너뛰고 패키지를 직접 열었다.
    """

    page: Tuple[Length, Length] = (Length(), Length())
    margins: Props = dataclasses.field(default_factory=dict)
    header_refs: Tuple[Tuple[str, str], ...] = ()   # (type, rid)
    footer_refs: Tuple[Tuple[str, str], ...] = ()


@dataclasses.dataclass(frozen=True)
class Part:
    """머리말·꼬리말·각주처럼 본문 흐름 밖의 파트."""

    name: str = ""                # word/header1.xml
    blocks: Tuple[Block, ...] = ()


@dataclasses.dataclass(frozen=True)
class Document:
    body: Tuple[Block, ...] = ()
    sections: Tuple[Section, ...] = ()
    parts: Tuple[Part, ...] = ()
    props: Props = dataclasses.field(default_factory=dict)  # docProps 3종
    source: str = ""
    # `styles.xml` 의 `w:docDefaults` 가 선언한 글자 크기 (half-point).
    # **마지막 수단이다.** 런 직접 → 런 rStyle → 문단 pStyle 이 전부 침묵할 때만
    # 쓴다. 실측: 이 값을 `StyleRef` 마다 주입하면 선언이 없는 `rStyle` 이
    # 문단의 `Heading` 스타일을 가려 `size_tiers` 가 비게 된다. 반대로 빼면
    # `L1_spec02` 의 `body_size` 가 캡션 크기 18 로 잡힌다 — 본문 문단이 아무
    # 선언도 않기 때문이다.
    default_size: Optional[int] = None
