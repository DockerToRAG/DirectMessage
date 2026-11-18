# 03. 중간 표현(IR) — `model.py`

> **기록 문서 — 다시 쓰기 전 엔진을 적은 것이다.**
>
> 이 문서는 `reader → 패스 1…15 → writer` 구조와 `04_tests/` · `06_mutate/` ·
> `05_run_tests.sh` 를 전제로 쓰였다. **그 구조와 그 파일들은 지금 없다.**
> 현재 구조는 `IR₀ → DLA → IR₁ → Materialize → Emitter` 이고
> 검사는 `04_check/` 16 종이다.
>
> 지우지 않는 이유: 왜 그 구조를 버렸는지가 여기 적혀 있다. 지금 상태를 알고
> 싶으면 `02_docs/spec/` 과 `02_docs/DECISIONS.md` 를 본다.

> **한 줄**: 리더가 만들고, 패스가 바꾸고, 작성기가 읽는 **공용어**. 순수
> 자료구조이고 파일을 읽지도 정책을 판단하지도 않는다.

| | |
|---|---|
| 행 수 | 233 |
| 타입 수 | 8 (`Length` `Run` `Image` `Paragraph` `Cell` `Table` `Meta` `Document`) |

---

## 1. 왜 중간 표현을 두나

변환기를 "XML 읽어서 마크다운 찍기"로 쓰면 한 함수 안에서 읽기와 판단과 출력이
섞인다. 그러면 세 가지가 불가능해진다.

1. **문서 전체를 본 뒤 결정하기.** 헤딩 깊이는 `min(전체 수준) - 1` 로 정한다.
   흘려 쓰면서는 계산할 수 없다.
2. **정책을 하나씩 켜고 끄기.** 점수가 어느 패스에서 올랐는지 분리할 수 없다.
3. **멱등성 검증.** 아래 2절.

---

## 2. 전부 불변(frozen), 자식은 튜플

```python
@dataclasses.dataclass(frozen=True)
class Paragraph:
    inlines: Tuple[Inline, ...] = ()
```

이 두 가지 덕분에 dataclass 가 **깊은 구조 비교를 공짜로** 준다. 그래서 정규화
멱등성 검증이 한 줄이다.

```python
assert normalize.apply(normalize.apply(doc)) == normalize.apply(doc)
```

이게 실제로 결함을 잡았다. 블록 14종을 길이 2~4 로 전수 조합한 **41,356개**
입력에서 멱등성 위반 **232건**이 나왔고, 세 가지 원인이 드러났다.

| 원인 | 고친 방법 |
|---|---|
| 두 패스가 **함께** 비우는 문단 | 빈 문단 제거를 `PASSES` 끝에서 한 번 더 |
| 인접성 의존 패스의 위치 | 캡션 패스를 빈 문단 재실행 **뒤**로 |
| 캡션을 하나씩 보는 판정 | **연속 캡션 구간** 단위로 판정 |

수정 후 위반 0건.

불변이라 패스는 `dataclasses.replace()` 로 새 객체를 만든다. 원본을 건드리지
않으므로 패스를 섞어도 서로 간섭하지 않는다.

---

## 3. 핵심 — 증거(E)와 판정(V)

필드마다 **누가 쓰는가**가 정해져 있다.

| 종류 | 누가 쓰나 | 뜻 | 예 |
|---|---|---|---|
| **E** (Evidence) | 리더 | 원본에서 **추출**한 사실 | `style`, `style_name`, `outline_level`, `colspan`, `merged`, `omml`, `indent`, `borderless`, `floating` |
| **V** (Verdict) | 패스 | 증거로 **내린 판정** | `level`, `quote`, `caption`, `alt`, `src`, `layout` |
| **T** (Transcription) | 리더 | 그대로 옮긴 내용 | `text`, `bold`, `italic`, `mono`, `link` |

### 왜 나누나

`Paragraph` 를 보자.

```python
style: str = ""            # E — styleId
style_name: str = ""       # E — 스타일의 w:name
outline_level: int = -1    # E — w:outlineLvl. -1=없음, 0~8=헤딩, 9=본문 명시
level: int = 0             # V — 헤딩 수준. 패스 0 이 채운다
```

증거 셋이 나란히 있고 판정이 따로 있다. 이렇게 두는 이유는 **어느 증거도 혼자서는
충분하지 않기** 때문이다. 세 픽스처가 각각 다른 자리에 구조를 적는다.

| 픽스처 | `outlineLvl` | 문단 styleId | 결정적 단서 |
|---|---|---|---|
| L1_naive_spec | **0개** | `Title`, `Heading1`~`3` | `w:name` |
| L1_spec02 | styles 4 + 본문 1 | `1`, `2`, `3`, `SubHead` | `outlineLvl` |
| L2_complex_spec | styles 4 + 본문 1 | `10`, `11`, `12`, `13` | `outlineLvl` |

`L2_complex` 의 styleId 는 `10`, `11` 이다. ID 만으로는 아무 뜻이 없고, `w:name`
을 조회해야 `'heading 1'` 이 나온다. `L1_spec02` 의 `SubHead` 는 이름으로는 못
맞추고 `outlineLvl=2` 로만 알 수 있다.

증거를 다 담아 두면 **판정이 틀렸을 때 근거를 되짚을 수 있다.** 섞으면 못 한다.

### 표에도 같은 분리가 있다

```python
borderless: bool = False   # E — tblBorders 가 전부 none. 리더가 세 근거를 합성
layout: str = ""           # V — ""|"grid"|"keyvalue". 패스 17 이 채운다
```

`borderless` 하나로는 부족하다는 것이 측정으로 드러났다. 테두리만 보면 **테두리 없는
데이터 표가 해체된다** — AGENTS.md §4 가 기록한 사고다. 그래서 패스 17 이 격자를
렌더링해 배치 증거를 함께 보고 판정을 내린다.

반대 방향도 실재한다. 테두리를 관문에서 빼면 **전폭 제목 행·전폭 소계 행·셀 안의
사진**을 가진 테두리 데이터 표가 해체된다 (적대적 입력 3종으로 확인). 두 오류의
우선은 AGENTS.md §4 가 정한다 — "표가 사라지는 것보다 나쁘다. 의미가 뒤섞인다."

`Image.floating` 도 같은 꼴이다. `wp:anchor`(떠 있음)와 `wp:inline`(글 흐름 안)을
문서가 구별해 **선언**하고, 그것을 어디에 놓을지는 패스 16 이 정한다.

### 수명 — 소비하고 비운다

일부 증거는 패스가 **소비하고 기본값으로 되돌린다.**

| 필드 | 쓰는 패스 | 되돌린 뒤 |
|---|---|---|
| `Cell.colspan`, `Cell.merged` | 패스 12 (병합 펼치기) | `1`, `False` |
| `Run.omml` | 패스 13 (수식 번역) | `""` |

**되돌리지 않으면 멱등성이 깨진다.** 같은 사실이 IR 에 두 번 있게 되어, 다시
적용하면 또 펼쳐지거나 울타리가 또 붙는다.

> `bold`/`italic` 만 두 주인을 가진다. 리더가 원본 서식으로 쓰고(T), 패스 5·10 이
> 정책으로 덮는다(V). 유일한 예외다.

---

## 4. 구조 — 트리가 아니라 평평한 목록 + 수준 표시

```
Document
 ├─ meta: Meta
 └─ blocks: Tuple[Block, ...]        ← 평평하다
         Block = Paragraph | Table
```

헤딩이 하위 문단을 **품지 않는다.** `# 1. 개요` 와 그 아래 본문이 형제다. 깊이는
`Paragraph.level` 숫자로만 표시한다.

재귀는 **한 군데뿐**이다.

```
Block → Table → rows → Cell → blocks → Block
```

### 왜 트리로 만들지 않았나

마크다운 자체가 평평하다. `##` 는 컨테이너가 아니라 줄 앞의 표시다. 트리로 담으면
작성기가 다시 평평하게 펴야 하고, 그 과정에서 "어디까지가 이 절인가"라는 판단이
**작성기에 생긴다** — 작성기는 구조를 바꾸면 안 되는데.

또 OOXML 자체가 평평하다. `w:body` 의 자식은 `w:p` 와 `w:tbl` 의 나열이고 중첩이
없다. 리더가 트리로 만들려면 **구조를 추론**해야 하는데, 그건 정책이다.

### 헤딩·목록·인용을 별도 타입으로 쪼개지 않는 이유

둘이다.

1. 쪼개려면 리더가 "이것은 헤딩이다"라고 **판단**해야 한다. 그것은 정책이다.
2. OOXML 에서 한 문단이 **헤딩이면서 번호 목록**일 수 있다. 배타적 분류가 성립하지
   않는다.

---

## 5. BNF 로 쓰면

```bnf
Document   ::= Meta Block*
Block      ::= Paragraph | Table

Paragraph  ::= Inline*  Evidence  Verdict
Evidence   ::= style:Str  style_name:Str  outline_level:Int  indent:Length
               list_id:Int  ordered:Bool  align:Str
Verdict    ::= level:Int  quote:Bool  caption:("" | "table" | "figure")

Inline     ::= Run | Image
Run        ::= text:Str  bold:Bool  italic:Bool  mono:Bool  link:Str
               break_page:Bool  omml:Str
Image      ::= rid:Str  width:Length  height:Length  alt:Str  src:Str
               floating:Bool                          ← 증거 (wp:anchor)

Table      ::= Row*  Evidence  Verdict
Evidence   ::= borderless:Bool                         ← 리더가 합성한 실효 테두리
Verdict    ::= layout:("" | "grid" | "keyvalue")       ← 패스 17 이 채운다
Row        ::= Cell+
Cell       ::= Block*  colspan:Int  merged:Bool        ← 둘 다 증거

Meta       ::= source_file:Str  doc_title:Str  doc_id:Str
               revision:Str  issued:Str  classification:Str
Length     ::= emu:Int
```

---

## 6. `Length` — 길이를 값 타입으로

OOXML 은 길이를 **자리마다 다른 단위로** 적는다.

| 자리 | 단위 |
|---|---|
| 이미지 크기 (`wp:extent`) | EMU |
| 들여쓰기 (`w:ind`) | twip (1/20 pt) |
| VML (`style="width:20px"`) | CSS 접미사 문자열 |

리더가 환산해서 저장하면 **반올림 손실**이 생긴다. 그래서 원본 단위로 받아
EMU(English Metric Unit, 워드 내부 길이 단위)로 보관하고, 환산은 읽는 쪽에서 한다.

```python
EMU_PER_INCH = 914400
EMU_PER_PT   = 12700     # 914400 / 72
EMU_PER_TWIP = 635       # 914400 / 1440
EMU_PER_PX   = 9525      # 914400 / 96 (화면 96dpi)
```

**EMU 를 정규 단위로 쓰는 이유**: 대상 단위가 전부 **정수 EMU 로 정확히 나뉜다.**
환산에 손실이 없다.

```python
Length.from_twip(504).emu == 320040
Length.from_twip(504).twip == 504.0      # 왕복해도 같다
```

모르는 접미사는 **거부한다.**

```python
Length.from_universal("10furlong")   # ValueError
```

0 으로 넘기면 조용히 틀린 길이가 되어, 장식 이미지 판정(40px 미만) 같은 곳에서
잘못된 결론이 난다.

**상대 길이는 담지 않는다.** `w:tblW w:type="pct"` 는 EMU 로 표현할 수 없는 다른
종류다. `from_pct` 가 존재하지 않는 것이 의도다.

---

## 7. 작은 결정들

### `Cell.rowspan` 을 두지 않는다

연속한 `merged` 셀을 세면 나온다. 같은 사실을 두 곳에 적으면 두 값이 어긋났을 때
어느 쪽이 맞는지 알 수 없다.

### `Run.merge_key` 에 `link` 가 들어간다

```python
return (self.bold, self.italic, self.mono, self.link)
```

작성기가 인접 런을 합칠 때 쓰는 키다. `link` 를 빠뜨리면 **링크 런이 앞뒤 평문에
흡수되어 하이퍼링크가 사라진다.**

`omml` 은 키에 없다. 작성기가 도는 시점에는 패스 13 이 이미 전부 비웠으므로 항상
같은 값이다.

### `Meta` 의 선언 순서 = 출력 순서

```python
class Meta:
    source_file: str = ""
    doc_title: str = ""
    doc_id: str = ""
    revision: str = ""
    issued: str = ""
    classification: str = ""
```

작성기가 `dataclasses.fields()` 를 순회하므로 선언 순서가 그대로 frontmatter
순서다. 정렬하지 않는다 — 결정적이어야 한다.

### 유도 속성은 **순수 함수인 것만**

```python
@property
def text(self) -> str:
    return "".join(r.text for r in self.inlines if isinstance(r, Run))
```

공백을 깎지 않는다. 임계값이나 문서 관례가 끼는 판정(장식 이미지 크기, 빈 문단
정의)은 전부 패스 소관이다.

---

## 8. 설계상의 약점 하나

`Run.omml` 은 **곱 타입 안에 합 타입을 인코딩**한 것이다. `Run(text="x",
omml="<m:oMath>…")` 같은 무효 상태가 표현 가능해진다.

새 `Inline` 생성자(`Math`)를 만드는 대안도 있었지만, 그러면
`isinstance(…, model.Run)` 을 쓰는 6곳을 전부 감사해야 했다. `Run.omml` 은 0곳이다.

대신 **불변식을 테스트로 고정**한다.

```
∀ run ∈ runs(normalize.apply(doc)) :  run.omml == ""
```

이 불변식은 멱등성 전수 조사에도 들어가 있다.
