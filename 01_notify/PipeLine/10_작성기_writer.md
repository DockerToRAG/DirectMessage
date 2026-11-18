# 10. 작성기 — `writer.py`

> **기록 문서 — 다시 쓰기 전 엔진을 적은 것이다.**
>
> 이 문서는 `reader → 패스 1…15 → writer` 구조와 `04_tests/` · `06_mutate/` ·
> `05_run_tests.sh` 를 전제로 쓰였다. **그 구조와 그 파일들은 지금 없다.**
> 현재 구조는 `IR₀ → DLA → IR₁ → Materialize → Emitter` 이고
> 검사는 `04_check/` 16 종이다.
>
> 지우지 않는 이유: 왜 그 구조를 버렸는지가 여기 적혀 있다. 지금 상태를 알고
> 싶으면 `02_docs/spec/` 과 `02_docs/DECISIONS.md` 를 본다.

> **한 줄**: IR 을 마크다운 문자열로 직렬화한다. **구조를 바꾸지 않는다** —
> 정규화가 끝난 IR 이 들어온다고 보고 들어온 것을 그대로 쓴다.

| | |
|---|---|
| 입력 | `model.Document` |
| 출력 | `str` (UTF-8, LF, 끝에 개행 1개) |
| 행 수 | 247 |
| 판단 | **구조 판단 없음.** 직렬화 규칙만 |

---

## 1. 출력 규약 — 금지 세 가지

RAG 전처리기의 출력이므로 청킹·임베딩에 유리한 형태를 지킨다. 기존 엔진 3종이
틀린 지점을 금지 조건으로 둔다.

| 금지 | 누가 틀렸나 | 왜 나쁜가 |
|---|---|---|
| HTML `<img>` / `<table>` | pandoc (절대 경로까지 노출) | 마크다운 파서가 다루지 못한다 |
| 문단을 열 너비로 강제 줄바꿈 | pandoc (72열에서 쪼갬) | 문장 중간에 개행이 들어가 청킹이 깨진다 |
| 과도한 이스케이프 | AnyDoc (`\[1]` 같은 출력) | 임베딩에 쓰레기 토큰이 섞인다 |

이스케이프는 **표 셀의 `|` 하나만** 처리한다.

---

## 2. 구조도

```
write(doc)
 ├─ _frontmatter(meta)                YAML 블록
 └─ _rendered_blocks(blocks)
      ├─ 목록 묶기 (같은 list_id 연속)  → _list()
      ├─ Table                          → _table()
      │                                    └─ _cell_text → _cell_inner
      │                                         └─ _flatten_nested (중첩 표)
      └─ Paragraph                      → _paragraph()
                                             └─ _body → _merged → _inline
```

블록 사이는 빈 줄 하나(`"\n\n".join`)로 잇는다.

---

## 3. 인접 런 병합

```python
if (isinstance(item, model.Run) and out
        and isinstance(out[-1], model.Run)
        and out[-1].merge_key == item.merge_key):
    out[-1] = dataclasses.replace(out[-1], text=out[-1].text + item.text)
```

워드는 같은 서식인데도 런을 임의로 쪼갠다. 합치지 않으면 이렇게 나온다.

```
**SAT****-EDGE-100**        ← 쪼개진 두 런에 각각 ** 가 붙는다
```

병합 키에 **`link` 가 들어 있다.** 빠뜨리면 링크 런이 앞뒤 평문에 흡수되어
하이퍼링크가 사라진다.

---

## 4. 인라인 직렬화 — 중첩 순서

```python
if item.mono:   text = "`" + text + "`"      # 1. 가장 안쪽
if item.italic: text = "*" + text + "*"      # 2.
if item.bold:   text = "**" + text + "**"    # 3.
if item.link:   text = "[%s](%s)" % (text, item.link)   # 4. 가장 바깥
```

**등폭을 가장 안쪽에 둔다.** 백틱 안의 `**` 는 강조가 아니라 **글자**가 되기
때문이다.

```
`**x**`   →  리터럴 "**x**"   ✗
**`x`**   →  굵은 코드         ✓
```

---

## 4-1. 이미지 표기 — 표준 마크다운이 아니다

```python
IMAGE_TOKEN = '[img(src="%s")]'
```

표준 `![alt](src)` 가 아니라 **하류 RAG 파이프라인의 입력 규격**을 따른다
(사용자 결정 2026-11-09). 경로가 위치 정보를 들고 있다.

`alt` 는 토큰에 넣지 않는다. 캡션은 패스 6 이 이미지 **바로 뒤** 문단으로 남겨
두므로 인접 블록이 그 역할을 한다. 경로가 없어도 토큰은 남긴다 — 지우면 그림이
있었다는 사실이 조용히 사라진다.

### 이 결정의 값

정답지 4개가 모두 `![alt](src)` 로 적혀 있고, 채점기(`harness/mdmodel.py`)는
`![](…)` 와 `<img>` 두 형태만 이미지로 인식한다. 그래서 **블록 점수가 −0.2** 다.
1호 문서가 1.000 → 0.9216 으로 내려간 원인이 이것이다.

정답지와 채점기는 수정 금지 파일이므로(AGENTS.md §2.4) 감수한다. 둘을 개정할지는
결정 대기 항목이다.

> 판단 근거를 정답지 점수에 두려 했던 것이 처음의 잘못이었다. 정답지는 우리가 쓴
> 것이므로 **표기 형식이라는 규약 문제를 판정할 자격이 없다.** 기준은 하류
> 파이프라인이 무엇을 입력으로 받는가다.

반대 방향의 증거도 있다. 외부에서 온 `sample.md` 는 `[img(src=…)]` 를 쓰고,
그 문서의 블록 점수는 표기를 바꾼 뒤 0.300 → 0.500 으로 올랐다.

---

## 5. 문단

```python
if para.level:  return "#" * para.level + " " + body.strip()
if para.quote:  return "> " + body.strip()
return body.rstrip()
```

**뒤쪽 공백만 떼어낸다.** 마크다운에서 줄 끝 공백 2개는 강제 줄바꿈이다. 앞쪽
공백 축약은 패스 9 소관이라 건드리지 않는다.

내용이 없으면 빈 문자열을 돌려주고, 직렬화에서 빠진다.

### `Paragraph.caption` 을 읽지 않는다

캡션 표시는 **패스가 쓰는 구조 정보**이고, 굵게·기울임은 런 서식으로 이미 들어와
있다. 둘을 다 보면 `**` 가 두 번 붙는다.

### 강조를 **지우는** 판단도 하지 않는다

`#`·`>`·표 구분행이 이미 표시하는 강조의 제거는 **패스 10** 소관이다. 작성기는
IR 의 `bold`/`italic` 을 그대로 쓴다.

---

## 6. 목록

```python
marker = "%d. " % number if para.ordered else "- "
```

**tight list** — 항목 사이에 빈 줄을 넣지 않는다.

**번호는 새로 생성한다.** 원문 본문에는 번호 문자가 들어 있지 않다
(→ `02_리더_reader.md` 6절).

### 목록 묶기는 작성기가 한다

```python
while (index < len(blocks)
       and isinstance(blocks[index], model.Paragraph)
       and blocks[index].list_id == list_id):
```

**OOXML 에도 마크다운에도 목록 컨테이너가 없다.** 목록은 "같은 번호 정의를 쓰는
문단이 이어지는 것"에서 생기는 성질이다. IR 에 컨테이너를 만들면 리더가 "여기부터
여기까지가 한 목록"이라고 판단해야 하는데, 그건 정책이다.

직렬화 시점에 연속 구간을 묶는 것이 맞다.

---

## 7. 표

```python
rows = [[_cell_text(cell) for cell in row] for row in table.rows]
width = max(len(row) for row in rows)
lines = [_row(rows[0], width), "| " + " | ".join(marks) + " |"]
lines.extend(_row(row, width) for row in rows[1:])
```

첫 행을 헤더로 보고 구분행을 넣는다. 행 길이가 모자라면 빈 칸으로 채운다
(패스 12 가 이미 맞춰 두지만 방어).

### 열 정렬

```python
ALIGN_MARKS = {"center": ":---:", "left": ":---", "right": "---:"}
DEFAULT_ALIGN = "---"
```

**열의 모든 셀이 같을 때만** 그 값을 쓴다.

OOXML 에는 "셀 정렬"이라는 것이 없다 — 셀 **안 문단**의 `w:jc` 다. 한 셀에 문단이
여럿이면 값이 여럿일 수 있고, 엇갈리면 기본값으로 떨어뜨린다.

### 중첩 표 — 평탄화는 이제 방어 경로다

> **파이프라인을 타면 여기 오지 않는다.** 패스 15(`hoist_nested_tables`)가 셀 안의
> 표를 바깥으로 꺼내므로, 작성기가 보는 셀에는 표가 없다. 아래는 작성기를 단독으로
> 부를 때의 방어이고, `test_writer.py` 가 그 경로를 직접 검증한다
> (→ `05_패스_구조.md` 패스 15).

```python
NESTED_CELL_JOIN = " / "
NESTED_ROW_JOIN  = " ; "
```

GFM 파이프 표에는 중첩 문법이 없다. 그냥 버리면 **조용한 데이터 손실**이고,
"작성기는 구조를 바꾸지 않는다"는 원칙에도 어긋난다 — 버리는 것은 구조 변경 중에서
가장 거친 쪽이다.

**복원이 아니라 보존이 목표다.** 구분자로 행·열 경계를 남기는 것이 요점이다.

```
구분자 없이:  "보어 120 외경 210"        ← 키와 값의 짝이 깨진다
구분자 있게:  "보어 / 120 ; 외경 / 210"  ✓
```

구분자에 **파이프를 쓰지 않는다.** 바깥 표의 칸 구분과 섞여 표가 깨진다.

### 이스케이프는 맨 바깥에서 한 번만

```python
def _cell_inner(cell):   # 이스케이프 없음. 재귀한다
def _cell_text(cell):    # 여기서 한 번만
    return _cell_inner(cell).replace("|", r"\|")
```

평탄화가 재귀하므로 안쪽에서도 이스케이프하면 `\\|` 가 된다.

> 바깥으로 들어내 **표로 되살리는** 것은 블록 순서를 바꾸므로 작성기가 아니라
> 패스 소관이다. 패스 15 가 그 일을 한다.

---

## 8. frontmatter

```python
for field in dataclasses.fields(meta):
    value = getattr(meta, field.name)
    if not value:
        continue
```

**선언 순서가 그대로 출력 순서다.** 정렬하지 않는다 — 결정적이어야 한다.

값이 없는 키는 쓰지 않는다. 전부 비면 블록 자체를 내지 않는다.

```python
QUOTED_META = ("revision",)
```

`revision: 1.2` 는 YAML 에서 **수로 읽힌다.** 정답지가 `revision: "1.2"` 로 적으므로
따옴표를 붙인다.

---

## 9. 출력 형식

```python
return "\n\n".join(parts) + "\n"
```

- 인코딩 **UTF-8**
- 줄바꿈 **LF (`\n`)** — 명령행이 `newline="\n"` 으로 연다
- 끝에 개행 **1개**

전부 결정성 요구사항이다. 플랫폼에 따라 CRLF 가 되면 같은 입력에 다른 바이트가
나온다.
