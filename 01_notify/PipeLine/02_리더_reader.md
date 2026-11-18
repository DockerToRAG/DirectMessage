# 02. 리더 — `reader.py` · `styles.py` · `numbering.py`

> **기록 문서 — 다시 쓰기 전 엔진을 적은 것이다.**
>
> 이 문서는 `reader → 패스 1…15 → writer` 구조와 `04_tests/` · `06_mutate/` ·
> `05_run_tests.sh` 를 전제로 쓰였다. **그 구조와 그 파일들은 지금 없다.**
> 현재 구조는 `IR₀ → DLA → IR₁ → Materialize → Emitter` 이고
> 검사는 `04_check/` 16 종이다.
>
> 지우지 않는 이유: 왜 그 구조를 버렸는지가 여기 적혀 있다. 지금 상태를 알고
> 싶으면 `02_docs/spec/` 과 `02_docs/DECISIONS.md` 를 본다.

> **한 줄**: OOXML 을 IR 로 **옮기기만** 한다. 삭제·이동·병합·판정은 전부 패스
> 소관이다.

| | |
|---|---|
| 입력 | `package.Package` |
| 출력 | `model.Document` |
| 행 수 | reader 269 + styles 199 + numbering 83 |
| 불변식 | **최상위 블록 수가 그대로 유지된다** |

---

## 1. 불변식 하나

리더가 지키는 규칙은 하나다. **최상위 블록 수를 바꾸지 않는다.**

빈 문단도, 페이지 나눔만 있는 문단도, 20px 장식 아이콘도 그대로 담는다. 지우는
것은 패스의 일이다. 이 불변식이 있으면 "리더가 뭔가 흘렸나"를 블록 수 비교 한
번으로 확인할 수 있다.

머리말·꼬리말·각주·미주·주석 파트는 **읽지 않는다.** `word/document.xml` 만
읽으므로 그 내용이 본문으로 새어 들어올 길이 없다.

---

## 2. 재귀 구조

```
_blocks(parent)                 ← 직계 자식만 본다
   ├─ w:p   → _paragraph → _inlines ─┬─ w:r         → _run → Run / Image
   │                                 ├─ w:hyperlink → _run (link 채움)
   │                                 └─ m:oMath     → _math → Run(omml=…)
   └─ w:tbl → _table → _cell → _blocks(...)      ← 유일한 재귀
```

**`_blocks` 가 직계 자식만 보는 것이 중요하다.** `.//` 로 전체를 긁으면 표 셀 안의
문단이 최상위로 올라와 블록 수가 어긋난다. 셀 안쪽은 `_cell` 이 같은 함수를 다시
부른다.

네임스페이스는 접두어가 아니라 **URI 로 비교**한다.

```python
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
if child.tag == W + "p": ...
```

`w:` 접두어를 문자열로 찾으면 생성기가 접두어를 바꿨을 때 깨진다.

---

## 3. 문단 읽기

입력:

```xml
<w:p>
  <w:pPr><w:pStyle w:val="Title"/></w:pPr>
  <w:r>
    <w:rPr><w:rFonts w:ascii="맑은 고딕"/></w:rPr>
    <w:t xml:space="preserve">SAT-EDGE-100 엣지 추론 모듈 기술 규격서</w:t>
  </w:r>
</w:p>
```

출력:

```python
Paragraph(
    inlines=(Run(text='SAT-EDGE-100 엣지 추론 모듈 기술 규격서', bold=True),),
    style='Title', style_name='Title', outline_level=-1,   # ← 증거
    level=0, quote=False, caption='',                      # ← 판정, 아직 비어 있음
)
```

눈여겨볼 두 가지.

**`bold=True` 인데 런에는 `<w:b/>` 가 없다.** `Title` 스타일의 `rPr` 에 있다.
`styles.run_format()` 이 합성한다 (아래 5절).

**`outline_level=-1` 이다.** 이 문서에서 `Title` 은 구조 선언이 아예 없다. 그래서
헤딩 판정이 `style_name` 으로 떨어진다 — 그 판단은 패스 0 이 한다.

### 런을 합치지도 쪼개지도 않는다

워드는 같은 서식인데도 런을 임의로 쪼갠다. 합치는 것은 **작성기** 소관이다
(`Run.merge_key`). 리더가 합치면 "원본에 런이 몇 개였나"를 잃는다.

한 런이 이미지와 텍스트를 함께 담을 수 있어서 `_run` 은 **목록**을 돌려준다.

---

## 4. 표 읽기

```python
span = _int(_val(node.find(W + "tcPr"), W + "gridSpan"))
vmerge = node.find(W + "tcPr/" + W + "vMerge")
merged = (vmerge is not None
          and (vmerge.get(W + "val") or "continue") == "continue")
```

- `w:gridSpan` → `Cell.colspan` (가로 병합: 이 셀이 차지하는 격자 열 수)
- `w:vMerge` → `Cell.merged` (세로 병합: 위 셀의 연장)

**값 없는 `<w:vMerge/>` 는 OOXML 상 `continue` 다.** `restart` 는 병합의 *시작*
이므로 내용을 가진 셀이다. 이것을 뒤집으면 병합의 첫 칸이 빈 칸이 된다.

숫자가 아니거나 0·음수인 `gridSpan` 은 1 로 본다. 음수를 그대로 두면 패스가 셀을
만들지 못해 열이 통째로 사라진다.

**덮인 자리를 채우는 것은 하지 않는다.** 그것은 정책이고 패스 12 소관이다.

### 테두리 판정 — 세 곳을 합성한다

`_borderless()` 는 표가 "테두리가 전부 없다고 **선언된**" 것인지 본다. 근거는
세 곳이다.

1. 표 스타일이 물려주는 `tblBorders` (`basedOn` 체인 포함)
2. 표가 직접 쓴 `tblBorders` — 1 을 덮는다
3. 셀의 `tcBorders` — 그 셀에 대해 1·2 를 덮는다

**모든 셀**이 테두리 없음으로 귀결될 때만 참이다. 셀 하나라도 테두리를 남기면
배치용으로 단정하지 않는다.

핵심은 "없다고 선언됨"과 "선언이 없음"의 구별이다.

```python
def _all_none(borders):
    if borders is None:  return None    # 선언 자체가 없음 → 상속을 타고 내려간다
    values = [...]
    if not values:       return None    # <w:tblBorders/> 빈 원소도 선언이 아니다
    return all(v in {"none", "nil"} for v in values)
```

`nil` 과 `none` 을 **둘 다** 본다. OOXML 이 양쪽을 쓰므로 한쪽만 보면 생성기에
따라 판정이 갈린다.

> 이 판정이 왜 세 곳인지는 실측에서 나왔다. 처음엔 표가 직접 쓴 `tblBorders` 만
> 봤는데, 2호 픽스처에서 **스타일로만 테두리를 지운 배치 표 2개**를 놓쳤다.

---

## 5. 스타일 해석 — `styles.py`

조회만 한다. 판정은 하지 않는다. 답하는 것은 셋이다.

| 질문 | 메서드 |
|---|---|
| 스타일의 이름(`w:name`)은? | `style_name(id)` |
| 스타일의 개요 수준(`w:outlineLvl`)은? | `outline_level(id)` |
| 런의 굵게·기울임·등폭이 결국 켜져 있나? | `run_format(...)` |

### 서식 합성 — 우선순위 네 단계

```python
merged = dict(self._defaults)                    # 1. docDefaults
for style_id in (para_style, char_style):        # 2. 문단 스타일 (basedOn 체인)
    for props in self._chain(style_id):          # 3. 문자 스타일
        _merge(merged, props)
if direct is not None:                           # 4. 직접 서식 — 가장 셈
    _merge(merged, _props(direct))
```

`_merge` 는 **지정된 값만** 덮어쓴다.

```python
def _toggle(rpr, tag):
    node = rpr.find(W + tag)
    if node is None: return None            # 지정 없음
    value = node.get(W + "val")
    return True if value is None else value not in {"0", "false", "off"}
```

`None`(지정 없음)과 `False`(껐음)를 구별해야 한다. 그래야 스타일이 켠 굵게를
`<w:b w:val="0"/>` 로 뒤집을 수 있다.

### 함정 — 끊어진 스타일 체인

실측 (`L1_naive_spec.docx`):

```
Normal 정의가 있나: False
Normal 을 basedOn 으로 가리키는 횟수: 11개
```

**모든 문단 스타일이 정의되지 않은 `Normal` 을 상속한다.** 끊어진 참조에서 예외를
던지거나 체인을 포기하면 헤딩 전체를 잃는다 — **기존 엔진 3종이 구조 점수 0점을
받은 경로**다.

```python
while current and current in self._known and current not in seen:
    seen.add(current)
    order.append(current)
    current = self._based_on.get(current, "")
```

- `current in self._known` → 끊어진 참조에서 **조용히 멈춘다**
- `current not in seen` → 순환 참조(`A basedOn B`, `B basedOn A`)에서 멈춤 장애를
  막는다. 조작된 문서에서 실제로 가능하다

색상과 글꼴 크기는 해석하지 않는다. 규약상 버리는 값이다.

---

## 6. 목록 번호 — `numbering.py`

`numbering.xml` 은 **두 단계**다.

```
w:num (numId=3) ──abstractNumId──▶ w:abstractNum (id=5) ──▶ numFmt="bullet"
```

**이 매핑은 항등이 아니다.** 실측으로 numId 3 → abstract 5, numId 4 → abstract 3,
numId 5 → abstract 4 다. 한 단계로 착각하면 **글머리 기호와 번호가 뒤바뀐다.**

```python
UNORDERED_FORMATS = frozenset({"bullet", "none"})
```

마크다운에는 순서 있는 목록과 없는 목록뿐이다. `lowerLetter`·`lowerRoman` 등은
전부 번호 목록으로 간다.

### `lvlText` 를 내보내지 않는다

`numbering.xml` 에는 `•`, `–`, `%1.`, `[%1]` 같은 **번호 문자**가 들어 있다. 이것을
본문에 주입하면 안 된다.

원문 본문에는 번호 문자가 들어 있지 않고, 마크다운 기호(`- `, `1. `)는 작성기가
**새로 생성**하는 것이다. 기존 엔진 3종은 이 값을 본문에 주입해 목록 항목 4종을
전부 틀렸다 (`- • 항목` 같은 출력이 된다).

---

## 7. 알려진 결함

### 결함 1 — `w:sdt`(콘텐츠 컨트롤)를 통째로 건너뛴다

`_inlines` 는 자식을 네 종류만 받고, `_table` 은 `findall` 로 직계 `w:tr`·`w:tc`
만 찾는다. 그래서 `w:sdt` 로 한 겹 감싼 내용이 **조용히 사라진다.**

실측 (`00_test/sample/sample.docx`, `w:sdt` 3개):

| 위치 | 경로 | 잃는 것 |
|---|---|---|
| 문단 안 | `w:r < w:sdtContent < w:sdt < w:p` | 런 |
| 행 안 | `w:p < w:tc < w:sdtContent < w:sdt < w:tr` | **셀 전체** |

행 안의 `sdt` 는 치수까지 바꾼다 — 참값이 `7×[3,3,3,3,3,3,3]` 인 표를
`7×[3,3,3,2,3,3,3]` 로 읽는다.

원문 텍스트 회수율: **word2md 96.2%**, anydoc·kordoc·pandoc **100%**. 세 경쟁
엔진은 전부 처리한다.

> 이것은 **수식 유실과 같은 양식**이다. `m:oMath` 도 `w:r` 의 형제여서 똑같이
> 빠져 있었고, 분기를 더해 막았다. 태그 하나씩 고치는 방식이라 다음 래퍼에서
> 또 생긴다.

### 결함 2 — 처리하지 않는 OOXML 원소

| 원소 | 내용 | 결과 |
|---|---|---|
| `w:sdt` | 콘텐츠 컨트롤 | **유실** (위) |
| `w:txbxContent` | 텍스트 상자 | 유실 (Layer 2 범위) |
| `w:fldSimple`, `w:instrText` | 필드 (쪽 번호, 목차) | 미확인 |
| `w:tab` | 탭 | 공백 1칸으로 (패스 9가 축약) |
