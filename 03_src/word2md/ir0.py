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
class ParaFormat:
    """문단 서식 선언 한 층 — 앞뒤 간격 · 줄 간격 · 들여쓰기 (D-157).

    높이 추정기의 재료다 (F-97). **선언을 옮긴 것이고 계산이 아니다** — 문단
    직접 · 스타일 · 표 스타일 · 번호 · 문서 기본값 가운데 어느 층이 이기는지는
    추정기가 정한다 (AGENTS §4). 값은 twip 이고 선언이 없거나 정수로 읽히지
    않으면 `None` 이다.

    줄 간격은 `line` 과 `line_rule` 이 **한 짝**이다 — `line_rule` 은 그
    `line` 을 선언한 층의 `@w:lineRule` 이고 빈 글자는 선언이 없다는 뜻이다.
    들여쓰기의 `left` · `right` 는 판마다 이름이 다른 `@w:start` · `@w:end` 를
    같은 값으로 읽는다 — 같은 원소에 둘 다 있으면 `left` · `right` 가 앞이다.

    `size` 만 단위가 다르다 — 문단 스타일 사슬이 선언한 **글자 크기**
    `w:rPr/w:sz` 이고 단위는 **반 포인트**다(`sz 24` = 12pt · twip 이 아니다).
    `StyleRef.format` 에만 채운다(문서 기본값의 크기는 `Document.default_size`
    다). 같은 문단의 `StyleRef.size` 와 같은 사슬에서 온 같은 값이다 — pStyle
    이 없거나 styles.xml 에 없는 스타일을 가리키는 문단에서는 둘 다 기본 문단
    스타일의 것이다. 높이 추정기는 이 칸을, 판정(D0 · 제목)은 `StyleRef.size`
    를 읽는다 (F-151 · D-168 · 보탬 F-155).
    """

    before: Optional[int] = None       # w:spacing/@w:before
    after: Optional[int] = None        # w:spacing/@w:after
    line: Optional[int] = None         # w:spacing/@w:line
    line_rule: str = ""                # w:spacing/@w:lineRule — `line` 과 한 짝
    left: Optional[int] = None         # w:ind/@w:left  (없으면 @w:start)
    right: Optional[int] = None        # w:ind/@w:right (없으면 @w:end)
    first_line: Optional[int] = None   # w:ind/@w:firstLine
    hanging: Optional[int] = None      # w:ind/@w:hanging
    size: Optional[int] = None         # w:rPr/w:sz — 반 포인트(sz 24 = 12pt)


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
    # **그 스타일이 직접 선언한 `w:name`.** `name` 은 `basedOn` 사슬에서
    # 물려받을 수 있다. "자신의 이름만" 을 묻는 규칙이 있어 따로 담는다
    # (F8-2 의 `toc_style`). 실측 — 물려받아 `toc N` 이 되는 문단은 **0건**
    # 이지만, 0 건이라는 사실과 규칙이 성립한다는 사실은 다른 것이다
    own: str = ""
    outline: Optional[int] = None  # 스타일이 준 w:outlineLvl
    # **실효 글자 크기** (half-point). 스타일 선언이 없으면 `docDefaults` 다.
    # 문단·런이 직접 선언한 `rPr/sz` 가 더 가까우므로 그쪽이 이긴다.
    # 문단의 스타일이면 pStyle 이 없거나 styles.xml 에 없는 스타일을 가리킬
    # 때 **기본 문단 스타일**의 사슬 값이다 — `format.size` 와 같다 (D-168
    # 보탬 · F-155)
    size: Optional[int] = None
    # 같은 규칙으로 합성한 굵게와 문단 앞 간격. 문단·런의 직접 선언이 이긴다.
    bold: Optional[bool] = None
    space_before: Optional[int] = None
    # **스타일 사슬이 거는 자동 번호** (S-1 · 승인 2026-12-01).
    # 문단이 직접 선언한 `numPr`(`Paragraph.numbering`)과 **다른**
    # 값이다 — 어느 쪽이 이기는지는 패스가 정한다.
    num_id: Optional[str] = None
    num_ilvl: Optional[int] = None
    keep_next: bool = False       # 스타일이 준 w:keepNext
    # **스타일이 거는 쪽 나눔** (PG-1 K · D-86). `w:pPr/w:pageBreakBefore`
    # 이고 **`Optional`** 이다 — 스타일이 `w:val="0"` 으로 **끌 수** 있어서
    # `False`("끔")와 `None`("선언 없음")을 갈라야 한다. 실측 켬 35 · 끔 3
    page_break_before: Optional[bool] = None
    broken: bool = False          # basedOn 체인이 끊겼다
    # **문단 서식 사슬 값** (D-157). `space_before` 와 같은 꼴로 `basedOn`
    # 사슬에서 합성한다. **문단의 스타일에만 채운다** — 런 · 표의 스타일에서는
    # 비어 있다(표 스타일은 `TableStyle` 이 선언을 담는다).
    #
    # pStyle 이 없거나 styles.xml 에 없는 스타일을 가리키면 **기본 문단
    # 스타일**(`w:type="paragraph" w:default="1"`)의 사슬 값이다 — Word 가 그
    # 문단에 거는 스타일이다. 글자 크기는 `size` 에도 같은 값을 싣지만(D-168
    # 보탬 · F-155) `space_before` 는 그 자리에서 **지금처럼 비어 있다** —
    # 판정(D0 · 제목)이 읽는 값이고 이 결정의 범위가 아니다. 그래서
    # `format.before` 와 다를 수 있다
    format: ParaFormat = ParaFormat()
    # 이 문단에 걸린 스타일이 **기본 문단 스타일**인가 — pStyle 이 없거나, 없는
    # 스타일을 가리키거나, 기본 스타일 자신이면 참이다 (D-157). 표 안 문단에서
    # 표 스타일과 문단 스타일의 순서를 가르는 재료다 — 순서는 추정기가 정한다
    default: bool = False

    @property
    def key(self) -> str:
        """비교용 정규형. 실측상 `heading 2` 와 `Heading 2` 가 섞여 온다."""
        return "".join(self.name.lower().split())

    @property
    def own_key(self) -> str:
        """`key` 와 같은 정규형이지만 **물려받은 이름을 쓰지 않는다**."""
        return "".join(self.own.lower().split())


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


# ── 차트 ────────────────────────────────────────────────────────────────
#
# 차트는 `w:drawing` 안에 있지만 **그림이 아니다.** `Drawing` 의 필드로 두면
# `rid` 가 그림을 가리키는지 차트 파트를 가리키는지 구별되지 않는다.
#
# 담는 근거: 지금 차트는 **빈 `Drawing`** 이 된다. `_drawing` 이
# `a:blip/@r:embed` 만 찾는데 차트는 `c:chart/@r:id` 를 쓰기 때문이다. 실측
# `00_test/Chart/` 다섯 문서에 차트 27개·계열 54개가 있고 전부 사라진다.
# 그리고 `roundtrip.py` 가 못 잡는다 — `Drawing` 개수는 맞다. 인라인 `Sdt` 와
# 같은 종류의 맹점이다.
#
# 출력 정책은 여기서 정하지 않는다. **그리고 아직 정해져 있지 않다** —
# `features.md` 의 차트 줄은 지시가 아니라 **난이도 표**의 한 행이고
# (`| Layer 2 (심화) | Layer 3 (도전) |`), `04_layer_plan.md` 는 차트를 L3 에
# 평평하게 두어 그 L2 배치와 어긋난다. 세 문서를 맞추는 것은 사람의 결정이다.
# IR0 의 일은 전사뿐이고, 담지 않으면 어느 결정을 내리든 데이터가 이미 없다.


@dataclasses.dataclass(frozen=True)
class Point:
    """캐시된 데이터 점 하나.

    **`idx` 를 생략할 수 없다.** 결측이 있기 때문이다 — 실측
    `05_차트_엣지케이스_모음.docx` 의 `chart8`(요일별 고장, `ptCount=7`)에서
    값의 `idx` 가 `0,1,2,3,5` 이고 **금(4)·일(6)이 빠져 있다.** 위치로 짝지으면
    금요일 자리에 토요일 값이 들어간다. `03/chart1` 의 `IM-03` 은 idx 6 결측,
    `04/chart4` 는 `cat11 val8` 이다.
    """

    idx: int = 0                  # c:pt/@idx
    value: str = ""               # c:v 원문. 숫자로 바꾸지 않는다


@dataclasses.dataclass(frozen=True)
class Cache:
    """`c:strCache`·`c:numCache`·`c:multiLvlStrCache` 하나.

    `count` 는 **선언된** 길이이고 `points` 와 다를 수 있다 — 그것이 결측이다.

    ## 왜 `levels` 인가

    범주가 **여러 수준**일 수 있다. 실측 `04/chart4`(공장·라인별 월간 전력
    사용량)의 `c:multiLvlStrCache`:

        ptCount=8
        lvl[0]  8점  A라인 B라인 C라인 P1 P2 M1 M2 M3      ← 최하위
        lvl[1]  3점  idx0 천안공장 · idx3 아산공장 · idx5 평택공장

    **상위 수준의 `idx` 가 묶음의 시작을 표시한다** — 천안은 0~2, 아산은 3~4,
    평택은 5~7 이다. 한 수준만 담으면 이 묶음이 사라지고, 실제로 처음에는
    사라졌다 (왕복 검사에서 33점 손실로 잡혔다).

    단일 수준 캐시는 `levels` 의 길이가 1 이다. `points` 는 그 첫 수준을 주는
    지름길이다 — 대부분의 소비자가 최하위만 쓴다.
    """

    count: int = 0                # c:ptCount — 모든 캐시에 있다 (누락 0)
    format: str = ""              # c:formatCode — General · #,##0 · 0.0 · 0.000
    levels: Tuple[Tuple[Point, ...], ...] = ()

    @property
    def points(self) -> Tuple[Point, ...]:
        """최하위 수준. 단일 수준이면 그것이 전부다."""
        return self.levels[0] if self.levels else ()


@dataclasses.dataclass(frozen=True)
class Axis:
    """차트 축 하나. **위치로 담는다.**

    종류로만 담으면 `scatterChart`·`bubbleChart` 를 잃는다 — 둘은 축이 모두
    `valAx` 이고 **`c:axPos` 로만 갈린다.** 실측 `03/chart3`:

        valAx pos=b  '금형 온도(℃)'      ← 가로
        valAx pos=l  '수축률(%)'         ← 세로

    `cat_title`·`val_title` 두 자리로는 이것을 적을 수 없다. 보조 축(`t`·`r`)도
    같은 자리에 들어온다 — 이 코퍼스에는 없지만 자리를 비워 두면 조용히 잃는다.
    `pieChart`·`doughnutChart` 는 축이 **0개**다.
    """

    pos: str = ""                 # c:axPos   b | l | t | r
    kind: str = ""                # catAx | valAx | dateAx | serAx
    title: str = ""


@dataclasses.dataclass(frozen=True)
class Series:
    """계열 하나. **데이터 모양이 두 가지**라 자리를 둘 다 둔다.

    범주/값(`c:cat`·`c:val`)과 좌표(`c:xVal`·`c:yVal`·`c:bubbleSize`)다.
    실측: `scatterChart`·`bubbleChart` 는 `cat`·`val` 이 비고 좌표만 있다.
    `bubbleChart` 는 계열마다 점 수가 다르다 (3 · 2 · 3).
    """

    name: str = ""
    cat: Cache = Cache()          # c:cat   범주
    val: Cache = Cache()          # c:val   값
    x: Cache = Cache()            # c:xVal  scatter · bubble
    y: Cache = Cache()            # c:yVal
    size: Cache = Cache()         # c:bubbleSize


@dataclasses.dataclass(frozen=True)
class Chart:
    """차트. 캐시된 데이터를 그대로 옮긴다. 끼워 넣은 통합문서는 보지 않는다.

    `.xlsx` 를 안 읽는 이유: 캐시에 제목·축 제목·계열명·범주·값이 전부 있다.
    실측 27개 차트 전부 `strCache` 100개 · `numCache` 62개로 채워져 있다.

    `kinds` 가 복수인 이유는 한 차트에 `barChart` 와 `lineChart` 가 함께 올 수
    있기 때문이다 (혼합 차트). 이 코퍼스에는 혼합이 없지만 자리를 비워 두면
    만났을 때 조용히 하나를 잃는다.
    """

    rid: str = ""                 # c:chart/@r:id
    part: str = ""                # rels 조회 결과. word/charts/chart1.xml
    kinds: Tuple[str, ...] = ()   # barChart · lineChart · pieChart …
    title: str = ""
    axes: Tuple[Axis, ...] = ()   # 문서 순서. 위치(`pos`)로 가로·세로를 가른다
    series: Tuple[Series, ...] = ()
    width: Length = Length()
    height: Length = Length()
    anchored: bool = False
    name: str = ""                # wp:docPr/@name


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
class Embed:
    """OLE 개체(`w:object`). **내용을 읽지 않는다** (D-83).

    `word/embeddings/` 의 통합 문서·문서를 열면 reader 의 전사 범위가
    넓어지고 IR₀ 스키마가 바뀐다. 그 결정은 발주처 문서에서 빈도가
    확인된 뒤로 미뤘다 (F-34). 여기서는 **XML 의 사실만 옮긴다.**

    `kind` 는 `o:OLEObject/@Type` 그대로다 — `Embed` 면 데이터가 묶음
    안에 있고 `Link` 면 **바깥 파일**을 가리킨다. 실측 324경로에서
    `Embed` **12건 · `Link` 0건**이다. 0건이라고 분기를 빼지 않는다
    (D-79): 연결 개체는 묶음 안에 데이터가 **아예 없으므로** 표시가
    없으면 그 사실도 사라진다.

    `preview` 는 `v:imagedata` 가 가리키는 미리보기 그림이다. 지금은
    출력에 쓰지 않는다 — 그 경로는 F-4 다.
    """

    prog_id: str = ""             # o:OLEObject/@ProgID
    kind: str = "Embed"           # o:OLEObject/@Type — Embed | Link
    rid: str = ""                 # o:OLEObject/@r:id (선언)
    target: str = ""              # rels 조회 결과 (포함이면 embeddings/…)
    external: bool = False        # rels 의 TargetMode="External"
    preview: str = ""             # v:imagedata 가 가리키는 그림


@dataclasses.dataclass(frozen=True)
class Break:
    kind: str = "textWrapping"    # textWrapping | page | column


@dataclasses.dataclass(frozen=True)
class Tab:
    pass


@dataclasses.dataclass(frozen=True)
class FootnoteRef:
    """각주 참조(`w:footnoteReference`)와 미주 참조(`w:endnoteReference`).

    `kind` 가 가른다 — 각주와 미주는 `w:id` 공간이 따로다. 실측
    `notes.docx` 는 각주와 미주가 둘 다 `w:id="1"` 이다. 미주 참조를 옮기는
    것은 IR₀ 스키마 변경이고 사용자가 승인했다 (D-140 · 2026-12-13).
    """

    ident: str = ""
    kind: str = "footnote"        # footnote | endnote


@dataclasses.dataclass(frozen=True)
class FieldMark:
    """필드 **구간**의 한 문단짜리 조각 (F8-1).

    복합 필드(`w:fldChar` begin·separate·end + `w:instrText`)와 간단
    필드(`w:fldSimple`)를 같은 모양으로 담는다.

    **인라인 노드로 두지 않는 이유는 `page_marks` 와 같다** (D-33) —
    `inlines` 를 빈 여부·개수·첫 원소로 보는 자리가 24곳이고, 거기에 노드를
    더하면 전부 다시 봐야 한다. 그래서 `text` 기준 **글자 offset** 으로
    자리를 담는다.

    **여러 문단에 걸친 필드는 조각이 여럿이고 `ident` 가 같다.** 조각을
    `ident` 로 모으면 하나의 구간이 된다 — IR₀ 가 블록을 문단으로 나누므로
    구간 자체를 한 객체로 둘 자리가 없다.
    """

    ident: int = 0          # 문서 안에서 유일한 번호. 문서 순서로 매긴다
    kind: str = ""          # 코드의 **첫 낱말**. TOC · PAGEREF · HYPERLINK …
    code: str = ""          # 코드 전문 (`w:instrText` 를 이어 붙인 것)
    depth: int = 0          # 중첩 깊이. 0 이 바깥
    simple: bool = False    # `w:fldSimple` 이면 참
    part: str = "result"    # "code"(코드 범위) | "result"(결과 범위)
    start: int = 0          # 이 문단 안 글자 offset
    end: int = 0
    opens: bool = False     # 이 문단에서 **시작**한다
    closes: bool = False    # 이 문단에서 **끝난다**


@dataclasses.dataclass(frozen=True)
class BookMark:
    """`w:bookmarkStart`·`w:bookmarkEnd` 하나.

    문단 **밖**(본문·행·칸 자리)의 책갈피는 **다음 문단**에 붙이고
    `outside` 를 참으로 둔다 — 블록 사이에 담을 자리가 없기 때문이다. 뒤에
    문단이 없는 것은 `Document.bookmarks` 로 간다.
    """

    name: str = ""          # `w:bookmarkStart/@w:name`. 끝 표시는 빈 문자열
    ident: str = ""         # `@w:id`
    kind: str = "start"     # start | end
    at: int = 0             # `text` 기준 글자 offset
    outside: bool = False   # 문단 밖에서 와 이 문단에 붙였다


# `Sdt` 가 들어 있는 이유: `w:sdt` 는 블록 자리에도, **런 자리에도** 온다.
# 실측 `sample.docx` 에 인라인 `w:sdt` 가 2 건이고 둘 다 `docProps` 결속이다
# (`제목` · `회사`). 선언에서 빼면 파서가 넣는 값과 타입이 어긋난다.
Inline = Union[Run, Drawing, Chart, Math, Hyperlink, Break, Tab, Embed,
               FootnoteRef, "Sdt"]


# ── 블록 ────────────────────────────────────────────────────────────────


@dataclasses.dataclass(frozen=True)
class Paragraph:
    inlines: Tuple[Inline, ...] = ()
    style: StyleRef = StyleRef()
    outline: Optional[int] = None  # 문단이 **직접** 쓴 w:outlineLvl
    numbering: Optional[NumRef] = None
    props: Props = dataclasses.field(default_factory=dict)
    # `w:lastRenderedPageBreak` 의 자리. **`text` 기준 글자 offset** 이다.
    #
    # 인라인 노드로 두지 않는 이유는 `DECISIONS.md` D-33 에 있다 — `inlines`
    # 를 **빈 여부·개수·전 원소**로 보는 자리 네 곳이 깨진다. 특히
    # `dla/blocks.py:148` 의 `not para.inlines` 와 `emit.py` 의 `_tagged` 다.
    #
    # 쪽 경계가 문단 **중간**에 오는 경우가 외부 코퍼스에서 472 건이므로
    # 자리를 버릴 수 없다. offset 이 그 자리를 담는다 — `0` 이면 문단 머리,
    # `len(text)` 면 문단 끝이다.
    page_marks: Tuple[int, ...] = ()
    # **필드 구간과 책갈피** (F8-1). 선언을 담기만 한다 — 판정하지 않는다.
    # 자리는 `page_marks` 와 같은 규약으로 `text` 기준 글자 offset 이다
    fields: Tuple[FieldMark, ...] = ()
    bookmarks: Tuple[BookMark, ...] = ()
    # **출처** — 텍스트 상자에서 펼친 블록이면 `"textbox"` (D-53).
    #
    # 블록은 문단 안에 들어갈 수 없으므로 상자의 블록을 **담고 있는 문단 바로
    # 뒤**에 펼친다 (선형화 규칙). 펼친 뒤에는 원문에서 어디서 왔는지가
    # 사라지므로 출처를 블록에 적는다 — `roundtrip` 이 이 속성으로 센다.
    origin: str = ""
    # 앵커 문단의 **같은 컨테이너 안 색인**. 펼친 블록만 채운다
    anchor: str = ""
    # 앵커 문단의 상자 가운데 **몇 번째 상자**에서 왔는가 (`"0"`, `"1"`, …).
    # 펼친 블록만 채운다 (D-138). `anchor` 만으로는 한 문단에 상자가 여럿
    # 앵커됐을 때 상자 경계가 사라진다. 순서는 XML 순서다 (D-115).
    # 안쪽 상자의 블록은 바깥 상자의 번호를 받는다 — `anchor` 와 같은 접힘
    box: str = ""

    @property
    def text(self) -> str:
        """런 글자만 이어 붙인 평문. 공백을 깎지 않는다.

        **인라인 `Sdt` 안도 본다.** 실측: `sample.docx` 의 `body[3].r2c2[0]`
        은 글자가 전부 결속된 `w:sdt` 안에 있어서, 꺼내지 않으면 `.text` 가
        빈 문자열이 되고 **문서 제목이 사라진다**
        (`차세대 크루아상 모델 개발(2026년)`).
        """
        return "".join(text_of(item) for item in self.inlines)

    @property
    def anchored(self) -> bool:
        """`wp:anchor` 로 선언된 그림·차트를 담았는가.

        **선언이다 — 판정이 아니다.** `wp:anchor` 는 그 그림이 글 흐름
        **밖**에 떠 있다고 OOXML 이 적은 것이다. 여기서 유도하는 이유는
        `.text` 와 같다 — 인라인 구성에서 바로 나오므로 읽는 쪽마다 다시
        훑을 이유가 없다.

        들어낼지 말지는 Materialize 가 정한다. IR₀ 는 사실만 말한다.

        짝이 되는 "글자가 함께 있는가" 는 **두지 않는다** — `.text` 가 이미
        그 자리에 있고, 논리곱을 따로 저장하면 어긋날 수 있는 세 번째 자리가
        생긴다. Materialize 는 `anchored ∧ text ≠ ∅` 로 쓴다.
        """
        return any(isinstance(item, (Drawing, Chart)) and item.anchored
                   for item in self.inlines)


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
    origin: str = ""           # D-53 — 텍스트 상자에서 펼친 표
    anchor: str = ""
    box: str = ""              # D-138 — `Paragraph.box` 와 같은 뜻


@dataclasses.dataclass(frozen=True)
class Sdt:
    """콘텐츠 컨트롤. `xpath` 가 `docProps` 필드를 직접 가리킨다.

    실측: `sample.docx` 에서 **결속된 3개 필드는 전부 정확하고, 결속 없는
    docProps 6개는 전부 틀렸다** (생성 2020년, 인쇄 2017년, 제목이 원본 템플릿
    것). 결속 유무가 신뢰도 신호다.
    """

    alias: str = ""
    xpath: str = ""
    # `w:sdtPr/w:docPartGallery/@w:val` 원문 (F8-2). `Table of Contents` 가
    # **명세가 정한 식별자**다 — 목차 구역의 신호 하나이고, 낱말 목록이
    # 아니다. 담기만 한다 (판정은 `dla/tocs.py` 가 한다)
    gallery: str = ""
    blocks: Tuple["Block", ...] = ()


Block = Union[Paragraph, Table, Sdt]


def text_of(item: Inline) -> str:
    """인라인 하나의 평문. **`Paragraph.text` 와 offset 계산의 단일 출처다.**

    `Paragraph.page_marks` 는 `text` 기준 offset 이므로, 글자를 세는 규칙이
    두 곳에 있으면 어긋난다 (`DECISIONS.md` D-33 비용 1). 그래서 `text`
    property 와 `parse._inlines` 가 **둘 다 이 함수만** 쓴다.

    `Math`·`Drawing`·`Chart`·`Break`·`Tab`·`FootnoteRef`·`Embed` 는 글자가
    없다 — `text` 가 세지 않으므로 여기서도 `""` 다. `Embed` 의 표시는
    Emitter 가 만드는 **표기**이고 원문 글자가 아니다.
    """
    if isinstance(item, Run):
        return item.text
    if isinstance(item, Hyperlink):
        return "".join(r.text for r in item.children if isinstance(r, Run))
    if isinstance(item, Sdt):
        return "".join(block.text for block in item.blocks
                       if isinstance(block, Paragraph))
    return ""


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
    # `w:type/@val`. 선언이 없을 때의 ECMA-376 기본값이 `nextPage` 다.
    #
    # **쪽을 나누는지 가르는 값이다.** `continuous` 는 나누지 않는다 — 이
    # 구분이 없으면 `L2_complex_spec` 의 절 2 개가 쪽 나눔으로 읽힌다.
    kind: str = "nextPage"
    # 이 절이 **끝나는** block 의 번호 (`doc.body` 기준). 본문 끝
    # `sectPr` 은 어느 문단에도 붙지 않으므로 `-1` 이다.
    #
    # 자리를 담는 이유: 절마다 `pgSz`·`pgMar` 가 다를 수 있고, 쪽 높이를
    # block 에 배분하려면 절의 경계를 알아야 한다. 전에는
    # `root.iter(sectPr)` 로 평평하게 모아 **자리를 잃었다.**
    at: int = -1
    # `w:cols/@num` 과 `@space`. **본문 폭을 바꾼다** (D-34).
    #
    #     단 폭 = (pgSz.w − left − right − gutter×(columns−1)) / columns
    #
    # 줄 수가 `ceil(글자 폭 합 ÷ 단 폭)` 이므로 이 값을 잃으면 다단 구역의
    # 줄 수가 틀린다 — 실측 `L2_complex_spec` 의 `7. 용어` 절에서
    # **7 줄 → 10 줄 (+43%)**.
    #
    # 추론으로 메울 수 없다. 표·그림 폭으로 역산하면 다단 39 구역 중
    # **3 개(7.7%)** 에서만 맞는다 — 34 구역이 산문뿐이고, 표는 단 폭의
    # 상한도 하한도 아니다 (실측 `2.24×` — 표가 단을 넘쳐 흐른다).
    columns: int = 1
    gutter: int = 0


@dataclasses.dataclass(frozen=True)
class Note:
    """각주·미주·주석 하나. **`w:id` 를 지킨다** (D-62 · F-1).

    참조(`w:footnoteReference/@w:id`)와 정의(`w:footnote/@w:id`)를 짝짓는
    유일한 근거다. 전에는 `parse` 가 래퍼를 펴면서 id 를 버렸고 `emit` 이
    그 손실을 **위치**로 메웠다 — 실측으로 각주가 있는 15문서 가운데
    **5문서**에서 참조 78개가 다른 각주의 글자를 받았다.

    위치로는 복원할 수 없다. 글자 없는 래퍼(`separator` −1 ·
    `continuationSeparator` 0 · `continuationNotice` 1)의 가짓수가 문서마다
    다르고, 삭제 뒤 번호(Word 가 쓰는 `1·2·4`)는 위치에 담겨 있지 않다.
    """

    ident: str = ""
    blocks: Tuple["Block", ...] = ()


@dataclasses.dataclass(frozen=True)
class Part:
    """머리말·꼬리말·각주처럼 본문 흐름 밖의 파트.

    `kind` 는 **관계 종류**(`document.xml.rels` 의 `Type` 마지막 조각)에서
    온다. 파일 이름이 아니다 — 이름은 `header1.xml` 이 관례일 뿐이고 묶음이
    `document2.xml` 처럼 달리 쓸 수 있다. 관계가 유일하게 믿을 수 있는 선언이고,
    그 값이 `02_docs/spec/ir1_schema.md` §4 의 컨테이너 종류와 그대로 맞는다.
    """

    name: str = ""                # word/header1.xml — 묶음 안의 경로
    kind: str = ""                # header | footer | footnotes | endnotes
                                  # | comments
    # **평평한 보기.** 기존 순회(`walk.parts` · `roundtrip` · `once`)가
    # 그대로 쓴다
    blocks: Tuple[Block, ...] = ()
    # 래퍼가 있는 파트(각주·미주·주석)의 **묶음과 id** (D-62). 래퍼가 없는
    # 파트(머리말·꼬리말)에서는 비어 있다
    notes: Tuple[Note, ...] = ()


@dataclasses.dataclass(frozen=True)
class NumLevel:
    """`w:lvl` 하나의 선언. **전사다** — 해석하지 않는다 (S-1).

    번호 글자를 만드는 일은 패스가 한다. 그런데 패스는 IR₀ 만 받으므로
    (`pipeline.run`), 재료인 `numbering.xml` 이 여기 있어야 한다.
    **담기만 하고 계산하지 않는다** — reader 정책은 그 뜻이다.
    """

    ilvl: int = 0
    start: Optional[int] = None   # w:start 또는 w:startOverride 의 실효값
    # `w:startOverride` 선언 자체. `None` = 선언이 없었다. `start` 와 값이
    # 같아도 뜻이 다르다 — 읽는 자리는 `dla/numbers.py` 하나이고 선언이
    # **있는지**만 묻는다(값은 `start` 가 든다). 있으면 그 실례를 처음 쓰는
    # 문단에서 공유 카운터를 다시 시작시킨다 (D-105 · F-58)
    start_override: Optional[int] = None   # w:startOverride
    fmt: str = ""                 # w:numFmt
    text: str = ""                # w:lvlText
    restart: Optional[int] = None  # w:lvlRestart
    legal: bool = False           # w:isLgl
    suffix: str = "tab"           # w:suff
    style: str = ""               # w:pStyle
    # `w:lvl/w:pPr/w:ind` (D-157). 들여쓰기 넷만 채운다 — 간격은 비어 있다.
    # `w:lvlOverride/w:lvl` 이 있으면 그 정의가 수준을 **통째로** 대신하므로
    # 들여쓰기도 그쪽 것이다 (ECMA-376 Part 1 `w:lvlOverride`)
    ind: ParaFormat = ParaFormat()


@dataclasses.dataclass(frozen=True)
class NumDef:
    """`w:num` 하나 — `numId` 가 가리키는 실효 수준들 (S-1)."""

    num_id: str = ""
    abstract: str = ""            # w:abstractNumId. 목록 사이의 이어짐 판정용
    levels: Tuple[NumLevel, ...] = ()


@dataclasses.dataclass(frozen=True)
class TableStyle:
    """표 스타일의 **테두리 선언**. 사슬은 걷지 않고 선언만 담는다 (D-90).

    `blayer.Layer` 가 측정 도구에서만 하던 층 합성을 제품으로 옮기기
    위한 전사다 (사용자 결정 2026-12-04). 그 층은 넷이고 **뒤가 앞을
    덮는다** — 표 스타일 전체 → 조건부(`tblLook` 이 켠 것) → 표 → 칸.
    앞의 둘이 여기 있고 뒤의 둘은 이미 `Table.props`·`Cell.props` 에 있다.

    **합성은 패스가 한다.** 여기서 `basedOn` 을 걷지 않는 이유는 reader
    가 정책 판단을 하지 않기 때문이다 — 사슬을 걷는 순서와 덮는 규칙이
    곧 정책이다 (AGENTS §4).

    `cond` 의 종류 순서는 **ECMA-376** 이 정한 우선이고 그 목록은 패스가
    가진다. 여기서는 선언된 것을 **문서 순서로** 담는다.
    """

    ident: str = ""
    based: str = ""
    # `w:tblPr/w:tblBorders` 하나. 키는 `Table.props` 와 같은 꼴이다
    props: Props = dataclasses.field(default_factory=dict)
    # `(w:tblStylePr/@w:type, 그 안의 props)`. 문서 순서다
    cond: Tuple[Tuple[str, Props], ...] = ()
    # **기본 표 스타일**인가 — `w:type="table"` 이고 `w:default` 가 켜진 첫
    # 스타일이다 (D-157). 표 스타일이 없는 표의 칸 문단 · 칸 여백이 이 사슬을
    # 쓴다. `props` 는 테두리 밖의 선언(`pPr/spacing` · `tblPr/tblCellMar`)도
    # 담고 있다 — `_props` 가 묶음 전부를 거둔다
    default: bool = False


@dataclasses.dataclass(frozen=True)
class Document:
    body: Tuple[Block, ...] = ()
    sections: Tuple[Section, ...] = ()
    parts: Tuple[Part, ...] = ()
    # 뒤에 문단이 없어 어느 문단에도 붙지 못한 책갈피 (F8-1). 문서 끝이나
    # 파트 끝의 `w:bookmarkEnd` 가 여기 온다 — 버리면 수가 맞지 않는다
    bookmarks: Tuple[BookMark, ...] = ()
    props: Props = dataclasses.field(default_factory=dict)  # docProps 3종
    source: str = ""
    # `styles.xml` 의 `w:docDefaults` 가 선언한 글자 크기 (half-point).
    # **마지막 수단이다.** 런 직접 → 런 rStyle → 문단 pStyle 이 전부 침묵할 때만
    # 쓴다. 실측: 이 값을 `StyleRef` 마다 주입하면 선언이 없는 `rStyle` 이
    # 문단의 `Heading` 스타일을 가려 `size_tiers` 가 비게 된다. 반대로 빼면
    # `L1_spec02` 의 `body_size` 가 캡션 크기 18 로 잡힌다 — 본문 문단이 아무
    # 선언도 않기 때문이다.
    default_size: Optional[int] = None
    # `numbering.xml` 의 전사 (S-1). 패스가 번호 글자를 만드는 재료다
    numbering_defs: Tuple[NumDef, ...] = ()
    # 표 스타일의 테두리 선언 (D-90). `styleId` 순이 아니라 **선언 순서**다
    table_styles: Tuple[TableStyle, ...] = ()
    # `w:docDefaults/w:pPrDefault/w:pPr` 의 간격 · 들여쓰기 (D-157). 모든 사슬의
    # 뿌리다 — 문단 · 표 스타일이 침묵할 때 쓴다. `default_size` 와 같이
    # `StyleRef` 마다 주입하지 않는다
    para_defaults: ParaFormat = ParaFormat()
