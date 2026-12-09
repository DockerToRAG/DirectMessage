# Q-81 번호꼴 측정 — 꼴마다 네 수

기준: `05_external/Q81_CRITERION.md` (측정 전에 적었다).
제품 사본의 묶음 해시: `d8f316f92745d573c36cc8ded33f532f63570eb8`
문서 351개 가운데 읽은 것 **350** · 읽지 못한 것 **1**

**분모**: md5 가 같은 사본을 하나로 줄인 351 목록 (05_external/results/Q81_paths.txt). 05_external/data 의 .docx 432개 가운데 별개 바이트는 351개다

## 1. 제안 규칙이 더 잡는 자리 `P` = **17914**

### (ㄱ) 관문별 독립 셈 — 한 자리가 여러 관문에 들면 여러 번 센다

| 관문 | 자리 |
|---|---:|
| 글상자 | 64 |
| 표 안 | 4974 |
| 목차 | 1312 |
| numPr | 289 |
| 윤곽 9 | 44 |
| 다른 역할 | 31 |
| 길다 | 8694 |
| 빈 문단 | 448 |
| 선언 | 3 |

### (ㄴ) 우선순위 귀속 셈 — 첫 관문에만. 합이 `|P|` 다

| 관문 | 자리 |
|---|---:|
| 글상자 | 64 |
| 표 안 | 4955 |
| 목차 | 1312 |
| numPr | 252 |
| 윤곽 9 | 44 |
| 다른 역할 | 30 |
| 길다 | 7757 |
| 빈 문단 | 231 |
| 선언 | 0 |
| 기타 | 3269 |
| **합** | **17914** |

`기타` 가 과녁 `T` 다 — 관문 아홉을 다 지났고 신호 다섯이 다 거짓이다.

### (ㄷ) 꼴마다 **자리가 어디로 갔는가** — 모집단 전체

`전체` 는 `pipeline._body` 의 자리 수다. `이미 제목` 은 제품이 제목으로
낸 것이고, 관문 칸은 `P` 의 (ㄴ) 귀속이다. `그 밖` 은 제목도 아니고
`P` 도 아닌 자리다 (꼴이 `번호없음` 이고 크지도 않다).

| 꼴 | 전체 | 이미 제목 | 글상자 | 표 안 | 목차 | numPr | 윤곽 9 | 다른 역할 | 길다 | 빈 문단 | 선언 | 기타 | 그 밖 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 괄호쌍-숫자 | 3621 | 5 | 0 | 29 | 15 | 45 | 0 | 0 | 2738 | 0 | 0 | 789 | 0 |
| 괄호쌍-글자 | 6554 | 47 | 0 | 66 | 0 | 0 | 0 | 0 | 4056 | 0 | 0 | 2385 | 0 |
| 닫는괄호-숫자 | 473 | 31 | 0 | 336 | 16 | 0 | 0 | 0 | 59 | 0 | 0 | 31 | 0 |
| 십진 | 6423 | 1601 | 13 | 3035 | 1083 | 38 | 17 | 0 | 636 | 0 | 0 | 0 | 0 |
| 한글-점 | 64 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 28 | 0 | 0 | 36 | 0 |
| 로마-점 | 69 | 14 | 0 | 38 | 7 | 0 | 0 | 0 | 5 | 0 | 0 | 5 | 0 |
| 글자-점 | 163 | 33 | 0 | 86 | 7 | 0 | 0 | 0 | 16 | 0 | 0 | 21 | 0 |
| 글자-닫는괄호 | 22 | 12 | 0 | 6 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 2 | 0 |
| 원문자 | 9 | 1 | 0 | 8 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 번호없음 | 88577 | 6884 | 51 | 1351 | 184 | 169 | 27 | 30 | 217 | 231 | 0 | 0 | 79433 |

## 2. 꼴마다 네 수 (과녁 `T` = **3269**)

| 꼴 | 자리 수 | 제목으로 보이는 것 | 아닌 것 | 가를 수 없는 것 | 문서 수 | 판정률 | 제목 비율 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 괄호쌍-숫자 | 789 | 86 | 281 | 422 | 8 | 46.5% | 23.4% |
| 괄호쌍-한글 | 0 | 0 | 0 | 0 | 0 | - | - |
| 괄호쌍-글자 | 2385 | 14 | 1915 | 456 | 11 | 80.9% | 0.7% |
| 닫는괄호-숫자 | 31 | 0 | 28 | 3 | 6 | 90.3% | 0.0% |
| 십진 | 0 | 0 | 0 | 0 | 0 | - | - |
| 한글-점 | 36 | 2 | 33 | 1 | 3 | 97.2% | 5.7% |
| 한글-닫는괄호 | 0 | 0 | 0 | 0 | 0 | - | - |
| 로마-점 | 5 | 3 | 0 | 2 | 1 | 60.0% | 100.0% |
| 로마-닫는괄호 | 0 | 0 | 0 | 0 | 0 | - | - |
| 글자-점 | 21 | 3 | 10 | 8 | 4 | 61.9% | 23.1% |
| 글자-닫는괄호 | 2 | 0 | 1 | 1 | 2 | 50.0% | 0.0% |
| 원문자 | 0 | 0 | 0 | 0 | 0 | - | - |
| 번호없음 | 0 | 0 | 0 | 0 | 0 | - | - |

`열밖` 판정이 있으면 셈이 깨진 것이다: 0

## 3. 채택선 A1…A4 (기준 §4)

| 꼴 | A1 자리≥30 | A2 문서≥5 | A3 판정률≥50% | A4 제목비율≥80% | 결론 |
|---|---|---|---|---|---|
| 괄호쌍-숫자 | 충족 | 충족 | 미달 | 미달 | 기각 |
| 괄호쌍-글자 | 충족 | 충족 | 충족 | 미달 | 기각 |
| 닫는괄호-숫자 | 충족 | 충족 | 충족 | 미달 | 기각 |
| 한글-점 | 충족 | 미달 | 충족 | 미달 | 기각 |
| 로마-점 | 미달 | 미달 | 충족 | 충족 | 보류 (자리 모자람) |
| 글자-점 | 미달 | 미달 | 충족 | 미달 | 기각 |
| 글자-닫는괄호 | 미달 | 미달 | 충족 | 미달 | 기각 |

## 4. V2 — 글상자**만** 막은, 신호가 서는 자리 (기준 §5)

자리 **34**

| origin | 자리 |
|---|---:|
| textbox | 34 |

| 꼴 | 자리 |
|---|---:|
| 십진 | 11 |
| 번호없음 | 23 |

| 선 신호 | 자리 |
|---|---:|
| keepNext | 0 |
| 굵게 | 17 |
| 큼 | 23 |
| 간격최상위 | 0 |
| 십진세그먼트 | 11 |

## 5. V3 — 원문자 ①…⑳

| 어디서 | 자리 |
|---|---:|
| 워드가 그린다 (`numPr` · `DN` 글자) | 59 |
| 글자 앞머리가 원문자이고 `numPr` 도 있다 | 0 |
| 글자 앞머리가 원문자인데 `numPr` 이 없다 | 9 |

## 6. V4 — 제목으로 보이는 자리의 **바로 앞 제품 제목**

| 꼴 | 앞 제목 없음 | 앞 제목 있음 | 앞 제목 수준 분포 | 앞 제목 근거 분포 |
|---|---:|---:|---|---|
| 괄호쌍-숫자 | 0 | 86 | 1:8 4:1 5:77 | 번호세그먼트:4 번호없음:4 스타일outlineLvl:78 |
| 괄호쌍-글자 | 1 | 13 | 1:4 5:9 | 번호세그먼트:1 스타일outlineLvl:12 |
| 한글-점 | 0 | 2 | 1:2 | 번호없음:2 |
| 로마-점 | 0 | 3 | 1:3 | 번호세그먼트:1 번호없음:2 |
| 글자-점 | 0 | 3 | 1:3 | 번호없음:3 |

제품이 **십진 추론 제목**을 가진 문서 62 · **선언 제목**을 가진 문서 123

## 7. 꼴마다 표본 글자 (판정별 앞 4개 · 문서 순서)

### 괄호쌍-숫자

- **제목** (86)
  - `05_external/data/docx-corpus/files/85cb35fdf7932714261a91d7fc90a7a365c625cb11a3b52c3e047c71e168414f.docx` "(1)\tIn this Act —" — R=False C=True S=True len=17 q1=40
  - `05_external/data/docx-corpus/files/85cb35fdf7932714261a91d7fc90a7a365c625cb11a3b52c3e047c71e168414f.docx` "(2)\tIn subsection (1) —" — R=False C=True S=True len=23 q1=40
  - `05_external/data/docx-corpus/files/85cb35fdf7932714261a91d7fc90a7a365c625cb11a3b52c3e047c71e168414f.docx` "(3)\tIn this section —" — R=False C=True S=True len=21 q1=40
  - `05_external/data/docx-corpus/files/85cb35fdf7932714261a91d7fc90a7a365c625cb11a3b52c3e047c71e168414f.docx` "(1)\tIn this section —" — R=False C=True S=True len=21 q1=40
- **아님** (281)
  - `05_external/data/docx-corpus/files/85cb35fdf7932714261a91d7fc90a7a365c625cb11a3b52c3e047c71e168414f.docx` "(3)\tA district can only be designated a city if —" — R=True C=False S=False len=49 q1=40
  - `05_external/data/docx-corpus/files/85cb35fdf7932714261a91d7fc90a7a365c625cb11a3b52c3e047c71e168414f.docx` "(2)\tThe council’s governing role includes the following —" — R=True C=False S=False len=57 q1=40
  - `05_external/data/docx-corpus/files/85cb35fdf7932714261a91d7fc90a7a365c625cb11a3b52c3e047c71e168414f.docx` "(5)\tThis section is subject to section 2.18A." — R=True C=False S=False len=45 q1=40
  - `05_external/data/docx-corpus/files/85cb35fdf7932714261a91d7fc90a7a365c625cb11a3b52c3e047c71e168414f.docx` "(2)\tA councillor may —" — R=True C=False S=True len=22 q1=40
- **가를수없음** (422)
  - `05_external/data/docx-corpus/files/85cb35fdf7932714261a91d7fc90a7a365c625cb11a3b52c3e047c71e168414f.docx` "(1)\tThis Act provides for a system of local government by —" — R=False C=False S=False len=59 q1=40
  - `05_external/data/docx-corpus/files/85cb35fdf7932714261a91d7fc90a7a365c625cb11a3b52c3e047c71e168414f.docx` "(2)\tThis Act is intended to result in —" — R=False C=False S=True len=39 q1=40
  - `05_external/data/docx-corpus/files/85cb35fdf7932714261a91d7fc90a7a365c625cb11a3b52c3e047c71e168414f.docx` "(2)\tFor the purposes of this Act —" — R=False C=False S=True len=34 q1=40
  - `05_external/data/docx-corpus/files/85cb35fdf7932714261a91d7fc90a7a365c625cb11a3b52c3e047c71e168414f.docx` "(1)\tRegulations may —" — R=False C=False S=True len=21 q1=40

### 괄호쌍-글자

- **제목** (14)
  - `05_external/data/docx-corpus/files/df3968f8a62828dc566b2ada0a9f0167a2fa1a871004af71fbe566ffd030e84d.docx` "(i)\tright to life; or" — R=False C=True S=True len=21 q1=23
  - `05_external/data/docx-corpus/files/85cb35fdf7932714261a91d7fc90a7a365c625cb11a3b52c3e047c71e168414f.docx` "(a)\ta vehicle; or" — R=False C=True S=True len=17 q1=40
  - `05_external/data/docx-corpus/files/85cb35fdf7932714261a91d7fc90a7a365c625cb11a3b52c3e047c71e168414f.docx` "(I)\tthe prescribed amount; or" — R=False C=True S=True len=29 q1=40
  - `05_external/data/docx-corpus/files/85cb35fdf7932714261a91d7fc90a7a365c625cb11a3b52c3e047c71e168414f.docx` "(v)\tinvestments; or" — R=False C=True S=True len=19 q1=40
- **아님** (1915)
  - `05_external/data/docx-corpus/files/df3968f8a62828dc566b2ada0a9f0167a2fa1a871004af71fbe566ffd030e84d.docx` "(a)\tthe Autonomous Sanctions Act 2011;" — R=True C=False S=False len=38 q1=23
  - `05_external/data/docx-corpus/files/df3968f8a62828dc566b2ada0a9f0167a2fa1a871004af71fbe566ffd030e84d.docx` "(b)\tthe Customs Act 1901;" — R=True C=False S=False len=25 q1=23
  - `05_external/data/docx-corpus/files/df3968f8a62828dc566b2ada0a9f0167a2fa1a871004af71fbe566ffd030e84d.docx` "(c)\tthe Migration Act 1958." — R=True C=False S=False len=27 q1=23
  - `05_external/data/docx-corpus/files/df3968f8a62828dc566b2ada0a9f0167a2fa1a871004af71fbe566ffd030e84d.docx` "(a)\tbribery; or" — R=True C=False S=True len=15 q1=23
- **가를수없음** (456)
  - `05_external/data/docx-corpus/files/df3968f8a62828dc566b2ada0a9f0167a2fa1a871004af71fbe566ffd030e84d.docx` "(i)\tright to life; or" — R=True C=True S=True len=21 q1=23
  - `05_external/data/docx-corpus/files/df3968f8a62828dc566b2ada0a9f0167a2fa1a871004af71fbe566ffd030e84d.docx` "(i)\tright to life; or" — R=True C=True S=True len=21 q1=23
  - `05_external/data/au_gov/dtf_annual_2024-25.docx` "(a) Contribution is net of administrative costs to support the fund to 202829." — R=False C=False S=False len=78 q1=36
  - `05_external/data/au_gov/dtf_annual_2024-25.docx` "(a) Table may not add due to rounding." — R=False C=False S=False len=38 q1=36

### 닫는괄호-숫자

- **제목** (0)
  - (없다)
- **아님** (28)
  - `05_external/data/docx-corpus/files/79d8711a86e34c821ccafcea7a24117f60108bda7246055964b5b6f3e8805a82.docx` "1) катехоламиновая (КА), дофаминовая (ДА) системы в лимбических структурах мозга;" — R=True C=False S=False len=81 q1=41
  - `05_external/data/docx-corpus/files/79d8711a86e34c821ccafcea7a24117f60108bda7246055964b5b6f3e8805a82.docx` "2) эндогенная опиоидная система;" — R=True C=False S=True len=32 q1=41
  - `05_external/data/docx-corpus/files/79d8711a86e34c821ccafcea7a24117f60108bda7246055964b5b6f3e8805a82.docx` "3) ГАМК–ергическая система (ГАМК – гамма–аминомасляная кислота);" — R=True C=False S=False len=64 q1=41
  - `05_external/data/docx-corpus/files/79d8711a86e34c821ccafcea7a24117f60108bda7246055964b5b6f3e8805a82.docx` "4) N–метил–D–аспартатная система;" — R=True C=False S=True len=33 q1=41
- **가를수없음** (3)
  - `05_external/data/docx-corpus/files/79d8711a86e34c821ccafcea7a24117f60108bda7246055964b5b6f3e8805a82.docx` "5) эндогенные лиганды каннабиноидных рецепторов (анандамид и палмитоилэтаноламид)." — R=True C=True S=False len=82 q1=41
  - `05_external/data/docx-corpus/files/db822096314e52bdad631dad5d2105564740bcb7509f70e017a0a60ea15e10b6.docx` "4) 25-ти дворовых территорий городского округа общей площадью 24664,0 м2;" — R=True C=True S=True len=73 q1=73
  - `05_external/data/docx-corpus/files/0322da5b7508006be3cdad8b918f6315f1e2b8699283f9974b404449b23355f5.docx` "2) от Главы Арамильского городского округа 18.01.2023." — R=True C=True S=False len=54 q1=29

### 한글-점

- **제목** (2)
  - `05_external/data/docx-corpus/files/a57732c3537d9d458a0f8b7b7c73a47e8c83e23f07b4ed4c90ecac290983d9d8.docx` "나. 개인정보 이용 목적" — R=False C=True S=True len=13 q1=13
  - `05_external/data/docx-corpus/files/a57732c3537d9d458a0f8b7b7c73a47e8c83e23f07b4ed4c90ecac290983d9d8.docx` "다. 개인정보 보유기간" — R=False C=True S=True len=12 q1=13
- **아님** (33)
  - `05_external/data/docx-corpus/files/b6f6c7d44b86d0974df06500a8816c9a08b211057493f6f6cac150093822aa51.docx` "가. 사 업 명 : 병 제조용 PET CHIP 구매" — R=True C=False S=False len=28 q1=21
  - `05_external/data/docx-corpus/files/b6f6c7d44b86d0974df06500a8816c9a08b211057493f6f6cac150093822aa51.docx` "나. 사업기간 : 계약체결일로부터 2023년 12월 31일까지" — R=True C=False S=False len=34 q1=21
  - `05_external/data/docx-corpus/files/b6f6c7d44b86d0974df06500a8816c9a08b211057493f6f6cac150093822aa51.docx` "마. 계약방법 : 제한경쟁입찰(품질), 단가계약" — R=True C=False S=False len=26 q1=21
  - `05_external/data/docx-corpus/files/b6f6c7d44b86d0974df06500a8816c9a08b211057493f6f6cac150093822aa51.docx` "바. 낙찰자결정방법 : 최저가로 입찰한 자 / 물품복수낙찰제" — R=True C=False S=False len=33 q1=21
- **가를수없음** (1)
  - `05_external/data/docx-corpus/files/a57732c3537d9d458a0f8b7b7c73a47e8c83e23f07b4ed4c90ecac290983d9d8.docx` "가. 개인정보의 수집 항목" — R=False C=True S=False len=14 q1=13

### 로마-점

- **제목** (3)
  - `05_external/data/docx-corpus/files/d70ca03f952bfc5c32f6306502f9b1853d1e9ad1a37f8f716af158166e4df5fc.docx` "IV. Announcements" — R=False C=True S=True len=17 q1=32
  - `05_external/data/docx-corpus/files/d70ca03f952bfc5c32f6306502f9b1853d1e9ad1a37f8f716af158166e4df5fc.docx` "VI.       GECAP\t\t(Attachment #2)" — R=False C=True S=True len=32 q1=32
  - `05_external/data/docx-corpus/files/d70ca03f952bfc5c32f6306502f9b1853d1e9ad1a37f8f716af158166e4df5fc.docx` "VIII.    New Business" — R=False C=True S=True len=21 q1=32
- **아님** (0)
  - (없다)
- **가를수없음** (2)
  - `05_external/data/docx-corpus/files/d70ca03f952bfc5c32f6306502f9b1853d1e9ad1a37f8f716af158166e4df5fc.docx` "II. Motion to Approve Senate Meeting Agenda" — R=False C=True S=False len=43 q1=32
  - `05_external/data/docx-corpus/files/d70ca03f952bfc5c32f6306502f9b1853d1e9ad1a37f8f716af158166e4df5fc.docx` "III. Motion to Approve Senate Meeting Minutes" — R=False C=True S=False len=45 q1=32

### 글자-점

- **제목** (3)
  - `05_external/data/au_gov/pc_productivity_vol3 copy.docx` "a. Primary applicants granted." — R=False C=True S=True len=30 q1=84
  - `05_external/data/au_gov/pc_productivity_vol3 copy.docx` "a. Australia implemented changes to its screening regime from 1 January 2022." — R=False C=True S=True len=77 q1=84
  - `05_external/data/docx-corpus/files/d70ca03f952bfc5c32f6306502f9b1853d1e9ad1a37f8f716af158166e4df5fc.docx` "I.  Test Zoom Voting" — R=False C=True S=True len=20 q1=32
- **아님** (10)
  - `05_external/data/docx-corpus/files/d16ad0960d4e3666d18b4635f6b1f43234c2377c241ff8c99b068f18de586a5a.docx` "a. 신청서" — R=True C=False S=True len=6 q1=25
  - `05_external/data/docx-corpus/files/d16ad0960d4e3666d18b4635f6b1f43234c2377c241ff8c99b068f18de586a5a.docx` "b. 이전 년도 세금 신고서" — R=True C=False S=True len=15 q1=25
  - `05_external/data/docx-corpus/files/d16ad0960d4e3666d18b4635f6b1f43234c2377c241ff8c99b068f18de586a5a.docx` "c. 최소 2개의 가장 최근 급여 명세서" — R=True C=False S=True len=22 q1=25
  - `05_external/data/docx-corpus/files/d16ad0960d4e3666d18b4635f6b1f43234c2377c241ff8c99b068f18de586a5a.docx` "d. 최소 3개의 저축 및 당좌 예금세이빙즈 및 체킹 계좌에 대한 가장 최근 은행 거래 내역서" — R=True C=False S=False len=52 q1=25
- **가를수없음** (8)
  - `05_external/data/au_gov/pc_productivity_vol3 copy.docx` "a. The HerfindahlHirschman Index (HHI) is a measurement of the concentration of economic activity. The market power inde" — R=False C=False S=False len=191 q1=84
  - `05_external/data/au_gov/pc_productivity_vol3 copy.docx` "a. Entry and exit rates are expressed as a percentage of the number of businesses operating at the beginning of the peri" — R=False C=False S=False len=123 q1=84
  - `05_external/data/au_gov/pc_productivity_vol3 copy.docx` "a. Forecasts are firms’ expected capital expenditure; adjusted for past average differences between expected and realise" — R=False C=True S=False len=131 q1=84
  - `05_external/data/au_gov/pc_productivity_vol3 copy.docx` "a. Technical barriers to trade (TBTs) relate to technical regulations, standards and conformity assessment procedures. S" — R=False C=False S=False len=202 q1=84

### 글자-닫는괄호

- **제목** (0)
  - (없다)
- **아님** (1)
  - `05_external/data/docx-corpus/files/387919cfe04f114abb0972f0018607b21d7b1e1f9fc2c59b5810fe4fb57c3867.docx` "a) student learning of core science concepts changed," — R=True C=False S=False len=53 q1=32
- **가를수없음** (1)
  - `05_external/data/docx-corpus/files/d16ad0960d4e3666d18b4635f6b1f43234c2377c241ff8c99b068f18de586a5a.docx` "c) \t본 정책의 절차 섹션 (J) 아래에 기재된 각 시설의 재정 상담원과 연락." — R=False C=True S=False len=45 q1=25

## 8. 읽지 못한 문서

- `05_external/data/pandoc/fixtures/alternate_document_path.docx` — ValueError

