# Q-74 · `80/84` 에 남은 **4자리의 원인** — 측정 기록

> **측정 전용이다.** 제품(`03_src`)·검사기(`04_check`)·정답지(`00_test`)·
> 하네스(`harness`)·기록 문서(`02_docs`)를 **한 줄도 고치지 않았다**.
> 더한 것은 이 파일과 `05_external/tools/q74_tail4.py`·`q74_shape.py` 뿐이다.

## 0. 기준과 규약

| 칸 | 값 |
|---|---|
| 기준 커밋 | `27f51fa0c00498457ba09be6858b54a2bd329954` |
| `03_src` 묶음 해시 | `2f29046acd78f580ff21141b189923d115c02403` |
| `04_check` 묶음 해시 | `c84b05550e9057840435dda954b9e159b90047db` |
| 겨눈 문서 | `05_external/data/au_gov/dtf_annual_2024-25.docx` |
| 겨눈 자리 | `_Toc210213996` … `_Toc210213999` 넷 |

측정은 모두 **`git archive` 사본**을 겨눴다 — 작업 트리의 제품을 읽지 않았다.
사본은 `git archive <커밋> 03_src 04_check` + `00_test`·`harness`·`08_output`·
`05_external`·`02_docs` **`ln -sfn` 심링크** + `AGENTS.md` **복사**다.
`00_test` 를 `git archive` 로 꺼내지 않았고 **사본에서 `--update` 를 돌리지
않았다.**

| 사본 | 무엇 | 제품 묶음 |
|---|---|---|
| `base` | `27f51fa` 그대로 | `2f29046acd78f580ff21141b189923d115c02403` |
| `pA` | `base` + **탐침 A** (§6) | 사본 (diff 는 §6) |
| `pB` | `base` + **탐침 B** (§6 · 대조군) | 사본 (diff 는 §6) |

**심링크 확인 — 측정 전과 후 모두 빈 출력이다.**

```bash
find 00_test 02_docs 05_external 08_output harness -maxdepth 1 -type l
# 측정 전: 빈 출력 · 측정 후: 빈 출력
```

**사본을 겨눠도 작업 트리를 겨눠도 출력이 같다** — `q74_tail4.py` 와
`q74_shape.py` 를 `--src <사본 base>/03_src` 와
`--src <저장소>/03_src` 로 각각 돌려 `적재한 제품` 줄만 빼고 **바이트 동일**
이다. 같은 사본을 두 번 돌려도 **바이트 동일**이다.

**검사기가 사본의 제품을 읽는다는 증거** — `04_check/emitted.py` 는 자기
`ROOT` 를 `__file__` 에서 유도해 `sys.path.insert` 한다. 그 유도를 그대로
흉내 내 찍으면 `<사본 base>/03_src/word2md/dla/numbers.py` ·
`<사본 pB>/03_src/word2md/dla/numbers.py` 가 나온다. 그리고 **탐침 B 에서
`numcount` 가 rc=0 → rc=1 로 넘어간다** (§6-⑤) — 사본을 겨눈 검사가 사본의
변이를 실제로 본다는 뜻이다.

---

## 1. 한 줄 답 — **빠진 문단은 없다. 우리가 카운터를 지운다**

과업 카드 §2-① 은 "Word 가 한 번 더 올린 그 문단" 을 찾으라고 했다.
**그런 문단은 없다.**

`ilvl 1` 전수(§2)를 문서 순서로 보면 Word 와 우리의 값은 `_Toc210213995`
(`body[950]` · 둘 다 `2.1`)까지 **같다**. 갈리는 자리는 **그 다음 문단
자신**(`body[957]`)이고, 거기서 우리는 **공유 카운터 `ilvl 1` 을 지운 뒤
다시 1 부터 센다.**

| | |
|---|---|
| `body[950]` | `numId 11` · `ilvl 1` · **직접** `numPr` · 우리 `2.1` · 캐시 `2.1` |
| `body[957]` | `numId 32` · `ilvl 1` · **스타일**(`Heading2numbered`)이 건 `numPr` · 우리 **`2.1`** · 캐시 **`2.2`** |

`numId 32` 와 `numId 11` 은 **같은 `abstractNumId 32`** 를 가리켜 카운터를
공유한다 (D-105). 그런데 `numId 32` 는 `ilvl 1` 에 **`w:startOverride = 1`**
을 선언했고, 제품은 그 선언을 `(numId, ilvl)` 쌍마다 **한 번 쓴다**
(`dla/numbers.py` 의 `used` 집합). `numId 32` 는 그 앞에서 **`ilvl 0` 에만**
쓰였으므로 `(32, 1)` 은 아직 쓰이지 않은 선언이고, 그래서 `body[957]` 에서

```python
if here.start_override is not None and (num_id, ilvl) not in used:
    seats.pop(ilvl, None)        # 형제(numId 11)가 올려 둔 1 을 버린다
```

가 발동해 `seats[1]` 의 `1` 이 사라지고 `start - 1 + 1 = 1` 로 다시 센다.
그래서 **`2.1` 이 두 줄 나간다** (`body[950]` · `body[957]`) — 캐시의 정답은
`2.1` · `2.2` 다. 뒤 셋은 그 하나의 어긋남이 **그대로 끌려간 것**이다.

**Word 는 그 선언을 다시 쓰지 않았다.** `numId 32` 는 `body[924]` 에서 이미
그 실례를 시작했으므로, Word 쪽에서는 그 실례의 `startOverride` 가 **그때
이미 쓰였다.**

---

## 2. 과업 카드 §2-① 의 목록 — 네 문단 **앞**의 `ilvl 1` 전수

도구: `05_external/tools/q74_tail4.py`. 칸은 카드 §2-① 이 정한 일곱에
`출처`(직접 `numPr` 인가 스타일 사슬이 건 것인가 · D-75)를 보탰다 — 갈리는
자리가 바로 그 전환이기 때문이다.

### 겨누는 네 앵커 (분모 4)

| 앵커 | 캐시 | 우리 라벨 | 경로 | `numId` | `ilvl` |
|---|---|---|---|---|---|
| `_Toc210213996` | `2.2` | `2.1` | `body[957]` | `32` | `1` |
| `_Toc210213997` | `2.3` | `2.2` | `body[984]` | `32` | `1` |
| `_Toc210213998` | `2.4` | `2.3` | `body[1000]` | `32` | `1` |
| `_Toc210213999` | `2.5` | `2.4` | `body[1009]` | `32` | `1` |

### ① `ilvl 1` 전수 — 네 문단과 그 앞. **자리 무관** (문단 수 **24**)

카드 §2-① 이 요구한 목록이다. 네 문단 자신을 포함한다.

| # | 경로 | `numId` | `abstract` | 자리 | `ilvl` | 출처 | 글자 수 | 표 칸 | `startOverride` | `start` | `lvlText` | 우리 라벨 | `_Toc` | 캐시 |
|---:|---|---|---|---|---:|---|---:|---|---|---|---|---|---|---|
| 79 | `body[79]` | `87` | `58` | `abstract:58` | 1 | `style` | 37 | 아니다 | **(없다)** | `1` | `` | `` | **(없다)** | **(없다)** |
| 80 | `body[80]` | `87` | `58` | `abstract:58` | 1 | `style` | 64 | 아니다 | **(없다)** | `1` | `` | `` | **(없다)** | **(없다)** |
| 82 | `body[82]` | `87` | `58` | `abstract:58` | 1 | `style` | 38 | 아니다 | **(없다)** | `1` | `` | `` | **(없다)** | **(없다)** |
| 83 | `body[83]` | `87` | `58` | `abstract:58` | 1 | `style` | 89 | 아니다 | **(없다)** | `1` | `` | `` | **(없다)** | **(없다)** |
| 85 | `body[85]` | `87` | `58` | `abstract:58` | 1 | `style` | 74 | 아니다 | **(없다)** | `1` | `` | `` | **(없다)** | **(없다)** |
| 86 | `body[86]` | `87` | `58` | `abstract:58` | 1 | `style` | 52 | 아니다 | **(없다)** | `1` | `` | `` | **(없다)** | **(없다)** |
| 88 | `body[88]` | `87` | `58` | `abstract:58` | 1 | `style` | 74 | 아니다 | **(없다)** | `1` | `` | `` | **(없다)** | **(없다)** |
| 89 | `body[89]` | `87` | `58` | `abstract:58` | 1 | `style` | 47 | 아니다 | **(없다)** | `1` | `` | `` | **(없다)** | **(없다)** |
| 91 | `body[91]` | `87` | `58` | `abstract:58` | 1 | `style` | 53 | 아니다 | **(없다)** | `1` | `` | `` | **(없다)** | **(없다)** |
| 92 | `body[92]` | `87` | `58` | `abstract:58` | 1 | `style` | 58 | 아니다 | **(없다)** | `1` | `` | `` | **(없다)** | **(없다)** |
| 93 | `body[93]` | `87` | `58` | `abstract:58` | 1 | `style` | 56 | 아니다 | **(없다)** | `1` | `` | `` | **(없다)** | **(없다)** |
| 95 | `body[95]` | `87` | `58` | `abstract:58` | 1 | `style` | 72 | 아니다 | **(없다)** | `1` | `` | `` | **(없다)** | **(없다)** |
| 96 | `body[96]` | `87` | `58` | `abstract:58` | 1 | `style` | 89 | 아니다 | **(없다)** | `1` | `` | `` | **(없다)** | **(없다)** |
| 324 | `body[324]` | `87` | `58` | `abstract:58` | 1 | `style` | 42 | 아니다 | **(없다)** | `1` | `` | `` | **(없다)** | **(없다)** |
| 325 | `body[325]` | `87` | `58` | `abstract:58` | 1 | `style` | 34 | 아니다 | **(없다)** | `1` | `` | `` | **(없다)** | **(없다)** |
| 326 | `body[326]` | `87` | `58` | `abstract:58` | 1 | `style` | 48 | 아니다 | **(없다)** | `1` | `` | `` | **(없다)** | **(없다)** |
| 628 | `body[538].r1c0[0]` | `10` | `48` | `abstract:48` | 1 | `style` | 0 | **예** | **(없다)** | `1` | `` | **(없다)** | **(없다)** | **(없다)** |
| 1030 | `body[629].r15c5[0]` | `10` | `48` | `abstract:48` | 1 | `style` | 0 | **예** | **(없다)** | `1` | `` | **(없다)** | **(없다)** | **(없다)** |
| 2945 | `body[949]` | `11` | `32` | `abstract:32` | 1 | `direct` | 0 | 아니다 | **(없다)** | `1` | `%1.%2` | **(없다)** | **(없다)** | **(없다)** |
| 2946 | `body[950]` | `11` | `32` | `abstract:32` | 1 | `direct` | 12 | 아니다 | **(없다)** | `1` | `%1.%2` | `2.1` | `_Toc210213995` | `2.1` |
| 2953 | `body[957]` | `32` | `32` | `abstract:32` | 1 | `style` | 62 | 아니다 | `1` | `1` | `%1.%2` | `2.1` | `_Toc210213996` | `2.2` |
| 3196 | `body[984]` | `32` | `32` | `abstract:32` | 1 | `style` | 49 | 아니다 | `1` | `1` | `%1.%2` | `2.2` | `_Toc210213997` | `2.3` |
| 3282 | `body[1000]` | `32` | `32` | `abstract:32` | 1 | `style` | 27 | 아니다 | `1` | `1` | `%1.%2` | `2.3` | `_Toc210213998` | `2.4` |
| 3326 | `body[1009]` | `32` | `32` | `abstract:32` | 1 | `style` | 12 | 아니다 | `1` | `1` | `%1.%2` | `2.4` | `_Toc210213999` | `2.5` |

**읽는 법.** 앞의 18줄은 **다른 카운터 자리**(`abstract:58` · `abstract:48`)
이고 겨누는 네 자리의 둘째 성분과 무관하다. 그래서 같은 표를 **자리로**
한 번 더 좁힌다.

### ② 같은 자리 `abstract:32` 를 건드린 문단 전수 — 모든 `ilvl` (문단 수 **10**)

둘째 성분의 카운터가 오르내린 자리가 **전부 여기 있다.**

| # | 경로 | `numId` | `abstract` | 자리 | `ilvl` | 출처 | 글자 수 | 표 칸 | `startOverride` | `start` | `lvlText` | 우리 라벨 | `_Toc` | 캐시 |
|---:|---|---|---|---|---:|---|---:|---|---|---|---|---|---|---|
| 2919 | `body[923]` | `32` | `32` | `abstract:32` | 0 | `style` | 0 | 아니다 | `1` | `1` | `%1` | **(없다)** | `_Toc210213992` | `(캐시에 없다)` |
| 2920 | `body[924]` | `32` | `32` | `abstract:32` | 0 | `style` | 17 | 아니다 | `1` | `1` | `%1` | `1` | `_Toc210213993` | `1` |
| 2943 | `body[947]` | `11` | `32` | `abstract:32` | 0 | `direct` | 0 | 아니다 | **(없다)** | `1` | `%1` | **(없다)** | **(없다)** | **(없다)** |
| 2944 | `body[948]` | `11` | `32` | `abstract:32` | 0 | `direct` | 28 | 아니다 | **(없다)** | `1` | `%1` | `2` | `_Toc210213994` | `2` |
| 2945 | `body[949]` | `11` | `32` | `abstract:32` | 1 | `direct` | 0 | 아니다 | **(없다)** | `1` | `%1.%2` | **(없다)** | **(없다)** | **(없다)** |
| 2946 | `body[950]` | `11` | `32` | `abstract:32` | 1 | `direct` | 12 | 아니다 | **(없다)** | `1` | `%1.%2` | `2.1` | `_Toc210213995` | `2.1` |
| 2953 | `body[957]` | `32` | `32` | `abstract:32` | 1 | `style` | 62 | 아니다 | `1` | `1` | `%1.%2` | `2.1` | `_Toc210213996` | `2.2` |
| 3196 | `body[984]` | `32` | `32` | `abstract:32` | 1 | `style` | 49 | 아니다 | `1` | `1` | `%1.%2` | `2.2` | `_Toc210213997` | `2.3` |
| 3282 | `body[1000]` | `32` | `32` | `abstract:32` | 1 | `style` | 27 | 아니다 | `1` | `1` | `%1.%2` | `2.3` | `_Toc210213998` | `2.4` |
| 3326 | `body[1009]` | `32` | `32` | `abstract:32` | 1 | `style` | 12 | 아니다 | `1` | `1` | `%1.%2` | `2.4` | `_Toc210213999` | `2.5` |

Word 와 우리가 갈리는 것은 **일곱째 줄 하나**(`body[957]`)이고, 그 앞 여섯
줄에서는 캐시가 말하는 값과 우리 라벨이 **전부 같다**.

### 선언 대조 — 제품의 전사를 믿지 않고 원문을 직독했다

`q74_tail4.py` 는 `word/numbering.xml` 을 `zipfile` + `xml.etree` 로 직접
읽어 제품의 `ir0.NumLevel` 과 나란히 찍는다. 쓰인 `numId` 셋(`32`·`11`·`87`)
의 **36줄 전부 `같다`** 이고 `다르다` 는 **0줄**이다. 그러므로 이 어긋남은
**전사가 아니라 셈법**이다.

### 원문 모양 — 글자로

```xml
<!-- body[923] — 글자 0 · 스타일 Heading1numbered (numId 32 ilvl 0) -->
<w:p><w:pPr><w:pStyle w:val="Heading1numbered"/><w:ind .../><w:sectPr .../></w:pPr>
     <w:bookmarkStart w:name="_Toc210213992"/>…</w:p>

<!-- body[924] — "About this report" · 같은 스타일 -->
<w:p><w:pPr><w:pStyle w:val="Heading1numbered"/></w:pPr>
     <w:bookmarkStart w:name="_Toc210213993"/><w:r><w:t>About this report</w:t></w:r></w:p>

<!-- body[948] — "Funding delivery of services" · 직접 numPr -->
<w:p><w:pPr><w:pStyle w:val="Heading1numbered"/>
       <w:numPr><w:ilvl w:val="0"/><w:numId w:val="11"/></w:numPr></w:pPr>…</w:p>

<!-- body[949] — 글자 0 · 직접 numPr (ilvl 1) -->
<w:p><w:pPr><w:pStyle w:val="Heading2numbered"/>
       <w:numPr><w:ilvl w:val="1"/><w:numId w:val="11"/></w:numPr><w:sectPr .../></w:pPr></w:p>

<!-- body[950] — "Introduction" · 직접 numPr (ilvl 1) -->
<w:p><w:pPr><w:pStyle w:val="Heading2numbered"/>
       <w:numPr><w:ilvl w:val="1"/><w:numId w:val="11"/></w:numPr></w:pPr>
     <w:bookmarkStart w:name="_Toc210213995"/><w:r><w:t>Introduction</w:t></w:r></w:p>

<!-- body[957] — 갈리는 자리. 직접 numPr 이 **없다** — 스타일이 numId 32 를 건다 -->
<w:p><w:pPr><w:pStyle w:val="Heading2numbered"/></w:pPr>
     <w:r><w:br w:type="column"/></w:r>
     <w:bookmarkStart w:name="ParlAppropriations"/>
     <w:bookmarkStart w:name="_Toc210213996"/>
     <w:r><w:t>Summary of compliance with annual parliamentary appropriations</w:t></w:r></w:p>
```

재현: `python3 -I <모래상자>/probe_xml.py <문서> 923 924 947 948 949 950 957`
(탐침은 모래상자에만 둔다 — §8 에 소스를 적는다).

---

## 3. 기각한 다른 가설 — **빈 문단을 Word 가 세었나**

`abstract:32` 의 `ilvl 1` 자리에서 글자가 없는 문단은 `body[949]` 하나다.
"Word 가 그 빈 문단을 세어 하나 더 올렸다" 는 가설은 **캐시 자신이
기각한다**.

| 값 | 근거 |
|---|---|
| `body[949]` 는 `abstract:32` · `ilvl 1` 의 **첫 자리**이고 글자 수 **0** | §2 의 둘째 표 다섯째 줄 |
| `body[950]` 의 캐시 값이 **`2.1`** | §2 의 둘째 표 여섯째 줄 |

Word 가 `body[949]` 를 세었다면 `body[950]` 은 `2.2` 여야 한다. 캐시는
`2.1` 이라고 **글자로** 말한다. 그러므로 Word 는 그 빈 문단을 **세지 않았다**
— D-102 가 이 자리에서 캐시와 맞다. `ilvl 0` 쪽도 같다: `body[923]`·
`body[947]` 이 빈 문단인데 `body[924]` 가 `1` · `body[948]` 이 `2` 다.

---

## 4. 모양 S — **글자로 적은 정의**와 코퍼스 분모

도구: `05_external/tools/q74_shape.py`. 고정 수치도 낱말 목록도 쓰지 않는다
— 선언과 문서 순서만 본다.

> **모양 S** — 문단 하나가 다음을 **모두** 만족한다.
>
> | | 조건 |
> |---|---|
> | **(가)** | 실효 `numPr` 이 `(numId = N, ilvl = L)` 이고, `N` 의 수준 `L` 선언에 `w:startOverride` 가 있다 |
> | **(나)** | 그 문단이 **번호 셈에 드는 문단**이다 — 글자가 있거나 표 칸 안이다 (D-102 · D-106) |
> | **(다)** | 셈에 드는 문단을 문서 순서로 볼 때 그 문단이 **`(N, L)` 의 첫 자리**다 |
> | **(라)** | 같은 `N` 이 그 앞에서 **다른 수준** `L′ ≠ L` 에 이미 쓰였다 |
> | **(마)** | `N` 이 `w:abstractNumId` 를 가진다 — 카운터 자리를 **형제와 공유**한다 |

(가)…(다) 는 제품이 `w:startOverride` 를 **쓰는** 자리다. (라) 가 그 가운데
**실례를 이미 시작한 뒤에 그 수준을 처음 쓰는** 자리를 가른다. (마) 가 그
가운데 **형제가 올려 둔 값을 버릴 수 있는** 자리를 가른다.

### 사다리 — 자리 수

| 조건 | 전체 330문서 | `00_test/` 20문서 |
|---|---:|---:|
| (가) `w:startOverride` 가 선언된 수준을 쓴 문단 | 135 | 12 |
| (가나다) + 셈에 들고 그 `(N,L)` 의 첫 자리 | 39 | 4 |
| (가나다라) + `N` 을 다른 수준에서 이미 썼다 | 2 | 0 |
| **(가나다라마) 모양 S** + 자리를 형제와 공유한다 | 2 | 0 |

| 칸 | 값 |
|---|---:|
| **모양 S 가 있는 문서** | 1 / 330 |
| └ `00_test/` 안 | 0 / 20 |

### 자리마다 — (가나다라) 가 걸린 문단 전부

| 문서 | 경로 | `numId` | `abstract` | `ilvl` | 처음 쓴 `ilvl` | 표 칸 | `startOverride` | `start` | 글자 (앞 40) |
|---|---|---|---|---:|---:|---|---|---|---|
| `05_external/data/pandoc/repo/test/docx/alternate_document_path.docx` | 터졌다: word/document.xml 이 없다: ./05_external/data/pandoc/repo/test/docx/alternate_document_path.docx | | | | | | | | |
| `05_external/data/au_gov/dtf_annual_2024-25.docx` | `body[957]` | `32` | `32` | 1 | 0 | 아니다 | `1` | `1` | `Summary of compliance with annual parlia` |
| `05_external/data/au_gov/dtf_annual_2024-25.docx` | `body[1025]` | `32` | `32` | 2 | 0 | 아니다 | `1` | `1` | `Employee benefit expense in the comprehe` |

`alternate_document_path.docx` 는 `word/document.xml` 이 없어 변환이 터진다
(목록 331 · 터진 1 · 견준 330). 세 벌 모두 같은 자리에서 터진다.

### 두 자리 가운데 **출력을 바꾸는 것은 하나**다

| 경로 | `base` 라벨 | 탐침 `pA` 라벨 | 캐시 |
|---|---|---|---|
| `body[957]` | `2.1` | **`2.2`** | `2.2` |
| `body[1025]` | `3.2.1` | `3.2.1` | **(책갈피가 없어 캐시에 없다)** |

`body[1025]` 는 `ilvl 2` 이고 그 앞에서 얕은 수준이 올라가 깊은 수준이 이미
재시작돼 있으므로 **지울 값이 없다** — `seats.pop` 이 빈 자리를 지운다.
그래서 모양 S 는 2자리지만 **출력이 바뀌는 자리는 1** 이다.

**`00_test` 20문서에 모양 S 는 0자리다.** 그러므로 이 자리를 고치는 과업은
**합성 증인이 없으면 지키는 상시 검사가 0종**이다 — 아래 §6-⑤ 가 그것을
변이로 확인한다.

---

## 5. 탐침 — 제품에 넣지 않는다

모래상자 사본에만 넣었다. `03_src` 는 `git archive 27f51fa 03_src` 사본이고
변이가 들어갔는지 **출력으로** 확인했다 (`grep` 결과를 §8 에 적는다).

### 탐침 A — `w:startOverride` 는 **실례마다** 한 번 쓰인다

`used` 의 열쇠를 `(numId, ilvl)` 에서 `numId` 로 좁힌다. **한 줄 둘**이다.

```diff
--- base/03_src/word2md/dla/numbers.py
+++ pA/03_src/word2md/dla/numbers.py
@@ -274,9 +274,9 @@
-        if here.start_override is not None and (num_id, ilvl) not in used:
+        if here.start_override is not None and num_id not in used:
             seats.pop(ilvl, None)
-        used.add((num_id, ilvl))
+        used.add(num_id)
```

### 탐침 B — 대조군. **재시작을 아예 없앤다**

D-105 의 둘째 조각(자기 선언이 공유 카운터를 다시 시작시킨다)을 지운다.

```diff
--- base/03_src/word2md/dla/numbers.py
+++ pB/03_src/word2md/dla/numbers.py
@@ -274,9 +274,7 @@
-        if here.start_override is not None and (num_id, ilvl) not in used:
-            seats.pop(ilvl, None)
         used.add((num_id, ilvl))
```

---

## 6. 과업 카드 §2-③ 의 표 — 네 칸이 아니라 **다섯 칸**을 같은 표에

### ① `TOC` 캐시 84자리

| 문서 | 분모 | `base` | **`pA`** | `pB` |
|---|---:|---:|---:|---:|
| `dtf_annual_2024-25` | 40 | 36 | **40** | 40 |
| `e374310f…`(`docx-corpus`) | 33 | 33 | **33** | 33 |
| `ga_technical_148546` | 11 | 11 | **11** | 11 |
| **합** | **84** | **80/84** | **84/84** | **84/84** |

`base` 의 어긋남 4는 전부 `내려감`(우리 값이 작다)이고 `올라감`·`못 가름` 은
0 이다. `pA`·`pB` 는 세 문서 모두 `내려감 0 · 올라감 0 · 못 가름 0` 이다.

### ② 오라클 ① — `pc_productivity_vol3` Word 평문

| 갈래 | 분모 | `base` 일치 | **`pA` 일치** | 다름 | 대조 못 함 |
|---|---:|---:|---:|---:|---:|
| 전체 | 16 | 16 | **16** | 0 | 0 |
| ㉮ 여러 단계 | 13 | 13 | **13** | 0 | 0 |

`base` 와 `pA` 의 출력이 **바이트 동일**이고, `base` 의 출력이 커밋된
`05_external/results/Q58_oracle_pc3_after.txt` 와 **바이트 동일**이다 —
측정 틀의 기준 재현이다.

### ③ pandoc 정답 — **글자까지** 같은가

정답은 `.native` 의 `OrderedList` start 값이다 —
`lists_restart_8367.native` 가 `(1,Decimal,Period)` **둘**,
`lists_level_override.native` 가 `( 1 , … )`…`( 6 , … )` **여섯**이다.

| 문서 | 정답 | `base` | **`pA`** | `pB` |
|---|---|---|---|---|
| `lists_restart_8367` | `1. 2. 3.` + `1. 2. 3. 4.` | `1. 2. 3. 1. 2. 3. 4.` ✓ | **`1. 2. 3. 1. 2. 3. 4.`** ✓ | `1. 2. 3. 4. 5. 6. 7.` ✗ |
| `lists_level_override` | `1.`…`6.` | `1. 2. 3. 4. 5. 6.` ✓ | **`1. 2. 3. 4. 5. 6.`** ✓ | `1. 2. 3. 4. 5. 6.` ✓ |

**이것이 두 탐침을 가른다.** 캐시만 보면 A 와 B 가 똑같이 `84/84` 지만,
pandoc 정답은 **재시작 자체는 남아야 한다**고 말한다. B 는 `w:startOverride`
를 통째로 버려 둘째 목록의 머리를 `4.` 로 낸다.

### ④ 출력이 바뀌는 문서 · 글자 **세 갈래** (`AGENTS.md` §6.6)

`base` → `pA`. 한 갈래가 0 이어도 칸을 비우지 않았다.

| 칸 | 수 |
|---|---:|
| 목록 전체 (`Q64_paths.txt`) | 331 |
| 변환이 터진 문서 (두 벌 모두 같다) | 1 |
| 견준 문서 | 330 |
| **바뀐 문서** (`.md` 또는 미디어 `sha256`) | **1** |
| └ `Q22_paths.txt` 안 (분모 325) | **0** |
| └ `00_test/` 안 (분모 20) | **0** |

| 문서 | **줄어든 글자(0번·손실)** | 그대로인 글자(1번) | **늘어난 글자(2번 이상·추가)** | 길이 차 | 바뀐 줄 | 더해진 줄 | 지워진 줄 |
|---|---:|---:|---:|---:|---:|---:|---:|
| `au_gov/dtf_annual_2024-25.docx` | **1** | 400,207 | **1** | **+0** | **4** | **0** | **0** |

**블록이 생기거나 사라지지 않는다** — 더해진 줄·지워진 줄이 0 이다.
바뀐 4줄은 §1 의 넷 그대로다.

```diff
-### 2.1 Summary of compliance with annual parliamentary appropriations
+### 2.2 Summary of compliance with annual parliamentary appropriations
-### 2.2 Summary of compliance with special appropriations
+### 2.3 Summary of compliance with special appropriations
-### 2.3 Annotated income agreements
+### 2.4 Annotated income agreements
-### 2.4 Other income
+### 2.5 Other income
```

**`dtf` 의 번호 겹침** — 제목 줄의 번호가 되풀이되는 수다. `base` 가
`3종 8줄` 로 D-105 의 기록과 같고, `pA` 는 **`2종 6줄`** 이다.

| 벌 | 제목 줄 | 서로 다른 번호 | **겹친 번호** |
|---|---:|---:|---|
| `base` | 62 | 57 | **3종 8줄** — `1`×2 · `17`×4 · **`2.1`×2** |
| **`pA`** | 62 | 58 | **2종 6줄** — `1`×2 · `17`×4 |

사라진 겹침이 바로 §1 의 `2.1` 두 줄이다. 남은 `1`×2 · `17`×4 는
**이 탐침이 건드리지 않는다** — 카드 §3 이 범위 밖으로 둔 자리다.
`b718caa5…`(0179) 는 **바뀐 1문서에 들어 있지 않으므로 움직이지 않는다**.

### ⑤ 상시 27종 · 골든 · 하네스 — **탐침 A 를 잡는 검사가 0종이다**

| 벌 | 초록 | 빨간불 |
|---|---:|---|
| `base` (기준) | **25 / 27** | `emitted` rc=1 · `robust` rc=1 |
| **`pA`** | **25 / 27** | `emitted` rc=1 · `robust` rc=1 — **`base` 와 줄 단위로 같다** |
| `pB` (대조군) | 24 / 27 | `emitted` rc=1 · `robust` rc=1 · **`numcount` rc=1** |

**변이 실험의 결과를 그대로 적는다.** 탐침 A 를 넣고 상시 27종을 전부
돌렸는데 **rc 가 하나도 움직이지 않았다** — 즉 **`w:startOverride` 를
수준마다 쓰는가 실례마다 쓰는가를 지키는 상시 검사는 0종**이다. 까닭은
§4 가 쟀다: `00_test` 20문서에 모양 S 가 **0자리**다. 대조군 `pB` 가
`numcount` 를 빨간불로 만드는 것이 **검사기가 사본의 제품을 실제로 읽고
있다는 증거**다.

| 칸 | `base` | **`pA`** |
|---|---|---|
| 골든 4문서 출력 | — | **바이트 동일** (`00_test` 0/20 문서 변경 · 골든 diff **0줄**) |
| `04_check/golden.py` 출력 | — | **바이트 동일** |
| 절 경로 정확도 | `59/59 · 63/63 · 76/76 · 76/76` | **같다** (`= 1.0000`) |
| 하네스 종합 | `0.955 / 0.959 / 0.966 / 1.000` | **같다** — 네 케이스 출력이 경로 글자만 빼고 **바이트 동일** |
| 하네스 STRUCT · BLOCK · TEXT · ASSETS · FEATURES | `1.000 / 0.971 / 0.986 / 6/6 / 31,35` 등 | **같다** |
| 결정성 | — | 같은 입력 · 같은 `--media` 2회 **바이트 동일** |

하네스는 케이스마다 `rm -rf 00_test/_out/word2md` 뒤 단독으로 돌렸다.

---

## 7. 재지 않은 것 — **추측으로 채우지 않는다**

| 칸 | 왜 비어 있는가 |
|---|---|
| **둘째 읽기** — "실례를 시작할 때 **선언된 모든 수준**의 override 를 적용한다" | `numId 32` 는 아홉 수준 전부에 `startOverride = 1` 을 선언하고 `w:start` 도 1 이라, 이 자리에서는 탐침 A 와 **같은 값**을 낸다. 다른 자리에서 갈리는지는 **재지 않았다** — 코퍼스에 그 갈림을 보이는 자리가 있는지도 재지 않았다 |
| `b718caa5…`(0179) 의 겹침 | 카드 §3 이 범위 밖으로 뒀다. 다만 **탐침 A 가 바꾸는 문서가 `dtf` 하나**이므로 그 문서는 움직이지 않는다 (§6-④) |
| `dtf` 에 남은 겹침 `1`×2 · `17`×4 의 **옳음** | 카드 §3 이 범위 밖으로 뒀다. 그 자리에 오라클이 없다 |
| `body[1025]`(`3.2.1`)의 **옳음** | 책갈피가 없어 `TOC` 캐시에 항목이 0 이다 — 오라클이 없다 |
| 탐침 A 의 `emitted 05_external/data` 전수 | 돌리지 않았다. 상시 `emitted`(`00_test`) 는 rc 와 출력이 `base` 와 같다 |
| `pB` 의 출력 변화 문서 수 · 글자 세 갈래 | 돌리지 않았다 — `pB` 는 pandoc 정답이 **글자로 기각**한 대조군이다 |
| 모양 S 가 **외부 데이터 밖**(`05_external/data` 에 없는 문서)에 몇인가 | 그런 문서를 쓰지 않았다 |

## 8. 재현 명령

```bash
SB=<모래상자>/q74            # 과업 이름을 넣은 자리. 남과 공유하지 않는다
R=/…/word2md

# 사본 셋
for v in base pA pB; do
  rm -rf "$SB/$v"; mkdir -p "$SB/$v"
  git -C $R archive 27f51fa 03_src 04_check | tar -x -C "$SB/$v"
  cp $R/AGENTS.md "$SB/$v/AGENTS.md"
  for d in 00_test harness 08_output 05_external 02_docs; do
    ln -sfn "$R/$d" "$SB/$v/$d"     # ln -sfn · 빈 디렉터리에만
  done
done
git -C $R rev-parse 27f51fa:03_src 27f51fa:04_check
find $R/00_test $R/02_docs $R/05_external $R/08_output $R/harness \
     -maxdepth 1 -type l          # 측정 전·후 모두 빈 출력이어야 한다

# 탐침 A · B — 변이를 넣고 **출력으로** 확인한다
#   A: `(num_id, ilvl) not in used` → `num_id not in used` · `used.add(num_id)`
#   B: `if here.start_override …` 두 줄을 지운다
grep -n "not in used\|used.add" $SB/pA/03_src/word2md/dla/numbers.py
grep -n "not in used\|used.add" $SB/pB/03_src/word2md/dla/numbers.py

cd $R

# §2 — 네 자리 앞의 ilvl 1 전수 + 선언 직독 대조
python3 -I 05_external/tools/q74_tail4.py --src $SB/base/03_src \
  --docx 05_external/data/au_gov/dtf_annual_2024-25.docx \
  --anchor _Toc210213996 --anchor _Toc210213997 \
  --anchor _Toc210213998 --anchor _Toc210213999

# §4 — 모양 S 의 코퍼스 분모 (331 · 00_test 20)
python3 -I 05_external/tools/q74_shape.py --src $SB/base/03_src \
  --paths 05_external/results/Q64_paths.txt --prefix 00_test/

# §6-① — TOC 캐시 84자리
for n in au_gov/dtf_annual_2024-25 \
   docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef \
   au_gov/ga_technical_148546; do
  python3 -I 05_external/tools/q65_judge.py \
    --product base=$SB/base/03_src --product pA=$SB/pA/03_src \
    --product pB=$SB/pB/03_src --docx "05_external/data/$n.docx"
done

# §6-② — 오라클 ① (도구가 ROOT 를 자기 __file__ 에서 유도하므로 사본의 것을 돌린다)
for v in base pA; do
  python3 -I "$SB/$v/05_external/tools/q58_oracle.py" \
    "05_external/data/au_gov/pc_productivity_vol3.docx" \
    "05_external/data/au_gov/pc_productivity_vol3 copy.txt"
done

# §6-③ — pandoc 정답
for v in base pA pB; do for d in lists_restart_8367 lists_level_override; do
  PYTHONPATH=$SB/$v/03_src python3 -m word2md \
    "05_external/data/pandoc/repo/test/docx/$d.docx" -o /tmp/pd.md
  grep -oE '^[0-9]+\.' /tmp/pd.md | tr '\n' ' '; echo " <- $v $d"
done; done

# §6-④ — 바뀐 문서 · 글자 세 갈래
for v in base pA; do
  python3 -I 05_external/tools/q72_dump.py --src $SB/$v/03_src \
    --paths 05_external/results/Q64_paths.txt --out $SB/dump_$v
done
python3 -I 05_external/tools/q72_cmp.py --dump 앞=$SB/dump_base \
  --dump 뒤=$SB/dump_pA --subset 05_external/results/Q22_paths.txt \
  --prefix 00_test/

# §6-④ — dtf 겹침
for v in base pA; do
  PYTHONPATH=$SB/$v/03_src python3 -m word2md \
    "05_external/data/au_gov/dtf_annual_2024-25.docx" -o $SB/dtf_$v.md
done
diff -u $SB/dtf_base.md $SB/dtf_pA.md
python3 - $SB/dtf_base.md <<'PY'
import re, sys, collections
nums = collections.Counter()
for ln in open(sys.argv[1], encoding="utf-8"):
    m = re.match(r"^#{1,6} ([0-9]+(?:\.[0-9]+)*)\s", ln)
    if m: nums[m.group(1)] += 1
dup = {k: v for k, v in nums.items() if v > 1}
print("제목 줄 %d · 서로 다른 번호 %d · 겹친 번호 %d종 %d줄 %s"
      % (sum(nums.values()), len(nums), len(dup), sum(dup.values()),
         sorted(dup.items())))
PY

# §6-⑤ — 상시 27종 · 골든 · 하네스 (사본에서 --update 를 돌리지 않는다)
for v in base pA pB; do cd "$SB/$v"
  for c in roundtrip headings tables numbering rels order captions \
           invariants snapshot labels ir1 emitted output golden coarse \
           robust pages once segs fields tocs borders canon fullrow \
           numcount startover roster; do
    PYTHONPATH=03_src python3 04_check/$c.py >/dev/null 2>&1
    echo "$c rc=$?"
  done
done
for v in base pA; do cd "$SB/$v"
  PYTHONPATH=03_src python3 04_check/golden.py       # 절 경로 정확도
  for c in L1_naive_spec L1_spec02 L2_complex_spec L2_math_spec; do
    rm -rf $R/00_test/_out/word2md
    python3 -m harness -c $c -e word2md
  done
done

# 검사기가 사본의 제품을 읽는다는 증거 (emitted.py 의 ROOT 유도를 흉내 낸다)
for v in base pB; do cd "$SB/$v"; PYTHONPATH=03_src python3 -c "
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath('04_check/emitted.py')))
sys.path.insert(0, os.path.join(ROOT, '03_src'))
from word2md.dla import numbers; print(numbers.__file__)"; done
```

### §2 의 원문 모양을 찍은 탐침 (모래상자에만 둔다)

```python
# probe_xml.py — body 상위 블록 번호가 제품의 `body[i]` 와 맞는지 본다
import sys, zipfile, xml.etree.ElementTree as ET
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
docx = sys.argv[1]
want = {int(x) for x in sys.argv[2:]}
root = ET.fromstring(zipfile.ZipFile(docx).read("word/document.xml"))
body = root.find(W + "body")
i = -1
for child in list(body):
    if child.tag not in (W + "p", W + "tbl", W + "sdt"):
        continue
    i += 1
    if i not in want:
        continue
    print("===== body[%d] %s =====" % (i, child.tag.split('}')[1]))
    print(ET.tostring(child, encoding="unicode")[:4000])
```

짝이 맞는 증거: `body[923]` 이 `_Toc210213992`, `body[924]` 가
`_Toc210213993` 을 들고 있고 §2 의 제품 쪽 표와 같다.
