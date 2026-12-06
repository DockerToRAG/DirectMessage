# Q-75 · `w:startOverride` 의 **두 읽기** — 갈리는 자리와 그 자리의 오라클

## 0. 기준과 규약

| | |
|---|---|
| 내 첫 커밋의 부모 | `ade13baea81e7c4a281dc00273b3eeb53fb997f8` |
| 커밋 | `b588602`(측정 도구 둘) · `1698108`(정책 + 증인 ⑪) · 이 파일 |
| 모래상자 | `scratchpad/q75` (과업 이름을 넣은 자리 — 남과 공유하지 않는다) |

측정은 **`git archive` 사본**을 겨눴다 — 작업 트리의 제품을 읽지 않았다.
사본에 `03_src`·`04_check` 만 꺼내고 `00_test`·`harness`·`08_output`·
`05_external`·`02_docs` 를 **`ln -sfn`** 으로 걸고 `AGENTS.md` 를 **복사**
했다 (`roster` 가 `ROOT/AGENTS.md` 를 읽는다 · D-104). `00_test` 를
`git archive` 로 꺼내지 않았고 (NFC/NFD → `snapshot` 거짓 빨간불)
**사본에서 `--update` 를 돌리지 않았다.**

| 사본 | 무엇 | `03_src` 묶음 해시 | `04_check` 묶음 해시 |
|---|---|---|---|
| `base` | `ade13ba` 그대로 | `2f29046acd78f580ff21141b189923d115c02403` | `c84b05550e9057840435dda954b9e159b90047db` |
| `pA` | `base` + 읽기 (A) 탐침 | 사본 | 같다 |
| `pB` | `base` + 읽기 (B) 탐침 | 사본 | 같다 |
| `m0` | `1698108` 그대로 (채택한 정책 + 증인 ⑪) | `d8f316f92745d573c36cc8ded33f532f63570eb8` | `d10c2b778dbc06cc7cc4df45f33c51856c9c82aa` |
| `m1` | `m0` + 변이 ① 열쇠를 `(numId, ilvl)` 로 되돌림 | 사본 | 같다 |
| `m2` | `m0` + 변이 ② 다시 시작을 아예 없앰 | 사본 | 같다 |
| `m3` | `m0` + 읽기 (B) | 사본 | 같다 |

**심링크 확인 — 측정 전과 후 모두 빈 출력이다.**

```bash
find 00_test 02_docs 05_external 08_output harness -maxdepth 1 -type l
# 측정 전: 빈 출력 · 측정 후: 빈 출력
```

**사본을 겨눠도 작업 트리를 겨눠도 출력이 같다.** `q75_tocrun.py` 를
`--product tree=03_src` 와 `--product tree=<m0 사본>/03_src` 로 돌려
**적재 경로 줄만 빼고 바이트 동일**이고, `q75_split.py` 를 작업 트리와 `m0`
사본 두 벌로 돌려 **갈린 자리 0** 이다. 같은 사본 두 번도 **바이트 동일**이다.

---

## 1. 한 줄 답

**두 읽기는 코퍼스에서 갈린다 — 한 문서 일곱 자리다. 그리고 그 자리에
오라클이 있다** — 그 문서 자신의 `TOC` 결과 캐시이고, **읽기 (A)** 를
가리킨다. 그래서 (A) 를 채택했다.

| 읽기 | 문장 | 판정 |
|---|---|---|
| **(A)** | 선언은 **그 실례를 처음 쓰는 문단에서** 쓰이고 거기서 끝난다. 그 문단이 쓰는 수준의 선언만 쓰인다 | **채택** |
| (B) | 실례를 시작할 때 **선언된 모든 수준**의 override 를 그 자리에서 함께 적용한다 | **기각** — 캐시가 글자로 어긋난다 |

---

## 2. §2 의 결과 — 갈리는 자리 전수

`q75_split.py` 로 코퍼스 331경로의 `DN` 라벨을 **자리마다** 견줬다.

| 칸 | `pA` ↔ `pB` | `base` ↔ `pA` ↔ `pB` |
|---|---:|---:|
| 목록 줄 | 331 | 331 |
| 변환이 터진 문서 (`alternate_document_path.docx` — `word/document.xml` 이 없다) | 1 | 1 |
| 견준 문서 | 330 | 330 |
| 라벨이 붙은 자리 (견준 문서 합집합) | 5153 | 5153 |
| **라벨이 갈린 자리** | **7** | **11** |
| 한쪽에만 라벨이 있는 자리 | 0 | 0 |
| 라벨이 갈린 문서 | **1** | 2 |
| 앞머리 `00_test/` — 견준 20 가운데 갈린 문서 | **0** | **0** |

### (A)·(B) 가 갈리는 일곱 자리 — 전부

문서는 `05_external/data/docx-corpus/files/f6e3d1e4a6f8c67bb73a9f05a1d50fc6b3f7584925dc2efd7251a13bf3ae51b8.docx`
하나다 (호주 "Statement of Principles" 법령문).

| # | 자리 | `numId` | `ilvl` | 출처 | `base` | `pA` | `pB` | `_Toc` 책갈피 | 문단 글자 |
|---:|---|---|---:|---|---|---|---|---|---|
| 1 | `body[92]` | `14` | 1 | `style` | `(3)` | `(3)` | `(1)` | (없다) | While schizophrenia attracts ICD10AM code F20.0-F20.3… |
| 2 | `body[93]` | `14` | 1 | `style` | `(4)` | `(4)` | `(2)` | (없다) | For subsection (3), a reference to an ICD10AM code is… |
| 3 | `body[95]` | `14` | 1 | `style` | `(5)` | `(5)` | `(3)` | (없다) | For the purposes of this Statement of Principles, sch… |
| 4 | `body[97]` | `14` | 0 | `style` | `8` | `8` | `1` | `_Toc464055616` | Basis for determining the factors |
| 5 | `body[100]` | `14` | 0 | `style` | `9` | `9` | `2` | `_Toc464055617` | Factors that must exist |
| 6 | `body[127]` | `14` | 0 | `style` | `10` | `10` | `3` | `_Toc464055618` | Relationship to service |
| 7 | `body[130]` | `14` | 0 | `style` | `11` | `11` | `4` | `_Toc464055619` | Factors referring to an injury or disease covered by… |

### 왜 갈리는가 — 원문 직독

`word/numbering.xml` 을 `zipfile`+`xml.etree` 로 직독했다 (제품 import 없음).

| `numId` | `abstractNumId` | `w:lvlOverride` |
|---|---|---|
| `14` | `10` | 없다 |
| `16` | **`10`** (14 와 같다) | **아홉 수준 전부**에 `startOverride = 1` |
| `15` | `12` | 없다 |
| `18` | `12` (15 와 같다) | 아홉 수준 전부에 `startOverride = 1` |

`numId 16` 은 **`ilvl 3` 에서만 쓰인다** (`body[87]`·`body[88]`). 읽기 (B)
는 그 **첫 문단에서 선언된 아홉 수준을 모두** 적용하므로, 그 실례가 쓰지도
않는 `ilvl 0`·`ilvl 1` 의 공유 카운터(그때 7 과 2)를 **지운다**. 그래서
뒤의 절 번호가 `8 9 10 11` 대신 `1 2 3 4` 가 된다. 읽기 (A) 는 그 문단이
쓰는 수준(`ilvl 3`)만 다시 시작시키므로 얕은 수준이 **이어진다**.

### 그 자리의 오라클 — **있다. 그 문서 자신의 `TOC` 결과 캐시다**

이 문서의 `TOC` 지시는 `TOC \o "3-9" \t "…"` 로 **`\h` 가 없다.** 그래서
Word 는 목차 항목을 하이퍼링크로 싸지 않고 평범한 런으로 적었고, 쪽만
`PAGEREF` 필드로 뒀다. `q65_cache.py` 는 항목을 `w:hyperlink` 로 찾으므로
이 문서를 **항목 0개**로 읽는다 (§7 참조). `q75_tocrun.py` 가 필드 구간으로
읽은 결과는 이렇다.

| 칸 | 수 |
|---|---:|
| `TOC` 필드 | 1 |
| 결과 구역의 항목 | 13 |
| 앵커가 있는 항목 | 13 |
| **번호가 있는 항목** | 12 |
| 본문 라벨과 짝이 맞는 항목 | 12 |
| 번호가 없는 항목 | 1 (`Schedule 1 - Dictionary`) |

| 제품 | 같다 | 다름 | 라벨 없음 | 분모 |
|---|---:|---:|---:|---:|
| `base` | **12** | **0** | 0 | 12 |
| `pA` · `m0` | **12** | **0** | 0 | 12 |
| `pB` · `m3` | **8** | **4** | 0 | 12 |

갈리는 네 제목에서 캐시가 글자로 말하는 번호:

| 앵커 | 캐시 | `pA`·`m0` | `pB`·`m3` |
|---|---|---|---|
| `_Toc464055616` | `8` | `8` | `1` |
| `_Toc464055617` | `9` | `9` | `2` |
| `_Toc464055618` | `10` | `10` | `3` |
| `_Toc464055619` | `11` | `11` | `4` |

**보조 근거 — 문서 자신의 본문 상호 참조** (저자가 적은 글자다. 필드가
아니다 — 그 문단에 `w:instrText` 가 0개이고 문서 전체의 `instrText` 14개는
`PAGEREF` 13개와 `TOC` 1개뿐이다).

| 본문 글자 | (A) 에서 | (B) 에서 |
|---|---|---|
| `For subsection (3), a reference to an ICD10AM code is…` | 바로 앞 문단이 `(3)` 이고 그 문단이 **ICD10AM 코드를 말한다** | `(3)` 이 **뒤에 오는** 문단이고 ICD10AM 과 무관하다 |
| `any factor referred to in section 9` | `section 9` = `Factors that must exist` | 절 번호가 `1 2 3 4` 라 **`section 9` 가 없다** |
| `The factors set out in subsections 9(8) to 9(15)` | 그 절의 소항이 `(1)`…`(15)` 이고 `(8)`…`(15)` 가 악화 요인이다 | 같은 이유로 가리킬 자리가 없다 |

**세 자리(#1~#3)에는 `TOC` 항목이 없다** — 그 자리의 근거는 위 상호 참조
하나다. 네 자리(#4~#7)는 캐시가 직접 말한다.

---

## 3. 과업 카드 §3 의 표 — 전 · 후

| 칸 | 기대 (카드) | `base` (전) | **`m0` (후)** | 맞나 |
|---|---|---|---|---|
| `TOC` 캐시 (하이퍼링크 꼴 · `q65_judge`) | `84/84` | **80/84** | **84/84** | ✓ |
| └ `dtf_annual_2024-25` | 40/40 | 36/40 (내려감 4) | **40/40** | ✓ |
| └ `e374310f…` | 33/33 | 33/33 | 33/33 | ✓ |
| └ `ga_technical_148546` | 11/11 | 11/11 | 11/11 | ✓ |
| pandoc `lists_restart_8367` | 바이트 동일 | — | **바이트 동일** (`1. 2. 3.` + `1. 2. 3. 4.`) | ✓ |
| pandoc `lists_level_override` | 바이트 동일 | — | **바이트 동일** (`1.`…`6.`) | ✓ |
| pandoc `lists_restarting` | 바이트 동일 | — | **바이트 동일** (`2. 3. 4.` + `1.`) | ✓ |
| ① `pc3` ㉮ 여러 단계 | `13/13` | 13/13 | **13/13 · 다름 0** | ✓ |
| ① `pc3` 전체 | `16/16` | 16/16 | **16/16 · 다름 0** | ✓ |
| 바뀐 문서 | 1 (목록 331 · 터진 1 · 견준 330) | — | **1** · `Q22` **0/325** · `00_test` **0/20** | ✓ |
| 줄 | 4줄 | — | **4줄** | ✓ |
| 글자 세 갈래 | 줄어든 1 · 그대로 400,207 · 늘어난 1 | — | **1 · 400,207 · 1** · 길이 차 **+0** · 더해진 줄 **0** · 지워진 줄 **0** | ✓ |
| `dtf` 번호 겹침 | `3종 8줄` → `2종 6줄` | `3종 8줄` (`1`×2 · `17`×4 · `2.1`×2) | **`2종 6줄`** (`1`×2 · `17`×4) | ✓ |
| 골든 | 0줄 | — | **0줄** | ✓ |
| 하네스 | `0.955 / 0.959 / 0.966 / 1.000` | 같다 | **같다** | ✓ |
| 절 경로 | `59/59 · 63/63 · 76/76 · 76/76` | 같다 | **같다** | ✓ |

`pc3` 는 `base` 와 `m0` 의 **출력이 바이트 동일**이고, `base` 출력이 커밋된
`05_external/results/Q58_oracle_pc3_after.txt` 와 **바이트 동일**이다
(측정 틀의 기준 재현).

### 바뀐 네 줄 전부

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

---

## 4. 증인 ⑪ 과 변이 두 방향

증인 ⑪ 의 짜임 — `numId` 1 과 6 이 같은 `abstractNumId` 0 을 가리키고,
`numId` 6 은 `ilvl 0`·`ilvl 1` **둘 다**에 `w:startOverride` 1 을 선언한다.
`numId` 6 은 `ilvl 0` 에서 먼저 쓰이고, 그 뒤에 형제 `numId` 1 이 `ilvl 1`
을 올려 둔 다음 `numId` 6 이 `ilvl 1` 을 쓴다.

기댓값 `1. · 2. · 1. · 2. · 2.1 · 2.2` 는 **정책 문장에서 손으로
끌어냈다** — 유도표는 `04_check/numcount.py` 머리말 ⑪ 절이 한 줄씩 적는다.

| 벌 | `numcount` | ⑪ 의 라벨 | 27종 초록 | 빨간불 |
|---|---|---|---:|---|
| `base` (증인 ⑪ 없음) | rc=0 | — | **25 / 27** | `emitted`(F-46) · `robust`(F-39) |
| **`m0`** | **rc=0** | `1. 2. 1. 2. 2.1 2.2` | **25 / 27** | `emitted` · `robust` |
| `m1` 변이 ① 열쇠를 쌍으로 | **rc=1** | 마지막이 **`2.1`** | 24 / 27 | + **`numcount`** |
| `m2` 변이 ② 다시 시작 없앰 | **rc=1** | 셋째가 **`3.`** (`1. 2. 3. 4. 4.1 4.2`) · ③ 도 Red | 24 / 27 | + **`numcount`** |
| `m3` 읽기 (B) | **rc=1** | ⑪ 은 **통과**하고 **⑨** 가 Red (`7.1`) | 24 / 27 | + **`numcount`** |

변이는 **사본의 `03_src` 파일 자리**에 넣었다 — `PYTHONPATH` 로 겨누지
않았다 (`04_check/emitted.py` 가 자기 `sys.path.insert` 를 해서 거짓 초록이
난다). 변이가 들어갔는지 `grep` 출력으로 확인했다.

**기존 증인 아홉은 바이트 동일이다.** `base` 와 `m0` 의 `numcount` 출력
diff 는 **두 줄**뿐이다 — ⑪ 한 줄이 늘고 꼬리 집계가 `증인 9` → `증인 10`
이다 (집계는 이제 돌린 증인을 **세어서** 찍는다).

```diff
 증인 ⑩ 표 칸 안 · 표 밖             라벨 ['1.', '2.', '4.']
+증인 ⑪ 선언은 실례마다 한 번            라벨 ['1.', '2.', '1.', '2.', '2.1', '2.2']

-증인 9 · 어긋남 0건
+증인 10 · 어긋남 0건
```

---

## 5. 전수 목록 (상시 묶음이 아니다)

| 검사 | `base` | `m0` |
|---|---|---|
| `emitted 05_external/data` (I8 전수) | rc=1 · `문서 432개 · 잎 84125개 중 19130개 어긋남 (변환 실패 2개)` | rc=1 · **출력이 `base` 와 바이트 동일** |
| `fullrow $(cat Q22_paths.txt)` (677표) | rc=0 · `증인 1표 · 문서 324개(읽지 못한 것 1개) · 표 677개 · 행 5905개 · 전폭 행 583개 · 어긋난 행 0건` | rc=0 · **출력이 `base` 와 바이트 동일** |

---

## 6. 하네스 · 골든 · 결정성

케이스마다 `rm -rf 00_test/_out/word2md` 뒤 단독으로 돌렸다.

| 케이스 | OVERALL | (3층) | STRUCT | BLOCK | TEXT | ASSETS | FEATURES | 절 경로 |
|---|---|---|---|---|---|---|---|---|
| `L1_naive_spec` | 0.955 | 0.953 | 1.000 | 0.971 | 0.986 | 6/6 | 31/35 (+2부분) | `59/59` |
| `L1_spec02` | 0.959 | 0.958 | 1.000 | 0.975 | 1.000 | 7/7 | 0/1 | `63/63` |
| `L2_complex_spec` | 0.966 | 0.966 | 1.000 | 1.000 | 0.998 | 4/4 | 0/1 | `76/76` |
| `L2_math_spec` | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0/0 | 0/1 | `76/76` |

`base` 와 `m0` 의 하네스·`golden` 출력은 **사본 경로 글자만 빼고 바이트
동일**이다. 골든 파일은 **0줄** 바뀌었다 (`00_test` 20문서의 출력이 그대로다).

결정성 — 같은 입력 2회 변환이 바이트 동일이다
(`dtf_annual_2024-25` · `00_test/L1_naive_spec.docx`). 측정 도구도
같은 사본 두 번에 바이트 동일이다.

---

## 7. 측정 도구의 한계 — **먼저 적는다**

| 도구 | 한계 |
|---|---|
| `q75_split.py` | **출력 횟수를 세지 않는다** (§6.6) — 라벨 **값**이 두 벌에서 같은가만 본다. 손실·중복의 근거로 쓰지 않았다 (그 셋은 `q72_cmp.py` 가 낸 §3 의 값이다) |
| `q75_tocrun.py` | ① **출력 횟수를 세지 않는다.** ② `q65_cache.py` 의 **규칙 C**(가름을 본문 책갈피 구간으로 확인한다)를 **넣지 않았다.** 그래서 `다름` 칸에 "번호가 본문 글자다" 가 섞인다 — 전수에서 `88556f1d…` 가 세 벌 모두 `다름 28` 인 것이 그 꼴이다. **이 도구의 절대값을 84 분모와 견주지 마라.** 이 보고가 쓰는 주장은 **같은 도구로 제품 셋을 견준 차이**뿐이다 |
| `q65_cache.py` (먼저부터 있던 것) | 항목을 **`w:hyperlink`** 로만 찾는다. `TOC` 지시에 `\h` 가 없는 문서는 **항목 0개**로 읽는다 — `Q65_census.md` 의 "캐시가 있는 문서 10" 과 "오라클로 쓸 수 있는 항목 84" 가 **그만큼 적게 센 수**다 |

### 런 꼴까지 넣은 전수 — **같은 도구로 세 벌을 견뤘다**

`q75_tocrun.py` 를 331경로 전부에 돌렸다 (`번호가 있는 항목` 합 1113 ·
변환이 터진 문서 1). 세 벌의 `같다/다름` 이 **다른 문서는 둘뿐**이다.

| 문서 | 번호 있는 항목 | `base` | `pA` | `pB` |
|---|---:|---|---|---|
| `au_gov/dtf_annual_2024-25` | 50 | 36 같다 · **4 다름** · 10 라벨 없음 | **40 같다 · 0 다름** | 40 같다 · 0 다름 |
| `docx-corpus/files/f6e3d1e4…` | 12 | **12 같다 · 0 다름** | **12 같다 · 0 다름** | 8 같다 · **4 다름** |
| `docx-corpus/files/e374310f…` | 33 | 33 같다 | 33 같다 | 33 같다 |
| `au_gov/ga_technical_148546` | 11 | 11 같다 | 11 같다 | 11 같다 |
| `pandoc/…/0_level_headers` | 1 | 1 같다 | 1 같다 | 1 같다 |
| `docx-corpus/files/88556f1d…` | 80 | 0 같다 · 28 다름 · 52 라벨 없음 | **같다** | **같다** |
| `docx-corpus/files/85cb35fd…` | 878 | 0 같다 · 0 다름 · 878 라벨 없음 | **같다** | **같다** |
| `docx-corpus/files/55a8de25…` | 30 | 0 같다 · 0 다름 · 30 라벨 없음 | **같다** | **같다** |
| `docx-corpus/files/b5de15e4…` | 14 | 0 같다 · 14 라벨 없음 | **같다** | **같다** |
| `docx-corpus/files/df3968f8…` | 4 | 0 같다 · 4 라벨 없음 | **같다** | **같다** |

`88556f1d…` 의 `다름 28` 은 세 벌이 **같은 수**다 — 내 변경이 건드리지
않는다. 그 수는 규칙 C 가 없어서 생긴 것이고 (§7 첫 표) 이 보고의 주장에
쓰지 않는다.

---

## 8. 재현 명령

```bash
SB=<모래상자>/q75
R=/…/word2md

# 사본 — 03_src·04_check 만 꺼내고 나머지는 ln -sfn · AGENTS.md 는 복사
for v in base pA pB; do
  rm -rf "${SB:?}/${v:?}"; mkdir -p "$SB/$v"
  git -C $R archive ade13ba 03_src 04_check | tar -x -C "$SB/$v"
  cp $R/AGENTS.md "$SB/$v/AGENTS.md"
  for d in 00_test harness 08_output 05_external 02_docs; do
    ln -sfn "$R/$d" "$SB/$v/$d"
  done
done
for v in m0 m1 m2 m3; do      # 같은 꼴로 1698108 에서 꺼낸다
  rm -rf "${SB:?}/${v:?}"; mkdir -p "$SB/$v"
  git -C $R archive 1698108 03_src 04_check | tar -x -C "$SB/$v"
  cp $R/AGENTS.md "$SB/$v/AGENTS.md"
  for d in 00_test harness 08_output 05_external 02_docs; do
    ln -sfn "$R/$d" "$SB/$v/$d"
  done
done
git -C $R rev-parse ade13ba:03_src ade13ba:04_check \
                    1698108:03_src 1698108:04_check
find $R/00_test $R/02_docs $R/05_external $R/08_output $R/harness \
     -maxdepth 1 -type l          # 측정 전·후 모두 빈 출력

# 탐침·변이 — `numbers.py` 의 세 줄을 바꾼다. 넣은 뒤 grep 출력으로 확인한다
#  pA : `(num_id, ilvl) not in used` → `num_id not in used` · `used.add(num_id)`
#  pB·m3 : `if num_id not in used:` + `one.levels` 를 돌며 선언된 수준을 모두 pop
#  m1 : 열쇠를 `(num_id, ilvl)` 로 되돌린다
#  m2 : `if here.start_override …` 두 줄을 지운다
grep -n "not in used\|used.add\|seats.pop" $SB/*/03_src/word2md/dla/numbers.py

cd $R

# §2 — 갈리는 자리 전수
python3 -I 05_external/tools/q75_split.py \
  --product base=$SB/base/03_src --product pA=$SB/pA/03_src \
  --product pB=$SB/pB/03_src --paths 05_external/results/Q64_paths.txt \
  --prefix 00_test/ --out $SB/out/split3.md
python3 -I 05_external/tools/q75_split.py \
  --product pA=$SB/pA/03_src --product pB=$SB/pB/03_src \
  --paths 05_external/results/Q64_paths.txt --prefix 00_test/ \
  --out $SB/out/splitAB.md
# 채택한 제품이 탐침 A 와 같은 답을 내는가 → 갈린 자리 0
python3 -I 05_external/tools/q75_split.py \
  --product pA=$SB/pA/03_src --product m0=$SB/m0/03_src \
  --paths 05_external/results/Q64_paths.txt --out $SB/out/split_pA_m0.md

# §2 — 그 문서의 선언 직독 (제품 import 없음)
python3 -I - "05_external/data/docx-corpus/files/f6e3d1e4a6f8c67bb73a9f05a1d50fc6b3f7584925dc2efd7251a13bf3ae51b8.docx" <<'PY'
import sys, zipfile, xml.etree.ElementTree as ET
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
root = ET.fromstring(zipfile.ZipFile(sys.argv[1]).read("word/numbering.xml"))
for num in root.iter(W + "num"):
    ab = num.find(W + "abstractNumId")
    ov = [(lo.get(W + "ilvl"),
           (lo.find(W + "startOverride").get(W + "val")
            if lo.find(W + "startOverride") is not None else None))
          for lo in num.iter(W + "lvlOverride")]
    print("numId %-4s abstract=%-4s lvlOverride=%s"
          % (num.get(W + "numId"), ab.get(W + "val") if ab is not None else None, ov))
PY

# §2 — 런 꼴 TOC 캐시 오라클
python3 -I 05_external/tools/q75_tocrun.py \
  --docx "05_external/data/docx-corpus/files/f6e3d1e4a6f8c67bb73a9f05a1d50fc6b3f7584925dc2efd7251a13bf3ae51b8.docx" \
  --product base=$SB/base/03_src --product m0=$SB/m0/03_src \
  --product m3=$SB/m3/03_src

# §3 — 하이퍼링크 꼴 TOC 캐시 84자리
for n in au_gov/dtf_annual_2024-25 \
   docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef \
   au_gov/ga_technical_148546; do
  python3 -I 05_external/tools/q65_judge.py \
    --product base=$SB/base/03_src --product m0=$SB/m0/03_src \
    --docx "05_external/data/$n.docx"
done

# §3 — 오라클 ① (도구가 ROOT 를 자기 __file__ 에서 유도하므로 사본의 것을 돌린다)
for v in base m0; do
  python3 -I "$SB/$v/05_external/tools/q58_oracle.py" \
    "05_external/data/au_gov/pc_productivity_vol3.docx" \
    "05_external/data/au_gov/pc_productivity_vol3 copy.txt"
done

# §3 — pandoc 정답 셋
for d in lists_restart_8367 lists_level_override lists_restarting; do
  for v in base m0; do
    PYTHONPATH=$SB/$v/03_src python3 -m word2md \
      "05_external/data/pandoc/repo/test/docx/$d.docx" -o $SB/out/pd_${d}_$v.md
  done
  cmp $SB/out/pd_${d}_base.md $SB/out/pd_${d}_m0.md
done

# §3 — 바뀐 문서 · 글자 세 갈래
for v in base m0; do
  python3 -I 05_external/tools/q72_dump.py --src $SB/$v/03_src \
    --paths 05_external/results/Q64_paths.txt --out $SB/dump_$v
done
python3 -I 05_external/tools/q72_cmp.py --dump 앞=$SB/dump_base \
  --dump 뒤=$SB/dump_m0 --subset 05_external/results/Q22_paths.txt \
  --prefix 00_test/

# §3 — dtf 번호 겹침
for v in base m0; do
  PYTHONPATH=$SB/$v/03_src python3 -m word2md \
    "05_external/data/au_gov/dtf_annual_2024-25.docx" -o $SB/out/dtf_$v.md
done
diff -u $SB/out/dtf_base.md $SB/out/dtf_m0.md

# §4 — 상시 27종 · 변이 (사본에서 --update 를 돌리지 않는다)
for v in base m0 m1 m2 m3; do cd "$SB/$v"
  for c in roundtrip headings tables numbering rels order captions \
           invariants snapshot labels ir1 emitted output golden coarse \
           robust pages once segs fields tocs borders canon fullrow \
           numcount startover roster; do
    PYTHONPATH=03_src python3 04_check/$c.py >/dev/null 2>&1; echo "$c rc=$?"
  done
done

# §5 — 전수 목록
for v in base m0; do cd "$SB/$v"
  PYTHONPATH=03_src python3 04_check/emitted.py 05_external/data
  PYTHONPATH=03_src python3 04_check/fullrow.py $(cat $R/05_external/results/Q22_paths.txt)
done

# §6 — 하네스 · 골든 · 결정성
for v in base m0; do
  for c in L1_naive_spec L1_spec02 L2_complex_spec L2_math_spec; do
    rm -rf $R/00_test/_out/word2md; cd "$SB/$v"
    python3 -m harness -c $c -e word2md
  done
  cd "$SB/$v"; PYTHONPATH=03_src python3 04_check/golden.py
done
cd $R
PYTHONPATH=03_src python3 -m word2md 00_test/L1_naive_spec.docx -o /tmp/a.md
PYTHONPATH=03_src python3 -m word2md 00_test/L1_naive_spec.docx -o /tmp/b.md
cmp /tmp/a.md /tmp/b.md
```
