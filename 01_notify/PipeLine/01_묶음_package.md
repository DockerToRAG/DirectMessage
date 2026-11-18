# 01. 묶음 열기 — `package.py`

> **기록 문서 — 다시 쓰기 전 엔진을 적은 것이다.**
>
> 이 문서는 `reader → 패스 1…15 → writer` 구조와 `04_tests/` · `06_mutate/` ·
> `05_run_tests.sh` 를 전제로 쓰였다. **그 구조와 그 파일들은 지금 없다.**
> 현재 구조는 `IR₀ → DLA → IR₁ → Materialize → Emitter` 이고
> 검사는 `04_check/` 16 종이다.
>
> 지우지 않는 이유: 왜 그 구조를 버렸는지가 여기 적혀 있다. 지금 상태를 알고
> 싶으면 `02_docs/spec/` 과 `02_docs/DECISIONS.md` 를 본다.

> **한 줄**: `.docx`(zip)와 풀어놓은 디렉터리를 같은 인터페이스로 열고, 파트의
> 바이트를 **변형 없이** 꺼낸다.

| | |
|---|---|
| 입력 | 파일 경로 또는 디렉터리 경로 |
| 출력 | 파트 바이트, 관계 매핑 |
| 행 수 | 168 |
| 판단 | **없음.** 내용을 해석하지 않는다 |

---

## 1. `.docx` 안에는 무엇이 있나

`.docx` 는 zip 파일이다. 풀면 이렇다 (실제 `L1_naive_spec.docx`).

```
[Content_Types].xml
_rels/.rels
docProps/app.xml, core.xml, custom.xml
word/document.xml          ← 본문. 이것만 읽는다
word/styles.xml            ← 스타일 정의
word/numbering.xml         ← 목록 번호 정의
word/header1.xml           ← 머리말
word/footer1.xml           ← 꼬리말
word/_rels/document.xml.rels   ← 관계 (rId3 → media/image1.png)
word/media/*.png           ← 이미지 바이트
word/comments.xml, footnotes.xml, endnotes.xml, settings.xml, fontTable.xml
```

본문 변환에 쓰는 것은 **`document.xml`, `styles.xml`, `numbering.xml`,
`document.xml.rels`** 넷이다. 머리말은 메타데이터 추출에만 쓴다
(→ `09_미디어_메타.md`).

---

## 2. 세 가지 기능

### 2.1 `read(part)` — 파트 바이트

```python
data = pkg.read("word/styles.xml")   # bytes 또는 None
```

**파트가 없으면 `None` 이고, 그것은 정상이다.** 목록이 없는 문서에는
`numbering.xml` 이 아예 없다. 여기서 예외를 던지면 멀쩡한 문서가 터진다.

### 2.2 `rels(part)` — 관계 매핑

```python
pkg.rels("word/document.xml")
# {"rId8": "word/media/image1.png", "rId12": "https://example.com"}
```

OOXML 은 이미지와 링크를 `rId8` 같은 **식별자**로만 가리킨다. 실제 대상은
`_rels/document.xml.rels` 에 따로 있다. 이 함수가 그 간접 참조를 푼다.

내부 관계의 `Target` 은 **파트가 있는 디렉터리 기준 상대 경로**다
(`media/image1.png`). 그대로 쓰면 못 찾으므로 묶음 기준 경로
(`word/media/image1.png`)로 바꾼다. 외부 관계(`TargetMode="External"`)는 URL 이라
그대로 둔다.

### 2.3 `validate(src)` — 입력 검증

변환 대상이 아니면 `ValueError` 를 올린다.

---

## 3. 설계 결정

### 결정 1 — zip 과 디렉터리를 같게 읽는다

생성자가 두 경우를 흡수한다.

```python
if os.path.isdir(src):      self._zip = None       # 디렉터리
elif zipfile.is_zipfile(src): self._zip = ZipFile(src)
```

분석할 때는 `unzip` 한 트리를 들여다보고, 채점할 때는 `.docx` 를 쓴다. **둘이
같게 읽히지 않으면 디버깅한 내용이 채점에 적용되는지 알 수 없다.** 실제로 하네스는
우리 변환기를 풀어놓은 트리로 호출한다.

### 결정 2 — 묶음 밖을 가리키는 경로는 거부한다

```python
def _safe(part):
    if part.startswith("/") or os.path.isabs(part):
        raise ValueError("절대 경로는 묶음 파트가 아닙니다: %s" % part)
    norm = posixpath.normpath(part)
    if norm == ".." or norm.startswith("../"):
        raise ValueError("묶음 밖을 가리키는 경로입니다: %s" % part)
    return norm
```

**입력 문서는 신뢰할 수 없는 데이터다.** zip 입력에서는 `ZipFile.read` 가
막아 주지만, **디렉터리 입력에서는 곧바로 파일 유출**이 된다.
`Target="../../../../etc/passwd"` 같은 관계를 그대로 따라가면 묶음 밖 파일을
읽어 출력에 싣게 된다.

### 결정 3 — 대상 판정의 근거는 확장자가 아니라 **모양**

```python
MAIN_PART = "word/document.xml"
```

`word/document.xml` 이 있으면 받아들인다. 확장자는 **거부 메시지를 구체적으로
쓰기 위한 단서**로만 본다.

받아들이는 확장자 **목록을 두지 않는 이유**는, 그러면 `.docm`(매크로 포함)·
`.dotx`(서식 파일)처럼 **형식이 같은 것을 이유 없이 거부**하기 때문이다. 반대로
이름이 `.doc` 여도 모양이 맞으면 받아들인다 — 비대상인 것은 `.doc` 라는 *형식*이지
파일 이름이 아니다.

### 결정 4 — 실패 메시지는 서로 구별되어야 한다

오타 난 경로와 비대상 형식이 같은 메시지를 내면, 검증이 있는 것과 없는 것의 차이가
없다. 다섯 갈래로 나눈다.

| 상황 | 메시지 |
|---|---|
| 경로 없음 | `입력을 찾을 수 없습니다: …` |
| 디렉터리인데 `document.xml` 없음 | `WordprocessingML 묶음이 아닙니다 — …가 없습니다` |
| 비대상 확장자 | `.hwp 는 비대상 형식입니다 (한글 이진 형식). .docx 로 다시 저장한 뒤…` |
| OLE2 서명 | `구형 워드 이진 형식이거나 암호로 보호된 문서입니다…` |
| zip 아님 | `zip 묶음이 아닙니다: …` |

**OLE2 서명을 따로 보는 이유**: 구형 `.doc` 와 **암호로 보호된 `.docx`** 가 같은
서명(`D0 CF 11 E0 A1 B1 1A E1`)을 쓴다. "zip 이 아닙니다"만 내면 사용자가 다음에
무엇을 해야 할지 알 수 없다 — 암호를 풀어야 하는 상황일 수 있다.

### 결정 5 — 검증 단계에서 XML 을 파싱하지 않는다

```python
def _has_main_part(src):
    """`word/document.xml` 이 있는지만 본다. 읽지는 않는다."""
```

신뢰할 수 없는 입력이므로 **파트 목록만** 본다. XML 엔티티 폭탄이나 압축 폭탄을
검증 단계에서 뒤집어쓰지 않기 위해서다.

---

## 4. 알려진 한계

| 항목 | 상태 |
|---|---|
| XML 엔티티 폭탄 (`billion laughs`) | 미대응. 본문 파싱 단계에서 방어 필요 |
| 압축 폭탄 (zip bomb) | 미대응 |
| 암호 해제 | 비대상. 메시지로 안내만 한다 |
