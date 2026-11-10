"""중간 표현(IR, Intermediate Representation).

순수 자료구조다. 파일을 읽지 않고 정책을 판단하지 않는다. 리더가 만들고,
정규화 패스가 바꾸고, 작성기가 읽는다.

모든 타입이 불변(frozen)이고 자식을 튜플로 담는다. 덕분에 dataclass 가
깊은 구조 비교를 공짜로 제공하므로, 정규화 멱등성 검증이 한 줄로 끝난다.

    assert normalize(normalize(doc)) == normalize(doc)

길이는 `Length` 값 타입으로 담는다. 리더가 단위를 환산해 저장하면 손실이
되므로, 원본 단위로 받아 보관하고 환산은 읽는 쪽에서 한다.

필드의 순수 함수인 유도 속성만 여기에 둔다. 임계값이나 문서 관례가 끼는
판정(장식 이미지 크기, 빈 문단 정의 등)은 정규화 패스 소관이다.
"""

from __future__ import annotations

import dataclasses
import re
from typing import Tuple, Union


EMU_PER_INCH = 914400
EMU_PER_PT = 12700     # 914400 / 72
EMU_PER_TWIP = 635     # 914400 / 1440
EMU_PER_PX = 9525      # 914400 / 96 (화면 96dpi 기준)
EMU_PER_CM = 360000
EMU_PER_MM = 36000
EMU_PER_PICA = 152400  # 12 pt

# 단위 접미사가 붙은 길이 문자열에서 쓰이는 단위들.
_SUFFIX_EMU = {
    "in": EMU_PER_INCH, "pt": EMU_PER_PT, "cm": EMU_PER_CM,
    "mm": EMU_PER_MM, "pc": EMU_PER_PICA, "pi": EMU_PER_PICA,
    "px": EMU_PER_PX,
}
_SUFFIXED = re.compile(r"^(-?\d+(?:\.\d+)?)(%s)$" % "|".join(_SUFFIX_EMU))


@dataclasses.dataclass(frozen=True)
class Length:
    """절대 길이. EMU(English Metric Unit, 워드 내부 길이 단위)로 보관한다.

    OOXML 은 길이를 자리마다 다른 단위로 적는다 — 이미지는 EMU, 들여쓰기와
    여백은 twip(1/20 pt), VML 은 `"20px"` 같은 접미사 문자열이다. 리더는 원본
    단위로 받아 그대로 담고, 읽는 쪽이 필요한 단위로 꺼낸다. 리더가 환산해서
    저장하면 반올림 손실이 생긴다.

    EMU 를 정규 단위로 쓰는 이유는 대상 단위가 전부 정수 EMU 로 정확히 나뉘기
    때문이다 (1 twip = 635, 1 px = 9525, 1 pt = 12700).

    상대 길이(`w:tblW w:type="pct"` 등)는 EMU 로 표현할 수 없는 다른 종류이므로
    이 타입으로 담지 않는다.
    """

    emu: int = 0

    @classmethod
    def from_emu(cls, value) -> "Length":
        """DrawingML 길이. `wp:extent`, `a:ext`, `a:off`."""
        return cls(int(round(value)))

    @classmethod
    def from_twip(cls, value) -> "Length":
        """WordprocessingML 길이. `w:ind`, `w:pgSz`, `w:tblW w:type="dxa"`."""
        return cls(int(round(value * EMU_PER_TWIP)))

    @classmethod
    def from_pt(cls, value) -> "Length":
        return cls(int(round(value * EMU_PER_PT)))

    @classmethod
    def from_px(cls, value) -> "Length":
        """VML 의 `style="width:20px"` 처럼 CSS 형식으로 적힌 길이."""
        return cls(int(round(value * EMU_PER_PX)))

    @classmethod
    def from_universal(cls, text: str) -> "Length":
        """단위 접미사가 붙은 문자열. `"2.5cm"`, `"12pt"`, `"1in"`, `"-0.5in"`.

        접미사가 없거나 모르는 단위면 거부한다. 0 으로 넘기면 조용히 틀린
        길이가 되어, 장식 이미지 판정 같은 곳에서 잘못된 결론이 나온다.
        """
        matched = _SUFFIXED.match(text.strip())
        if matched is None:
            raise ValueError("길이 문자열을 해석할 수 없습니다: %r" % text)
        return cls(int(round(float(matched.group(1))
                             * _SUFFIX_EMU[matched.group(2)])))

    @property
    def twip(self) -> float:
        return self.emu / EMU_PER_TWIP

    @property
    def pt(self) -> float:
        return self.emu / EMU_PER_PT

    @property
    def px(self) -> float:
        return self.emu / EMU_PER_PX

    @property
    def inch(self) -> float:
        return self.emu / EMU_PER_INCH

    @property
    def cm(self) -> float:
        return self.emu / EMU_PER_CM


@dataclasses.dataclass(frozen=True)
class Run:
    """서식이 같은 텍스트 조각. OOXML `<w:r>` 에 1:1 대응한다."""

    text: str = ""
    bold: bool = False
    italic: bool = False
    mono: bool = False
    link: str = ""            # 하이퍼링크 대상. 없으면 빈 문자열
    break_page: bool = False  # `<w:br w:type="page"/>`
    omml: str = ""            # 수식 원문 XML. 번역 패스가 소비하고 비운다

    @property
    def merge_key(self) -> tuple:
        """인접 런을 합쳐도 되는지 판정하는 키.

        워드는 같은 서식인데도 런을 임의로 쪼개므로 병합이 필요하다. 다만
        `link` 를 키에서 빠뜨리면 링크 런이 앞뒤 평문에 흡수되어 하이퍼링크가
        사라진다. 순서는 Run 선언 순서를 따른다.
        `omml` 은 키에 넣지 않는다 — 작성기가 도는 시점에는 번역 패스가 이미
        전부 비웠으므로 항상 같은 값이다.
        """
        return (self.bold, self.italic, self.mono, self.link)


@dataclasses.dataclass(frozen=True)
class Image:
    """이미지. OOXML 에서 `<w:drawing>` 은 항상 `<w:r>` 안에 있다.

    `floating` 은 **증거**다 — `wp:anchor`(떠 있음)와 `wp:inline`(글 흐름 안)을
    문서가 구별해 선언하고, 그것을 어디에 놓을지는 패스가 정한다 (RQ-NM-17).
    """

    rid: str = ""              # 관계 식별자 (rId)
    width: Length = Length()   # 렌더 크기. 장식 이미지 판정에 쓴다
    height: Length = Length()
    alt: str = ""            # 캡션 정규화 패스가 채운다
    src: str = ""            # media 모듈이 채운다 (media/img001.png)
    floating: bool = False   # wp:anchor — 글 흐름 밖에 떠 있다 (증거)


Inline = Union[Run, Image]


@dataclasses.dataclass(frozen=True)
class Paragraph:
    """문단. OOXML `<w:p>` 에 1:1 대응한다.

    헤딩·목록·인용을 별도 타입으로 쪼개지 않는다. 쪼개면 리더가 "이것은
    헤딩이다"라고 판단해야 하는데 그것은 정책이고, 또 OOXML 에서는 한 문단이
    헤딩이면서 번호 목록일 수 있어 배타적 분류가 성립하지 않는다.

    `style`·`style_name`·`outline_level` 은 리더가 기록하는 **증거**이고,
    `level` 은 패스가 그 증거로 내리는 **판정**이다. 스타일은 헤딩의 근거로
    약하다 — styleId 는 현지화·사용자 정의에서 깨지고, 직접 서식으로만 만든
    헤딩에는 스타일이 아예 없다.
    """

    inlines: Tuple[Inline, ...] = ()
    style: str = ""            # styleId. 헤딩 판정 패스의 증거
    style_name: str = ""       # 스타일의 w:name. styleId 보다 안정적이다
    outline_level: int = -1    # w:outlineLvl. -1=없음, 0~8=헤딩, 9=본문 명시
    level: int = 0             # 헤딩 수준. 리더가 아니라 패스 0 이 채운다
    list_id: int = 0           # 0=목록 아님. OOXML numId 그대로
    ordered: bool = False      # numFmt=decimal
    indent: Length = Length()  # `w:ind/@left`. 인용 승격 판정에 쓴다
    align: str = ""        # `w:jc`. 표 열 정렬 유도에만 쓴다
    quote: bool = False    # 정규화가 켠다
    caption: str = ""      # ""|"table"|"figure". 정규화가 채운다

    @property
    def text(self) -> str:
        """런 텍스트만 이어붙인 평문. 이미지는 건너뛴다.

        공백을 깎지 않는다. 축약과 제거는 정규화 소관이다.
        """
        return "".join(r.text for r in self.inlines if isinstance(r, Run))


@dataclasses.dataclass(frozen=True)
class Cell:
    """표의 셀. 문단 하나가 아니라 블록 목록을 담는다.

    `colspan` 과 `merged` 는 **증거**다 — 문서가 선언한 병합 사실이고, 덮인 자리에
    무엇을 넣을지는 패스가 정한다 (RQ-NM-13). `outline_level`(증거)과
    `level`(판정)의 관계와 같다.

    `rowspan` 은 두지 않는다. 연속한 `merged` 셀을 세면 나오므로 같은 사실을 두 곳에
    적는 셈이고, 두 값이 어긋나면 어느 쪽이 맞는지 알 수 없다.
    """

    blocks: Tuple[Block, ...] = ()
    colspan: int = 1          # w:gridSpan — 이 셀이 차지하는 격자 열 수
    merged: bool = False      # w:vMerge continue — 위 셀의 연장


@dataclasses.dataclass(frozen=True)
class Table:
    """표. 셀이 블록을 담으므로 재귀 구조다.

    `borderless` 는 **증거**다 — 문서가 선언한 테두리를 리더가 합성한 결과다.
    `layout` 은 패스 17 이 그 증거와 격자 모양·셀 내용으로 내리는 **판정**이고,
    해체 여부와 순회 방향은 패스 3 이 이 값만 보고 정한다.
    `Paragraph.outline_level`(증거)과 `level`(판정)의 관계와 같다.
    """

    rows: Tuple[Tuple[Cell, ...], ...] = ()
    borderless: bool = False  # `tblBorders` 가 전부 none. 리더가 기록하는 증거
    layout: str = ""          # ""=데이터 표 | "grid" | "keyvalue". 패스 17 의 판정


Block = Union[Paragraph, Table]


@dataclasses.dataclass(frozen=True)
class Meta:
    """frontmatter. 선언 순서가 그대로 출력 순서다.

    쪽수는 패키지에서 도출할 수 없어 제외했다 (결정 D-01).
    """

    source_file: str = ""
    doc_title: str = ""
    doc_id: str = ""
    revision: str = ""
    issued: str = ""
    classification: str = ""


@dataclasses.dataclass(frozen=True)
class Document:
    blocks: Tuple[Block, ...] = ()
    meta: Meta = Meta()
