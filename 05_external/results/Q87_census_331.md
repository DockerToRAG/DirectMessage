# Q-87 census — 번호가 붙은 **빈 문단**

도구: `05_external/tools/q87_census.py` · **선언 쪽 한 방향만 센다**
(`AGENTS.md` §6.6). 출력에 나갔는지는 `q87_numout.py` 가 센다.

| 칸 | 값 |
|---|---|
| `03_src` 자리 | `사본` |
| `03_src` 묶음 해시 | `dc7ad9134c6bed7156a533752c64a84e75ec3ffa` |
| `03_src` 내용 해시 | `9df94ffcd4ea080e15c8bafbe3c483f20887c37c` |
| 경로 목록 | `05_external/results/Q64_paths.txt` |

## 0. 분모

| 칸 | 값 | 분모 |
|---|---:|---|
| 받은 경로 | 331 | 목록 파일 줄 수 |
| 읽지 못한 문서 | 1 | /331 경로 |
| 읽은 문서 | 330 | /331 경로 |
| 번호 선언이 있는 문단 | 5525 | /330 읽은 문서 |
| 그 가운데 **빈 문단** | 372 | /5525 선언 문단 |
| 빈 문단이 있는 문서 | 11 | /330 읽은 문서 |
| 번호 선언 문단이 있는 문서 | 126 | /330 읽은 문서 |

읽지 못한 문서:

* `05_external/data/pandoc/repo/test/docx/alternate_document_path.docx` — `ValueError`: word/document.xml 이 없다: 05_external/data/pandoc/repo/test/docx/alternate_documen

## 1. 두 기준 — **선언 기준**과 **닿는 기준**

| 기준 | 문단 | 문서 | 분모 |
|---|---:|---:|---|
| 선언 기준 (`numId ∉ {"","0"}` · 글자 없음) | 372 | 11 | /5525 선언 문단 |
| 닿는 기준 (+ `w:num` 정의 · `w:lvl` 선언 있음) | 372 | 11 | /372 빈 문단 |
| 정의가 없어 **앞에서** 끊긴 자리 | 0 | 0 | /372 빈 문단 |

## 2. L2 — 끊는 자리를 **따로** 센다 (선언 쪽에서 보이는 것만)

| 자리 | 문단 | 문서 | 분모 |
|---|---:|---:|---|
| `dla/numbers.py` 가 **라벨을 세우지 않았다** | 372 | 11 | /372 닿는 빈 문단 |
| 라벨이 **섰다** | 0 | 0 | /372 닿는 빈 문단 |
| 라벨이 섰고 **글자가 있다** | 0 | 0 | /372 닿는 빈 문단 |

표 밖(`continue` · D-102) / 표 칸 안(`blank_cell` · D-106) 으로 가른 값:

| 자리 | 문단 | 문서 | 분모 |
|---|---:|---:|---|
| 표 밖 — `numbers.py` `continue` (D-102) | 17 | 5 | /372 닿는 빈 문단 |
| 표 칸 안 — `blank_cell` (D-106) | 355 | 7 | /372 닿는 빈 문단 |

라벨이 **섰는데** 뒤 단계가 버리는 자리는 이 도구가 셀 수 없다 —
출력을 봐야 한다 (`q87_numout.py` 의 MUT-L).

## 3. L3 — A·B 를 다시 가른다 (근거: `walk.Site.in_table`)

| 무리 | 근거 | 문단 | 문서 | 분모 |
|---|---|---:|---:|---|
| **A** 표 칸 안 | `in_table=True` | 355 | 7 | /372 빈 문단 |
| **B** 표 밖 | `in_table=False` | 17 | 5 | /372 빈 문단 |

A 의 칸 단위: **칸 355개 · 표 14개** (분모 355 문단)

A 의 열 번호 분포 (`.rNcM` 의 M · **날값**):

| 열 | 문단 | 분모 |
|---|---:|---|
| c0 | 279 | /355 A 문단 |
| c5 | 76 | /355 A 문단 |

A 가 든 표의 **첫 행 첫 칸 글자** — 날값이고 판정에 쓰지 않는다:

| 문서 | 표 | 첫 칸 글자 | 그 표의 빈 자리 |
|---|---|---|---:|
| `342a9a307ebf61d86ca754bb97f18adae66531027b8929171537b726ce52c745.docx` | `body[254]` | `№ п/п` | 225 |
| `72696a37328169df2b5f14c737f69479cc38479ff65311270e120c762353d9e9.docx` | `body[2]` | `` | 21 |
| `0ed0d60bb04b8b0a96f492152d3d1a5d8b4ec338851aa3a33aaee30bd8668db6.docx` | `body[36]` | `` | 17 |
| `dtf_annual_2024-25.docx` | `body[664]` | `Performance measures` | 17 |
| `dtf_annual_2024-25.docx` | `body[629]` | `Performance measures` | 14 |
| `dtf_annual_2024-25.docx` | `body[594]` | `Performance measures` | 12 |
| `dtf_annual_2024-25.docx` | `body[585]` | `Performance measures` | 11 |
| `dtf_annual_2024-25.docx` | `body[635]` | `Performance measures` | 10 |
| `3f0585fac165eafb63e6a91412693091e6ad1146ee529e9e82444a49d30edee5.docx` | `body[17]` | `№ п/п` | 8 |
| `dtf_annual_2024-25.docx` | `body[679]` | `Performance measures` | 8 |
| `dtf_annual_2024-25.docx` | `body[668]` | `Performance measures` | 4 |
| `89de609ec1772bb96a54bc3a9bc9552779c55bccb984702fbd6810a9ebdaa7c8.docx` | `body[18]` | `№ п/п` | 3 |
| `dtf_annual_2024-25.docx` | `body[538]` | `` | 3 |
| `0322da5b7508006be3cdad8b918f6315f1e2b8699283f9974b404449b23355f5.docx` | `body[38]` | `№` | 2 |

B 전수 (17 자리) — `sect_end` 는 `ir0.Section.at` 이 적은 선언이다:

| 문서 | 경로 | numId | ilvl | 출처 | `w:sectPr` | `lvlText` | fmt |
|---|---|---|---:|---|---|---|---|
| `dgs_annual_2024-25.docx` | `body[250]` | 3 | 0 | style | 없다 | `` | bullet |
| `dgs_annual_2024-25.docx` | `body[1977]` | 3 | 0 | style | 없다 | `` | bullet |
| `dgs_annual_2024-25.docx` | `body[2078]` | 17 | 0 | direct | 없다 | `(%1)` | decimal |
| `dgs_annual_2024-25.docx` | `body[2089]` | 19 | 0 | direct | 없다 | `(%1)` | decimal |
| `dgs_annual_2024-25.docx` | `body[2096]` | 45 | 0 | direct | 없다 | `(%1)` | decimal |
| `dtf_annual_2024-25.docx` | `body[923]` | 32 | 0 | style | 없다 | `%1` | decimal |
| `dtf_annual_2024-25.docx` | `body[947]` | 11 | 0 | direct | 없다 | `%1` | decimal |
| `dtf_annual_2024-25.docx` | `body[949]` | 11 | 1 | direct | 없다 | `%1.%2` | decimal |
| `dtf_annual_2024-25.docx` | `body[1017]` | 11 | 0 | direct | 없다 | `%1` | decimal |
| `dtf_annual_2024-25.docx` | `body[1075]` | 11 | 0 | direct | 없다 | `%1` | decimal |
| `dtf_annual_2024-25.docx` | `body[1101]` | 32 | 2 | style | 없다 | `%1.%2.%3` | decimal |
| `dtf_annual_2024-25.docx` | `body[1202]` | 32 | 2 | style | 없다 | `%1.%2.%3` | decimal |
| `dtf_annual_2024-25.docx` | `body[1211]` | 32 | 2 | style | 없다 | `%1.%2.%3` | decimal |
| `dtf_annual_2024-25.docx` | `body[1499]` | 32 | 1 | style | 없다 | `%1.%2` | decimal |
| `finance_019.docx` | `body[376]` | 16 | 0 | direct | 없다 | `` | bullet |
| `03cd29dc2f67a29e0fb011b58e6c07ab377c3b677a38fa29710e735a3bb43575.docx` | `body[17]` | 1 | 0 | direct | 없다 | `%1.` | decimal |
| `6e6d444be20d085e4be6c811a4d4978318018f7a86d1bfe95431ed66397b7b4e.docx` | `body[30]` | 18 | 0 | direct | 없다 | `` | bullet |

| B 의 갈래 | 문단 | 분모 |
|---|---:|---|
| `w:sectPr` 를 든다 (구역 끝) | 0 | /17 B |
| 들지 않는다 | 17 | /17 B |

## 4. 문서별 (빈 문단)

| 문서 | 빈 문단 | A | B | 분모(그 문서 선언 문단) |
|---|---:|---:|---:|---:|
| `05_external/data/docx-corpus/files/342a9a307ebf61d86ca754bb97f18adae66531027b8929171537b726ce52c745.docx` | 225 | 225 | 0 | 287 |
| `05_external/data/au_gov/dtf_annual_2024-25.docx` | 88 | 79 | 9 | 717 |
| `05_external/data/docx-corpus/files/72696a37328169df2b5f14c737f69479cc38479ff65311270e120c762353d9e9.docx` | 21 | 21 | 0 | 21 |
| `05_external/data/docx-corpus/files/0ed0d60bb04b8b0a96f492152d3d1a5d8b4ec338851aa3a33aaee30bd8668db6.docx` | 17 | 17 | 0 | 35 |
| `05_external/data/docx-corpus/files/3f0585fac165eafb63e6a91412693091e6ad1146ee529e9e82444a49d30edee5.docx` | 8 | 8 | 0 | 12 |
| `05_external/data/au_gov/dgs_annual_2024-25.docx` | 5 | 0 | 5 | 361 |
| `05_external/data/docx-corpus/files/89de609ec1772bb96a54bc3a9bc9552779c55bccb984702fbd6810a9ebdaa7c8.docx` | 3 | 3 | 0 | 3 |
| `05_external/data/docx-corpus/files/0322da5b7508006be3cdad8b918f6315f1e2b8699283f9974b404449b23355f5.docx` | 2 | 2 | 0 | 10 |
| `05_external/data/bizdocbench/files/finance_019.docx` | 1 | 0 | 1 | 235 |
| `05_external/data/docx-corpus/files/03cd29dc2f67a29e0fb011b58e6c07ab377c3b677a38fa29710e735a3bb43575.docx` | 1 | 0 | 1 | 129 |
| `05_external/data/docx-corpus/files/6e6d444be20d085e4be6c811a4d4978318018f7a86d1bfe95431ed66397b7b4e.docx` | 1 | 0 | 1 | 36 |

## 5. 선언의 꼴 — 빈 자리의 `numFmt` 와 `lvlText`

| numFmt | `lvlText` | 문단 | 분모 |
|---|---|---:|---|
| decimal | `%1.` | 277 | /372 빈 문단 |
| bullet | `` | 64 | /372 빈 문단 |
| bullet | `` | 15 | /372 빈 문단 |
| decimal | `%1` | 4 | /372 빈 문단 |
| decimal | `(%1)` | 3 | /372 빈 문단 |
| decimal | `%1.%2.%3` | 3 | /372 빈 문단 |
| bullet | `` | 2 | /372 빈 문단 |
| decimal | `%1.%2` | 2 | /372 빈 문단 |
| bullet | `` | 1 | /372 빈 문단 |
| bullet | `` | 1 | /372 빈 문단 |

