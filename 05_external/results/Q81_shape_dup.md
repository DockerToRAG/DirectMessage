# Q-81 번호꼴 측정 — 꼴마다 네 수

기준: `05_external/Q81_CRITERION.md` (측정 전에 적었다).
제품 사본의 묶음 해시: `d8f316f92745d573c36cc8ded33f532f63570eb8`
문서 432개 가운데 읽은 것 **430** · 읽지 못한 것 **2**

**분모**: 05_external/data 의 .docx 432 전부. **md5 가 같은 사본 81개가 섞여 있다** (별개 바이트 351) — 자리와 문서 수가 그만큼 부풀어 있다

## 1. 제안 규칙이 더 잡는 자리 `P` = **17974**

### (ㄱ) 관문별 독립 셈 — 한 자리가 여러 관문에 들면 여러 번 센다

| 관문 | 자리 |
|---|---:|
| 글상자 | 64 |
| 표 안 | 5000 |
| 목차 | 1328 |
| numPr | 295 |
| 윤곽 9 | 45 |
| 다른 역할 | 34 |
| 길다 | 8697 |
| 빈 문단 | 449 |
| 선언 | 3 |

### (ㄴ) 우선순위 귀속 셈 — 첫 관문에만. 합이 `|P|` 다

| 관문 | 자리 |
|---|---:|
| 글상자 | 64 |
| 표 안 | 4981 |
| 목차 | 1328 |
| numPr | 258 |
| 윤곽 9 | 45 |
| 다른 역할 | 33 |
| 길다 | 7758 |
| 빈 문단 | 232 |
| 선언 | 0 |
| 기타 | 3275 |
| **합** | **17974** |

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
| 십진 | 6441 | 1602 | 13 | 3036 | 1099 | 38 | 17 | 0 | 636 | 0 | 0 | 0 | 0 |
| 한글-점 | 64 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 28 | 0 | 0 | 36 | 0 |
| 로마-점 | 69 | 14 | 0 | 38 | 7 | 0 | 0 | 0 | 5 | 0 | 0 | 5 | 0 |
| 글자-점 | 194 | 33 | 0 | 110 | 7 | 0 | 0 | 0 | 17 | 0 | 0 | 27 | 0 |
| 글자-닫는괄호 | 22 | 12 | 0 | 6 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 2 | 0 |
| 원문자 | 9 | 1 | 0 | 8 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 번호없음 | 90707 | 7084 | 51 | 1352 | 184 | 175 | 28 | 33 | 217 | 232 | 0 | 0 | 81351 |

## 2. 꼴마다 네 수 (과녁 `T` = **3275**)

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
| 글자-점 | 27 | 5 | 10 | 12 | 5 | 55.6% | 33.3% |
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
| 글자-점 | 미달 | 충족 | 충족 | 미달 | 기각 |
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
| 글자-점 | 0 | 5 | 1:5 | 번호없음:5 |

제품이 **십진 추론 제목**을 가진 문서 62 · **선언 제목**을 가진 문서 150

## 7. 꼴마다 표본 글자 (판정별 앞 4개 · 문서 순서)

### 괄호쌍-숫자

- **제목** (86)
  - `05_external/data/au_gov/dgs_annual_2024-25.docx` "(1)\tSecured by leased assets." — R=False C=True S=True len=29 q1=31
  - `05_external/data/docx-corpus/files/55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx` "(1)\tIn this Act, unless the contrary intention appears:" — R=False C=True S=True len=55 q1=57
  - `05_external/data/docx-corpus/files/55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx` "(9)\tIn a Schedule to this Act:" — R=False C=True S=True len=30 q1=57
  - `05_external/data/docx-corpus/files/55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx` "(2)\tIn this section:" — R=False C=True S=True len=20 q1=57
- **아님** (281)
  - `05_external/data/au_gov/dgs_annual_2024-25.docx` "(1)\tClassified in accordance with the fair value hierarchy." — R=True C=False S=False len=59 q1=31
  - `05_external/data/au_gov/dgs_annual_2024-25.docx` "(1)\tHeadcount is based on payroll system data." — R=True C=False S=False len=46 q1=31
  - `05_external/data/docx-corpus/files/0cbd600489793bc20f3e340ffc03cc87b68bf1b048870058764e5b53d3404f40.docx` "(1) Opinion on whether the child was maltreated: abused at an emotional or physical level; neglected at emotional or phy" — R=True C=False S=False len=257 q1=111
  - `05_external/data/docx-corpus/files/0cbd600489793bc20f3e340ffc03cc87b68bf1b048870058764e5b53d3404f40.docx` "(2) Risk assessment of the child suffering significant physical and emotional harm, if she remains with her biological f" — R=True C=False S=False len=208 q1=111
- **가를수없음** (422)
  - `05_external/data/au_gov/dgs_annual_2024-25.docx` "(1)\tRefer to Note 4.2.1 for more details on administered items." — R=False C=False S=False len=63 q1=31
  - `05_external/data/au_gov/dgs_annual_2024-25.docx` "(1)\tNew output in 2025." — R=False C=False S=True len=23 q1=31
  - `05_external/data/au_gov/dgs_annual_2024-25.docx` "(1)\tNew output in 2025." — R=False C=False S=True len=23 q1=31
  - `05_external/data/au_gov/dgs_annual_2024-25.docx` "(1)\tRevaluation gain/(loss) due to changes in bond rates." — R=False C=False S=False len=57 q1=31

### 괄호쌍-글자

- **제목** (14)
  - `05_external/data/docx-corpus/files/55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx` "(i)\tsection 15;" — R=False C=True S=True len=15 q1=57
  - `05_external/data/docx-corpus/files/55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx` "(w)\tdecisions under the Witness Protection Act 1994;" — R=False C=True S=True len=52 q1=57
  - `05_external/data/docx-corpus/files/55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx` "(i)\tnotice under section 6A of that Act; or" — R=False C=True S=True len=43 q1=57
  - `05_external/data/docx-corpus/files/8152a6be0e2692d463da36ddaf0b2828031c074897b03b195b85e22d7b95f70d.docx` "(C)  an accredited primary or secondary school." — R=False C=True S=True len=47 q1=83
- **아님** (1915)
  - `05_external/data/au_gov/dtf_annual_2024-25.docx` "(b) Lower actuals primarily reflect lower funds held in the State Administration Unit." — R=True C=False S=False len=86 q1=36
  - `05_external/data/au_gov/dtf_annual_2024-25.docx` "(a) Includes only Parliamentary appropriations." — R=True C=False S=False len=47 q1=36
  - `05_external/data/au_gov/dtf_annual_2024-25.docx` "(a)\tEssential Services Commission" — R=True C=False S=True len=33 q1=36
  - `05_external/data/au_gov/dtf_annual_2024-25.docx` "(b)\tInfrastructure Victoria" — R=True C=False S=True len=27 q1=36
- **가를수없음** (456)
  - `05_external/data/au_gov/dtf_annual_2024-25.docx` "(a) Contribution is net of administrative costs to support the fund to 202829." — R=False C=False S=False len=78 q1=36
  - `05_external/data/au_gov/dtf_annual_2024-25.docx` "(a) Table may not add due to rounding." — R=False C=False S=False len=38 q1=36
  - `05_external/data/au_gov/dtf_annual_2024-25.docx` "(a) Represents undiscounted nominal amount." — R=False C=False S=False len=43 q1=36
  - `05_external/data/au_gov/dtf_annual_2024-25.docx` "(a) Other funds include constitutionally protected schemes and the Health Super Fund." — R=False C=True S=False len=85 q1=36

### 닫는괄호-숫자

- **제목** (0)
  - (없다)
- **아님** (28)
  - `05_external/data/docx-corpus/files/311181f8e02dab4f5a71df35c87f6ae8bf949ca47044f279df4c1c8debaa896a.docx` "5) 공단연수장려금 : 최대 80만원 (연수과정 합격자 대상)" — R=True C=False S=False len=34 q1=25
  - `05_external/data/docx-corpus/files/311181f8e02dab4f5a71df35c87f6ae8bf949ca47044f279df4c1c8debaa896a.docx` "7) 고용기업 별 자체 장학금 (해당자 대상)" — R=True C=False S=True len=25 q1=25
  - `05_external/data/docx-corpus/files/311181f8e02dab4f5a71df35c87f6ae8bf949ca47044f279df4c1c8debaa896a.docx` "8)  숙소/교통지원금 (천안아산과정)" — R=True C=False S=True len=21 q1=25
  - `05_external/data/docx-corpus/files/387919cfe04f114abb0972f0018607b21d7b1e1f9fc2c59b5810fe4fb57c3867.docx` "3) Show how the learning goals are aligned with the unit plan assessment tools." — R=True C=False S=False len=79 q1=32
- **가를수없음** (3)
  - `05_external/data/docx-corpus/files/0322da5b7508006be3cdad8b918f6315f1e2b8699283f9974b404449b23355f5.docx` "2) от Главы Арамильского городского округа 18.01.2023." — R=True C=True S=False len=54 q1=29
  - `05_external/data/docx-corpus/files/79d8711a86e34c821ccafcea7a24117f60108bda7246055964b5b6f3e8805a82.docx` "5) эндогенные лиганды каннабиноидных рецепторов (анандамид и палмитоилэтаноламид)." — R=True C=True S=False len=82 q1=41
  - `05_external/data/docx-corpus/files/db822096314e52bdad631dad5d2105564740bcb7509f70e017a0a60ea15e10b6.docx` "4) 25-ти дворовых территорий городского округа общей площадью 24664,0 м2;" — R=True C=True S=True len=73 q1=73

### 한글-점

- **제목** (2)
  - `05_external/data/docx-corpus/files/a57732c3537d9d458a0f8b7b7c73a47e8c83e23f07b4ed4c90ecac290983d9d8.docx` "나. 개인정보 이용 목적" — R=False C=True S=True len=13 q1=13
  - `05_external/data/docx-corpus/files/a57732c3537d9d458a0f8b7b7c73a47e8c83e23f07b4ed4c90ecac290983d9d8.docx` "다. 개인정보 보유기간" — R=False C=True S=True len=12 q1=13
- **아님** (33)
  - `05_external/data/docx-corpus/files/6846163b6465e4d72c3052a54bf987d5b506a0039adc7c1c6f6025490584dd33.docx` "가. 개인정보의 수집ㆍ이용자(개인정보처리자): LG CNS" — R=True C=False S=True len=32 q1=32
  - `05_external/data/docx-corpus/files/6846163b6465e4d72c3052a54bf987d5b506a0039adc7c1c6f6025490584dd33.docx` "나. 개인정보수집이용목적: 본인 확인, 공지사항 전달 등" — R=True C=False S=True len=31 q1=32
  - `05_external/data/docx-corpus/files/6846163b6465e4d72c3052a54bf987d5b506a0039adc7c1c6f6025490584dd33.docx` "다. 개인정보의 수집 이용항목: 주민등록번호를 제외한 나머지 개인정보(성명, 나이, 학교, 학년, 이메일, 연락처(핸드폰), 주소, 사진 등 사항)" — R=True C=False S=False len=82 q1=32
  - `05_external/data/docx-corpus/files/b6f6c7d44b86d0974df06500a8816c9a08b211057493f6f6cac150093822aa51.docx` "가. 사 업 명 : 병 제조용 PET CHIP 구매" — R=True C=False S=False len=28 q1=21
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

- **제목** (5)
  - `05_external/data/au_gov/pc_productivity_vol3 copy.docx` "a. Primary applicants granted." — R=False C=True S=True len=30 q1=84
  - `05_external/data/au_gov/pc_productivity_vol3 copy.docx` "a. Australia implemented changes to its screening regime from 1 January 2022." — R=False C=True S=True len=77 q1=84
  - `05_external/data/au_gov/pc_productivity_vol3.docx` "a. Primary applicants granted." — R=False C=True S=True len=30 q1=84
  - `05_external/data/au_gov/pc_productivity_vol3.docx` "a. Australia implemented changes to its screening regime from 1 January 2022." — R=False C=True S=True len=77 q1=84
- **아님** (10)
  - `05_external/data/au_gov/dgs_annual_2024-25.docx` "a.\tCenitex" — R=True C=False S=True len=10 q1=31
  - `05_external/data/au_gov/dgs_annual_2024-25.docx` "b. \tVGPB" — R=True C=False S=True len=8 q1=31
  - `05_external/data/au_gov/dgs_annual_2024-25.docx` "c.\tBusiness Licensing Authority" — R=True C=False S=True len=31 q1=31
  - `05_external/data/au_gov/dgs_annual_2024-25.docx` "d.\tMotor Car Traders Claims Committee" — R=True C=False S=False len=37 q1=31
- **가를수없음** (12)
  - `05_external/data/au_gov/dgs_annual_2024-25.docx` "f.\tVictorian Local Government Grants Commission." — R=True C=True S=False len=48 q1=31
  - `05_external/data/au_gov/pc_productivity_vol3 copy.docx` "a. The HerfindahlHirschman Index (HHI) is a measurement of the concentration of economic activity. The market power inde" — R=False C=False S=False len=191 q1=84
  - `05_external/data/au_gov/pc_productivity_vol3 copy.docx` "a. Entry and exit rates are expressed as a percentage of the number of businesses operating at the beginning of the peri" — R=False C=False S=False len=123 q1=84
  - `05_external/data/au_gov/pc_productivity_vol3 copy.docx` "a. Forecasts are firms’ expected capital expenditure; adjusted for past average differences between expected and realise" — R=False C=True S=False len=131 q1=84

### 글자-닫는괄호

- **제목** (0)
  - (없다)
- **아님** (1)
  - `05_external/data/docx-corpus/files/387919cfe04f114abb0972f0018607b21d7b1e1f9fc2c59b5810fe4fb57c3867.docx` "a) student learning of core science concepts changed," — R=True C=False S=False len=53 q1=32
- **가를수없음** (1)
  - `05_external/data/docx-corpus/files/d16ad0960d4e3666d18b4635f6b1f43234c2377c241ff8c99b068f18de586a5a.docx` "c) \t본 정책의 절차 섹션 (J) 아래에 기재된 각 시설의 재정 상담원과 연락." — R=False C=True S=False len=45 q1=25

## 8. 읽지 못한 문서

- `05_external/data/pandoc/fixtures/alternate_document_path.docx` — ValueError
- `05_external/data/pandoc/repo/test/docx/alternate_document_path.docx` — ValueError

