# 파이프라인 전수 지도 — 분기 하나까지

검토용이다. **코드에서 뽑았고 기억으로 쓰지 않았다.** 모든 항목에 파일과
줄을 달았다.

서술과 사유는 `02_docs/DECISIONS.md`(결정 31건) · `02_docs/spec/`(명세) ·
`05_external/DEFECTS.md`(결함 20건)가 가진다. 이 문서는 **지금 코드가 무엇을
하는가**만 적는다.

새 정규화 패스를 제안하려면 **§9(각 층이 거부한 것)** 과 **§8(attrs 사전)**
을 보면 된다 — 접점이 거기다.

---

## 0. 읽는 법

| 기호 | 뜻 |
|---|---|
| `D-NN` | 결정 (`DECISIONS.md`) |
| `F-NN` | 결함 (`05_external/DEFECTS.md`) |
| `I<N>` · `I<N>′` | 불변식 (`spec/invariants.md`) |
| `D0`…`DR` | DLA 패스 이름 (`dla/pipeline.py:ORDER`) |
| 실측 | 우리 코퍼스 10문서 또는 외부 314문서에서 센 값 |

```
.docx (zip)
   │
   ├─ 1. Parse ─────────────► IR₀        전사만. 정책 판단 0
   │     parse.py 509 · ir0.py 512 · styles.py 191 · rels.py 120
   │     numbering.py 152 · charts.py 171 · omml.py 473
   │
   ├─ 2. DLA 8패스 ─────────► 라벨       라벨만. 구조 변경 0 · 전역 상태 0
   │     dla/ 10파일 1,987줄       의존 간선 15 · 선형 확장 16
   │
   ├─ 3. DR ────────────────► 평면 열     문단당 태그 **정확히 하나**
   │     dla/refined.py 201
   │
   ├─ 4. Materialize 5단계 ─► 재배치      기록된 이동(σ)만
   │     materialize.py 484
   │
   ├─ 5. 트리 ──────────────► IR₁ 트리    묶기만. 순서 보존
   │     ir1/tree.py 310           Group 7종
   │
   └─ 6. Emit ──────────────► Markdown   폴드. 자기 노드만 본다
         emit.py 806 · __main__.py 68 (미디어 바이트)
```

## 1. 층별 계약

| 층 | 할 수 있는 것 | **할 수 없는 것** | 지키는 불변식 |
|---|---|---|---|
| Parse | OOXML → IR₀ 전사 | 정책 판단 일체 | — |
| DLA | 라벨 붙이기 | 구조 변경 · 전역 상태 · 다른 패스 라벨 읽기(의존 선언 없이) | I2 · I5′ |
| DR | 태그를 한 열로 | 묶기 | I2 |
| Materialize | 순서 변경 · 묶음 · attrs 싣기 | 기록 없는 이동 | I1′ · I4 |
| 트리 | 묶기 | 순서 변경 · 노드 버리기 | I6 |
| Emit | 직렬화 | 이웃 노드 읽어 판단 · 구조 변경 | I8 |

---

## 2. 단계 1 — Parse → IR₀

### 2-1. 파트를 찾는 법

| | 자리 | 방법 |
|---|---|---|
| 본문 | `parse.py:478` | **이름 `word/document.xml`** ← F-11. 루트 관계를 보지 않는다 |
| 딸린 파트 | `parse.py:491` | `_RELS.by_kind("word/document.xml", _PART_KINDS)` — **관계 타입** |
| `_PART_KINDS` | `parse.py:46` | `header` `footer` `footnotes` `endnotes` `comments` |
| 차트 | `parse.py:470` | `word/charts/*.xml` 이름으로 |
| 미디어 바이트 | `__main__.py:33` | `parse.part(src, target)` — 관계 Target 을 `word/` 기준으로 푼다 ← F-7 |

### 2-2. 속성 전사

```python
_GROUPS = {pPr, rPr, tblPr, tcPr, trPr}        # parse.py:49
_prop(node) = (attrs 정렬, 자식 재귀)            # parse.py:57 — 손실 0
```
속성은 묶음 이름을 접두어로 붙여 담는다 — `"pPr/spacing"` · `"rPr/sz"`.

### 2-3. 스타일 합성 (`styles.py`)

| | |
|---|---|
| 합성하는 속성 | `sz` · `b` · `spacing/before` · `outlineLvl` · `keepNext` · `name` (`styles.py:164-188`) |
| 합성하지 않는 속성 | `color` 등 — "문단이 직접 선언하는 것과 겹친다" (`styles.py:25`) |
| `basedOn` 체인 | 최대 `_MAX_CHAIN` 번. 끊기면 `broken=True` |
| `docDefaults` | **`sz` 만** 읽어 `Styles.default_size` 로 (`styles.py:126-130`). **`b` 는 읽지 않는다** |
| 실측 | 체인이 "다섯 중 넷에서 한 칸 만에 끊긴다" (`styles.py:52`) |

### 2-4. IR₀ 노드 21종 (`ir0.py`)

```
인라인  Run · Drawing · Math · Hyperlink · Break · Tab · FootnoteRef · Sdt
블록    Paragraph · Table · Row · Cell · Sdt
문서    Document · Section · Part
보조    Prop · Length · StyleRef · NumRef
차트    Chart · Series · Axis · Point · Cache
```

### 2-5. 전사 구멍 (측정됨)

| 원소 | 지금 | 규모 | ID |
|---|---|---|---|
| `w:pict` (VML) | **`ir0.Math` 로 담는다** (`parse.py:173`) | A 2문서 · C 3문서 | F-4 |
| `w:customXml` | 통과 못 함 | 101자 (전부) | F-6 |
| 중첩 `w:smartTag` | 통과 못 함 | 1,341자 | F-6 |
| `w:docPartBody` | 통과 못 함 | 667자 | F-6 |
| 텍스트 상자 | 통과 못 함 | 11,790자 | Layer 2·3 유보 |
| 변경 추적 | 통과 못 함 | 573자 | Layer 3 유보 |

**메운 것 (D-33 · 2026-11-23)**

| 원소 | 지금 | 규모 |
|---|---|---|
| `w:lastRenderedPageBreak` | **`Paragraph.page_marks`** 로 담는다 — `text` 기준 글자 offset (`parse.py:_run`) | 외부 2,522 · 우리 2 |
| `w:sectPr/w:type` | **`Section.kind`** (`parse.py:_section`) | `continuous` 2 (`L2_complex_spec`) |
| `w:sectPr` 이 붙은 자리 | **`Section.at`** — block 번호. `-1` 이면 본문 끝 (`parse.py:_sections`) | 문단에 붙은 것 178 · 35문서 |

`sectPr` 의 나머지(`pgSz`·`pgMar`·`cols`·머리말/꼬리말 참조)는 **문단에
붙은 경우 `props["pPr/sectPr"]` 에 이미 통째로 들어 있었다** — `_props`
가 `w:pPr` 을 재귀로 담기 때문이다. 구멍은 본문 끝 `sectPr` 과 자리뿐이었다.

---

## 3. 단계 2 — DLA 8패스

### 3-0. 의존 그래프 (`pipeline.py:51-81`)

```
D0 ──┐
     ├──► D3 ──┬──► DB ──► DQ ──┐
D1 ──┘         │                 ├──► DR
     ├──► D7 ──┴──► D7b ─────────┘
     └──────────────▲
```

| 간선 | 왜 진짜 의존인가 |
|---|---|
| `D0 ≺ D3` | 기준값(`body_size`·`median_len`·`space_tiers`)이 필요 |
| `D1 ≺ D3` | 해체 대상 표의 **셀 안에서도** 제목을 판정한다 (D-15) |
| `D1 ≺ D7b` | 격자 안의 캡션은 같은 열 위 셀을 본다 — 어느 표가 `grid` 인지 알아야 |
| `D7 ≺ D7b` | 앞뒤 양쪽이 후보일 때 **방향 관례**로 고르고, 그 근거에 D7a 간선이 들어간다 |
| `D3·D7·D7b ≺ DB` | 이미 붙인 자리를 건너뛰어야 태그가 둘이 되지 않는다 (I2) |
| `D3·DB ≺ DQ` | 제목·목록·artifact 를 인용 대상에서 빼야 |
| 전부 `≺ DR` | 합치는 패스 |

**`D3 ≺ D7b` 는 적지 않는다.** D7b 의 제외 조건이 `headings.declared_tier`
(IR₀ 의 `outlineLvl`·`w:name`)이고 D3 의 **라벨이 아니다** — 거짓 제약을
적으면 I5′ 의 선형 확장 수가 줄어 검증력이 떨어진다.

---

### 3-1. D0 — 문서 기준값 (`stats.py:133 measure`)

상수가 없다. 전부 **문서 내 비교**다.

| 값 | 계산 | 쓰는 곳 |
|---|---|---|
| `body_size` | 본문 문단 런의 **글자 수 가중 최빈값**. 동점이면 **작은 쪽** | `is_candidate` 의 `bigger` |
| `median_len` | 본문 문단 길이 중위값. **목록·빈 문단 제외** | `is_candidate` 의 길이 배제 관문 |
| `size_tiers` | `body_size` 보다 큰 크기를 큰 것부터 `0,1,2…` | **판정 코드 호출 0건** ← F-19 |
| `space_tiers` | 문단 앞 간격(`>0`)을 큰 것부터 `0,1,2…` | `is_candidate` 의 `space_tier == 0` |
| `default_size` | `docDefaults` 의 `sz` | 크기 낙하의 마지막 지점 (D-31) |

**실효 크기 사슬** (`stats.py:36 _run_size`):
```
런 직접 rPr/sz  →  런의 rStyle.size  →  문단의 pStyle.size
                (그 끝은 styles.py 가 basedOn 체인으로 채운 값)
para_size(para, default_size=None)         ← stats.py:58
    런들의 max  →  para.style.size  →  default_size
```
`measure()` 는 런 없는 문단의 스타일 크기를 **가중 0 으로** 등록한다 (D-31).
`para_size()` 의 기본 호출은 `default_size` 를 넘기지 않으므로 **여전히
비대칭**이다 — `size_tier(para_size(p)) is None` 이 "본문 크기 이하" 를 뜻하지
않는다.

| 실측 (외부 314문서) | |
|---|---|
| `size_tiers` 채워진 문서 | 151 (48.1%) |
| 서열 개수 분포 | 0단 163 · 1단 80 · 2단 30 · 3단 18 · 4단 12 · 5단+ 11 |
| `docDefaults sz` 있는 문서 | 220 (70.1%) |

---

### 3-2. D1 — 표 분류 (`tables.py:274 classify`)

**판정 순서**. 앞이 이기면 뒤를 보지 않는다.

```python
rows, cols = dimensions(table)             # tables.py:131
if rows == 1:                   → degenerate_row  "R_eff=1"        structural
elif cols == 1 and rows >= 2:   → degenerate_col  "C_eff=1"        structural
elif _all_columns_have_picture: → grid            "모든 열에 그림 또는 차트"  inferred
elif separator_column(t) is not None:
                                → key_value       "구분자 열 c%d"   inferred
else:                           → data            "증거 없음"      inferred
```

| 보조 술어 | 자리 | 규칙 |
|---|---|---|
| `dimensions` | `tables.py:131` | `R_eff` 는 `vMerge=continue` 만으로 된 행을 뺀다 · `C_eff` 는 행별 셀 수의 **최대** |
| `_all_columns_have_picture` | `tables.py` | 열마다 `Drawing` 또는 `Chart` 가 있는가 — 불리언 |
| `separator_column` | `tables.py` | 폭 ≥ 3 ∧ 머리 행 없음 ∧ **비어 있지 않은 칸이 모두 구분자 셀** ∧ **짝 조건**(구분자 칸 비어있지않음 ⟺ 왼쪽 키 칸 비어있지않음) ∧ 좌우 열이 구분자 열이 아님 |
| `_wordy` | `tables.py:170` | 유니코드 범주 `L*` 또는 `N*` 가 하나라도 — **낱말 목록 아님** |
| `header_row` | `stats.py:172` | DLA 와 Materialize 가 **같은 함수**를 본다 |

**없앤 규칙 둘**:

| | 언제 | 왜 |
|---|---|---|
| `글자 있는 행 = 1 → degenerate_row` | **D-27 로 제거** | 명세가 "셀 글자를 읽지 않는다"고 적었고, 외부 13건이 전부 빈 양식 표였다 |
| `최대 셀 > 나머지 합 ∧ 문단 2+ → abstract` | **D-28 로 제거** | 선언된 목적("한 절 포장")에 구조적으로 닿지 않았다. 외부 41건 중 한 절 포장 0 |

**두 속성이 갈린다** (`ir1_schema.md` · `pipeline.py:125`):

| 라벨 | `unwrap` (격자 제거, Emitter) | `promote_cells` (셀 승격, D3) |
|---|---|---|
| `degenerate_row` `degenerate_col` `grid` | 예 | 예 (`_PROMOTE`) |
| `key_value` | 예 | **아니다** |
| `data` | 아니다 | 아니다 |

`key_value` 를 `_PROMOTE` 에 넣었을 때 `sample body[3]` 의 값 둘
(`2026. 01 ~ 2026. 09` · `2026. 09.30`)이 번호 세그먼트로 읽혀 제목이 됐다.

| 실측 | 우리 코퍼스 35표 | 외부 314문서 576표 |
|---|---|---|
| `data` | 26 | 408 (70.8%) |
| `degenerate_row` | 4 | 154 (26.7%) |
| `degenerate_col` | 1 | 13 (2.3%) |
| `grid` | 2 | 1 (0.2%) |
| `key_value` | 1 | 0 |

`TUNED_ON = {"separator_column": ("sample body[3]",)}` (`tables.py:162`)

---

### 3-3. D3 — 제목 (`headings.py`)

#### 경로 둘. **선언이 먼저고, 선언이 있으면 추론을 묻지 않는다.**

```python
# label() — headings.py:167
tier = declared_tier(site)
if tier is None:
    if not is_candidate(site, stat, layout):  continue
    tier = inferred_tier(site)
...
level = tier - min(tier) + 1        # 마지막에 한 번만 정렬
```

#### `declared_tier` (`headings.py:79`) — 위에서부터 이기는 사슬

| 순 | 근거 | 눈금 | 비고 |
|---:|---|---|---|
| 1 | `para.outline` (**문단 직접** `outlineLvl`) | 그 값 | ← **F-18**. 선언 184 중 109(59.2%)가 추론과 불일치 |
| 2 | `para.style.outline` (스타일 `outlineLvl`) | 그 값 | |
| 3 | `w:name` `heading N` | `N - 1` | |
| 4 | `w:name` `title` | `_TOP` = `-1` | |

**`outlineLvl` 이 스타일 이름보다 먼저다.** 충돌은 외부 299문서에서 2건·
1문서(합성 픽스처)이고 **실문서 200건에서 0건**이라 바꾸지 않는다 (D-29).

#### `is_candidate` (`headings.py:94`) — 배제는 AND, 인정은 OR

```python
# 배제 — 하나라도 걸리면 후보 아님
not text.strip()                                   # 글자 없음
para.numbering is not None                         # 워드 목록
site.in_table and 해체 대상 표가 아님                 # 데이터 표의 칸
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

**뺀 신호**: `site.path == first`(문서의 첫 문단) — **D-30 으로 제거**.
외부 70문서에서 제목 68개가 사라졌고 실문서 31건 라벨로는 제목 18 ·
캡션 오분류 2 · 제목 아님 11 이었다.

**인정 신호가 다섯인 이유** (docstring 실측):
```
L1_spec02        keepNext 12건이 떠받친다. 간격은 전 문서가 None
L1_naive_spec    keepNext·굵게·크기 전부 0. 간격 서열만 남는다
L2_math_spec     keepNext 가 전부 떠받친다
```

#### `inferred_tier` (`headings.py:147`)

```python
번호 세그먼트가 있다  →  len(group(1).split(".")) - 1
없다               →  0, "번호없음"       ← 크기·간격을 쓰지 않는다
```

전에는 번호 없는 후보를 `-1`(최상위)로 봤고, **쓰이자마자 틀렸다** —
`sample` 의 `보고`·`Abstract :`·`Keywords :` 셋이 최상위를 주장해 번호 절이
한 칸씩 밀렸다. 그래서 번호 세그먼트의 최상위와 **같은 눈금**을 준다.

| 실측 | |
|---|---|
| 우리 코퍼스 제목 | 95개 |
| 외부 314문서 제목 | 8,319개 (선언 4,143 · 추론 4,176) |
| 선언 중 문단 직접 `outlineLvl` | 184 (41문서) |

---

### 3-4. D7 — 캡션 귀속, **선언 경로** (`captions.py:157 attribute`)

캡션인지는 **선언에서만** 온다 — `StyleRef.key == 'caption'`. `styleId` 를
보지 않는다(같은 `w:name` 이 문서마다 다른 ID 를 갖는다).

```
caption 스타일 문단  ∧  앞 형제가 표            →  table    "앞 블록이 표"
                    ∧  앞 형제가 이미지 문단     →  figure   "앞 문단이 이미지"
                    ∧  뒤 형제가 표            →  table    "뒤 블록이 표"
                    ∧  뒤 형제가 이미지 문단     →  figure   "뒤 문단이 이미지"
                    그 외                     →  target="" (kind 도 빈 문자열)
```

| 설계 | 근거 |
|---|---|
| **앞을 먼저** 본다 | 선언 캡션 20개 중 **19개가 대상 아래**에 있다. 순서가 갈리는 자리는 `L2_complex body[76]` 하나이고 정답지와 맞는 것이 앞이다 |
| 종류를 **대상에서** 읽는다 | 캡션 글자(`표`·`그림`)에서 뽑지 않는다 — 그러면 낱말 목록이 판정 근거가 되고 그것이 D7b 의 일이다. 교차검증: 구조에서 읽은 종류가 글자와 **20/20 일치** |
| 차트도 대상 | `00_test/Chart/` 다섯 문서의 캡션 16개가 전부 차트를 가리킨다 |
| 빈 문단을 건너뛰지 않는다 | 20개 전부 대상이 색인 `±1` 에 붙어 있고 빈 문단이 끼는 사례가 **0건**. 몇 개까지 건너뛸지는 임계값이다 |
| 대상을 못 찾으면 비운다 | **못 찾았다는 사실이 정보다.** 실측 0건 |

상수가 없다 — `style.key == 'caption'`(불리언) · 형제 색인 `±1`(구조) ·
노드 타입(불리언).

---

### 3-5. D7b — 캡션, **글자 패턴 경로** (`captions.py:378 pattern`)

**추론이다.** I3 의 보호를 받지 않는다.

```python
_PATTERN = re.compile(r"^\s*(표|그림|Table|Figure|도|사진)\s*\d")   # :209
_NUMBER  = r"^\s*(?:표|그림|Table|Figure|도|사진)\s*(\d+(?:[-.]\d+)*)"  # :220
_TABLE_WORDS = ("표", "Table")                                    # :231
```

대상: `_declared(site)` 가 거짓이고 `_PATTERN` 에 맞는 문단. **실측 13건.**

`_declared` (`captions.py:273`) = 캡션 스타일이거나 `headings.declared_tier`
가 있는 문단. **라벨을 읽지 않고** IR₀ 의 `outlineLvl`·`w:name` 만 보는
순수 함수다 — 그래서 `D3 ≺ D7b` 가 아니다.

#### 3단계 알고리즘

```
1단계  후보를 모은다 (고르지 않는다)
         접두어가 표 계열  →  want = (table,)
         그 밖            →  want = (figure, chart)
         앞(-1) · 뒤(+1) 를 **대칭으로** 본다 → hits
         hits 가 비면  _column_above  (격자면 같은 열 **바로 위** 셀)

2단계  모호하지 않은 간선(len(hits)==1)만으로 **방향 관례**를 센다
         convention(declared, resolved)    captions.py:345
         계열마다 따로 센다 — 한 문서가 표는 위, 그림은 아래인 경우가 실제로 있다

3단계  라벨을 낸다
         hits 1개     →  간선. "패턴 + {앞|뒤} 블록이 {kind}"
         hits 2개     →  관례로 고른다. 관례가 ⊥ 면 target="" · "관례 ⊥"
         hits 0개     →  target="" 이지만 **kind 는 접두어가 말한다**
```

`_FAMILY = {table: 표 계열, figure: 그림 계열, chart: 그림 계열}` (`:255`)

| 왜 대칭인가 | D7a 가 앞을 먼저 보는 것은 "19/20이 아래" 라는 실측이 있어서다. D7b 에는 그 실측이 없으므로 한쪽을 먼저 보면 **근거 없는 편향**이 된다 |
|---|---|
| 왜 `kind` 는 채우나 | 비우면 Emitter 가 표 캡션을 그림 서식으로 낸다 — 실측 `sample body[18]` 의 `Table 2` 가 기울임으로 나왔다 |
| 왜 관례가 ⊥ 면 비우나 | 모호한 자리를 **문서 밖의 추측으로 메우지 않는다** |

```python
TUNED_ON = {                                           # captions.py:244
    "grid_column_above":            ("L1_naive_spec body[44]",),
    "caption_direction_convention": ("L1_naive_spec body[56]",),
}
```

**패턴이 놓치는 꼴** (외부 실측 — 캡션 꼴 110 중 32 놓침):

| 꼴 | 건수 | 왜 |
|---|---:|---|
| `[그림1. …]` 괄호 | **30** | `^\s*` 다음에 접두어를 요구하므로 여는 괄호에 막힌다 |
| `S3 Table. …` | 1 | 번호가 낱말 **앞** |
| `Fig. S2 …` | 1 | `Fig` 가 낱말 목록에 없다 |

`captions.py:216` 이 **왜 넓히지 않았는지** 적어 두었다 — "넓히면 그 순간
부터 낱말 목록이 자라고, 자란 만큼을 반증할 오라클이 없다."

---

### 3-6. DB — 블록 종류 (`blocks.py:113 classify`)

다른 패스가 태그하지 않은 문단을 **전부** 태그한다. IR₀ 선언만 본다.

```python
num = para.numbering
if num is not None and num.num_id != "0":      → list    (bullet|ordered)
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
| `numId == "0"` | OOXML 에서 **"목록에서 제거"** 다. 빼지 않으면 목록이 아닌 문단이 목록이 된다 |
| `artifact` | **표시만 하고 남긴다.** 지우면 I1(텍스트 보존)이 깨진다 |
| `anchored` | IR₀ 가 유도한 값을 **나르기만** 한다 |
| 목록 attrs | `lvl` · `num_id` · `lvl_text` 를 싣는다 |

실측 (우리 코퍼스): `text` 557 · `list` 52 · `math` 49 · `artifact` 46 ·
`chart` 26 · `figure` 22.

---

### 3-7. DQ — 인용 (`quotes.py:label`)

**선언 하나와 문서 내 서열 하나.**

```python
style.key == 'quote'               →  source="declared"   "style=quote"
왼쪽 들여쓰기 > 본문 최빈값           →  source="indent"     "들여쓰기 %d > 최빈값 %d"
```

| | |
|---|---|
| 대상 | `container == "body"` ∧ `taken` 에 없음 ∧ 글자 있음 (`_plain`) |
| `taken` | D3 의 제목 + DB 의 `list`·`artifact` |
| 들여쓰기 | `leftChars`(1/100자 → ×2.4 twip)가 `left` 를 **덮는다**. `firstLine` 은 쓰지 않는다 |
| 최빈값 동점 | **작은 쪽**을 쓴다 (결정성) |

근거가 둘인 이유 — 정답지의 인용 3건이 **서로 다른 근거**를 가진다.
```
L1_spec02 body[7]    ind left=800   style=''        들여쓰기
L1_spec02 body[46]   ind 없음        style='quote'   선언
L1_naive  body[62]   ind left=504   style=''        들여쓰기
```
실측: 일치 3 · 누락 0 · 초과 0. 열 문서 179문단 중 들여쓰기가 0이 아닌 것이
**2개**라 최빈값은 전부 0 이고 "최빈값보다 크다" 가 사실상 "0이 아니다" 다.

---

### 3-8. DR — 평면 열 (`refined.py:132 build`)

#### 덮어쓰기 우선순위 — 낮은 것부터 넣어 높은 것이 덮는다

```
DB(블록)  →  DQ(인용)  →  D1(표)  →  D7/D7b(캡션)  →  D3(제목)
                                                      ▲ 가장 높다
```
"한 문단이 캡션이면서 인용일 수 없고, 캡션 쪽이 더 구체적이다."

#### 근거 등급 (`provenance` · `evidence`)

| 태그 | provenance | evidence |
|---|---|---|
| `list` `math` `artifact` | `schema` | 1 |
| `chart` `figure` | `heuristic` | 2 |
| `text` | `""` | 0 |
| `table` structural / inferred | `schema` / `heuristic` | 1 / 2 |
| `caption` declared / pattern | `style` / `heuristic` | `item.count` |
| `heading` 문단outlineLvl / 그 밖 선언 / 추론 | `schema` / `style` / `heuristic` | 1 / 1 / 2 |
| `quote` declared / indent | `style` / `heuristic` | 1 / 2 |

I3(선언 불변)은 `style`·`schema` 만 보호한다.

#### 정렬 키 (`refined.py:88 _sort_key`)

```python
head = 경로에서 [N] 과 .rNcN 을 지운 것
rank = 0            if head == "body"           # 셀도 body 로 시작하므로 같은 묶음
       1+index      if container in _PART_ORDER  # header footer footnotes endnotes comments
       99           그 밖
key  = (rank, head, 경로의 숫자 열)
```
**셀을 본문과 같은 묶음**에 두는 이유: `cell` 을 별 순위로 두면 셀 문단이
본문 전부 뒤로 밀려 읽기 순서가 깨진다 — I1 이 잡았다.

숫자 **열**로 비교해야 `body[2] < body[10]` 이 된다.

---

## 4. 단계 4 — Materialize 5단계 (`materialize.py:425 apply`)

**선언적이다** — 최종 순서를 먼저 계산하고 σ 를 차이에서 도출한다.
기록하는 것은 "**규칙이 자리를 정한** 노드" 이고, 그 때문에 밀려난 노드는
적지 않는다. 그래서 `Move` 는 `before == after` 일 수 있다 — "규칙이 여기
놓았고 자리는 그대로" 라는 뜻이다.

```python
pairs = _pairs(nodes)                      # caption_of 를 양방향 맵으로
final = _arrange(nodes, pairs, moved)      # M2′
final = _anchor(final, anchored)           # M3
final = _extract_nested(final, …)          # M4
final = _rowwise(final)                    # M6
final = _serve(final)                      # 맥락 싣기
```

| 단계 | 규칙 | Move `reason` |
|---|---|---|
| `_pairs` | `caption_of` 양방향. 대상이 열에 없으면 넣지 않는다 | — |
| **`_arrange`** M2′ | **표 계열 캡션은 대상 바로 앞 · 그림 계열은 바로 뒤.** "캡션+대상"을 **한 단위**로 묶고 단위를 원문에서 더 앞선 구성원의 자리에 놓는다. 블록 안쪽으로 재귀 | `caption_of` |
| **`_anchor`** M3 | 떠 있는 그림을 **글자 뒤**로. `attrs.anchor` 에 적는다. IR₀ 는 `[Drawing, Run]` 순이고 정답지는 글자 먼저다 — 둘이 **한 문단 안**이라 노드 순서가 아니라 문단 안 순서가 바뀐다 | `anchor` |
| **`_extract_nested`** M4 | `table/data` 셀 안의 중첩 표를 **바깥 표 단위 뒤**로. 셀에 두면 GFM 으로 못 내고, 셀 안에서 평탄화하면 행·열이 한 칸에 뭉개진다 | `nested_table` |
| **`_rowwise`** M6 | `key_value` 표에 **한 줄 렌더링 표시**(`row_join`). 풀기만 하면 `문서번호`·`:`·`Tech-2026-12121` 이 블록 셋이 되어 키와 값이 끊긴다 (D-18) | **없음** (순서 불변) |
| **`_serve`** | Emitter 가 **자기 노드만 보고** 낼 수 있게 맥락을 `attrs` 로 옮긴다 — `alt`(캡션 글자를 대상에게) · `ref_label`(가리키는 표의 `origin_*` 를 문구로). **새 판정이 아니다** | — |

`check(before, result)` (`materialize.py:459`) 가 σ 재구성을 검산한다 —
I1′ 의 한 조각. 외부 314문서에서 **2건 불일치**(F-16, 캡션–대상 사이의
빈 문단).

**단위로 묶는 이유**: 묶지 않으면 "대상 바로 뒤"라는 자리가 다른 이동에
따라 흔들린다. 묶으면 단위 안은 규칙이, 단위 사이는 원문 순서가 정하므로
계산이 한 번에 끝난다 — **차례로 적용하지 않는다.**

---

## 5. 단계 5 — 트리 (`ir1/tree.py:277 build`)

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

| 함수 | 규칙 |
|---|---|
| `_pair` (`:113`) | **표는 캡션이 없어도 묶음**이 된다(셀 내용을 담을 자리가 필요). **그림·차트는 캡션이 있을 때만**(담을 것이 없으면 빈 껍데기). 대상이 **이 시퀀스 안에 있을 때만** 묶는다 |
| `_rows_of` (`:86`) | `row_join` 이 실린 표에서만. `w:tr` 단위로 모은다. 행을 알 수 없는 member 는 **그대로 둔다** — 버리면 잎 불변식이 깨진다 |
| `_runs` (`:223`) | 연속한 목록 항목을 묶는다. **`numId` 가 경계다** — 같으면 `ilvl` 이 달라도 같은 목록의 **중첩** |
| `_nest_list` (`:187`) | `ilvl` 로 중첩. 스택 하나. 깊어지면 마지막 항목 아래로, 얕아지면 그 깊이까지 닫는다 |
| `_nest` (`:251`) | 제목으로 절을 세운다. **수준이 같거나 얕은 제목에서 닫힌다** |

**`owner = parent.rsplit(".r", 1)[0]`** — 마지막 `.r` 에서 끊는 이유:
첫 `.r` 에서 끊으면 `body[75].r1c1[1].r0c0` 의 소유자가 안쪽 표가 아니라
바깥 표 `body[75]` 가 되어 중첩 표의 셀이 바깥 셀 앞으로 올라간다. 실측
`L2_complex body[75]`, I1 이 트리를 보게 된 뒤에 잡혔다.

`Group` 7종: `root` `part` `section` `list` `table` `row` `figure`

---

## 6. 단계 6 — Emit (`emit.py` 806줄)

**폴드다.** 다른 노드의 라벨이나 내용을 읽어 판단하지 않는다.

### 6-1. 태그별 분기 (`_paragraph` `emit.py:329`)

```python
body  = _squeeze(_inline(para.inlines, pen, False))
shots = _pictures(para)                   # :345  ← 아래 둘이 쓰지 않는다
alt   = _attr(node, "alt")
pointer = _attr(node, "ref_label")
if pointer: body = "%s (중첩 표 %s 참조)" % (body, pointer)

if node.tag == "caption":                 # :352
    mark = "**%s**" if detail == "table" else "*%s*"
    return [indent + mark % _unmark(body)]            ← shots 를 버린다 (F-3)

if node.tag == "heading":                 # :361
    level = max(1, min(6, int(node.detail or 1)))
    return ["%s %s" % ("#"*level, _unmark(body))]     ← shots 를 버린다 (F-3)

if body and shots and not anchor and 전부 비-anchored Drawing:   # :374
    head = " ".join("![%s](%s)" % (alt, pen.image(x.target)) for x in shots)
    → **그림과 글자를 한 줄에**  (정답지가 그렇다)

if node.tag == "quote": → "> " 접두어      # :405
```

`#` 수준은 **1…6 으로 clamp** 한다. 구조적 굵게는 `_unmark` 로 벗긴다
(`#` 가 이미 제목을 말한다).

### 6-2. 그 밖

| | 자리 | 규칙 |
|---|---|---|
| frontmatter | `:729 _front` | **두 열만** — `source_file` · `doc_title`. `doc_title` 은 `docProps/core.xml` 의 `dc:title` → 없으면 첫 `heading` |
| 각주 | `:760` | **`footnotes` 만** 낸다. 미주·주석은 경로가 없다 (F-5) |
| 각주 짝짓기 | `:763-767` | id `N` ↔ `footnotes.xml` 의 **N번째 비어 있지 않은 문단**. 위치 기반 (F-1) |
| 절 밖 각주 | `:789` | `pen.pending()` 를 문서 끝에 |
| 문자 정규화 | `:153 NORMALIZE` | U+2212 → `-` 등 |
| 미디어 | `:116` | `media/img%03d{ext}` 로 번호를 매기고 `(target, name)` 을 `pen.media` 에 |
| 앵커 | `:242` | `url = item.url or ("#" + item.anchor)` — **그대로** (F-17) |
| 차트 | `:301 _chart_table` | 계열을 표로 |

미디어 **바이트**는 Emitter가 아니라 `__main__.convert` 가 회수한다
(`parse.part(src, target)`) — 풀어놓은 OOXML 트리에서도 돌아야 하기 때문.

---

## 7. 라벨 어휘 전수

| 층 | 어휘 | 실측 (우리 코퍼스) |
|---|---|---|
| 표 분류 (D1) | `degenerate_row` `degenerate_col` `grid` `key_value` `data` | 4·1·2·1·26 |
| 블록 종류 (DB) | `list` `math` `chart` `figure` `artifact` `text` | 52·49·26·22·46·557 |
| 평면 태그 (DR) | `text` `heading` `list` `caption` `math` `artifact` `table` `chart` `figure` `quote` | 557·95·52·49·49·46·35·26·22·3 |
| 트리 묶음 | `root` `part` `section` `list` `table` `row` `figure` | |
| 컨테이너 | 명세 **9종** — `body` `cell` `textbox` `footnote` `endnote` `header` `footer` `comment` `altChunk` | 때리는 것 **6종**: `cell` 464 · `body` 413 · `footnotes` 8 · `header` 6 · `endnotes` 4 · `footer` 4. **`textbox`·`comment`·`altChunk` 는 0건** |
| provenance | `schema` `style` `heuristic` `""` | |
| Move reason | `caption_of` `anchor` `nested_table` | |

## 8. `attrs` 사전 — 층 사이의 접점

새 패스는 **여기에 싣고 Emitter가 읽는** 모양이 된다.

| 이름 | 누가 싣나 | 누가 읽나 | 실측 |
|---|---|---|---|
| `lvl` `num_id` `lvl_text` | DB → DR | `tree._nest_list` · `_runs` | 52 |
| `rows` `cols` | D1 → DR | 진단 | 35 |
| `number` | D7/D7b → DR | Emitter (캡션 번호) | 29 |
| `anchored` | DB → DR | Materialize `_anchor` | 2 |
| `anchor` | Materialize `_anchor` | Emitter (그림 자리) | 1 |
| `alt` | Materialize `_serve` | Emitter (`![alt](…)`) | 31 |
| `ref_to` `ref_label` | Materialize `_extract_nested` · `_serve` | Emitter (참조 문구) | 1·1 |
| `origin_seq` `origin_row` `origin_col` `origin_number` | Materialize `_extract_nested` | `_serve` 가 `ref_label` 로 조립 | 1 each |
| `row_join` | Materialize `_rowwise` | `tree._rows_of` · Emitter | 1 |
| `src` `value` | — | — | 0 (코드에만) |

---

## 9. 각 층이 **거부한** 것 — 새 패스가 들어갈 자리

코드가 "넣지 않는다" 를 명시한 자리다. 각 항목에 **왜 거부했는지**와
**무엇이 있으면 뒤집히는지**를 적었다.

### 9-1. 임계값을 거부한 자리

| 자리 | 거부한 것 | 사유 (코드에 적힌 것) | 뒤집으려면 |
|---|---|---|---|
| `captions.attribute` | 빈 문단을 **몇 개까지** 건너뛸지 | "20개 전부 대상이 색인 ±1 에 붙어 있고 빈 문단이 끼는 사례가 0건. 몇 개까지는 임계값" | 빈 문단이 끼는 사례의 **분포** |
| `tables._all_columns_have_picture` | 장식 아이콘 판정(두 변 40px 미만) | "걸러낼 대상이 0개" (`tables.py:53`) | 장식 아이콘이 표에 든 사례 |
| `quotes.label` | 들여쓰기 **절대값** | "최빈값은 그 문서가 스스로 말한 기준선" | — (설계 의도) |
| `captions._NUMBER` | 낱말 목록 확장 | "넓히면 낱말 목록이 자라고, 자란 만큼을 반증할 오라클이 없다" | 괄호꼴 **30건** 측정됨 — 오라클만 없다 |
| `emit.py:41` | 장식 아이콘 제거 | "가를 선언 신호가 없다" | 선언 신호 |

### 9-2. 신호를 만들어 두고 쓰지 않는 자리

| | 지금 | 쓰면 무엇이 되나 |
|---|---|---|
| `stats.size_tiers` · `size_tier()` | 계산해서 **DLA 로그에만** 찍는다. 판정 코드 호출 **0건** | 제목 **수준**의 둘째 축. `L1_naive_spec` 에서 합성 크기가 정답 수준과 **1:1**(40→h1·30→h2·25→h3·22→h4) |
| `inferred_tier` 의 수준 | 번호 세그먼트 없으면 **무조건 0** | 번호도 선언도 없는 제목의 인접 쌍 **571** 중 **195**(34.1%)가 크기 서열이 다르다 |
| `stats.space_tiers` | `== 0` 만 본다 | 서열 전체 |
| `blocks.BlockLabel.anchored` | Materialize `_anchor` 만 읽는다 | |
| `attrs` 의 `src` · `value` | 코드에만 있고 실측 0건 | |

### 9-3. 패스가 **아예 없는** 정책 (외부 측정으로 드러남)

| 현상 | 지금 | 규모 | ID |
|---|---|---|---|
| 목차(`toc1`…`toc9`)가 제목이 된다 | `_OTHER_ROLES = ("caption", "quote")` — **둘뿐이라** `toc*` 가 배제를 통과한다. 주 신호는 `_SEGMENT` 704건 | 목차 문단 1,448 중 **1,085** 승격 · 10문서 | F-8 |
| 캡션 괄호꼴 `[그림1. …]` | `_PATTERN` 이 줄 머리 접두어만 | 캡션 꼴 110 중 **32** 놓침 (괄호 30) | §7-6 |
| 미주 출력 | IR₀ 전사만. `emit.py:761` 이 `footnotes` 만 낸다 | 1문서 | F-5 |
| 주석 출력 | 같음. 명세는 `Unsupported` 인데 I8 검사기는 출력을 기대 | 8건 | F-5 |
| VML 그림 | `ir0.Math` 로 담겨 출력 0 | A 2 · C 3문서 | F-4 |
| 투명 포장 원소 | 자식을 통과시키지 못한다 | 2,109자 | F-6 |
| 앵커 escape | 목적지를 그대로 넣는다 | 1문서 17앵커 | F-17 |
| 각주 짝짓기 | **위치 기반** (`N번째 비어있지않은 문단`) | 각주 있는 16문서 중 **5** · 각주 71개 오염 | F-1 |
| 제목·캡션 안의 그림 | 두 분기가 `shots` 를 버린다 | 24문서 · 36개 | F-3 |
| 본문 파트 이름 | `word/document.xml` 하드코딩 | 300문서 중 **유일한 변환 실패** | F-11 |
| 미디어가 `word/` 밖 | 출력이 없는 파일을 가리킨다 | 1문서 2개 | F-7 |

### 9-4. Layer 2·3 유보 — `AGENTS.md` §5 가 미뤘다 (고치지 않는 것이 맞다)

병합 셀 · Word 차트 · 수식 · 각주 · 텍스트 상자 · 다단 편집 · 변경 추적

---

## 10. `TUNED_ON` 전수 — 어느 픽스처를 보고 만든 규칙인가

`04_check/labels.py:_tuned` 가 세 모듈의 것을 모아 낸다. **한 픽스처가 여러
규칙의 근거로 올라오면** 일반 규칙이 아니라 그 픽스처의 사본을 쓰고 있다는
신호다.

```
captions   caption_direction_convention   L1_naive_spec body[56]
captions   grid_column_above              L1_naive_spec body[44]
headings   in_table_unwrapped             sample body[1] · sample body[5]
headings   inferred_tier_번호없음            sample body[1] · sample body[5]
tables     separator_column               sample body[3]
```

**`sample` 이 세 표(`body[1]`·`body[3]`·`body[5]`)로 세 규칙을 떠받친다.**
그런데 `sample` 답안은 채점 오라클이 아니다 — 원문과 어긋난 자리가 **7건**
측정돼 있고(D-20) `coarse` 로만 본다.

적혀 있지 **않은** 것도 있다. D-28 로 없앤 `abstract` 규칙은 `TUNED_ON` 에
항목이 없었고 근거가 `sample body[5]` 하나였다.

---

## 11. 불변식과 검사기

| 불변식 | 무엇 | 검사기 | 외부 314문서 |
|---|---|---|---|
| **I1′** | `text(IR₁) = σ(text(IR₀))` | `invariants.py` | 21문서 위반 |
| **I2** | 문단마다 라벨 **하나** | `invariants.py` | 20문서 |
| **I3** | 선언 불변 — 추론이 선언을 덮지 않는다 | `invariants.py` | **0** |
| **I4** | 추적성 | `invariants.py` | 20문서 |
| **I5′** | **선형 확장 무관성** — 패스 순서 16가지가 바이트 동일 | `order.py` | **0** |
| **I6** | 트리 적형성 | `invariants.py` | 14문서 (D-27·D-28 로 25→14) |
| **I8** | 출력이 글자를 잃지 않는다 | `emitted.py` | 보정 뒤 10문서 · **본문 0** |

위반의 원인은 넷이다 — 머리말·꼬리말·주석 파트 **안의 표**(F-14, 13문서) ·
중첩 `w:sdt`(F-15, 7문서) · 표 셀 안의 제목(F-13, I6) · σ 기록 누락(F-16, 2문서).

### 검사기 16종

`roundtrip` `headings` `tables` `numbering` `rels` `order` `captions`
`invariants` `snapshot` `labels` `ir1` `emitted` `output` `golden`
`coarse` `robust`

> **`coarse` 는 게이트가 아니다.** `main()` 이 항상 `return 0`
> (`coarse.py:421`). 지금 `sample` 에서 **불일치 15건**·캡션 귀속 **0/5** 를
> 보고하면서 통과한다. 그중 하나가 `Figure 1. 잔여 열량과 시행 계획` 이
> 캡션 대신 `### ` 제목으로 나오는 것이다.

동결 3중: `04_check/snapshots/` 의 `dla.labels.txt`(Λ 934줄) ·
`ir1.order.txt`(1,151줄) · `hashes.txt` + `*.ir0.json`

---

## 12. 숫자

| | |
|---|---|
| 제품 코드 | **23파일 · 5,836줄** (`dla/` 10파일 1,987 · `emit.py` 806 · `ir0.py` 512 · `parse.py` 509 · `materialize.py` 484 · `omml.py` 473 · `ir1/tree.py` 310) |
| 하네스 (4문서) | 0.955 · 0.959 · 0.966 · 1.000 |
| └ 남은 차이의 74–99% | **frontmatter 2/6** (`source_file`·`doc_title` 만 낸다) |
| 외부 검증 | 315문서 중 **314 변환** (실패 1 = F-11) |
| I5′ · 결정성 | 299문서 어긋남 **0** |
| 결정 기록 | D-01 … D-31 |
| 결함 등록 | F-1 … F-20 (보류 F-19·F-20) |
| 결정 대기 | F-18 · F-12(라벨 0건이 병목) · 2단계 계층(선언 쌍 98.0%) |
