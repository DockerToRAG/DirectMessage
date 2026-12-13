# IR₁ 노드 스키마와 라벨 집합 — **동결**

이 문서는 승인 없이 수정하지 않는다. 명세에 없는 판단이 필요하면 임의로 정하지
말고 질문한다.

> **이름이 바뀌었다** (D-121 · D-127 · 2026-12-12). 평평한 열은 **태그 열**이라
> 부르고, **IR₁ 은 Materialize 가 만든 트리**다. 이 문서는 그 전에 쓰였다 —
> 이름 때문에 고친 곳은 §1 도식뿐이고, 나머지 본문의 이름은 다시 쓰지 않았다.

관련 문서: [재귀 규약](recursion_contract.md) · [불변식](invariants.md)

---

## 1. 층 구분

```
IR₀          물리. OOXML 선언의 무손실 전사
  ↓ DLA Pass        apply(IR₀, labels) → labels        구조를 바꾸지 않는다
태그 열      라벨이 붙은 노드 집합 (평면)
  ↓ Materialize     splice · merge · 트리 구성          구조를 바꾼다
IR₁          논리. Materialize 가 만든 트리
  ↓ Emitter         → Markdown
```

**DLA 는 라벨만 낸다.** splice(배치 표 해체), merge(병합 셀 펼치기), 트리 구성은
전부 **Materialize 층**이다. 그래서 DLA 패스의 출력이 서로 영향을 주지 않고,
[불변식 I5′](invariants.md#i5)(의존 부분순서의 모든 선형 확장에서 출력 동일)이
성립한다.

### 원칙 — **Emitter 는 구조를 바꾸지 않는다**

구조 변경은 **IR₁ 이전 층에서만** 한다. 표를 합치는 것, 셀을 펼치는 것, 블록을
옮기는 것, 캡션을 끌어올리는 것 — 전부 Materialize 까지다. Emitter 는 완성된
트리를 직렬화할 뿐이다.

**그래야 [I1](invariants.md#i1)·[I4](invariants.md#i4)가 검사할 수 있다.**
두 불변식은 IR₀ 와 IR₁ 트리를 맞대어 본다. Emitter 가 구조를 바꾸면 그 변경은
**두 끝 어디에도 나타나지 않으므로** 검사 바깥에서 일어난다 — 글자가 사라져도
블록이 겹쳐도 통과한다.

실측으로 겪었다. 묶음이 읽기 순서를 바꾸던 결함 2 건은 I1 이 IR₁ 트리를 보게
된 뒤에야 잡혔고, 그 전까지는 **글자 수가 같아서** 아무 검사도 걸리지 않았다.
Emitter 로 내려가면 그런 결함을 볼 수단이 아예 없어진다.

그래서 "Emitter 에서 처리하면 간단하다" 는 제안은 **거의 항상 검사 회피**다.
간단해 보이는 이유가 검사받지 않기 때문인 경우를 구별해야 한다.

---

## 2. 노드 스키마

```text
Node {
  id          : str          IR₀ 경로. `body[7]` · `body[7].r0c1[2]`
  label       : L            §3 의 라벨 하나. 정확히 하나 (I2)
  container   : C            §4 의 컨테이너 종류
  order       : int          컨테이너 내부 읽기 순서
  level       : int | null   Heading·Title 만. 그 밖은 null
  parent      : str          담은 컨테이너의 경로. body 는 빈 문자열
  src         : [str]        추적성. IR₀ 경로 목록 (I4)
  provenance  : P            §5. schema | style | heuristic
  evidence    : int          §5. 합성한 증거의 개수 (순서형)
  detail      : str          라벨 안의 갈래. §3 의 표 참조
  text        : str          원문 글자. 판정이 아니다
  attrs       : {...}        §6
}

Edge  contain  부모 → 자식 (Materialize 가 만든다)
      ref      caption_of | nested_table | anchor
```

`ref` 간선은 셋이다 (D-139). 각주·하이퍼링크는 IR₀ 인라인 참조이고 하강이
푼다 (D-131). 상호 참조(`xref`) 간선은 만들지 않는다.

`id` 가 **경로이고 그것이 `container` 와 `order` 를 유도한다.** 별 필드로 두지
않는 이유: 경로에서 기계적으로 뽑히는 값을 따로 저장하면 둘이 어긋날 수 있다.
`container`·`order`·`parent` 는 경로의 파생값으로 둔다.

`src` 는 DLA 단계에서 `[id]` 하나다 — 라벨은 구조를 바꾸지 않으므로 1:1 이다.
**1:N(splice)과 N:1(merge)은 Materialize 에서 생긴다.**

### `caption_of` 는 **집합**이다

```text
caption_of : [str]        대상의 경로 목록. 0개 · 1개 · 여러 개
```

캡션 하나가 대상 여럿을 가리킬 수 있다. 실측: `L1_naive_spec` 의
`표 4 및 표 5. 저온 및 고온 특성` 이 표 **둘**을 가리킨다 (`body[48]`·
`body[50]`, 사이에 빈 문단 하나).

**집합으로 정의하되 다중 할당은 구현하지 않는다.** 지지 픽스처가 1 건이고,
"어디까지가 한 캡션의 대상인가" 를 정하려면 거리나 번호 파싱이 들어온다 —
둘 다 임계값이거나 낱말 목록이다. 현행대로 **간선을 만들지 않고 진단으로
보고하며 채점에서 뺀다.**

지금 구현은 `target : str` 로 0개 또는 1개만 담는다. 스키마가 집합인 것은
**그 자리를 비워 둔다는 뜻**이고, 다중 대상이 필요해지면 `target` 을
`caption_of` 로 올린다 (승격 규칙).

빈 집합도 정보다. 못 찾았다는 사실을 추측으로 메우지 않는다.

### 삭제한 필드

`conf : [0,1]` 을 두지 않는다. 현재 규칙은 전부 불리언 또는 문서 내 서열이라
확률이 나오지 않고, 임의의 수를 넣으면 근거 없는 값이 생긴다. 대신 `evidence`
에 **합성한 증거의 개수**를 둔다 — 셀 수 있고 반증 가능하다 (§5).

---

## 3. 라벨 집합 `L`

DocLayNet 라벨에 맞추고 DOCX 전용 확장을 더한다.

| DocLayNet | 본 프로젝트 | `detail` | 비고 |
|---|---|---|---|
| Title | `Title` | — | 문서당 0 또는 1 |
| Section-header | `Heading` | — | `level` 필수 |
| Text | `Paragraph` | — | 기본값 |
| List-item | `ListItem` | `bullet` \| `ordered` | `numFmt` 에서 |
| Table | `DataTable` | — | 표로 남는 표 |
| Picture | `Figure` | — | `w:drawing` |
| — | **`Chart`** | 차트 종류 | 확장. 캐시 데이터를 **표로** 출력한다 |
| Caption | `Caption` | `table` \| `figure` \| `chart` | `ref:caption_of` 를 가진다 |
| Footnote | `Footnote` | — | |
| Page-header | `PageHeader` | — | |
| Page-footer | `PageFooter` | — | |
| Formula | `Formula` | `display` \| `inline` | `m:oMathPara` \| `m:oMath` |

### 확장 라벨

| 라벨 | 뜻 | `detail` |
|---|---|---|
| `KeyValue` | 라벨-값 쌍을 담은 표 | — |
| `LayoutGrid` | 배치용 격자 표. Materialize 가 splice 한다 | — |
| `Wrapper` | 포장만 하는 표(퇴화 차원). **"한 절 포장" 은 D-28 로 철회** — 그 모양은 앞 분기에서 걸리므로 별 라벨이 필요하지 않았다 | `row` \| `col` |
| `Callout` | 주의 박스 | — |
| `TOC` | 목차 | — |
| `Comment` | 주석 | — |
| `Metadata` | frontmatter 로 갈 문서 수준 값 — **D-151 로 머리글이 없어져 갈 자리가 없다** | 필드 이름 |
| `Artifact` | 내용 없는 자리. **표시만 하고 남긴다** | `empty` \| `page_break` \| `separator` |
| **`Unsupported`** | 아직 다루지 않는 요소. **글자를 보존한다** | 원소 이름 |

`Unsupported` 가 I1(텍스트 보존)의 안전망이다. 모르는 요소를 버리지 않고
`(kind, raw_text)` 로 담아 내보내므로, 버려졌으면 I1 이 검출한다.

### 표 라벨의 판정 기준 — **모양과 내용을 섞지 않는다**

표 라벨은 두 질문을 **순서대로** 묻는다. 섞으면 임계값이 생긴다.

```
1  모양   표를 벗겨도 잃는 것이 있는가      행·열 관계가 없으면 없다   → DLA
2  내용   벗긴 뒤 무엇으로 낼 것인가        목록? 정의 목록? 문단?     → Emitter
```

#### `degenerate_row` · `degenerate_col` 은 **모양 기준**이다

```
R_eff = 1              →  degenerate_row
C_eff = 1 ∧ R_eff ≥ 2  →  degenerate_col
```

**내용 갈래가 아니다.** `Fragment`·`KeyValue`·`Sequence`·`List` 와 **대응하지
않으며 대체하지도 않는다.** 이 판정은 셀 글자를 읽지 않고 테두리도 보지 않는다
— 행이 하나거나 열이 하나면 행·열 관계가 **정의상** 없으므로 포장을 벗겨도
잃을 것이 없다. 그래서 추론이 0 이다.

실측 (코퍼스 35 표): 퇴화 4 건이 전부 진짜 배치용이고, `data` 28 건 중 퇴화
모양은 **0 건**이다. 오탐 0.

#### `key_value` 도 **모양 기준**이다 (DLA v1.3)

```
구분자 열이 있다  ∧  관계 신호가 없다   →  key_value
```

구분자 열은 **유니코드 일반 범주**로 가른다 — 비어 있지 않고 `L*`(글자)·
`N*`(수)가 하나도 없는 셀로만 이뤄진 내부 열이다. 기호를 나열하지 않으므로
셀 **글자를 읽는 것이 아니고**, 어느 범주에 드는지만 본다. 조건 전문과 측정은
D-17 에 있다.

실측: 코퍼스 35 표에서 **1 건**(`sample body[3]`), 오탐 0.

#### "해체" 는 **두 속성**이다

한 낱말로 묶어 두면 둘이 함께 움직인다. 갈라 적는다.

| 속성 | 뜻 | 읽는 자리 |
|---|---|---|
| `unwrap` (격자 제거) | 행·열 격자를 내지 않고 담긴 것을 블록 흐름으로 낸다 | Emitter — `detail != "data"` |
| `promote_cells` (셀 승격) | 셀 문단을 **본문 문단과 같은 자격**으로 본다. 제목 판정이 그 안에 들어간다 | DLA D3 — `pipeline._PROMOTE` |

| 라벨 | `unwrap` | `promote_cells` |
|---|---|---|
| `degenerate_row` · `degenerate_col` · `grid` | 예 | 예 |
| `key_value` | 예 | **아니다** |
| `data` | 아니다 | 아니다 |

`key_value` 가 `promote_cells` 를 받지 않는 이유는 **행 묶음이 남기 때문**이다
(D-18). 포장이 완전히 사라지는 표에서는 셀이 자유 블록이 되지만, 행이 남으면
셀은 여전히 **키의 값**이다. 값에서 제목을 찾을 이유가 없다.

측정이 강제했다. 둘을 한 집합으로 묶어 `key_value` 에 `promote_cells` 를
주면 `sample body[3]` 의 값 둘(`2026. 01 ~ 2026. 09` · `2026. 09.30`)이 번호
세그먼트로 읽혀 **제목이 됐다.**

`key_value` 는 여기에 **셋째 속성**을 하나 더 가진다 — `row_join`(한 행을 한
줄, D-18). 세 속성이 독립이므로 새 라벨이 생길 때 **표로 적을 수 있다.**

| 경로 | 모양 | 담긴 것 |
|---|---|---|
| `L1_spec02 body[38]` | 1×2 | 그림 + 캡션 쌍 둘 |
| `L1_spec02 body[62]` | 3×1 | 그림 · 그림 · 주석 평문 |
| `L2_complex body[45]` | 1×2 | 그림 + 캡션 쌍 둘 |
| `L2_complex body[77]` | 1×1 | 주의 박스 |

내용 갈래를 DLA 로 끌어오지 않는 이유는 **임계값을 부르기 때문**이다.
`KeyValue` 를 가르려면 "2×N" "좌열이 짧다" 같은 수치가 필요해진다. 그리고 지금
지지 증거가 없다 — `L1_spec02` 표지의 6×2 키-값 표는 `data` 로 분류되고
정답지도 그것을 **표로 유지**한다. 따로 가를 이유가 0 건이다.

#### 1×1 퇴화 표 → **평문으로 푼다** (인용 블록 규칙 철회)

`R_eff = C_eff = 1` 인 표는 행·열 관계가 없고 셀이 하나뿐이라 담은 것이
**문단 흐름 그대로**다. 표로 내면 `| 주의: … |` + `| --- |` 라는 뜻 없는
구분자가 생긴다. [M5](materialize.md) 가 풀고 Emitter 는 **평문 문단**으로
낸다.

지지: `L2_complex body[77]` 1 건. **판정은 모양 하나뿐**이고 "주의 박스인가"를
묻지 않는다.

> **"인용 블록으로 낸다" 는 규칙을 철회했다** (승인: 2026-11-16). 정답지는 그
> 자리를 평문 문단으로 낸다 (`L2_complex_spec.golden.md:205`, `>` 없음).
>
> 정답지에 있는 인용 둘은 표가 아니라 **들여쓰기된 문단**이다
> (`L1_spec02.golden.md:29·121`). 같은 문서 160 줄의 `※ 지그 상세 도면은…` 은
> 들여쓰기가 없어 평문이다 — 글자가 `※` 로 시작하는 것이 근거가 아니라는 뜻이다.
> 즉 **인용의 근거는 `ind` 이지 1×1 표도 `※` 도 아니다.**
>
> `ind` 기반 인용 승격은 아직 구현하지 않았다. 측정만 하고 결정을 기다린다.

#### 레코드 단위 출력은 **명세에만 둔다**

블록 셀(문단 2+ · 목록 · 제목 · 중첩 표 · 그림)을 담은 표를 GFM 표 대신
행마다 한 덩어리로 펴내는 출력이다. **구현하지 않는다.**

측정([`12_table_block_cells.md`](../12_table_block_cells.md)): `R_eff ≥ 2 ∧
C_eff ≥ 2` 인 31 표 중 블록 셀을 가진 것이 5 건이고, 그중 넷은 이미 다른
라벨(`grid` 2 · `abstract` 1 — `abstract` 는 **D-28 로 철회됐다**)이거나
중첩 표 문제다. **진짜 후보는
`sample body[31]` 하나**이고, 그 표는 D6b(수동 입력 목록)의 지지 근거 10 건이
전부 몰려 있던 바로 그 표다. 한 표가 두 정책의 유일한 근거가 되면 둘 다 일반
규칙이 아니라 그 표의 사본이 된다.

**관계 구조 신호 (c)(모든 행의 실효 셀 수가 같음)는 쓰지 않는다 — 31/31
참이다.** 배치용 격자까지 전부 참이라 참·거짓이 갈리지 않고, 따라서 관계
구조의 증거가 되지 못한다. (a) `tblHeader` 는 13/31, (b) 첫 행만 굵게·음영은
20/31 로 갈린다.

#### `Fragment`(인접 표 병합)는 구현하지 않는다 — 0 건

연달아 선언된 표가 원래 한 표인 경우를 말한다. 코퍼스에 **0 건**이라 구현하지
않는다. 지지 픽스처도 만들지 않는다 — 만들면 그 픽스처가 규칙의 거울이 된다.

필요해지면 **Emitter 가 아니라 DLA 의 관계 라벨**로 처리한다. 두 표를 합치는
것은 구조 변경이고, 구조를 바꾸는 주체는 Materialize 다. DLA 가 "이 둘은 한
표다" 라는 **간선**(`ref`)을 내고 Materialize 가 합친다. Emitter 에서 합치면
직렬화 중에 구조가 바뀌어 I1·I4 가 볼 수 없는 자리가 된다.

### 미결

`Wrapper` 의 `section` 갈래(격자가 한 절을 포장한 표)는 지지 픽스처가
`sample body[5]` **하나**다. `Callout` 은 지지 픽스처가 `L2_complex body[77]`
하나이고 현재 `Wrapper/row` 로도 설명된다. 둘의 경계는 사람의 결정이 필요하다.

---

## 4. 컨테이너 종류 `C`

```
body · cell · textbox · footnote · endnote · header · footer · comment · altChunk
```

실측 등장 (6문서):

| 컨테이너 | 등장 | 상태 |
|---|---|---|
| `body` | 전부 | 구현 |
| `cell` | 전부 | 구현 |
| `header` · `footer` | 4문서 | IR₀ 에 `Part` 로 있음. DLA 가 순회하지 않음 |
| `footnote` · `endnote` | 3문서 | 같음 |
| `textbox` · `comment` · `altChunk` | **0건** | **명세만. 구현 미룸** |

0건인 셋은 만나면 `Unsupported` 로 글자를 보존한다. 픽스처를 만들지 않는다 —
만들면 그 픽스처가 규칙의 거울이 된다.

---

## 5. `provenance` 와 `evidence`

```
provenance  schema     OOXML 원소·속성이 직접 말한다      예: m:oMathPara
            style      styles.xml 의 선언을 거친다        예: w:name = caption
            heuristic  둘 이상의 증거를 합성한다           예: 글자 없음 ∧ Drawing
```

`field`(fldChar 유래)와 `model`(기계학습)을 두지 않는다. 전자는 대상이
`PAGE`·`NUMPAGES` 뿐이고 그것은 제거 대상이며, 후자는 AGENTS.md §2(표준
라이브러리만·네트워크 금지)가 금지한다.

`evidence` 는 **합성한 증거의 개수**다. 순서형이고 작을수록 안전하다.

```
0   기본값 (`Paragraph`)
1   선언 하나로 끝난다 — 04_layer_plan.md 의 L1 기준
2+  합성. 과적합 노출면
```

문서 전체의 `evidence ≥ 2` 노드 수가 **과적합 노출면의 정량 지표**다. 줄여야
할 값이 아니라 **알고 있어야 할 값**이고, 늘어나면 보고한다.

`provenance` 가 `schema` 또는 `style` 인 라벨은 추론 패스가 바꾸지 않는다
([I3](invariants.md#i3)).

---

## 6. `attrs`

라벨마다 쓰는 열이 다르다. 없는 열은 담지 않는다.

| 라벨 | 열 | 값 |
|---|---|---|
| `Heading` | `corrected` | D9 가 수준 건너뛰기를 보정했으면 원래 수준 (I6) |
| `ListItem` | `num_id` · `lvl` · `lvl_text` | `numbering.xml` 조회 결과 |
| `Chart` | `kinds` · `series` · `axes` | 캐시. 표 출력의 재료 |
| `DataTable` 외 표 | `rows` · `cols` | 실효 행·열 |
| `Caption` | `target` | `ref:caption_of` 의 상대 |
| `Metadata` | `field` | `doc_title` · `doc_id` 등 |
| `Unsupported` | `kind` · `raw_text` | 원소 이름과 원문 글자 |
