# IR₀ 가 하는 일 — 전수 목록

`03_src/word2md/` 의 `parse.py` · `ir0.py` · `styles.py` · `numbering.py` 가
실제로 수행하는 작업 전부다. 모든 숫자는 실측이고 재현 명령을 §10 에 적었다.

**IR₀ 의 일은 전사(轉寫) 하나다.** 판정하지 않는다. 라벨은 DLA(`dla/`), 구조
변경은 정규화 층, 문자열 생성은 Emitter 소관이고 둘 다 아직 없다.

---

## 1. 읽는 파일

| 파일 | 읽는 모듈 | 무엇을 |
|---|---|---|
| `word/document.xml` | `parse.py` | 본문 블록 전부 |
| `word/styles.xml` | `styles.py` | `w:name` · `outlineLvl` · `keepNext` |
| `word/numbering.xml` | `numbering.py` | `numFmt` · `lvlText` · `start` |
| `word/header*.xml` `footer*.xml` | `parse.py` | `Part` 로 담는다 |
| `word/footnotes.xml` `endnotes.xml` | `parse.py` | `Part` 로 담는다 |
| `docProps/core.xml` `app.xml` `custom.xml` | `parse.py` | `Document.props` |
| `word/_rels/*.rels` 와 모든 파트의 `_rels` | `rels.py` | `rId` → 경로 또는 URL |
| `word/charts/chart*.xml` | `charts.py` | 종류 · 제목 · 축 · 계열 · 캐시 |

**안 읽는 파일**: `word/media/*`(바이트), `word/embeddings/*.xlsx`,
`word/theme/*`, `word/settings.xml`, `word/glossary/*`.

`embeddings/*.xlsx` 는 차트의 원본 통합문서다. **캐시에 데이터가 전부 있어서**
읽지 않는다 — 27개 차트에서 `strCache` 100개 · `numCache` 62개가 채워져 있고
제목·축 제목·계열명·범주·값이 모두 들어 있다. 열려면 또 하나의 패키지 파서가
필요하다.

`media` 바이트를 안 담는 것은 의도다. IR₀ 은 **경로만** 담고 Emitter 가 zip
에서 직접 꺼낸다 — `Document` 가 무거워지는 것을 막고, 이미지 복사는 출력
정책(파일명·중복 처리)과 묶여 있어 IR₀ 의 일이 아니다.

`.docx` 와 **풀어놓은 디렉터리**를 둘 다 받는다. 같은 문서면 출력이 같다.

---

## 2. 노드로 만드는 것

파트 루트가 셋이라 한 겹을 벗기는 규칙이 다르다. `header1.xml` · `footer1.xml`
은 루트 직속이 `w:p` 지만 `footnotes.xml` · `endnotes.xml` 은 **`w:footnote`
래퍼가 한 겹 더** 있다.

| OOXML | IR₀ | 담는 것 |
|---|---|---|
| `w:body` | `Document.body` | `Tuple[Block]` |
| `w:p` | `Paragraph` | `inlines` · `style` · `outline` · `numbering` · `props` |
| `w:r` | `Run` | `text` · `style` · `props` |
| `w:tbl` | `Table` | `rows` · `grid` · `style` · `props` |
| `w:tr` | `Row` | `cells` · `binding` · `props` |
| `w:tc` | `Cell` | `blocks` · `grid_span` · `v_merge` · `binding` · `props` |
| `w:tblGrid/w:gridCol` | `Table.grid` | `Tuple[Length]` (twip) |
| `w:sdt` | `Sdt` | `alias` · `xpath` · `blocks` |
| `w:drawing` · `w:pict` | `Drawing` | `rid` · **`target`** · `width` · `height` · `anchored` · `name` |
| `m:oMath` · `m:oMathPara` | `Math` | `xml` · `display` |
| `c:chart` (in `w:drawing`) | `Chart` | `rid` · `part` · `kinds` · `title` · `axes` · `series` · 프레임 |
| `c:ser` | `Series` | `name` · `cat` · `val` · `x` · `y` · `size` |
| `c:strCache` · `c:numCache` · `c:multiLvlStrCache` | `Cache` | `count` · `format` · `levels` |
| `c:catAx` · `c:valAx` · `c:dateAx` · `c:serAx` | `Axis` | `pos` · `kind` · `title` |
| `c:pt` | `Point` | `idx` · `value` |
| `w:hyperlink` | `Hyperlink` | `rid` · `anchor` · **`url`** · `children` |
| `w:br` | `Break` | `kind` |
| `w:tab` | `Tab` | — |
| `w:footnoteReference` | `FootnoteRef` | `ident` |
| `w:sectPr` | `Section` | `page` · `margins` · `header_refs` · `footer_refs` |

`Row` 를 튜플이 아니라 **노드로 둔 이유**: 실측상 `trHeight` 12 건 ·
`tblHeader` 14 건 · `jc` 5 건과 행을 감싼 `w:sdt` 의 결속이 그대로 사라졌다.

### 전사에서 조심한 세 자리

전부 실측으로 겪은 손실이다.

1. **`mc:AlternateContent`** 는 같은 그림을 `Choice`(DrawingML)와
   `Fallback`(VML) **두 벌**로 싼다. 둘 다 취하면 이미지가 두 배로 센다.
   그래서 앞의 것만 취한다.
2. **`w:sdt` 는 세 자리에 온다** — 블록, 행·셀, 런. 셋을 다 꺼내야 하고, 행과
   셀을 감싼 경우 **결속을 그 행·셀에 붙여야** 한다 (`sample` 의 `주제`).
3. **인라인 `w:sdt`** 는 `Inline` 에 선언돼 있어야 하고 `Paragraph.text` 가 그
   안을 봐야 한다. 안 보면 `sample` 의 **문서 제목이 사라진다** (§7).
4. **차트는 `w:drawing` 안에 있지만 `a:blip` 이 아니라 `c:chart/@r:id` 를 쓴다.**
   `blip` 만 찾으면 차트가 **rid 없는 빈 `Drawing`** 이 되고 이름과 크기만 남는다
   — 실측 27개가 그렇게 사라졌다 (§5.5).
5. **`Point.idx` 를 생략할 수 없다.** 차트 값에 결측이 있다 — `05/chart8` 은
   `ptCount=7` 인데 값 `idx` 가 `0,1,2,3,5` 다. 위치로 짝지으면 금요일 자리에
   토요일 값이 들어간다.

---

## 3. `props` 로 담는 것

`pPr` · `rPr` · `tblPr` · `trPr` · `tcPr` 안의 선언을 **해석하지 않고** 전부
거둔다. 키는 `"pPr/spacing"` 꼴이고, `pPr` 안의 `rPr`(문단 표식 서식)은
`"pPr/rPr/sz"` 로 한 겹 더 적는다.

다섯 문서에서 **속성 키 57 종 (본문 · 파트 · 섹션 전체)**이 나온다. 전부 1급 필드로 만들면 설계가
비대해지고 버리면 증거가 사라지므로

- `props` 가 **57 종 전부** 담는다 (손실 0)
- 1급 필드는 **소비하는 단계가 확정된 것만** 둔다
- **승격 규칙**: 쓰는 단계가 생길 때 올린다. 미리 올리지 않는다

### `Prop` 은 재귀 구조다

```
Prop ├ attrs:    Tuple[(이름, 값)]      정렬됨 (결정성)
     └ children: Tuple[(이름, Prop)]    문서 순서 (w:tabs 는 순서가 뜻)
```

전에는 `xml: str` 에 `ET.tostring` 결과를 담았다. 측정 결과 **읽는 코드 0 곳 ·
무게 `attrs` 의 4.5~5.3 배 · 그중 namespace 반복이 57~79 %** 였다. 그런데
자식을 실제로 가진 키가 7 종 있어 버릴 수도 없었다:

```
tcPr/tcMar       88    tcPr/tcBorders   33    tblPr/tblBorders 12
pPr/numPr        53    pPr/sectPr        2    pPr/tabs          2
tblPr/tblCellMar  1
```

`numPr` 은 이미 `NumRef` 로 파싱되므로, 실질적으로 유일한 보관 수단이던 것은
**테두리·여백 계열 136 건**이고 그것이 AGENTS.md §4 가 레이아웃 표 판별의 주
근거로 지목한 **실효 테두리**다. 이제 재파싱 없이 읽힌다:

```
tblPr/tblBorders
   top      color=000000 space=0 sz=4 val=single
   insideH  color=000000 space=0 sz=4 val=single
```

---

## 4. `styles.xml` 조회

**조회만 한다.** `heading 2` 라는 이름을 돌려줄 뿐 그것이 헤딩인지는 DLA 가
정한다. 건지는 것은 셋이다.

| | 쓰임 |
|---|---|
| `w:name` | 역할 판정의 주 근거. 대체 불가 |
| `outlineLvl` | 비표준 이름의 유일한 근거 (`L1_spec02` 의 `세부항목`) |
| `keepNext` | 캡션·헤딩 보조 단서. 실측 12 건 전부 스타일에만 있다 |

**`styleId` 를 분기 조건으로 쓰면 안 된다.** 같은 `w:name 'heading 1'` 이
`'1'` · `'10'` · `'Heading1'` 세 ID 로 흩어지고, 반대 방향 충돌은 0 건이다.

`basedOn` 체인은 **다섯 중 넷에서 한 칸 만에 끊긴다.** 끊긴 사실을 `broken`
으로 남긴다 — 기존 엔진 3 종이 구조 점수 0 점을 받은 자리다.

**`sz` 는 넷째로 합성한다.** 소비자가 생겼기 때문이다 — `dla/stats.py` 의
`size_tiers` 가 다섯 문서 전부 빈 튜플이었고 원인이 이 합성의 부재였다.
`b`·`i`·`color`·`spacing` 은 여전히 합성하지 않는다 (승격 규칙).

제목 스타일이 `sz` 를 **직접** 선언하므로 체인이 끊겨도 풀린다:

```
L1_naive    Title 40 · Heading1 30 · Heading2 25 · Heading3 22   (outline 전부 None, broken 전부 True)
sample      heading1 28 · heading2 24 · heading3 20
```

`docDefaults` 는 `Document.default_size` 로 한 번만 담고 **마지막 수단으로만**
쓴다. 우선순위를 틀리면 정반대가 된다 — §7 참조.

---

## 5. `numbering.xml` 조회

**번호 글자가 본문에 없다.** 목록 문단 전부 `w:t` 에 번호가 없고 워드가 이
파일을 보고 그려낸다. 안 읽으면 `- 항목` 과 `1. 항목` 을 구별할 방법이 없다.

```
w:num/@numId → w:num/w:abstractNumId → w:abstractNum/w:lvl[ilvl]
```

`w:numStyleLink` · `w:styleLink`(세 번째 겹)는 **다섯 문서 전부 0 건**이라
따라가지 않는다. `w:lvlOverride` 는 `L1_naive_spec` 에 5 건이고 전부
`startOverride` 뿐이지만 `w:lvl` 전체 교체도 받는다.

### 쓸 수 있는 정보는 1 비트다

선언은 풍부한데 Markdown 이 받아주는 구별이 적다.

```
선언 ganada  '%1.'   →  정답지 `1. 제품명 및 형식`      ← 가. 가 아니다
선언 decimal '[%1]'  →  정답지 `1. ECSS-Q-ST-60C …`    ← [1] 이 아니다
선언 decimal '%1)'   →  sample (정답지 없음)
```

순서 목록 문법이 하나뿐이라 전부 `1.` 로 붕괴한다. **남는 것은 불릿인가
순서인가 1 비트**이고, 그 정확도는 **47/47 · 틀림 0 · 조회실패 0** 이다.

나머지 선언은 참조용으로 남긴다. `ganada` 를 쓰는 출력을 정하게 되면 그때
꺼내 쓴다.

---

## 5.5 `charts/chart*.xml` 조회

**조회만 한다.** 차트를 표로 낼지 이미지로 낼지는 뒤 단계가 정한다.

> **정정.** 이 문서는 전에 "`features.md` 가 차트 + 데이터 시트 동시 추출 로
> 정해 두었다" 고 적었다. **오독이다.** 그 줄은 난이도 표의 한 행이고
> 머리글이 `| Layer 2 (심화) | Layer 3 (도전) |` 이다 — 왼쪽
> `네이티브 Word 차트 객체 (OOXML chart part)` 가 L2 항목, 오른쪽
> `차트 + 데이터 시트 동시 추출` 이 L3 항목이다. **무엇을 출력하라는 지시가
> 아니다.**
>
> 게다가 `04_layer_plan.md:27` 은 차트를 L3 에 평평하게 두어 그 L2 배치와
> 어긋나고, `01_requirements.md:37` 은 네이티브 차트를 범위 밖으로 둔다.
> **세 문서가 서로 다르게 말한다** — 맞추는 것은 사람의 결정이다 (§5).
>
> 그래도 전사는 한다. 무손실 전사는 레이어와 무관하고, 담지 않으면 어느 결정을
> 내리든 데이터가 이미 없다.

실측 `00_test/Chart/` 다섯 문서: 차트 27개 · 계열 54개 · 캐시 점 893개.
종류 9가지 — `barChart` 12 · `lineChart` 4 · `pieChart` 4 · `areaChart` 2 ·
`doughnutChart`·`scatterChart`·`radarChart`·`bubbleChart`·`bar3DChart` 각 1.

### 측정이 설계를 세 번 고쳤다

**① 축을 종류가 아니라 위치로 담는다.** `scatterChart`·`bubbleChart` 는 축이
**모두 `valAx`** 이고 `c:axPos` 로만 갈린다:

```
03/chart3   valAx pos=b '금형 온도(℃)'      ← 가로
            valAx pos=l '수축률(%)'          ← 세로
```

`cat_title`·`val_title` 두 자리로는 적을 수 없다. `pieChart`·`doughnutChart` 는
축이 **0개**다.

**② 데이터 모양이 두 가지다.** 범주/값(`c:cat`·`c:val`)과 좌표
(`c:xVal`·`c:yVal`·`c:bubbleSize`). `scatter`·`bubble` 은 `cat`·`val` 이 비고,
`bubble` 은 계열마다 점 수가 다르다 (3·2·3).

**③ `Cache.levels` — 다수준 범주.** `04/chart4` 가 `multiLvlStrCache` 를 쓴다:

```
ptCount=8
lvl[0]  A라인 B라인 C라인 P1 P2 M1 M2 M3
lvl[1]  idx0 천안공장 · idx3 아산공장 · idx5 평택공장
```

**상위 수준의 `idx` 가 묶음의 시작을 표시한다** — 천안은 0~2, 아산은 3~4,
평택은 5~7 이다. 한 수준만 담았더니 33점을 잃었고 왕복 검사가 잡았다.

범주의 캐시는 **글자일 수도 숫자일 수도** 있다 (`strCache` / `numCache`).
한쪽만 보면 숫자 범주를 가진 차트에서 범주가 사라진다.

---

## 6. 커버리지

본문 파트(`document.xml` · `header*` · `footer*` · `footnotes` · `endnotes`)의
`w:*` 태그 기준.

| | 종류 |
|---|---|
| 보존 (노드 또는 `props`) | **89 종 (86 %)** |
| 의도적 무시 | 2 종 — `proofErr` 86 건 · `lastRenderedPageBreak` 2 건 |
| 미처리 | **13 종** |

미처리 전부:

| 태그 | 건수 | 뜻 | 소관 |
|---|---:|---|---|
| `fldChar` · `instrText` | 12 · 4 | 필드 코드. 실측 **전부 `PAGE`·`NUMPAGES` 이고 전부 `footer1.xml`** | 불필요 — `features.md` F29 |
| `separator` · `continuationSeparator` | 5 · 5 | 각주 구분선 | 꾸밈. 버려도 된다 |
| `footnoteRef` · `endnoteRef` | 4 · 2 | 각주 본문 안의 번호 자리 | Layer 2 |
| `tag` · `placeholder` · `docPart` · `text` | 3 · 3 · 3 · 3 | `w:sdt` 내부 선언 | 결속(`dataBinding`)만 쓰므로 불필요 |
| `docGrid` · `pgNumType` · `titlePg` | 2 · 1 · 1 | 섹션 세부 | Layer 3 |

### 필드 코드는 결정할 것이 없다

처음에는 이것을 "명세가 필요한 자리" 로 봤는데 측정하니 아니었다.

```
L1_naive_spec   footer1.xml   PAGE · NUMPAGES
L1_spec02       footer1.xml   PAGE
L2_complex_spec footer1.xml   PAGE
L2_math_spec    (없음)        sample   (없음)
```

**16 건 전부 `PAGE`·`NUMPAGES` 이고 전부 꼬리말에 있다. `document.xml` 에는
0 건이다.** 그리고 `00_test/L1_naive_spec.features.md` 가 이미 정해 두었다:

    | 꼬리말 + PAGE/NUMPAGES 필드 | 전 쪽 | 제거 | 중 |      (F29)
    | 페이지 번호 | 제거 (`- 3 / 5 -   Rev. 1.2`) |

제거 대상이므로 코드를 읽을 이유가 없다.

**필드의 값은 이미 들어온다.** `separate`~`end` 사이의 `w:t` 가 캐시된 결과이고
파서가 그것을 `Run` 으로 읽는다. 실측:

    L1_spec02   꼬리말 `.text` = '- 1 -'            ← `1` 이 PAGE 의 캐시
    L1_naive    꼬리말 `.text` = '-  /  -     Rev. 1.2'   ← 캐시가 비어 있다

들어오지 않는 것은 **코드**(`PAGE` 라는 글자)뿐이다.

**일반적인 경우의 주의**: `REF`·`SEQ`·`TOC`·`HYPERLINK` 필드는 본문에서 내용을
담을 수 있다. 이 코퍼스에는 **0 건**이다. 만나면 AGENTS.md §5 에 따라 보고한다
— 새 명세가 아니라 기존 규칙이다.

---

## 7. 접근자와 그 함정

```
Paragraph.text    런 글자를 이어 붙인 평문. 공백을 깎지 않는다
Prop.val          w:val 하나만 쓰는 흔한 경우의 지름길
Prop.get(name)    속성 하나
Prop.child(name)  자식 하나. 같은 이름이 여럿이면 첫 번째
StyleRef.key      이름을 소문자로 모으고 공백을 없앤 것 — 분기 조건용
StyleRef.size     스타일이 선언한 글자 크기. None 이면 선언 없음
Length.to(unit)   emu / twip / pt / px / eighth_pt 환산
NumRef.fmt        numbering.xml 조회 결과. 빈 문자열이면 조회 실패
Drawing.target    rels 조회 결과. 빈 문자열이면 조회 실패 또는 rid 없음
Hyperlink.url     rels 조회 결과. **글자에서 복원할 수 없다**
```

### 글자 크기의 우선순위 — 틀리면 정반대가 된다

```
런 직접 rPr/sz  →  런 rStyle  →  문단 pStyle  →  Document.default_size
```

실측으로 양쪽 실패를 다 겪었다.

| 틀린 방식 | 결과 |
|---|---|
| `docDefaults` 를 `StyleRef` 마다 주입 | 선언 없는 `rStyle` 이 20 을 받아 문단의 `Heading`(30) 을 **가린다** → `size_tiers` 전부 빔 |
| `docDefaults` 를 아예 안 씀 | `L1_spec02` 의 `body_size` 가 **캡션 크기 18** 로 잡힌다 — 본문 문단이 아무 선언도 않아 가중치에 안 들어가고, 선언이 있는 제목·캡션만 집계된다 |

그래서 `Document.default_size` 로 한 번만 담고 `dla/stats.py` 에서 **마지막
수단으로만** 쓴다.

`Paragraph.text` 는 **인라인 `Sdt` 안도 본다.** 안 보던 때 실측:

```
body[3].r2c2[0]   .text = ''           ← 비어 있었다
                  Sdt 안 = '차세대 크루아상 모델 개발(2026년)'   ← 문서 제목
body[3].r6c2[0]   .text = ' 박철수 '
                  Sdt 안 = '연구1 팀'
```

`ir0.py` 가 "결속된 `sdt` 가 가장 믿을 만한 메타데이터 신호" 라고 적어 두고도
접근자로는 볼 수 없었다.

---

## 8. 손실 점검의 한계

`04_check/roundtrip.py` 는 원본 XML 의 개수와 IR₀ 의 개수를 견준다 — 문단 ·
표 · 셀 · 글자 · `Drawing` · `Math` · `Sdt` · 속성. 현재 **다섯 문서 손실 0 건**.

**그런데 못 잡는 것이 있다.**

| 못 잡는 것 | 실제로 놓친 사례 |
|---|---|
| 접근자가 못 꺼내는 값 | 글자 수를 원본 `w:t` 로 세므로 IR₀ 에 값이 있기만 하면 통과. 인라인 `Sdt` 의 제목이 그렇게 통과했다 |
| 속성의 **자식** | 속성 **키 개수**만 센다. 자식이 사라져도 통과한다 |
| 타입 선언과 실제의 어긋남 | `Sdt` 가 `inlines` 에 있는데 `Inline` Union 에 없었다 |
| **검사 대상에 없는 문서** | `DOCS` 가 5개로 고정돼 있어 차트 픽스처를 아예 안 봤다. 27개 차트가 빈 `Drawing` 이 돼도 통과했다 |
| **빈 컨테이너** | 차트 **개수**가 맞아도 캐시가 비면 모른다. 그래서 계열 수와 점 수를 함께 센다 — 그 덕에 다수준 범주 33점 손실을 잡았다 |

두 번째는 자식 총수를 따로 세어 확인했다 — `434 · 52 · 53 · 4 · 128` 건.
세 번째는 `04_check/dump_ir0.py` 가 찾았다. **개수 대조만으로는 부족하다.**

---

## 9. 결정성

| 규칙 | 지키는 방법 |
|---|---|
| `set` 순회를 출력 순서에 쓰지 않는다 | `attrs` 는 정렬, `children` 은 문서 순서 |
| 파일시스템 순회 순서에 의존하지 않는다 | `_names` 가 `sorted` |
| 시각·난수·환경변수 미사용 | 없음 |
| 인코딩 UTF-8, 줄바꿈 `\n` | 쓰는 쪽에서 고정 |

전부 frozen 데이터클래스이고 자식을 튜플로 담으므로 깊은 비교와 해시가 공짜다
— 멱등성·결정성 확인이 `a == b` 한 줄이다.

---

## 10. 재현

```bash
PYTHONPATH=03_src python3 04_check/roundtrip.py          # 손실 0
PYTHONPATH=03_src python3 04_check/style_effect.py       # styles.xml 효과
PYTHONPATH=03_src python3 04_check/numbering.py          # 불릿/순서 1비트
PYTHONPATH=03_src python3 04_check/rels.py               # 참조 해결 · 정답지 URL
PYTHONPATH=03_src python3 04_check/captions.py           # D7a 귀속
PYTHONPATH=03_src python3 04_check/dump_ir0.py <docx>    # 사람이 읽기용
    … -p    속성 키만        … -pp   값까지
    … --runs                … --parts        … --width 0
```

---

## 11. 남은 일

| | 결손 | 영향 | 판정 |
|---|---|---|---|
| ~~1~~ | ~~`rels` 미독~~ | **해결** — 참조 25 건 전부 풀림, 정답지 URL 3/3 | — |
| ~~2~~ | ~~`sz` 미합성~~ | **해결** — `size_tiers` 4 문서에서 채워짐 | — |
| ~~3~~ | ~~`fldChar` · `instrText` 미처리~~ | **결손 아님** — 16 건 전부 `PAGE`·`NUMPAGES`·꼬리말이고 `features.md` F29 가 제거로 정해 두었다 (§6) | — |

**남은 결손이 없다.** 전사 계층에서 결정할 것이 남지 않았다.

다만 **소비자가 없는 것**과 **결손**은 다르다. IR₀ 이 담고 있으나 아직 쓰는
단계가 없는 것:

| 담은 것 | 기다리는 단계 |
|---|---|
| `Part.*` (머리말 `사내 기밀 (Confidential)`) | frontmatter 추출 — `features.md` 가 분류 표시를 frontmatter 로 옮기라고 한다 |
| `Sdt.alias` · `xpath` | frontmatter 추출 |
| `Section.*` | 머리말·꼬리말 제거 |
| `NumRef.fmt` · `lvl_text` | D6 · Emitter |
| `Drawing.target` · `Hyperlink.url` | Emitter |

`sample.docx` 는 `docDefaults` 가 없어 `size_tiers` 가 여전히 빈 튜플이다.
이것은 결손이 아니라 **그 문서의 사실**이다 — 본문보다 큰 글자를 쓰는 문단이
없다. 오히려 그 사실이 신호가 된다: 선언이 `heading 3` 인 `Figure 1.` 의
크기가 20 이고 본문이 22 이므로, **선언보다 작다**는 것이 오선언의 증거다.
