# 파이프라인 전수 지도 — 분기 하나까지

검토용이다. **코드에서 뽑았고 기억으로 쓰지 않았다.** 모든 항목에 파일과
줄을 달았다.

서술과 사유는 `02_docs/DECISIONS.md`(결정 **92건** · `^## D-` 92 · D-01…D-92) ·
`02_docs/spec/`(명세) · `05_external/DEFECTS.md`(결함 **43건** · F-1…F-43)가
가진다. 이 문서는 **지금 코드가 무엇을 하는가**만 적는다.

새 정규화 패스를 제안하려면 **§9(각 층이 거부한 것)** 과 **§8(attrs 사전)**
을 보면 된다 — 접점이 거기다.

> **갱신 기준** (Q-07 · 2026-12-04, base `800b96c`). 아래 수치는 모두 그
> 자리에서 다시 셌다. 셀 수 없는 것(외부 코퍼스 300여 문서의 측정값)은
> **인용**임을 항목마다 적었다 — 이 저장소에 원본이 없다
> (`.gitignore` 의 `05_external/data/`).
>
> **"우리 코퍼스" 는 `00_test/**/*.docx` 를 `04_check/` 와 같은 glob 으로
> 찾은 20문서**다 — 커밋된 12 + 내려받은 증인 8(`00_test/witness/`, 외부
> 데이터셋과 같은 이유로 저장소에 두지 않는다). 동결 `hashes.txt` 가
> **20줄**이라 그 20이 의도된 코퍼스다. 12문서만으로 센 값이 크게 다른
> 자리는 따로 적었다.

---

## 0. 읽는 법

| 기호 | 뜻 |
|---|---|
| `D-NN` | 결정 (`DECISIONS.md`) |
| `F-NN` | 결함 (`05_external/DEFECTS.md`) |
| `I<N>` · `I<N>′` | 불변식 (`spec/invariants.md`) |
| `D0`…`DR` · `P0`·`P1`·`DN` | DLA 패스 이름 (`dla/pipeline.py:105` 의 `ORDER`) |
| 실측 | 우리 코퍼스 20문서에서 **이번에 센** 값 |
| 인용 | 외부 300여 문서의 측정값 — `05_external/` 이 가진다 |

```
.docx (zip)
   │
   ├─ 1. Parse ─────────────► IR₀        전사만. 정책 판단 0
   │     parse.py 1,042 · ir0.py 749 · styles.py 265 · rels.py 120
   │     numbering.py 208 · charts.py 171 · omml.py 473
   │     serialize.py 47 (IR₀ → JSON 동결용)
   │
   ├─ 2. DLA 11패스 ────────► 라벨       라벨만. 구조 변경 0 · 전역 상태 0
   │     dla/ 16파일 4,042줄     의존 간선 17 · 선형 확장 7,216
   │     보조: canon.py 320 · grid.py 155 (표 기하 · 정규형 격자)
   │
   ├─ 3. DR ────────────────► 평면 열     문단당 태그 **정확히 하나**
   │     dla/refined.py 212
   │
   ├─ 4. Materialize 7단계 ─► 재배치      기록된 이동(σ)만
   │     materialize.py 653
   │
   ├─ 5. 트리 ──────────────► IR₁ 트리    묶기만. 순서 보존
   │     ir1/tree.py 324           Group 7종
   │
   └─ 6. Emit ──────────────► Markdown   폴드. 자기 노드만 본다
         emit.py 1,116 · __main__.py 86 (미디어 바이트)
```

제품 코드 전체 **31파일 · 9,777줄** (`find 03_src -name '*.py' | xargs wc -l`).

## 1. 층별 계약

| 층 | 할 수 있는 것 | **할 수 없는 것** | 지키는 불변식 |
|---|---|---|---|
| Parse | OOXML → IR₀ 전사 | 정책 판단 일체 | — |
| DLA | 라벨 붙이기 | 구조 변경 · 전역 상태 · 다른 패스 라벨 읽기(의존 선언 없이) | I2 · I5′ · I3-P |
| DR | 태그를 한 열로 | 묶기 | I2 |
| Materialize | 순서 변경 · 묶음 · attrs 싣기 | 기록 없는 이동 | I1′ · I4 |
| 트리 | 묶기 | 순서 변경 · 노드 버리기 | I6 |
| Emit | 직렬화 | 이웃 노드 읽어 판단 · 구조 변경 | I8 |

---

## 2. 단계 1 — Parse → IR₀

### 2-1. 파트를 찾는 법

| | 자리 | 방법 |
|---|---|---|
| 본문 | `parse.py:997` | **이름 `word/document.xml`** ← F-11. 루트 관계를 보지 않는다 |
| 딸린 파트 | `parse.py:1011` | `_RELS.by_kind("word/document.xml", _PART_KINDS)` — **관계 타입** |
| `_PART_KINDS` | `parse.py:48` | `header` `footer` `footnotes` `endnotes` `comments` |
| 차트 | `parse.py:991` | `word/charts/*.xml` 이름으로 |
| 관계 묶음 | `parse.py:982` | `*/_rels/*.rels` 전부. `word/_rels/` 만 보면 차트 rels 를 놓친다 |
| 미디어 바이트 | `__main__.py:38` | `parse.part(src, target)` — 관계 Target 을 `word/` 기준으로 푼다 ← F-7 |

### 2-2. 속성 전사

```python
_GROUPS = {pPr, rPr, tblPr, tcPr, trPr}        # parse.py:51
_prop(node) = (attrs 정렬, 자식 재귀)            # parse.py:59 — 손실 0
_props(owner)                                  # parse.py:66
```
속성은 묶음 이름을 접두어로 붙여 담는다 — `"pPr/spacing"` · `"rPr/sz"`.
실측: IR₀ 에 `Prop` 노드가 **41,564개**로 가장 많다.

### 2-3. 스타일 합성 (`styles.py`)

| | |
|---|---|
| 합성하는 속성 **여덟** | `sz` · `b` · `spacing/before` · `outlineLvl` · `keepNext` · `name` · `pageBreakBefore` · `numPr`(`numId`+`ilvl` 함께) (`styles.py:238-255`) |
| `numId`·`ilvl` | **함께 움직인다** — `numId` 만 물려받고 `ilvl` 을 자기 것으로 쓰면 다른 목록의 수준을 가리킨다 (`styles.py:252-255`) |
| 합성하지 않는 속성 | `color` — "문단이 직접 선언하는 것과 겹친다" (`styles.py:27-29`) |
| `basedOn` 체인 | 최대 `_MAX_CHAIN` = **16** (`styles.py:65`). 끊기면 `broken=True` |
| `own` vs `name` | `own` 은 **그 스타일이 직접 선언한 `w:name`**, `name` 은 사슬에서 물려받은 것 (`styles.py:257` · `ir0.py:132`). 목차 판정이 `own` 만 쓴다 (D-66) |
| `docDefaults` | **`sz` 만** 읽어 `Styles.default_size` 로 (`styles.py:178-182`). **`b` 는 읽지 않는다** |
| 실측 (인용) | 체인이 "다섯 중 넷에서 한 칸 만에 끊긴다" (`styles.py:52`) |

### 2-4. IR₀ 노드 **31종** (`ir0.py` 의 `class` 31개)

```
Inline  Run · Drawing · Chart · Math · Hyperlink · Break · Tab · Embed
        FootnoteRef · Sdt                        ← ir0.py:453 의 Union 그대로
Block   Paragraph · Table · Sdt                  ← ir0.py:571
표      Row · Cell
문서    Document · Section · Part · Note
문단 부속 FieldMark · BookMark                     ← Paragraph.fields·bookmarks
                                                   (ir0.py:479-480). Inline 이 아니다
보조    Prop · Length · StyleRef · NumRef
번호    NumDef · NumLevel
표 스타일 TableStyle
차트    Series · Axis · Point · Cache
```

실측: 20문서에서 **30종이 나타나고 `Tab` 만 0건**이다. 12문서(커밋된 것)만
보면 28종이고 `BookMark`·`Embed`·`Tab` 이 0 이다 — 증인 8문서가 그 둘을
가져왔다.

| 새로 들어온 타입 | 자리 | 근거 | 실측 |
|---|---|---|---|
| `Embed` — OLE 개체(`w:object`). **내용을 읽지 않는다** | `ir0.py:365` · 만드는 곳 `parse.py:736` | D-83 (F-34) | **3건 · 2문서** (`EmbeddedDocument` `Excel.Sheet.8` 1 · `embedded-xlsx` `Excel.Sheet.12` 2). `Link` 0건 |
| `FieldMark` — 필드 구간 (`fldChar`·`instrText`·`fldSimple`) | `ir0.py:406` · `parse.py:192` | D-65 (F8-1) | **17건 · 3문서** |
| `BookMark` — 책갈피. 붙일 문단이 없으면 `Document.bookmarks` 로 | `ir0.py:435` · `parse.py:262` | D-65 (F8-1) | **14건** |
| `Note` — 각주·미주·주석 하나. **`w:id` 를 지킨다** | `ir0.py:638` · `Part.notes` `ir0.py:673` | D-62 (F-1) | **32건 · 파트 37개 중** |
| `NumDef` · `NumLevel` — `numbering.xml` 전사 | `ir0.py:696` · `ir0.py:677` · `parse.py:574` | S-1 (D-76) | `NumDef` **124** · `NumLevel` **572** |
| `TableStyle` — 표 스타일의 테두리 선언. 사슬을 걷지 않는다 | `ir0.py:705` · `parse.py:549` | D-90 | **622건 · 10문서** |

`Document` 의 새 칸: `bookmarks`(`ir0.py:736`) · `numbering_defs`(`:747`) ·
`table_styles`(`:749`) · `default_size`(`:745`).

### 2-5. 전사 구멍 (인용 — `05_external/DEFECTS.md`)

| 원소 | 지금 | 규모 | ID |
|---|---|---|---|
| `w:pict` (VML) | **`ir0.Math` 로 담는다** (`parse.py:364`) | A 2문서 · C 3문서 | F-4 |
| `w:customXml` | 통과 못 함 | 101자 (전부) | F-6 |
| 중첩 `w:smartTag` | 통과 못 함 | 1,341자 | F-6 |
| `w:docPartBody` | 통과 못 함 | 667자 | F-6 |
| 변경 추적 | 통과 못 함 | 573자 | Layer 3 유보 |

**메운 것**

| 원소 | 지금 | 근거 |
|---|---|---|
| `w:lastRenderedPageBreak` | **`Paragraph.page_marks`**(`ir0.py:476`) — `text` 기준 글자 offset. `_marks_of`(`parse.py:192`)가 모으고 `_paragraph`(`parse.py:630`)가 싣는다 | D-33 |
| `w:sectPr/w:type` | **`Section.kind`** (`parse.py:857`) | D-33 |
| `w:sectPr` 이 붙은 자리 | **`Section.at`** — block 번호. `-1` 이면 본문 끝 (`parse.py:881`) | D-33 |
| 텍스트 상자 | **본문으로 펼친다.** `Paragraph.origin == "textbox"`(`ir0.py:486`)가 표시다 — `_textboxes`(`parse.py:759`) · `_blocks`(`parse.py:801`) | D-53. 실측 **18문단** |
| OLE 개체 | `ir0.Embed` (위 §2-4) | D-83 |
| 필드·책갈피 | `ir0.FieldMark`·`BookMark` | D-65 |

`sectPr` 의 나머지(`pgSz`·`pgMar`·`cols`·머리말/꼬리말 참조)는 **문단에
붙은 경우 `props["pPr/sectPr"]` 에 이미 통째로 들어 있었다** — `_props`
가 `w:pPr` 을 재귀로 담기 때문이다.

---

## 3. 단계 2 — DLA **11패스**

### 3-0. 의존 그래프 (`pipeline.py:55-102`)

`DEPENDS` 를 그대로 옮긴 것이다 — 왼쪽이 패스, 오른쪽이 **그보다 먼저
돌아야 하는** 패스다. 간선 수의 합이 **17**이다.

```
D0  ← ()                                     0
DN  ← ()                                     0      쪽·번호 축. DR 이 읽지 않는다
P0  ← ()                                     0
P1  ← (P0, D0)                               2
D1  ← ()                                     0
D3  ← (D0, D1)                               2
D7  ← ()                                     0
D7b ← (D1, D7)                               2
DB  ← (D3, D7, D7b)                          3
DQ  ← (D3, DB)                               2
DR  ← (D1, D3, D7, D7b, DB, DQ)              6
                                            ──
                                            17
```

`ORDER` (`pipeline.py:105`) = `D0 DN P0 P1 D1 D3 D7 D7b DB DQ DR` — **11개**.

| 간선 **17개** | 왜 진짜 의존인가 |
|---|---|
| `D0 ≺ D3` · `D1 ≺ D3` | 기준값(`body_size`·`median_len`·`space_tiers`)이 필요하고, **목차 구역**(`D1` 이 함께 내는 `tocs`)을 제목에서 빼야 한다 (D-67) |
| `D1 ≺ D7b` · `D7 ≺ D7b` | 격자 안의 캡션은 같은 열 위 셀을 본다 · 앞뒤 양쪽이 후보일 때 **방향 관례**의 근거에 D7a 간선이 든다 |
| `D3·D7·D7b ≺ DB` | 이미 붙인 자리를 건너뛰어야 태그가 둘이 되지 않는다 (I2) |
| `D3·DB ≺ DQ` | 제목·목록·artifact 를 인용 대상에서 빼야 |
| `D1·D3·D7·D7b·DB·DQ ≺ DR` | 합치는 패스 (6간선) |
| `P0 ≺ P1` · `D0 ≺ P1` | `P₁` 이 `P₀` 의 경계를 입력으로 받고(`I3-P` 가 **더하기만** 하게) `D0` 에서 글자 크기 폴백을 받는다 |
| `DN` · `P0` · `D1` · `D7` · `D0` | 들어오는 간선이 없다 |

**`D3 ≺ D7b` 는 적지 않는다.** D7b 의 제외 조건이 `headings.declared_tier`
(IR₀ 의 `outlineLvl`·`w:name`)이고 D3 의 **라벨이 아니다** — 거짓 제약을
적으면 I5′ 의 선형 확장 수가 줄어 검증력이 떨어진다.

**`DR` 은 `DN`·`P0`·`P1` 을 읽지 않는다** (D-37). 쪽과 번호는 Materialize 가
노드 속성으로 싣는다. 그래서 간선이 늘지 않고 `04_check/order.py` 가 그
전제를 `DEPENDS` 로 확인한다.

| 선형 확장 | 값 | 어디서 |
|---|---|---|
| 패스 | **11** | `pipeline.py:105` 의 `ORDER` |
| 순열 | **39,916,800** (= 11!) | — |
| 제약을 만족하는 선형 확장 | **7,216** | 부분집합 DP (`order.py:63`) |
| 명세의 수치 줄 | 같다 | `02_docs/spec/invariants.md:157` — `order.py:199 _spec` 이 실행값과 **대조한다** |
| 상시 검사가 실제로 돌리는 확장 | **197** (기존 패스 전수 144 + 쪽 패스 자리 54, 겹침 제거) | D-37 의 쪼개기. `order.py` 출력 |

---

### 3-1. D0 — 문서 기준값 (`stats.py:133 measure`)

상수가 없다. 전부 **문서 내 비교**다.

| 값 | 계산 | 쓰는 곳 |
|---|---|---|
| `body_size` | 본문 문단 런의 **글자 수 가중 최빈값**. 동점이면 **작은 쪽** (`stats.py:160`) | `is_candidate` 의 `bigger` |
| `median_len` | 본문 문단 길이 중위값. **목록·빈 문단 제외** (`stats.py:163`) | `is_candidate` 의 길이 배제 관문 |
| `size_tiers` | `body_size` 보다 큰 크기를 큰 것부터 `0,1,2…` | **판정 코드 호출 0건** ← F-19. `size_tier()` 를 부르는 제품 코드가 없다 (`grep -rn size_tier 03_src`: 정의와 dump 뿐) |
| `space_tiers` | 문단 앞 간격(`>0`)을 큰 것부터 `0,1,2…` | `is_candidate` 의 `space_tier == 0` (`headings.py:211`) |

`Stats` 는 칸 **넷**이다 (`stats.py:100-108`) — `default_size` 는 `Stats` 의
칸이 아니라 `measure(sites, default_size)` 의 **인자**다 (`stats.py:133`).

**입력에서 텍스트 상자를 뺀다** (D-53 · `pipeline.py:174 _outside_box`) —
`D0` 과 `D3` 에서만 뺀다.

**실효 크기 사슬** (`stats.py:36 _run_size`):
```
런 직접 rPr/sz  →  런의 rStyle.size  →  문단의 pStyle.size
                (그 끝은 styles.py 가 basedOn 체인으로 채운 값)
para_size(para)                            ← stats.py:58
    런들의 max  →  para.style.size
```
`para_size()` 는 **인자가 하나**다 — `default_size` 폴백이 없으므로
`size_tier(para_size(p)) is None` 이 "본문 크기 이하" 를 뜻하지 않는다.
`measure()` 는 런 없는 문단의 스타일 크기를 **가중 0 으로** 등록한다 (D-31 ·
`stats.py:154-157`).

| 실측 (인용 — 외부 314문서) | |
|---|---|
| `size_tiers` 채워진 문서 | 151 (48.1%) |
| 서열 개수 분포 | 0단 163 · 1단 80 · 2단 30 · 3단 18 · 4단 12 · 5단+ 11 |
| `docDefaults sz` 있는 문서 | 220 (70.1%) |

---

### 3-2. D1 — 표 분류 **+ 목차 라벨** (`tables.py:398 classify`)

**패스 하나가 튜플 둘을 낸다** (`pipeline.py:147 _d1`) — `tables.classify` 와
`tocs.label`. 패스를 더하면 `ORDER` 와 선형 확장 수가 바뀌고 그것은
아키텍처 변경이라 사람의 승인이 필요하다 (`pipeline.py:152`).

#### 종류 판정. 앞이 이기면 뒤를 보지 않는다 (`tables.py:410-421`)

```python
rows, cols = dimensions(table)             # tables.py:170
if rows == 1:                   → degenerate_row  "R_eff=1"        structural
elif cols == 1 and rows >= 2:   → degenerate_col  "C_eff=1"        structural
elif _all_columns_have_picture: → grid            "모든 열에 그림 또는 차트"  inferred
elif separator_column(t) is not None:
                                → key_value       "구분자 열 c%d"   inferred
else:                           → data            "증거 없음"      inferred
```

| 보조 술어 | 자리 | 규칙 |
|---|---|---|
| `dimensions` | `tables.py:170` | `R_eff` 는 `vMerge=continue` 만으로 된 행을 뺀다 · `C_eff` 는 행별 셀 수의 **최대** |
| `_all_columns_have_picture` | `tables.py:271` | 열마다 `Drawing` 또는 `Chart` 가 있는가 — 불리언 |
| `separator_column` | `tables.py:243` | 폭 ≥ 3 ∧ 머리 행 없음 ∧ **비어 있지 않은 칸이 모두 구분자 셀** ∧ **짝 조건** ∧ 좌우 열이 구분자 열이 아님 |
| `_wordy` | `tables.py:193` | 유니코드 범주 `L*` 또는 `N*` 가 하나라도 — **낱말 목록 아님** |
| `roles` | `tables.py:292` | 행마다 `full`·`void`·`blank`·`body` (D-42). 구조만 본다 |
| `header_row` | `stats.py:175` | DLA 와 Materialize 가 **같은 함수**를 본다 |

#### `unwrap` — **풀어도 되는가** (`tables.py:360 unwrap_of` · D-91)

`kind` 를 "표로 나가는가" 로 쓰지 않는다. **푸는 결정은 따로 낸다** —
두 뜻을 한 칸에 담으면 "퇴화인데 풀지 않는다" 를 적을 자리가 없다.

```
(가) 1×1          묶을 열이 없다                                     → 푼다
(나) 정렬용        정규형 격자에서 퇴화 ∧ 보이는 선 0 ∧ 칸 음영 0
                  ∧ tblHeader 없음 ∧ 스타일 머리 서식 없음            → 푼다
그 밖                                                              → 표로 둔다
```

| 실측 (20문서 · 표 52개) | |
|---|---|
| `unwrap=True` | **6** — `(가) 1×1` 3 · `(나) 정렬용` 3 |
| `unwrap=False` | **46** — `퇴화가 아니다` 41 · `보이는 선 N구간` 5 |
| `head_src` | `tblHeader` **13** · 없음 **39** |

`head_src` (`tables.py:344 head_source` · D-92)는 머리 행의 **근거**다 —
행의 `w:tblHeader` 선언, 또는 표 스타일 조건부의 머리 서식(`firstRow`·
`firstCol`, `tblLook` 이 켠 것만). 1행으로 출력되는 표가 그 행을 머리로
둘지 정하는 데 쓴다 (`emit.py:740`).

#### DC — 띠·구간·띠 제목 (`dla/segments.py:147 split` · D-58)

**분석용 라벨이고 출력을 바꾸지 않는다.** Emit 과 Materialize 가 읽지
않는다 (`tables.py:130-135`). 자르는 근거는 **선언된 전폭 행뿐**이고 빈 행은
근거가 아니다 (`segments.py:17-24`).

실측: 본문 구간 **45** · 띠 **4** · 띠 제목 행 **4**.

#### 없앤 규칙 둘

| | 언제 | 왜 |
|---|---|---|
| `글자 있는 행 = 1 → degenerate_row` | **D-27 로 제거** | 명세가 "셀 글자를 읽지 않는다"고 적었고, 외부 13건이 전부 빈 양식 표였다 |
| `최대 셀 > 나머지 합 ∧ 문단 2+ → abstract` | **D-28 로 제거** | 선언된 목적("한 절 포장")에 구조적으로 닿지 않았다. 외부 41건 중 한 절 포장 0 |

#### `promote_cells` 는 **코드에 없다** (D-72)

`spec/ir1_schema.md:183` 이 `promote_cells`(셀 문단을 본문과 같은 자격으로
보는 것)의 자리를 `DLA D3 — pipeline._PROMOTE` 로 적는데, **그 심볼이
없다.** U-2 규칙 ①(D-72)이 예외를 없앴고 `is_candidate` 는 이제
`site.in_table` 을 조건 없이 배제한다 (`headings.py:187`). 지운 사실은
`pipeline.py:190-193` 이 적어 두었다.

`grep -rn '_PROMOTE\|promote' 03_src` 의 결과는 **그 주석 한 줄뿐**이다.
표로 나갈지 풀지는 이제 `unwrap` 한 축이 정한다.

| 라벨 | `unwrap` (풀기 · Emitter) |
|---|---|
| `degenerate_row` `degenerate_col` | **(가)·(나)일 때만** (D-91) |
| `grid` | 예 |
| `key_value` | 예 (행 묶음으로 · `row_join`) |
| `data` | 아니다 |

표 셀 안의 선언된 제목은 그대로 제목이다 — `declared_tier` 가 `label()`
에서 `is_candidate` **앞**에 있다 (`headings.py:259`).

| 실측 분류 | 우리 20문서 52표 | 커밋된 12문서 37표 | 외부 314문서 576표 (인용) |
|---|---|---|---|
| `data` | **38** | 30 | 408 (70.8%) |
| `degenerate_row` | **8** | 3 | 154 (26.7%) |
| `degenerate_col` | **3** | 1 | 13 (2.3%) |
| `grid` | **2** | 2 | 1 (0.2%) |
| `key_value` | **1** | 1 | 0 |

`TUNED_ON = {"separator_column": ("sample body[3]",)}` (`tables.py:187`)

#### 목차 라벨 — 세 신호를 **따로** 담는다 (`dla/tocs.py:64 label` · D-66)

```
toc_field     문단이 속한 목차 필드의 결과 구역. 없으면 -1
toc_style     적용된 스타일이 **자신의 `w:name`** 으로 `toc N` 이라고 말할 때의 N
              — 물려받은 이름은 쓰지 않는다 (`own_key`)
toc_gallery   `w:docPartGallery == "Table of Contents"` 인 `w:sdt` 안인가.
              **기록만 한다** — 판정에 쓰지 않는다
```

해제 규칙은 `pipeline.py:198` 하나다 — `toc_field ∨ toc_style` 이면 제목
판정에서 뺀다(`blocked`). `toc_gallery` 는 쓰지 않는다: gallery 만 있는
문단은 **목차 자신의 제목**이다 (D-67).

**실측: 우리 코퍼스 20문서에 목차 라벨이 0건이다.** 세 신호를 고정하는
것은 `04_check/tocs.py` 의 **합성 증인**이다.

---

### 3-3. DN — 자동 번호의 글자 (`dla/numbers.py:147 label` · S-1 · D-76)

**추론이 아니다.** 재료는 `numbering.xml` 전사(`Document.numbering_defs`)와
문단의 실효 `numPr` 뿐이고 고를 자리가 없다 — 스타일 합성과 같은 성격이다.

| | 자리 | 규칙 |
|---|---|---|
| 실효 `numPr` | `numbers.py:127 effective` | 문단 직접 `w:numPr` → 없으면 **스타일 사슬** (D-75). `numId = 0` 은 "상속된 번호를 끈다" |
| 카운터 | `numbers.py:147` | 수준마다. 깊은 수준은 다시 시작하고 `w:lvlRestart` 를 따른다. **카운터는 `numId` 마다** (ECMA-376 의 `w:num` = 목록의 실례) |
| 번호 꼴 **아홉 갈래** | `numbers.py:102 render` | `decimal`(+`FullWidth`·`HalfWidth`·`Zero`) · `lowerLetter` · `upperLetter` · `lowerRoman` · `upperRoman` · `ganada`(`가나다…`) · `chosung`(`ㄱㄴㄷ…`) · `decimalEnclosedCircle`(`①…⑳`). 그 밖은 숫자로 내고 `unknown_fmt=True` (`:124`) |
| 표지 글자 | `_PLACE = %(\d)` (`numbers.py:50`) | `w:lvlText` 의 `%1`·`%2` 를 카운터로 채운다 |
| `NO_TEXT`·`BULLET` | `numbers.py:53-54` | 보이지 않는 번호와 글머리표 |

**라벨만 낸다** — 읽는 쪽은 Emit 이다 (`emit.py:118 number_of` ·
`_heading_line` 이 제목 앞에 붙인다 `emit.py:371`). 다른 패스가 이 라벨을
읽지 않으므로 `DEPENDS` 에 간선이 없다.

실측: 번호 라벨 **82개** — 문단 직접(`direct`) **67** · 스타일 사슬(`style`)
**15**. 모르는 꼴 0.

---

### 3-4. P0·P1 — 쪽 영역 (`dla/pages.py` · D-35·D-36·D-37)

**`D0` 과 같은 지위의 패스**이고 **IR₀ 만 본다** — 다른 DLA 라벨을 읽지
않는다. 쪽은 원본 렌더링에 관한 사실이므로 변환 결과(표 해체·제목 판정)에
의존하면 안 된다.

#### `P₀` — 사실과 캐시만 (`pages.py:221 label`)

```
사실 (schema)   w:br page · pageBreakBefore · sectPr/w:type       pages.py:157 _signals
관측 (cached)   Paragraph.page_marks (w:lastRenderedPageBreak)
```

| | 자리 | 규칙 |
|---|---|---|
| 중복 제거 | `pages.py:232-240` | 같은 자리의 신호를 하나로 접는다. **`schema` 가 이긴다** |
| 쪽 올리기 | `pages.py:203 _advance` | `nextPage`·`oddPage`·`evenPage`. `continuous` 는 올리지 않는다 (`NO_BREAK` `pages.py:45`) |
| 블록을 쪼개지 않는다 | `pages.py:246` | 걸친 범위를 `span` 에 남긴다. 문단을 쪼개면 IR₀ 에 없는 잎이 생겨 I2·I4 가 동시에 걸린다(잎은 IR₀ 에서만 온다). 표는 그릇이라 나눌 수 있지만 쪽 경계에서 나누는 길은 D-108 이 기각했다 |
| 마지막 절은 경계가 아니다 | `Section.at == -1` | 뒤에 내용이 없다 (D-35) |

#### `Boundary.sources` — 원천을 **구조로** 기록한다 (`pages.py:78` · D-88)

```python
block: str        # 최상위 block 경로
inside: int       # 0 = 이 block 이 새 쪽에서 시작 · k≥1 = block 안 k 번째
page: int
source: str       # schema | cached
sources: Tuple[str, ...]      # 원천 목록 — **판정은 이것으로**
@property evidence            # 표시용 한 줄. sources 에서 유도 (pages.py:81)
```

전에는 `evidence` 문자열만 있었고 같은 자리에 원천이 둘 이상이면
`sorted()` 가 순서를 정해, 앞부분으로 판정하는 쪽이 **절 경계를 통째로
놓쳤다** — F-38 이 그 사고이고 제품이 아니라 **검사기**를 고쳐야 했다.
읽는 쪽은 `04_check/pages.py:118` 하나다.

실측: `sources` 길이 1 이 **20건** · 길이 2 가 **1건**.

#### `P₁` — 추론을 더한다 (`pages.py:283 refine`)

| | 자리 | |
|---|---|---|
| 높이 추정 | `dla/heights.py` 338줄 | 쪽 높이 `H = pgSz.h − pgMar.top − pgMar.bottom`. 머리말·꼬리말은 **제외**한다 |
| 유일한 외부 상수 | `heights.py:51 em_ratio` | 글자 **폭**. UAX #11 East Asian Width — `{W, F}` → 1.0 em, 그 밖 0.5 (D-32) |
| 척도 | `heights.py:280 line_scale` | 그 문서의 **줄 높이 중위값**. 절대 상수가 아니다 |
| 판정 | `heights.py:323 cross_entropy` · `:334 binary_entropy` | `CE < τ = H_b(p̄)` 면 `cached`, 아니면 `cached_low` |
| `Verdict` | `pages.py:255` | `provenance`(`cached`·`cached_low`·`estimated`) · `ce` · `tau` · `rate` · `cached` · `added` · `pages` · `geometry` |
| **더하기만 한다** | `pages.py` `refine` | `B₀ ⊆ B₁` (`I3-P` · D-36). **마지막 캐시 앞에서는 `B₁ = B₀`** — 보충안(캐시 사이 메우기)은 채택하지 않았다. **꼬리(마지막 캐시 뒤)는 캐시 없는 문서와 같은 길로 추정한다**(D-156 · `_tail_start`) |
| 기하가 없으면 추정하지 않는다 | `pages.py:336` | `pgSz` 가 없으면 `H` 가 1 twip 이 되어 블록마다 경계가 생긴다 (실측 `task_list.docx` 의 목록 7항목이 7쪽) |

`TUNED_ON` (`pages.py:48`) = `section_break`(`L2_complex_spec body[82]`·
`body[89]`) · `cache_head_and_mid`(`sample body[7]`·`body[29]`).
**`04_check/labels.py:104` 의 `_tuned` 는 이 둘을 모으지 않는다** —
`captions`·`headings`·`tables` 세 모듈만 본다.

실측 (20문서): `P₀` 경계 **21** (`cached` 15 · `schema` 6) · `P₁` 경계
**38** (`estimated` 17 · `cached` 15 · `schema` 6). 출력의 `[Page_n]` 표식
**56개**.

---

### 3-5. D3 — 제목 (`headings.py:235 label`)

#### 경로 둘. **선언이 먼저고, 선언이 있으면 추론을 묻지 않는다.**

```python
# label() — headings.py:255
for site in sites:
    if site.path in blocked:      continue      # 목차 구역 (D-67)
    tier = declared_tier(site)
    if tier is None:
        if not is_candidate(site, stat):  continue
        tier = inferred_tier(site)
...
level = tier - min(tier) + 1        # 마지막에 한 번만 정렬
```

#### `declared_tier` (`headings.py:85`) — 위에서부터 이기는 사슬

| 순 | 근거 | 눈금 | 비고 |
|---:|---|---|---|
| 1 | `para.outline` (**문단 직접** `outlineLvl`) | 그 값 | ← F-18 |
| 2 | `para.style.outline` (스타일 `outlineLvl`) | 그 값 | |
| 3 | `w:name` `heading N` | `N - 1` | |
| 4 | `w:name` `title` | `_TOP` = `-1` | |

**값 9 는 "제목 아님" 이고 실효값에 적용한다** (`NOT_A_HEADING = 9` ·
`headings.py:82` · D-69). 문단이 9 를 선언하면 스타일로 **내려가지 않고**
바로 `None` 이다. 전에는 9 를 그대로 돌려줘 `level 10` 짜리 제목이 됐다 —
인용 **53블록 · 7문서**.

**`outlineLvl` 이 스타일 이름보다 먼저다.** 충돌은 외부 299문서에서 2건·
1문서(합성 픽스처)이고 **실문서 200건에서 0건**이라 바꾸지 않는다 (D-29).

#### `blocked_by_outline` (`headings.py:115`) — 실효 `outlineLvl 9` 가 **추론까지** 막는다 (D-87)

`is_candidate` 의 **첫 관문**이다 (`headings.py:180`). 뒤에 두면 신호를
먼저 세고 버리게 된다.

**예외 — 스타일 이름이 `heading N` 이나 `Title` 이면 막지 않는다.** 그
경우는 선언끼리 충돌하는 것이고 어느 쪽이 이기는지는 따로 정할 일이다.
인용 324경로에서 **예외는 0건**이고, 0건이라고 분기를 빼지 않는다 (D-79).

#### `is_candidate` (`headings.py:146`) — 배제는 AND, 인정은 OR

```python
# 배제 — 하나라도 걸리면 후보 아님
blocked_by_outline(site)                           # 실효 outlineLvl 9  (D-87)
not text.strip()                                   # 글자 없음
para.numbering is not None                         # 워드 목록
site.in_table                                      # **표 안에서는 추론하지 않는다** (D-72)
para.style.key in _OTHER_ROLES                     # 다른 역할 선언
    # _OTHER_ROLES = ("caption", "quote")   ← headings.py:53. **둘뿐이다**
stat.median_len and len(text) > stat.median_len     # 본문보다 길다

# 인정 — 하나라도 참이면 후보 (D-30 으로 여섯 → 다섯)
para.style.keep_next                               # 뒤 문단과 붙임
_stats.para_bold(para)                             # 글자 있는 런이 **전부** 굵음
size > stat.body_size                              # 본문보다 큼  ← F-19
stat.space_tier(space_before(para)) == 0           # 간격 최상위 서열
_SEGMENT.match(site.text)                          # 번호 세그먼트
```

**`site.in_table` 이 예외 없는 배제가 됐다** (U-2 규칙 ① · D-72 ·
`headings.py:187`). 전에는 해체 대상 표의 셀을 통과시켰고, 코퍼스로 재 보니
그 예외가 올린 제목 **238개 · 21문서**가 전부 추론이며 셋 이상을 낸 표 8개가
그중 190개를 냈다 — 설문 문항·용어집의 **라벨 목록**이다. 진짜 제목 24개를
함께 잃는 것이 받아들인 비용이다. 선언은 막지 않는다 — `declared_tier` 가
`label()` 에서 이 함수 **앞**에 있다.

**뺀 신호**: `site.path == first`(문서의 첫 문단) — **D-30 으로 제거**.

#### `inferred_tier` (`headings.py:215`)

```python
번호 세그먼트가 있다  →  len(group(1).split(".")) - 1
없다               →  0, "번호없음"       ← 크기·간격을 쓰지 않는다
```

전에는 번호 없는 후보를 `-1`(최상위)로 봤고, **쓰이자마자 틀렸다** —
`sample` 의 `보고`·`Abstract :`·`Keywords :` 셋이 최상위를 주장해 번호 절이
한 칸씩 밀렸다.

| 실측 (20문서) | |
|---|---|
| 제목 라벨 | **107** — 선언 96 · 추론 11 |
| 근거별 | 스타일`outlineLvl` 74 · `w:name` 14 · `번호없음` 7 · `Title` 6 · `번호세그먼트` 4 · 문단`outlineLvl` 2 |
| 수준 분포 | h1 21 · h2 56 · h3 26 · h4 4 |
| h7 이상 접힘 | **0건** — 증인은 `04_check/headings.py:169 _fold_doc`(합성)이고 기대는 `(("body[8]", 7), ("body[9]", 8))` |
| 외부 314문서 (인용) | 제목 8,319개 (선언 4,143 · 추론 4,176) |

`TUNED_ON` (`headings.py:60`) = `in_table_unwrapped` · `inferred_tier_번호없음`,
둘 다 `sample body[1]`·`sample body[5]`.

---

### 3-6. D7 — 캡션 귀속, **선언 경로** (`captions.py:157 attribute`)

캡션인지는 **선언에서만** 온다 — `StyleRef.key == 'caption'`. `styleId` 를
보지 않는다(같은 `w:name` 이 문서마다 다른 ID 를 갖는다).

```
caption 스타일 문단  ∧  앞 형제가 표            →  table    "앞 블록이 표"
                    ∧  앞 형제가 차트 문단      →  chart    "앞 문단이 차트"
                    ∧  앞 형제가 이미지 문단     →  figure   "앞 문단이 이미지"
                    ∧  뒤 형제가 …              →  같은 순서로 "뒤 …"
                    그 외                     →  target="" · "인접 대상 없음"
```

차트를 그림보다 먼저 본다 (`captions.py:187`) — 차트는 `w:drawing` 안에
있지만 `ir0.Chart` 로 따로 담기므로 둘이 겹치지 않는다.

| 설계 | 근거 |
|---|---|
| **앞을 먼저** 본다 | **다시 센 값: 선언 캡션 36개 중 35개가 대상 아래**에 있다 (`앞 문단이 차트` 16 · `앞 블록이 표` 10 · `앞 문단이 이미지` 9 / `뒤 블록이 표` 1). 규칙을 만들 때의 값은 20개 중 19 였고 비율이 유지됐다 |
| 종류를 **대상에서** 읽는다 | 캡션 글자(`표`·`그림`)에서 뽑지 않는다 — 그러면 낱말 목록이 판정 근거가 되고 그것이 D7b 의 일이다 |
| 차트도 대상 | `00_test/Chart/` 다섯 문서의 캡션 **16개가 전부 차트**를 가리킨다 (다시 센 값 — `앞 문단이 차트` 16) |
| 빈 문단을 건너뛰지 않는다 | 대상이 전부 색인 `±1` 에 붙어 있고 빈 문단이 끼는 사례가 **0건**. 몇 개까지 건너뛸지는 임계값이다 |
| 대상을 못 찾으면 비운다 | **못 찾았다는 사실이 정보다.** 다시 센 값: **선언 경로 0건** · 패턴 경로 1건 |

상수가 없다 — `style.key == 'caption'`(불리언) · 형제 색인 `±1`(구조) ·
노드 타입(불리언). 번호는 `number_of`(`captions.py:224`)가 나르기만 한다.

---

### 3-7. D7b — 캡션, **글자 패턴 경로** (`captions.py:378 pattern`)

**추론이다.** I3 의 보호를 받지 않는다.

```python
_PATTERN = re.compile(r"^\s*(표|그림|Table|Figure|도|사진)\s*\d")   # :209
_NUMBER  = r"^\s*(?:표|그림|Table|Figure|도|사진)\s*(\d+(?:[-.]\d+)*)"  # :220
_TABLE_WORDS = ("표", "Table")                                    # :231
_FAMILY = {table: 표 계열, figure: 그림 계열, chart: 그림 계열}       # :255
```

대상: `_declared(site)` 가 거짓이고 `_PATTERN` 에 맞는 문단. **실측 13건.**

`_declared` (`captions.py:273`) = 캡션 스타일이거나 `headings.declared_tier`
가 있는 문단. **라벨을 읽지 않고** IR₀ 의 `outlineLvl`·`w:name` 만 보는
순수 함수다 — 그래서 `D3 ≺ D7b` 가 아니다.

#### 3단계 알고리즘

```
1단계  후보를 모은다 (고르지 않는다)                       captions.py:411
         접두어가 표 계열  →  want = (table,)
         그 밖            →  want = (figure, chart)
         앞(-1) · 뒤(+1) 를 **대칭으로** 본다 → hits
         hits 가 비면  _column_above  (격자면 같은 열 **바로 위** 셀) :311

2단계  모호하지 않은 간선(len(hits)==1)만으로 **방향 관례**를 센다  :429
         convention(declared, resolved)                captions.py:345
         계열마다 따로 센다 — 한 문서가 표는 위, 그림은 아래인 경우가 실제로 있다

3단계  라벨을 낸다                                        captions.py:434
         hits 1개     →  간선. "패턴 + {앞|뒤} 블록이 {kind}"
         hits 2개     →  관례로 고른다. 관례가 ⊥ 면 target="" · "관례 ⊥"
         hits 0개     →  target="" 이지만 **kind 는 접두어가 말한다**
```

| 왜 대칭인가 | D7a 가 앞을 먼저 보는 것은 "35/36이 아래" 라는 실측이 있어서다. D7b 에는 그 실측이 없으므로 한쪽을 먼저 보면 **근거 없는 편향**이 된다 |
|---|---|
| 왜 `kind` 는 채우나 | 비우면 Emitter 가 표 캡션을 그림 서식으로 낸다 — 실측 `sample body[18]` 의 `Table 2` 가 기울임으로 나왔다 |
| 왜 관례가 ⊥ 면 비우나 | 모호한 자리를 **문서 밖의 추측으로 메우지 않는다** |

```python
TUNED_ON = {                                           # captions.py:244
    "grid_column_above":            ("L1_naive_spec body[44]",),
    "caption_direction_convention": ("L1_naive_spec body[56]",),
}
```

실측 (20문서): 캡션 라벨 **49** — 선언 36 · 패턴 13. 종류는 표 18 · 차트
16 · 그림 15. 패턴 13건의 근거 분포:

```
뒤 블록이 table                 4
앞 블록이 figure                3
격자 같은 열 위 블록이 figure      2      ← _column_above 가 실제로 쓰인다
앞 블록이 table                 2
양쪽 후보, 관례 after(근거 5건)    1      ← 관례가 실제로 쓰인다
인접 후보 없음                   1      ← target 이 비는 유일한 라벨
```

**패턴이 놓치는 꼴** (인용 — 캡션 꼴 110 중 32 놓침):

| 꼴 | 건수 | 왜 |
|---|---:|---|
| `[그림1. …]` 괄호 | **30** | `^\s*` 다음에 접두어를 요구하므로 여는 괄호에 막힌다 |
| `S3 Table. …` | 1 | 번호가 낱말 **앞** |
| `Fig. S2 …` | 1 | `Fig` 가 낱말 목록에 없다 |

`captions.py:218` 이 **왜 넓히지 않았는지** 적어 두었다 — "넓히면 그 순간
부터 낱말 목록이 자라고, 자란 만큼을 반증할 오라클이 없다."

---

### 3-8. DB — 블록 종류 (`blocks.py:123 classify`)

다른 패스가 태그하지 않은 문단을 **전부** 태그한다. IR₀ 선언만 본다.

```python
got = _numbers.effective(para)                        # **실효 numPr** (S-2 · D-77)
if got is not None and got[0] not in ("", "0"):  → list    (bullet|ordered)
if 어떤 Math 가 display                        → math    display   "m:oMathPara"
if 첫 Math 가 있다                             → math    inline    "m:oMath"
if 첫 Chart 가 있다                            → chart             "c:chart"
if 첫 Drawing 이 있다                          → figure            "w:drawing"
if _only_page_break(para)                     → artifact page_break
if not para.inlines                           → artifact empty
else                                          → text              "선언 없음"
```

| 주의 | |
|---|---|
| **실효 `numPr`** | 문단 직접 선언이 없으면 **스타일 사슬**이 건 것이다 (D-77 · `blocks.py:138`). 전에는 직접 선언만 보아 스타일로 번호를 건 문단이 목록이 되지 못했다 — 번호 전체 손실 146건 가운데 **131건**이 그 경로다 (N-2) |
| `numId == "0"` | OOXML 에서 **"목록에서 제거"** 다. 빼지 않으면 목록이 아닌 문단이 목록이 된다 |
| `artifact` | **표시만 하고 남긴다.** 지우면 I1(텍스트 보존)이 깨진다 |
| `anchored` | IR₀ 가 유도한 값을 **나르기만** 한다 (`blocks.py:130`) |
| 목록 attrs | `lvl` · `num_id` · `lvl_text` 를 싣는다 |
| `_LEVELS` | `label()` 이 도는 동안만 채우고 `finally` 로 비운다 — **전역 상태가 아니다** (`blocks.py:114` · `:187-193`) |

실측 (20문서): `text` **782** · `artifact` **254** · `list_item` **82** ·
`formula` **55** · `figure` **32** · `chart` **26**.
커밋된 12문서만: `text` 653 · `artifact` 57 · `list_item` 54 · `formula` 49 ·
`figure` 26 · `chart` 26 — `artifact` 가 증인 문서에서 크게 늘었다.

---

### 3-9. DQ — 인용 (`quotes.py:106 label`)

**선언 하나와 문서 내 서열 하나.**

```python
style.key == 'quote'               →  source="declared"   "style=quote"
왼쪽 들여쓰기 > 본문 최빈값           →  source="indent"     "들여쓰기 %d > 최빈값 %d"
```

| | |
|---|---|
| 대상 | `container == "body"` ∧ `taken` 에 없음 ∧ 글자 있음 (`quotes.py:98 _plain`) |
| `taken` | D3 의 제목 + DB 의 `list_item`·`artifact` (`pipeline.py:213 _dq`) |
| 들여쓰기 | `leftChars`(1/100자 → ×2.4 twip)가 `left` 를 **덮는다**. `firstLine` 은 쓰지 않는다 (`quotes.py:77`) |
| 최빈값 동점 | **작은 쪽**을 쓴다 (결정성 · `quotes.py:118`) |

근거가 둘인 이유 — 정답지의 인용 3건이 **서로 다른 근거**를 가진다.
```
L1_spec02 body[7]    ind left=800   style=''        들여쓰기
L1_spec02 body[46]   ind 없음        style='quote'   선언
L1_naive  body[62]   ind left=504   style=''        들여쓰기
```
실측 (20문서): 인용 **3건** — 선언 1 · 들여쓰기 2. 늘지 않았다.

> **D-169 (2026-12-16 · Q-167 `26029df`) 뒤** — 들여쓰기 갈래
> (`source="indent"`)가 없어졌다. DQ 는 `style.key == 'quote'` 선언만 보고
> 들여 쓴 문단은 보통 문단이다 (`dla/quotes.py` 머리말). 위 코드 · 표 · 수는
> 그 전 코드의 기록이다.

---

### 3-10. DR — 평면 열 (`refined.py:137 build`)

#### 덮어쓰기 우선순위 — 낮은 것부터 넣어 높은 것이 덮는다 (`refined.py:159-202`)

```
DB(블록)  →  DQ(인용)  →  D1(표)  →  D7/D7b(캡션)  →  D3(제목)
                                                      ▲ 가장 높다
```
"한 문단이 캡션이면서 인용일 수 없고, 캡션 쪽이 더 구체적이다."

#### 근거 등급 (`provenance` · `evidence`)

| 태그 | provenance | evidence | 자리 |
|---|---|---|---|
| `list_item` `formula` `artifact` | `schema` | 1 | `_BLOCK_GRADE` `refined.py:118` |
| `chart` `figure` | `heuristic` | 2 | 같음 |
| `text` | `""` | 0 | 같음 |
| `table` structural / inferred | `schema` / `heuristic` | 1 / 2 | `refined.py:180` |
| `caption` declared / pattern | `style` / `heuristic` | `item.count` | `refined.py:193` |
| `heading` 문단outlineLvl / 그 밖 선언 / 추론 | `schema` / `style` / `heuristic` | 1 / 1 / 2 | `_head_prov` `refined.py:132` |
| `quote` declared / indent | `style` / `heuristic` | 1 / 2 | `refined.py:175` — **D-169 뒤 `declared` 뿐**(`style` · 1) |

I3(선언 불변)은 `style`·`schema` 만 보호한다.
실측 (20문서): `""` 779 · `schema` 404 · `style` 131 · `heuristic` 125.

#### 정렬 키 (`refined.py:90 _sort_key`)

```python
head = 경로에서 [N] · .rNcN · sdt 를 지운 것        # refined.py:106
rank = 0            if head == "body"           # 셀도 body 로 시작하므로 같은 묶음
       1+index      if container in _PART_ORDER  # header footer footnotes endnotes comments
       99           그 밖
key  = (rank, head, 경로의 숫자 열)
```
**`sdt` 도 지운다** (D-57 · F-31) — 안 지우면 `body[0]sdt[0]` 의 머리가
`bodysdt` 가 되어 `rank 99` 로 떨어지고 본문 블록 전체 뒤로 밀린다.

**셀을 본문과 같은 묶음**에 두는 이유: `cell` 을 별 순위로 두면 셀 문단이
본문 전부 뒤로 밀려 읽기 순서가 깨진다 — I1 이 잡았다.
숫자 **열**로 비교해야 `body[2] < body[10]` 이 된다.

---

## 4. 단계 4 — Materialize **7단계** (`materialize.py:591 apply`)

**선언적이다** — 최종 순서를 먼저 계산하고 σ 를 차이에서 도출한다.
기록하는 것은 "**규칙이 자리를 정한** 노드" 이고, 그 때문에 밀려난 노드는
적지 않는다. 그래서 `Move` 는 `before == after` 일 수 있다 — "규칙이 여기
놓았고 자리는 그대로" 라는 뜻이다.

```python
nodes = _carry_pages(nodes, pages)         # 쪽 라벨을 attrs 로        :603
pairs = _pairs(nodes)                      # caption_of 를 양방향 맵으로 :604
final = _arrange(nodes, pairs, moved)      # M2′                      :606
final = _anchor(final, anchored)           # M3                       :608
final = _extract_nested(final, …)          # M4                       :611
final = _rowwise(final)                    # M6                       :612
final = _split_full(final, tables, tsites) # R1 조각 계획              :613
final = _serve(final)                      # 맥락 싣기                 :614
```

| 단계 | 자리 | 규칙 | Move `reason` |
|---|---|---|---|
| **`_carry_pages`** | `:547` | `page` 는 **쪽을 여는 블록에만** · `page_span` 은 **두 쪽 이상 걸친 블록에만**. 옮긴 노드는 원래 위치의 쪽을 유지한다. `page` 로 올린다 — `span[1]` 로 올리면 표식 395개가 사라졌다 (F-28 · D-54) | **없음** |
| `_pairs` | `:151` | `caption_of` 양방향. 대상이 열에 없으면 넣지 않는다 | — |
| **`_arrange`** M2′ | `:165` | **표 계열 캡션은 대상 바로 앞 · 그림 계열은 바로 뒤.** "캡션+대상"을 **한 단위**로 묶고 단위를 원문에서 더 앞선 구성원의 자리에 놓는다. 블록 안쪽으로 재귀 | `caption_of` |
| **`_anchor`** M3 | `:227` | 떠 있는 그림을 **글자 뒤**로. `attrs.anchor` 에 적는다. IR₀ 는 `[Drawing, Run]` 순이고 정답지는 글자 먼저다 — 둘이 **한 문단 안**이라 노드 순서가 아니라 문단 안 순서가 바뀐다 | `anchor` |
| **`_extract_nested`** M4 | `:275` | **표로 나가는 표**(`data`, 그리고 `unwrap` 이 아닌 퇴화 표 `:294-296`) 셀 안의 중첩 표를 바깥 표 단위 뒤로. 전에는 `data` 뿐이어서 표로 남은 퇴화 표의 중첩 표가 꺼내지지 않고 **글자가 사라졌다** — I8 이 2건으로 잡았다 (D-91) | `nested_table` |
| **`_rowwise`** M6 | `:415` | `key_value` 에 `row_join`. **`unwrap` 인 퇴화 표**에는 `row_join` + `row_pipe`(파이프로 이으라)를 함께 (U-2 규칙 ② · D-73). 표로 남는 퇴화 표에 실으면 행이 한 칸이 되어 GFM 표가 깨진다 | **없음** (순서 불변) |
| **`_split_full`** | `:515` | `data` 표에 R1 조각 계획(`r1_cut`·`r1_drop`·`r1_keep`)을 싣는다 (D-42·D-48). **사이의 전폭 행에서는 자르지 않는다** (`_plan` `:459`) | **없음** |
| **`_serve`** | `:377` | Emitter 가 **자기 노드만 보고** 낼 수 있게 맥락을 `attrs` 로 옮긴다 — `alt`(캡션 글자를 대상에게) · `ref_label`(가리키는 표의 `origin_*` 를 문구로). **새 판정이 아니다** | — |

`REASONS` 는 **닫힌 집합 네 개**다 (`materialize.py:49`) —
`caption_of` `anchor` `nested_table` `grid`. `apply` 가 기록하는 것은 **앞의
셋**이고 (`:618-620`) `grid` 는 집합에만 있다.

실측 (20문서): `caption_of` **14** · `nested_table` **6** · `anchor` **5** ·
`grid` **0**.

`check(before, result)` (`materialize.py:628`) 가 σ 재구성을 검산한다 —
I1′ 의 한 조각. 우리 코퍼스에서는 **어긋남 0** (F-16 은 `invariants.py` 가
"낡은 항목" 으로 표시한다). 인용: 외부 314문서에서 2건 불일치.

**단위로 묶는 이유**: 묶지 않으면 "대상 바로 뒤"라는 자리가 다른 이동에
따라 흔들린다. 묶으면 단위 안은 규칙이, 단위 사이는 원문 순서가 정하므로
계산이 한 번에 끝난다 — **차례로 적용하지 않는다.**

---

## 5. 단계 5 — 트리 (`ir1/tree.py:282 build`)

**깊은 컨테이너부터 묶어 올라온다.**

```python
by_parent = 노드를 parent 로 묶는다
for parent in sorted(by_parent, key=lambda p: -p.count(".r")):   # 깊은 것 먼저
    seq = _pair(by_parent[parent], cells)      # 표·그림·차트 묶기
    seq = _runs(seq)                           # 연속 목록 묶기
    owner = parent.rsplit(".r", 1)[0]          # **마지막** .r 에서 끊는다
    cells[owner].extend(_nest(seq))            # 절 세우기
body = _nest(_runs(_pair(by_parent["body"], cells)))
parts = 파트마다 평탄한 Group        # 절 계층이 없는 자리
return Group(kind="root", members=body + parts)
```

| 함수 | 자리 | 규칙 |
|---|---|---|
| `_pair` | `:118` | **표는 캡션이 없어도 묶음**이 된다(셀 내용을 담을 자리가 필요). **그림·차트는 캡션이 있을 때만**(담을 것이 없으면 빈 껍데기). 대상이 **이 시퀀스 안에 있을 때만** 묶는다 |
| `_rows_of` | `:91` | `row_join` 이 실린 표에서만. `w:tr` 단위로 모은다. 행을 알 수 없는 member 는 **그대로 둔다** — 버리면 잎 불변식이 깨진다 |
| `_runs` | `:228` | 연속한 목록 항목을 묶는다. **`numId` 가 경계다** — 같으면 `ilvl` 이 달라도 같은 목록의 **중첩** |
| `_nest_list` | `:192` | **깊이**(`_depths`)로 중첩한다 (D-142) — 부모는 앞에 나온 항목 가운데 `ilvl` 이 더 작은 가장 가까운 것이고, 깊이는 앞 항목보다 최대 한 단계만 깊어진다. 스택 하나. 깊어지면 마지막 항목 아래로, 얕아지면 그 깊이까지 닫는다 |
| `_nest` | `:256` | 제목으로 절을 세운다. **수준이 같거나 얕은 제목에서 닫힌다** |
| `_FLOW` | `:81` | 본문 흐름의 부모 — `body` 와 **본문 수준 `w:sdt` 사슬** (D-56). 실측 본문 수준 `w:sdt` **0건** |

**`owner = parent.rsplit(".r", 1)[0]`** — 마지막 `.r` 에서 끊는 이유:
첫 `.r` 에서 끊으면 `body[75].r1c1[1].r0c0` 의 소유자가 안쪽 표가 아니라
바깥 표 `body[75]` 가 되어 중첩 표의 셀이 바깥 셀 앞으로 올라간다. 실측
`L2_complex body[75]`, I1 이 트리를 보게 된 뒤에 잡혔다.

`Group` **7종** (`tree.py:54`): `root` `part` `section` `list` `table`
`row` `figure`.
실측 (20문서): `section` 107 · `table` 52 · `list` 38 · `part` 34 ·
`figure` 29 · `root` 20 · `row` 15.

---

## 6. 단계 6 — Emit (`emit.py` 1,116줄)

**폴드다.** 다른 노드의 라벨이나 내용을 읽어 판단하지 않는다.

### 6-1. 태그별 분기 (`_emit_paragraph` `emit.py:427`)

`_paragraph`(`:411`)가 얇게 감싸 **쪽 표식을 한 자리에서** 앞에 붙인다 —
`_emit_paragraph` 에 `return` 이 여럿이라 각각에 붙이면 하나를 빠뜨린다.

```python
body  = _squeeze(_inline(para.inlines, pen, False))
shots = _pictures(para)                   # :329  ← 아래 둘이 쓰지 않는다
alt   = _attr(node, "alt")
pointer = _attr(node, "ref_label")
if pointer: body = "%s (중첩 표 %s 참조)" % (body, pointer)

if node.tag == "caption":                 # :450
    mark = "**%s**" if detail == "table" else "*%s*"
    return [indent + mark % _unmark(body)]            ← shots 를 버린다 (F-3)

if node.tag == "heading":                 # :459
    return [_heading_line(node, _unmark(body),
                          pen.number_of(node.path), pen)]  ← shots 를 버린다 (F-3)

if body and shots and not anchor and 전부 비-anchored Drawing:   # :470
    head = " ".join("![%s](%s)" % (alt, pen.image(x.target)) for x in shots)
    → **그림과 글자를 한 줄에**  (정답지가 그렇다)

if node.tag == "quote": → "> " 접두어      # :501
```

**`#` 의 개수를 내는 자리는 `_heading_line`(`emit.py:349`) 하나다.**
`_paragraph` 와 `_data_table`(꺼낸 전폭 행 · F-30)이 함께 쓴다 — 두 곳이
따로 세면 한쪽만 고쳐진다. 수준은 **1…6 으로 clamp** 하고, 접힌 자리를
`pen.folded` 에 적는다 (D-85 · `emit.py:366-368`). 번호가 있으면 앞에
붙인다 (S-2 · `:371`). 구조적 굵게는 `_unmark` 로 벗긴다.

### 6-2. 그 밖

| | 자리 | 규칙 |
|---|---|---|
| frontmatter | `:1026 _front` | **두 열만** — `source_file` · `doc_title`. `doc_title` 은 `docProps/core.xml` 의 `dc:title` → 없으면 첫 `heading` |
| 각주 짝짓기 | `:1065-1077` | **`w:id` 로 짝짓는다** (D-62 · F-1). 보이는 번호만 차례대로 매긴다. 글자 없는 래퍼는 건너뛴다 |
| 각주 | `:1086` | 파트 Group 은 내보내지 않는다 — **`footnotes` 만** `pen.footnotes` 로 들어간다. 미주·주석은 경로가 없다 (F-5) |
| 절 밖 각주 | `:1098` | `pen.pending()`(`:129`)을 문서 끝에 |
| 쪽 표식 | `:597 _page_mark` | `page` 속성이 있으면 `[Page_n]` 한 블록. **노드 자신의 속성만** 본다 |
| OLE 개체 | `:261 EMBED_MARK` · `:264 _embed_mark` | `**[개체: ProgID · 포함]**`. 연결이면 바깥 경로를 적는다 (D-83) |
| 문자 정규화 | `:181 NORMALIZE` | **여섯 쌍** — U+2212→`-` · `“`·`”`→`"` · `‘`·`’`→`'` · U+00A0→공백 |
| 고정폭 글꼴 | `:61 MONO` | **사전이고 판정이 아니다.** 이름 **15개**. OOXML 에 "고정폭" 선언이 없다 |
| 줄 머리 escape | `:69 _LEAD` | `#>*+-`·`N.` 를 **줄 머리에서만** 피한다 |
| 미디어 | `:135 image` | `{prefix}/img%03d{ext}` 로 번호를 매기고 `(target, name)` 을 `pen.media` 에 (D-38) |
| 앵커 | `:292` | `url = item.url or ("#" + item.anchor)` — **그대로** (F-17). 실측 Hyperlink 6건 전부 `url` 이고 `anchor` 0건 |
| 차트 | `:383 _chart_table` | 계열을 표로 |
| 데이터 표 | `:751 _data_table` · `:700 _segment` | 조각마다 낸다. 1행이고 `head_src` 가 없으면 **빈 머리 행**을 끼운다 (`:740` · D-92) |
| 행 묶음 | `:830 _row_pipe` | `row_pipe` 가 실린 표는 파이프 구분자로, 그 밖은 공백으로 잇는다 |
| 표/풀기 갈림 | `:927` | `_attr(head, "unwrap")` **하나만** 본다 — 라벨 어휘를 여기서 다시 읽지 않는다 (D-05·D-91) |

미디어 **바이트**는 Emitter가 아니라 `__main__.convert`(`__main__.py:25`)가
회수한다 (`parse.part(src, target)` `:38`) — 풀어놓은 OOXML 트리에서도
돌아야 하기 때문.

`Output` (`emit.py:86`)의 칸 **셋**: `markdown` · `media` ·
**`folded`**(`:94` · D-85) — `(경로, 원래 수준)` 이고 문서 순서다.
`######` 로 접힌 자리를 **조용히 접지 않기 위해** 적는다. 읽는 쪽은
`04_check/headings.py:213`. 실측 코퍼스 **0건**, 증인은 합성이다.

---

## 7. 라벨 어휘 전수

실측은 **우리 코퍼스 20문서**다.

| 층 | 어휘 | 실측 |
|---|---|---|
| 표 분류 (D1) | `degenerate_row` `degenerate_col` `grid` `key_value` `data` | 8·3·2·1·38 |
| 표 풀기 (D1) | `unwrap` True/False | 6·46 |
| 머리 근거 (D1) | `tblHeader` · `firstRow`·`firstCol` · 없음 | 13 · 0 · 39 |
| 정규형 (D1) | `퇴화` `레코드 후보` `서식 후보` (`canon.py:55 KINDS`) | 11 · 39 · 2 |
| 목차 (D1) | `toc_field` `toc_style` `toc_gallery` | **0 · 0 · 0** (합성 증인으로만 고정) |
| 번호 (DN) | `direct` · `style` | 67 · 15 |
| 쪽 (P0·P1) | `schema` `cached` `estimated` `cached_low` | 6 · 15 · 17 · 0 |
| 블록 종류 (DB) | `list_item` `formula` `chart` `figure` `artifact` `text` | 82·55·26·32·254·782 |
| 평면 태그 (DR) | `text` `artifact` `heading` `list_item` `formula` `table` `caption` `figure` `chart` `quote` | 779·254·107·82·55·52·49·32·26·3 |
| 트리 묶음 | `root` `part` `section` `list` `table` `row` `figure` | 20·34·107·38·52·15·29 |
| 컨테이너 | 명세 **9종** `body` `cell` `textbox` `footnote` `endnote` `header` `footer` `comment` `altChunk` (`ir1_schema.md:273`) | 때리는 것 **6종**: `cell` 729 · `body` 607 · `footnotes` 18 · `endnotes` 14 · `header` 11 · `footer` 8. **`comments`·`altChunk` 는 0건** · `textbox` 는 본문으로 펼친다 (D-53, 18문단). **`body` 는 `tag == "table"` 노드 52개를 뺀 값이다** — 그냥 세면 659 이고 여섯 수의 합 1,387 이 전체 1,439 와 다른 까닭이 그것이다 (Q-07 검증이 지적했다) |
| provenance | `schema` `style` `heuristic` `""` | 404·131·125·779 |
| Move reason | `caption_of` `anchor` `nested_table` `grid` | 14·5·6·**0** |

## 8. `attrs` 사전 — 층 사이의 접점

새 패스는 **여기에 싣고 Emitter가 읽는** 모양이 된다. 실측은 Materialize 를
지난 뒤의 노드에서 센 것이고, "문서" 는 그 attrs 가 하나라도 있는 문서 수다.

| 이름 | 누가 싣나 | 누가 읽나 | 실측 |
|---|---|---|---|
| `lvl` `num_id` | DB → DR (`refined.py:165-167`) | `tree._nest_list`(`:209`)가 `lvl` · `_runs`(`:246`)가 `num_id` | 82 each · 7문서 |
| `lvl_text` | DB → DR (`refined.py:169`) | **읽는 자리가 없다** — 목록 표지는 `DN` 라벨에서 온다 (S-2) | 82 · 7문서 |
| `rows` `cols` | D1 → DR (`refined.py:186`) | 진단만 — 제품 코드에 읽는 자리가 없다 | 52 · 16문서 |
| **`unwrap`** | D1 → DR (`refined.py:187`) · D-91 | Materialize `_extract_nested`(`:296` 간접) · `_rowwise`(`:444`) · **Emit `:927`** | 6 · 3문서 |
| **`head_src`** | D1 → DR (`refined.py:188`) · D-92 | **Emit `:761`** → `_segment(head_src)` `:740` | 13 · 3문서 |
| `number` | D7/D7b → DR (`refined.py:198`) | Materialize `_extract_nested`(`:299`)가 `origin_number` 로 | 29 · 5문서 |
| `anchored` | DB → DR (`refined.py:164`) | Materialize `_anchor`(`:257`) | 6 · 4문서 |
| `anchor` | Materialize `_anchor`(`:259`) | Emit (`:470` · `:493`) | 5 |
| `alt` | Materialize `_serve`(`:401`) | Emit (`![alt](…)` `:473` · `:490`) | 31 |
| **`ref_to`** | Materialize `_extract_nested`(`:346`) — 중첩 표 **바로 앞** 문단에 | Materialize `_serve`(`:402`) — Emit 은 읽지 않는다 | 2 |
| `ref_label` | Materialize `_serve`(`:404`) | Emit (`:445` · `:584`) | 2 |
| **`origin_seq` `origin_row` `origin_col` `origin_number`** | Materialize `_extract_nested`(`:333-337` 조립 · `:354` 싣기) | `_serve` 가 `_label`(`:370`)로 `ref_label` 조립 · Emit `_nested_label`(`:969`) | 6 each |
| `row_join` | Materialize `_rowwise`(`:443`·`:453`) | `tree._rows_of`(`:163`) · Emit `_row_pipe` | 7 |
| **`row_pipe`** | Materialize `_rowwise`(`:453`) · D-73 | Emit `_group`(`:878`) → `_row_pipe`(`:830`) | 6 |
| **`page`** | Materialize `_carry_pages`(`:566`) · D-35 | Emit `_page_mark`(`:608`) | 56 |
| **`page_span`** | Materialize `_carry_pages`(`:568`) | 읽는 자리가 없다 — 진단용 | 8 |
| `r1_cut` `r1_drop` `r1_keep` | Materialize `_split_full`(`:543`) ← `_plan`(`:459`) | Emit `_r1`(`:684`) · `_marks`(`:695`) | 3 · 4 · 1 |

**`number` 는 DLA 가 싣고 Emit 이 직접 읽지 않는다** — 제목의 번호는 `DN`
라벨에서 `pen.number_of`(`emit.py:118`)가 따로 가져온다. 캡션 번호는
Materialize 가 중첩 표 참조 문구로 조립한다. 이 갈림이 D-05 의 경계다:
**판정은 DLA, 자리 옮김은 Materialize, 글자 만들기는 Emit.**

사라진 항목: 옛 판의 `src`·`value` 는 **코드에 없다** (`grep -rn
'"src"\|"value"' 03_src` 에 attrs 로 싣는 자리가 없다).

---

## 9. 각 층이 **거부한** 것 — 새 패스가 들어갈 자리

코드가 "넣지 않는다" 를 명시한 자리다. 각 항목에 **왜 거부했는지**와
**무엇이 있으면 뒤집히는지**를 적었다.

### 9-1. reader 가 거부한 것 (정책이므로 패스의 일이다)

| 자리 | 거부한 것 | 사유 (코드에 적힌 것) | 누가 대신 하나 |
|---|---|---|---|
| `parse._table_styles` `parse.py:553` | **`basedOn` 사슬을 걷지 않는다** (D-90) | "사슬을 걷는 순서와 층을 덮는 규칙이 곧 정책이고 그것은 패스의 일이다" (`ir0.py:713` 에도 같은 말) | `dla/borders.py:134 sheet_of` — "**`basedOn` 사슬을 여기서 걷는다**" (`:137`) |
| 같음 `parse.py:556` | **`w:tblStylePr` 를 정렬하지 않는다** | "종류의 우선은 ECMA-376 이 정하지만 그 목록도 패스가 가진다 — 여기서 정렬하면 reader 가 우선을 정하는 셈이 된다". `cond` 는 **문서 순서**다 (`ir0.py:725`) | `borders.COND`(`borders.py:73`)가 ECMA-376 순서를 가진다 |
| `parse.py:364` | `w:pict`(VML)를 해석하지 않는다 | "원문만 남긴다" → `ir0.Math` | — (F-4) |
| `ir0.Embed` `ir0.py:366` | **OLE 개체의 내용을 읽지 않는다** | "`word/embeddings/` 를 열면 reader 의 전사 범위가 넓어지고 IR₀ 스키마가 바뀐다. 그 결정은 발주처 문서에서 빈도가 확인된 뒤로 미뤘다" (F-34) | — |

### 9-2. Emitter 가 거부한 것

| 자리 | 거부한 것 | 사유 |
|---|---|---|
| `emit.py:738-739` | **테두리 층을 다시 합성하지 않는다** (D-92) | "근거는 DLA 가 판정해 attrs 로 보냈다 (D-05)". 보는 것은 `head_src` 한 칸이다 (`:761`) |
| `emit.py:923-927` | **라벨 어휘(`kind`)를 다시 읽지 않는다** (D-91) | "`unwrap` 이 정한다". `degenerate_*` 인데 `unwrap` 이 없으면 **표로 낸다** |
| `emit.py:41-53` | 장식 아이콘 제거 | "가를 선언 신호가 없다." 측정: `wp:inline`/`anchor` 넷 다 inline · `docPr/@descr`·`@title` **문서 전체 0건** · "두 변 40px 미만" 은 정답지에 맞춘 수치 임계값 |
| `emit.py:55-60` | `MONO` 를 판정으로 쓰는 것 | "OOXML 에는 '이 글꼴은 고정폭이다' 라는 선언이 없다 — **사전이고 판정이 아니다**" |
| `emit.py:431-434` (`lead`) | 문단이 자기 자리를 아는 것 | "부르는 쪽이 자리를 알고, 문단은 자기 글자만 본다" |

### 9-3. 임계값을 거부한 자리

| 자리 | 거부한 것 | 사유 (코드에 적힌 것) | 뒤집으려면 |
|---|---|---|---|
| `captions.attribute` | 빈 문단을 **몇 개까지** 건너뛸지 | "20개 전부 대상이 색인 ±1 에 붙어 있고 빈 문단이 끼는 사례가 0건. 몇 개까지는 임계값" | 빈 문단이 끼는 사례의 **분포** |
| `tables.py:74-77` | 격자 증거에서 장식 아이콘 판정(두 변 40px 미만) | "걸러낼 대상이 0개" | 장식 아이콘이 표에 든 사례 |
| `captions.py:61-63` | 캡션 대상에서 장식 이미지 배제 | "`tables.py` 가 장식 아이콘 판정을 미룬 것과 같은 이유" | 같음 |
| `quotes.label` | 들여쓰기 **절대값** | "최빈값은 그 문서가 스스로 말한 기준선" | — (설계 의도) · **D-169 뒤 이 자리가 없다** — 들여쓰기로 인용을 추론하지 않는다 |
| `captions.py:218` | 낱말 목록 확장 | "넓히면 낱말 목록이 자라고, 자란 만큼을 반증할 오라클이 없다" | 괄호꼴 **30건** 측정됨 — 오라클만 없다 |
| `segments.py:22-24` | **빈 행을 자르는 근거로** | "빈 행에서도 자르면 빈 행만으로 된 구간이 사라지거나 생겨 수가 양쪽으로 흔들린다" (DC-2: +79 / −163) | — |
| `segments.py:17-20` | 선(괘선)으로 드러나는 **숨은 병합** | "측정에서만 쓰고 여기서는 쓰지 않는다 (T1b-1 의 실패 모드: 머리 행만 세로선을 가진 표가 통째로 1열로 접힌다)" | — |
| `pages.py:294-296` | 캐시가 있는 문서에서 **빠진 경계 메우기** | "보충안은 아직 채택하지 않았다" (`PAGE_CRITERION.md` §6) | — |
| `heights.py:22-24` | `A`(Ambiguous) 글자 폭 | 코퍼스 글자의 **20.3%**. `0.5` 로 두고 민감도로 검증 | — |
| `numbers.py:24-29` | 같은 `abstractNumId` 를 가리키는 `w:num` 사이에 번호가 이어지는지 | "Word 정답으로 확인하지 못했다 — `pc_productivity_vol3` 에 그 꼴이 없다". 코퍼스에 85개·40문서 (N-1) | Word 정답 |

### 9-4. 신호를 만들어 두고 쓰지 않는 자리

| | 지금 | 쓰면 무엇이 되나 |
|---|---|---|
| `stats.size_tiers` · `size_tier()` | 계산해서 **DLA 덤프에만** 찍는다. 판정 코드 호출 **0건** (F-19) | 제목 **수준**의 둘째 축. `L1_naive_spec` 에서 합성 크기가 정답 수준과 **1:1**(40→h1·30→h2·25→h3·22→h4) |
| `inferred_tier` 의 수준 | 번호 세그먼트 없으면 **무조건 0** | 번호도 선언도 없는 제목의 인접 쌍 **571** 중 **195**(34.1%)가 크기 서열이 다르다 (인용) |
| `stats.space_tiers` | `== 0` 만 본다 (`headings.py:211`) | 서열 전체 |
| `TableLabel.bands`·`segs`·`titles` (DC) | **분석용.** Emit·Materialize 가 읽지 않는다 (D-58) | 표 구간 단위 청킹 |
| `TableLabel.canon`·`cprime`·`repeat`·`logical` | 나란히 둔 **둘째 의견**. 이관은 T2-2 이후 (D-49) | 표 종류 판정의 교체 |
| `attrs` 의 `page_span` | 싣지만 읽는 자리가 없다 | 블록이 걸친 쪽 범위 |
| `attrs` 의 `rows`·`cols`·`lvl_text` | 싣지만 읽는 자리가 없다 (`grep` 로 확인) | — |
| `Move.reason` 의 `grid` | 닫힌 집합에만 있고 기록 0건 (`materialize.py:49`) | 격자 재배치 |
| `TocLabel.gallery` | **기록만 한다** — 판정에 쓰지 않는다 (D-67) | 목차 자신의 제목 판정 |
| `Verdict.geometry`·`cached_low` | 계산하고 표시만 | 추정 신뢰도의 소비 |
| `blocks.BlockLabel.anchored` | Materialize `_anchor` 만 읽는다 | |

### 9-5. 패스가 **아예 없는** 정책 (인용 — 외부 측정)

| 현상 | 지금 | 규모 | ID |
|---|---|---|---|
| 캡션 괄호꼴 `[그림1. …]` | `_PATTERN` 이 줄 머리 접두어만 | 캡션 꼴 110 중 **32** 놓침 (괄호 30) | §3-7 |
| 미주 출력 | IR₀ 전사만. `emit.py:1086` 이 `footnotes` 만 낸다 | 1문서 | F-5 |
| 주석 출력 | 같음. 명세는 `Unsupported` 인데 I8 검사기는 출력을 기대 | 8건 | F-5 |
| VML 그림 | `ir0.Math` 로 담겨 출력 0 | A 2 · C 3문서 | F-4 |
| 투명 포장 원소 | 자식을 통과시키지 못한다 | 2,109자 | F-6 |
| 앵커 escape | 목적지를 그대로 넣는다 | 1문서 17앵커 (우리 코퍼스는 `anchor` 0건) | F-17 |
| 제목·캡션 안의 그림 | 두 분기가 `shots` 를 버린다 (`emit.py:450`·`:459`) | 24문서 · 36개 | F-3 |
| 본문 파트 이름 | `word/document.xml` 하드코딩 (`parse.py:997`) | 300문서 중 **유일한 변환 실패** | F-11 |
| 미디어가 `word/` 밖 | 출력이 없는 파일을 가리킨다 | 1문서 2개 | F-7 |
| 파트 안 표 셀에 라벨 없음 | 우리 코퍼스에서 **지금도 빨간불**이다 | **2문서** (`60329` · `tdf81345`) · 위반 6건 | F-14 |

**고친 것**: 목차가 제목이 되는 것(F-8)은 D-67 로 닫혔고, 각주 짝짓기
(F-1)는 D-62 로, 빈 양식 표 해체(F-9)는 D-27 로, 키-값 표가 `abstract` 로
해체되는 것(F-2)은 D-28 로 닫혔다 (`DEFECTS.md` 의 대응표).

### 9-6. Layer 2·3 유보 — `AGENTS.md` §5 가 미뤘다 (고치지 않는 것이 맞다)

병합 셀 · Word 차트 · 수식 · 각주 · 텍스트 상자 · 다단 편집 · 변경 추적

---

## 10. `TUNED_ON` 전수 — 어느 픽스처를 보고 만든 규칙인가

`04_check/labels.py:96 _tuned` 가 **세 모듈**(`captions`·`headings`·`tables`)의
것을 모아 낸다. **한 픽스처가 여러 규칙의 근거로 올라오면** 일반 규칙이
아니라 그 픽스처의 사본을 쓰고 있다는 신호다.

```
captions   caption_direction_convention   L1_naive_spec body[56]
captions   grid_column_above              L1_naive_spec body[44]
headings   in_table_unwrapped             sample body[1] · sample body[5]   ← 낡았다
headings   inferred_tier_번호없음            sample body[1] · sample body[5]
tables     separator_column               sample body[3]
```

**`in_table_unwrapped` 는 낡은 항목이다** (`headings.py:62`). 그 이름이
가리키는 규칙("해체 대상 표의 셀 안에서도 추론한다")은 **D-72 가 없앴는데**
`TUNED_ON` 항목이 남아 있다. 과적합 노출 표가 **없는 규칙을 세고 있다.**

**`dla/pages.py:48` 에도 `TUNED_ON` 이 있고 `_tuned` 가 모으지 않는다** —
`section_break`(`L2_complex_spec body[82]`·`body[89]`) ·
`cache_head_and_mid`(`sample body[7]`·`body[29]`). 모으는 모듈 목록이
`labels.py:104` 에 손으로 적혀 있어 새 모듈이 자동으로 들어오지 않는다.

**`sample` 이 다섯 자리(`body[1]`·`body[3]`·`body[5]`·`body[7]`·`body[29]`)로
네 규칙을 떠받친다** — `pages.py` 것까지 세면 그렇다. 그런데 `sample` 답안은
채점 오라클이 아니다 — 원문과 어긋난 자리가 측정돼 있고(D-20) `coarse` 로만
본다.

적혀 있지 **않은** 것도 있다. D-28 로 없앤 `abstract` 규칙은 `TUNED_ON` 에
항목이 없었고 근거가 `sample body[5]` 하나였다.

---

## 11. 불변식과 검사기

| 불변식 | 무엇 | 검사기 | 우리 20문서 (실측) | 외부 314문서 (인용) |
|---|---|---|---|---|
| **I1′** | `text(IR₁) = σ(text(IR₀))` | `invariants.py` | **F-14 2문서** | 21문서 위반 |
| **I2** | 문단마다 라벨 **하나** | `invariants.py` | **F-14 2문서** | 20문서 |
| **I3** | 선언 불변 — 추론이 선언을 덮지 않는다 | `invariants.py` | **0** | **0** |
| **I3-P** | `B₀ ⊆ B₁` — `P₁` 이 더하기만 한다 | `pages.py` | **0** | — |
| **I4** | 추적성 | `invariants.py` | **F-14 2문서** | 20문서 |
| **I5′** | **선형 확장 무관성** — 7,216 확장 중 상시 197이 바이트 동일 | `order.py` | **0** (20문서 전부 · 간선 17/17 포획) | **0** |
| **I6** | 트리 적형성 | `invariants.py` | **0** (F-13 은 "낡은 항목") | 14문서 |
| **I8** | 출력이 글자를 잃지 않는다 | `emitted.py` | — | 보정 뒤 10문서 · **본문 0** |

`invariants.py` 의 **알려진 실패**(D-61)는 지금 **F-14 6건 · 2문서**뿐이고,
`F-13`·`F-16` 은 **낡은 항목**(경고, 종료코드에 넣지 않는다)으로 나온다 —
우리 코퍼스에서 더는 걸리지 않는다는 뜻이다.

### 검사기 **22종** (`AGENTS.md:174-176` 의 상시 목록)

`roundtrip` `headings` `tables` `numbering` `rels` `order` `captions`
`invariants` `snapshot` `labels` `ir1` `emitted` `output` `golden`
`coarse` `robust` `pages` `once` `segs` `fields` `tocs` **`borders`**

`04_check/*.py` 는 **25파일 · 6,816줄**이고, 상시 22종이 6,105줄이다.
목록에 없는 셋: `canon.py`(정규형 격자 검사 — T2-1·D-49) ·
`dump_ir0.py`(읽기 전용 도구) · `style_effect.py`(측정 도구).
**`AGENTS.md:116` 은 아직 "21종" 이라고 적는다** — §3(54줄)과 §7(173줄)은
22종이다. 이 문서의 범위가 아니므로 고치지 않고 보고한다.

> **`coarse` 는 게이트가 아니다.** `main()` 이 항상 `return 0`
> (`coarse.py:421`). 지금 `sample` 에서 **불일치 23건**·캡션 귀속 **0/5** 를
> 보고하면서 통과한다. 그중 하나가 `Figure 1. 잔여 열량과 시행 계획` 이
> 캡션 대신 제목으로 나오는 것이다.

동결 3중: `04_check/snapshots/` 의 `dla.labels.txt`(Λ **1,439줄**) ·
`ir1.order.txt`(**1,693줄**) · `hashes.txt`(**20줄** = 코퍼스 문서 수) +
`*.ir0.json` **3개**. (`588ca61` 이 D-92 가 빠뜨린 갱신을 넣은 뒤의 값이다.)

---

## 12. 숫자

| | |
|---|---|
| 제품 코드 | **31파일 · 9,777줄** (`emit.py` 1,116 · `parse.py` 1,042 · `ir0.py` 749 · `materialize.py` 653 · `omml.py` 473 · `captions.py` 465 · `tables.py` 436 · `borders.py` 422 · `pages.py` 397 · `pipeline.py` 364 · `tree.py` 324 · `canon.py` 320) |
| └ `dla/` | **16파일 · 4,042줄** |
| 검사기 | **25파일 · 6,816줄** (상시 22종 6,105) |
| 하네스 | 14파일 · 2,837줄 |
| 하네스 점수 (4문서) | 0.955 · 0.959 · 0.966 · 1.000 (`DECISIONS.md` "현재 수치") |
| └ 기능 항목 | **31/35** (+2 부분) — F10 으로 32→31, `features.md` 와 골든이 서로 다른 것을 요구한다 |
| └ 절 경로 정확도 | **4문서 전부 1.0000** (59/59 · 63/63 · 76/76 · 76/76) · `golden.py` 결함 **0줄** · 확인 목록 어긋남 **0건** — 이번에 돌려 확인했다 |
| └ 정답지 유사도 | 0.9806 · 0.9819 · 0.9899 · 0.9997 (`golden.py`, 이번에 돌린 값) |
| └ 남은 차이의 74–99% | **frontmatter 2/6** (`source_file`·`doc_title` 만 낸다 — `emit.py:1039-1041`) |
| 우리 코퍼스 | `00_test/**/*.docx` **20문서** (커밋 12 + 증인 8) |
| 외부 검증 (인용) | 315문서 중 **314 변환** (실패 1 = F-11) |
| I5′ | 패스 11 · 순열 39,916,800 · 선형 확장 **7,216** · 상시 197 · 어긋남 **0** |
| 결정성 | 같은 입력 2회 실행 바이트 동일 (`AGENTS.md` §7) |
| 결정 기록 | **D-01 … D-92** (92건) |
| 결함 등록 | **F-1 … F-41** (41건, 빈 번호 없음). `grep -c '^### F-'` 가 **41** 이다 — Q-15 가 F-14·F-15 의 절을 만들고 F-18 의 레벨을 맞춘 뒤로 그 셈과 번호가 일치한다. F-39·F-40·F-41 은 Q-05 가 드러냈다 (2026-12-04) |
