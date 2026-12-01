# N-2 · 정답 대조의 대상 목록

정답은 **Word 에서 "일반 텍스트(.txt)" 로 저장한 파일**이다.
자동 번호가 그때 글자로 바뀐다. 아래 문서를 Word 로 열고,
`파일 → 다른 이름으로 저장 → 형식: 일반 텍스트` 로 저장해 주면 된다.
인코딩은 **UTF-8** 로 고른다.

문서 323개 가운데 번호 선언이 있는 **100개**에서 뽑았다. 골든 4문서는 늘 넣는다.
층은 (다단 꼴) × (스타일 사슬 링크) 넷이고 층마다 3문서, 씨앗 0.

| 문서 | 집단 | 다단 | 괄호꼴 | 지역꼴 | startOver | isLgl | 링크 | 공유 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `00_test/L1_naive_spec.docx` | 골든 | 0 | 1 | 0 | 5 | 0 | 0 | 0 |
| `00_test/L1_spec02.docx` | 골든 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| `00_test/L2_complex_spec.docx` | 골든 | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| `00_test/L2_math_spec.docx` | 골든 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `05_external/data/au_gov/dgs_annual_2024-25.docx` | 외부 | 16 | 46 | 0 | 7 | 0 | 12 | 1 |
| `05_external/data/au_gov/dtf_annual_2024-25.docx` | 외부 | 19 | 14 | 0 | 70 | 0 | 2 | 5 |
| `05_external/data/au_gov/dtf_model_report_p1.docx` | 외부 | 10 | 14 | 0 | 29 | 0 | 5 | 3 |
| `05_external/data/au_gov/ga_technical_148546.docx` | 외부 | 8 | 1 | 0 | 9 | 8 | 0 | 2 |
| `05_external/data/au_gov/pc_annual_2017-18.docx` | 외부 | 0 | 12 | 0 | 0 | 0 | 1 | 0 |
| `05_external/data/au_gov/pc_productivity_vol3.docx` | 외부 | 20 | 38 | 0 | 45 | 3 | 18 | 6 |
| `05_external/data/docx-corpus/files/b6f6c7d44b86d0974df06500a8816c9a08b211057493f6f6cac150093822aa51.docx` | 외부 | 0 | 28 | 28 | 0 | 0 | 0 | 0 |
| `05_external/data/docx-corpus/files/b82ad3216a6ebc04676f45379eb279062b630a95b651022f6aa12b9ddc890784.docx` | 외부 | 0 | 0 | 0 | 27 | 108 | 0 | 2 |
| `05_external/data/bizdocbench/files/policy_001.docx` | 외부 | 0 | 1 | 0 | 0 | 0 | 0 | 8 |
| `05_external/data/pandoc/repo/test/docx/german_styled_lists.docx` | 외부 | 0 | 0 | 0 | 0 | 0 | 1 | 1 |
| `05_external/data/docx-corpus/files/c2538dfec0d613d2bf90f276f23373862f9894bed234870d96d6be534baef75e.docx` | 외부 | 0 | 0 | 0 | 0 | 0 | 1 | 1 |
| `05_external/data/bizdocbench/files/finance_019.docx` | 외부 | 0 | 0 | 0 | 0 | 0 | 1 | 0 |
| `05_external/data/docx-corpus/files/b8f3950d0b66624c95df3a42d7400bb088d04fc3f3660d689e6369314ce12a6f.docx` | 외부 | 55 | 0 | 0 | 63 | 32 | 0 | 3 |
| `05_external/data/docx-corpus/files/f12dff0867e3da09528930ea18a1e34c125ef3b5e4ff592516e9b8b3e3adc40b.docx` | 외부 | 34 | 0 | 0 | 0 | 8 | 0 | 1 |
| `05_external/data/bizdocbench/files/legal_021.docx` | 외부 | 18 | 22 | 0 | 0 | 2 | 0 | 0 |
| `05_external/data/docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef.docx` | 외부 | 27 | 8 | 0 | 37 | 24 | 1 | 4 |
| `05_external/data/pandoc/repo/test/docx/text_in_shape_format.docx` | 외부 | 132 | 48 | 0 | 81 | 0 | 4 | 3 |
| `05_external/data/docx-corpus/files/55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx` | 외부 | 18 | 70 | 0 | 0 | 2 | 7 | 10 |

## 최소 집합 — 이것만 열어도 여섯 꼴을 전부 덮는다

   `05_external/data/au_gov/pc_productivity_vol3.docx`
      덮는 꼴 — multi · bracket · start · lgl · link
   `00_test/L1_spec02.docx`
      덮는 꼴 — local

덮지 못한 꼴 — 없다

열 뜻 — **다단**: `%1.%2.` 처럼 앞 수준을 참조하는 `w:lvl` 수 · **괄호꼴**: `(%1)`·`%1)` ·
**지역꼴**: `ganada`·`decimalEnclosedCircle` 등 · **startOver**: 시작 번호 재지정 ·
**링크**: `numStyleLink`·`styleLink` · **공유**: 같은 `abstractNumId` 를 둘 이상이 가리킴

