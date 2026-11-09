# 08. 수식 — `omml.py` + 패스 13 (`normalize/math.py`)

> **한 줄**: 리더가 OMML 원문을 증거로 담고, 패스 13 이 LaTeX 로 번역한다.
> 번역기(`omml.py`)는 IR 을 모르고, 패스는 XML 파싱을 모른다.

| | |
|---|---|
| `omml.py` | 147행. 조회·변환만. IR 의존 **없음** |
| `normalize/math.py` | 54행. 패스 13 |
| 리더 변경 | 14행 (`_math` 분기) |
| 작성기 변경 | **0행** |

---

## 1. 왜 세 조각으로 나뉘나

OMML(Office Math Markup Language)은 `w:r` 의 **형제**다.

```xml
<w:p>
  <w:r><w:t>면적은 </w:t></w:r>
  <m:oMath>…</m:oMath>              ← 형제. w:r 안이 아니다
  <w:r><w:t> 이다</w:t></w:r>
</w:p>
```

리더가 `w:r` 과 `w:hyperlink` 만 읽던 동안 **수식이 통째로 유실됐다.** 실측으로
L2_complex 의 인라인 2개가 빈칸이 되고 블록 5개가 **블록째** 사라졌다.

고치는 방법은 셋으로 나뉜다.

```
reader      m:oMath 원문 XML 을 Run.omml 에 담는다     ← 증거 (E)
            번역하지 않는다. 번역은 정책이다

omml.py     XML → LaTeX 본문 문자열                    ← 순수 변환
            구분자($)를 붙이지 않는다. IR 을 모른다

패스 13     omml.to_latex() 호출 + $·$$ 울타리         ← 정책 (V)
            Run.text 에 넣고 omml 을 비운다
```

---

## 2. 리더 — 증거 담기

```python
elif child.tag in (M + "oMath", M + "oMathPara"):
    out.append(self._math(child))

def _math(self, node):
    return model.Run(omml=ET.tostring(node, encoding="unicode"))
```

### 감싼 원소까지 직렬화한다

인라인(`m:oMath`)과 블록(`m:oMathPara`)의 구분이 **그 태그에만** 있다. 안쪽만
담으면 패스가 `$` 인지 `$$` 인지 복원할 수 없다. 추가 필드를 두는 대신 태그를
살린다.

### 수식 런은 서식을 갖지 않는다

`Run(omml=…)` 만 채운다. `text` 는 비어 있고 `bold`/`italic` 은 기본값이다.
수식은 텍스트가 아니다.

> 이 때문에 패스 2(빈 문단 제거)에 예외가 필요하다 (→ `06_패스_내용.md`).

---

## 3. `omml.py` — OMML → LaTeX

### 다루는 구조 원소 7종

| OMML | LaTeX | 비고 |
|---|---|---|
| `m:f` (num/den) | `\frac{…}{…}` | |
| `m:sSub` | `x_{…}` | |
| `m:sSup` | `x^{…}` | |
| `m:sSubSup` | `x_{…}^{…}` | |
| `m:nary` | `\sum_{…}^{…} …` | `m:chr` 로 연산자 결정 |
| `m:rad` | `\sqrt{…}` / `\sqrt[n]{…}` | `degHide="1"` 이면 차수 숨김 |
| `m:d` | `(…)` | |

### 간격은 번역기가 만든다

**`m:t` 에는 공백이 하나도 없다** (실측: 7개 수식 전부). 그래서 간격을 생성해야
하는데, 문맥에 따라 둘로 갈린다.

```python
_BODY = frozenset({"oMath", "oMathPara", "num", "den", "e", "lim"})
```

| 위치 | 규칙 | 예 |
|---|---|---|
| 본문 (`oMath` `num` `den` `e`) | 형제를 **공백 하나**로 잇는다 | `\frac{P + 0.1013}{0.1013}` |
| 첨자 (`sub` `sup` `deg`) | **붙여 쓴다** | `\sum_{i=1}^{n}` |

첨자에 공백을 넣으면 `\sum_{i = 1}` 이 되어 정규형과 어긋난다.

### 정체(upright) 처리

```python
if _val(node.find(M + "rPr"), "sty") == "p":
    return r"\mathrm{%s}" % text
```

기울임이 수식의 **기본**이다. `m:sty val="p"` 를 놓치면 `F_{max}` 가 되어
`m`·`a`·`x` 세 변수의 곱으로 읽힌다.

### 기호 치환

```python
SYMBOLS = {"π": r"\pi", "σ": r"\sigma", "×": r"\times", "≥": r"\geq", …}
```

원문은 유니코드 문자를 그대로 담으므로 바꿔야 렌더된다. **대응표에 없는 기호는
그대로 둔다** — 버리면 수식이 조용히 틀린다.

### 모르는 원소는 버리지 않는다

```python
# 모르는 원소: 구조는 못 살리지만 내용은 지킨다.
return _symbol(_text(node))
```

OMML 에는 다루지 않는 원소가 많다(행렬 `m:m`, 수식 배열 `m:eqArr`, 함수
`m:func`, 악센트 `m:acc`, 선행 첨자 `m:sPre`). 버리면 수식이 **조용히 사라진다.**
텍스트라도 남기면 사람이 보고 고칠 수 있다.

---

## 4. 패스 13 — `translate_math`

```python
def _fenced(xml):
    try:
        node = ET.fromstring(xml)
    except ET.ParseError:
        return ""                      # 깨진 XML 은 그 수식 하나만 비운다
    latex = omml.to_latex(node)
    if not latex:
        return ""                      # 빈 수식에 $$ 만 남기지 않는다
    fence = DISPLAY_FENCE if omml.is_display(node) else INLINE_FENCE
    return fence + latex + fence
```

### 증거를 소비하고 비운다

```python
item = dataclasses.replace(item, text=_fenced(item.omml), omml="")
```

`Cell.colspan`·`Cell.merged` 와 같은 수명이다. 남겨 두면 같은 사실이 IR 에 두 번
있게 되고, 다시 적용할 때 **울타리가 또 붙어** 멱등성이 깨진다.

불변식으로 고정한다.

```
∀ run ∈ runs(normalize.apply(doc)) :  run.omml == ""
```

### 왜 패스 9 뒤인가

패스 9 는 런 텍스트의 연속 공백을 1칸으로 줄이고 문단 양끝을 깎는다. **LaTeX 의
공백은 의미가 있으므로** 그 손을 타면 안 된다.

번역 **전** 수식 런은 `text` 가 비어 있어 패스 9 가 건드릴 것이 없다. 그래서 뒤에
두는 것이 안전하다.

### 작성기는 고치지 않는다

번역 결과가 평범한 `Run.text` 이므로 작성기가 **이미 출력한다.** 새 `Inline`
생성자를 만들었다면 작성기를 포함해 6곳을 고쳐야 했다.

### 블록 수식이 독립 블록이 되는 이유

실측: `m:oMathPara` 문단 35개(L2_complex 5 + L2_math 30)가 **전부 수식 전용**이고
텍스트가 섞이지 않았다. 번역 후 단일 런 문단이 되므로 그대로 독립 블록이 된다.
IR 에 블록/인라인 구분을 둘 필요가 없다.

---

## 5. 성과와 남은 것

### 배선 전후

| 케이스 | 전 | 후 | 텍스트 |
|---|---:|---:|---|
| L1_naive_spec | 1.000 | 1.000 | 변화 없음 (골든과 바이트 동일) |
| L1_spec02 | 0.889 | 0.889 | 변화 없음 |
| L2_complex_spec | 0.929 | **0.943** | 0.851 → 0.917 |
| L2_math_spec | 0.889 (3위) | **0.945 (1위)** | 0.569 → 0.849 |

### 남은 것은 번역 품질

L2_math 의 수식 **39개가 전부 출력**되지만 정답지와 **완전 일치는 5개**다.
원인은 미구현 원소다 — 선행 첨자(`m:sPre`), 행렬(`m:m`), 수식 배열(`m:eqArr`),
함수(`m:func`), 아래 극한(`m:limLow`), 악센트가 번역 없이 원문 텍스트로 이어
붙는다.

예를 들어 핵반응식에서 정답지는 `{}_{0}^{1}` 꼴의 선행 첨자를 쓰는데, 우리는
`m:sPre` 를 모르므로 숫자가 그대로 붙어 `01n` 이 된다.

### 부작용 하나

`−`(U+2212)가 수식 안에서 살아남는다. 패스 9 가 `-` 로 바꾸지만 **번역이 그 뒤**에
오기 때문이다. 이 순서는 LaTeX 공백 보존을 위해 의도한 것이라, 교정은 `omml.py`
의 `SYMBOLS` 쪽이 맞다.

---

## 6. 검증

변이 검사 11종(`06_mutate/sets.py` 의 `math_wiring`)을 등록했고 전부 포획된다.

| 변이 | 무엇을 확인하나 |
|---|---|
| 리더가 수식을 읽지 않음 | 배선 자체 |
| 블록/인라인 한쪽만 읽음 | 두 태그 모두 처리 |
| 감싼 태그를 버림 | `$` / `$$` 구분 근거 |
| 증거를 비우지 않음 | 멱등성 |
| 울타리 구분 제거 | 블록/인라인 구분 |
| 빈 수식에도 울타리 | `$$` 만 남는 경우 |
| 빈 문단 예외 삭제 | 블록 수식 보존 |
