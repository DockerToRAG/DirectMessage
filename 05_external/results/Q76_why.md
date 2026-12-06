# Q-76 · 옛 눈이 `TOC` 캐시를 왜 못 보았나 — **선언마다**

까닭이 **둘**이다 (F-59). 선언마다 가른다 — 이어 붙인 지시를 쪼개지 않는다.

| 칸 | 값 |
|---|---:|
| 분모 — 목록의 경로 | 331 |
| 읽기 실패 | 1 |
| `TOC` 선언이 있는 문서 | 21 |
| `TOC` 선언 수 | 31 |
| 선언 — 옛 눈이 본다 | 18 |
| 선언 — ㉠ `\h` 가 없다 | 12 |
| 선언 — ㉡ 앵커가 `_Toc` 이 아니다 | 1 |
| 선언 — `\h` 는 있는데 하이퍼링크가 0 | 0 |
| 선언 — 결과 없음 | 0 |

## 문서마다 — 옛 눈이 센 `_Toc` 하이퍼링크와 까닭

`옛 눈의 분자` 는 **문서 전체**의 `_Toc` 하이퍼링크 수다 (결과 구역 밖도 센다) — 옛 도구가 항목으로 세던 것이 그것이다.

| 문서 | 선언 | `\h` 있다 | 결과 구역 문단 | 구역 안 링크 | `_Toc` | 다른 앵커 | 앵커 없음 | **옛 눈의 분자** | 까닭 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `05_external/data/au_gov/dgs_annual_2024-25.docx` | 2 | 2 | 39 | 39 | 39 | 0 | 0 | **183** | 옛 눈이 본다 |
| `05_external/data/au_gov/dtf_annual_2024-25.docx` | 3 | 3 | 74 | 74 | 74 | 0 | 0 | **74** | 옛 눈이 본다 |
| `05_external/data/au_gov/dtf_model_report_p1.docx` | 4 | 4 | 30 | 30 | 30 | 0 | 0 | **30** | 옛 눈이 본다 |
| `05_external/data/au_gov/ga_technical_148546.docx` | 3 | 3 | 51 | 51 | 51 | 0 | 0 | **51** | 옛 눈이 본다 |
| `05_external/data/au_gov/pc_annual_2017-18.docx` | 1 | 0 | 23 | 0 | 0 | 0 | 0 | **0** | ㉠ `\h` 가 없다 |
| `05_external/data/docx-corpus/files/2711f7c963873a0daf9662c74788935278dd1e571ef8525c83fba0602e215fdc.docx` | 1 | 1 | 19 | 19 | 19 | 0 | 0 | **19** | 옛 눈이 본다 |
| `05_external/data/docx-corpus/files/5089ba70d8989dbb1f2e6121aef7fd02b117ae0211da5550eb7e398e4a5564c2.docx` | 1 | 0 | 93 | 0 | 0 | 0 | 0 | **0** | ㉠ `\h` 가 없다 |
| `05_external/data/docx-corpus/files/55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx` | 1 | 0 | 38 | 0 | 0 | 0 | 0 | **0** | ㉠ `\h` 가 없다 |
| `05_external/data/docx-corpus/files/79d8711a86e34c821ccafcea7a24117f60108bda7246055964b5b6f3e8805a82.docx` | 1 | 1 | 39 | 44 | 44 | 0 | 0 | **44** | 옛 눈이 본다 |
| `05_external/data/docx-corpus/files/850810a01fbdc43c52730f8afd3fce1dff42b7b440b724a9d8185f1b73c8edd8.docx` | 1 | 1 | 83 | 75 | 0 | 75 | 0 | **0** | ㉡ 앵커가 `_Toc` 이 아니다 |
| `05_external/data/docx-corpus/files/85cb35fdf7932714261a91d7fc90a7a365c625cb11a3b52c3e047c71e168414f.docx` | 1 | 0 | 1066 | 0 | 0 | 0 | 0 | **0** | ㉠ `\h` 가 없다 |
| `05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx` | 1 | 1 | 81 | 81 | 81 | 0 | 0 | **81** | 옛 눈이 본다 |
| `05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx` | 1 | 0 | 74 | 0 | 0 | 0 | 0 | **0** | ㉠ `\h` 가 없다 |
| `05_external/data/docx-corpus/files/b5de15e4a6fb00a0092a85e3ba9d40113f707a5f00725372f9307c5362825357.docx` | 1 | 0 | 40 | 0 | 0 | 0 | 0 | **0** | ㉠ `\h` 가 없다 |
| `05_external/data/docx-corpus/files/df3968f8a62828dc566b2ada0a9f0167a2fa1a871004af71fbe566ffd030e84d.docx` | 1 | 0 | 8 | 0 | 0 | 0 | 0 | **0** | ㉠ `\h` 가 없다 |
| `05_external/data/docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef.docx` | 1 | 1 | 38 | 38 | 38 | 0 | 0 | **38** | 옛 눈이 본다 |
| `05_external/data/docx-corpus/files/eda830930f8f833d881fbc2aafb7eb0fcd73953ce54002b9f65a9c9238c36050.docx` | 1 | 1 | 3 | 3 | 3 | 0 | 0 | **3** | 옛 눈이 본다 |
| `05_external/data/docx-corpus/files/f6e3d1e4a6f8c67bb73a9f05a1d50fc6b3f7584925dc2efd7251a13bf3ae51b8.docx` | 1 | 0 | 13 | 0 | 0 | 0 | 0 | **0** | ㉠ `\h` 가 없다 |
| `05_external/data/pandoc/repo/test/docx/0_level_headers.docx` | 3 | 0 | 5 | 0 | 0 | 0 | 0 | **0** | ㉠ `\h` 가 없다 |
| `05_external/data/pandoc/repo/test/docx/nested_anchors_in_header.docx` | 1 | 1 | 4 | 4 | 4 | 0 | 0 | **4** | 옛 눈이 본다 |
| `05_external/data/pandoc/repo/test/docx/pageref.docx` | 1 | 0 | 2 | 0 | 0 | 0 | 0 | **0** | ㉠ `\h` 가 없다 |

| 문서 까닭 | 수 |
|---|---:|
| ㉠ `\h` 가 없다 | 10 |
| ㉡ 앵커가 `_Toc` 이 아니다 | 1 |
| 옛 눈이 본다 | 10 |

## 선언마다 — 전수

| # | 문서 | 지시 | `\h` | 결과 문단 | 결과 글자 | 링크 | `_Toc` | 다른 | 까닭 |
|---:|---|---|---|---:|---:|---:|---:|---:|---|
| 1 | `05_external/data/au_gov/dgs_annual_2024-25.docx` | `TOC \o "1-4" \h \z \u` | 예 | 26 | 786 | 26 | 26 | 0 | 옛 눈이 본다 |
| 2 | `05_external/data/au_gov/dgs_annual_2024-25.docx` | `TOC \o "1-4" \h \z \u` | 예 | 13 | 417 | 13 | 13 | 0 | 옛 눈이 본다 |
| 3 | `05_external/data/au_gov/dtf_annual_2024-25.docx` | `TOC \h \z \t "Heading 1,1,Heading 1 App,2, Heading 1b,4" \n ` | 예 | 25 | 912 | 25 | 25 | 0 | 옛 눈이 본다 |
| 4 | `05_external/data/au_gov/dtf_annual_2024-25.docx` | `TOC \h \z \t " Heading Fin,1,Heading 1 numbered,1,Heading 2 ` | 예 | 44 | 1239 | 44 | 44 | 0 | 옛 눈이 본다 |
| 5 | `05_external/data/au_gov/dtf_annual_2024-25.docx` | `TOC \h \z di\t "Heading 1 App,2"` | 예 | 5 | 222 | 5 | 5 | 0 | 옛 눈이 본다 |
| 6 | `05_external/data/au_gov/dtf_model_report_p1.docx` | `TOC \o "1-2" \b Introduction \h \z` | 예 | 13 | 468 | 13 | 13 | 0 | 옛 눈이 본다 |
| 7 | `05_external/data/au_gov/dtf_model_report_p1.docx` | `TOC \h \z \t "Heading 1,1,Section Title,1" \b ModelReport` | 예 | 6 | 210 | 6 | 6 | 0 | 옛 눈이 본다 |
| 8 | `05_external/data/au_gov/dtf_model_report_p1.docx` | `TOC \o "2-2" \h \z \t "Section Title,2" \b ReportOfOperation` | 예 | 6 | 262 | 6 | 6 | 0 | 옛 눈이 본다 |
| 9 | `05_external/data/au_gov/dtf_model_report_p1.docx` | `TOC \h \z \t "Heading 1,2,Heading 1 numbered,2" \b ReportOfO` | 예 | 5 | 155 | 5 | 5 | 0 | 옛 눈이 본다 |
| 10 | `05_external/data/au_gov/ga_technical_148546.docx` | `TOC \o "1-3" \h \z \u` | 예 | 34 | 931 | 34 | 34 | 0 | 옛 눈이 본다 |
| 11 | `05_external/data/au_gov/ga_technical_148546.docx` | `TOC \h \z \c "Figure"` | 예 | 10 | 842 | 10 | 10 | 0 | 옛 눈이 본다 |
| 12 | `05_external/data/au_gov/ga_technical_148546.docx` | `TOC \h \z \c "Table"` | 예 | 7 | 549 | 7 | 7 | 0 | 옛 눈이 본다 |
| 13 | `05_external/data/au_gov/pc_annual_2017-18.docx` | `TOC \t "Part Title,1,Heading 1,1,Heading 1 (no chapter no.),` | **없다** | 23 | 532 | 0 | 0 | 0 | ㉠ `\h` 가 없다 |
| 14 | `05_external/data/docx-corpus/files/2711f7c963873a0daf9662c74788935278dd1e571ef8525c83fba0602e215fdc.docx` | `TOC \o "1-3" \h \z \u` | 예 | 19 | 316 | 19 | 19 | 0 | 옛 눈이 본다 |
| 15 | `05_external/data/docx-corpus/files/5089ba70d8989dbb1f2e6121aef7fd02b117ae0211da5550eb7e398e4a5564c2.docx` | `TOC` | **없다** | 93 | 8149 | 0 | 0 | 0 | ㉠ `\h` 가 없다 |
| 16 | `05_external/data/docx-corpus/files/55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx` | `TOC \o "1-9"` | **없다** | 38 | 2087 | 0 | 0 | 0 | ㉠ `\h` 가 없다 |
| 17 | `05_external/data/docx-corpus/files/79d8711a86e34c821ccafcea7a24117f60108bda7246055964b5b6f3e8805a82.docx` | `TOC \o "1-3" \h \z \u` | 예 | 39 | 1695 | 44 | 44 | 0 | 옛 눈이 본다 |
| 18 | `05_external/data/docx-corpus/files/850810a01fbdc43c52730f8afd3fce1dff42b7b440b724a9d8185f1b73c8edd8.docx` | `TOC \h \u \z \t "Heading 1,1,Heading 2,2,Heading 3,3,Heading` | 예 | 83 | 1865 | 75 | 0 | 75 | ㉡ 앵커가 `_Toc` 이 아니다 |
| 19 | `05_external/data/docx-corpus/files/85cb35fdf7932714261a91d7fc90a7a365c625cb11a3b52c3e047c71e168414f.docx` | `TOC \t "Heading 2,2,yScheduleHeading,2,yHeading 2,2,zHeading` | **없다** | 1066 | 45665 | 0 | 0 | 0 | ㉠ `\h` 가 없다 |
| 20 | `05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx` | `TOC \o "1-4" \h \z \u` | 예 | 81 | 2775 | 81 | 81 | 0 | 옛 눈이 본다 |
| 21 | `05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx` | `TOC \o "1-9"` | **없다** | 74 | 2820 | 0 | 0 | 0 | ㉠ `\h` 가 없다 |
| 22 | `05_external/data/docx-corpus/files/b5de15e4a6fb00a0092a85e3ba9d40113f707a5f00725372f9307c5362825357.docx` | `TOC \o "1-9"` | **없다** | 40 | 1404 | 0 | 0 | 0 | ㉠ `\h` 가 없다 |
| 23 | `05_external/data/docx-corpus/files/df3968f8a62828dc566b2ada0a9f0167a2fa1a871004af71fbe566ffd030e84d.docx` | `TOC \o "1-9"` | **없다** | 8 | 175 | 0 | 0 | 0 | ㉠ `\h` 가 없다 |
| 24 | `05_external/data/docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef.docx` | `TOC \o "1-3" \h \z \u` | 예 | 38 | 1187 | 38 | 38 | 0 | 옛 눈이 본다 |
| 25 | `05_external/data/docx-corpus/files/eda830930f8f833d881fbc2aafb7eb0fcd73953ce54002b9f65a9c9238c36050.docx` | `TOC \o "1-3" \h \z \u` | 예 | 3 | 153 | 3 | 3 | 0 | 옛 눈이 본다 |
| 26 | `05_external/data/docx-corpus/files/f6e3d1e4a6f8c67bb73a9f05a1d50fc6b3f7584925dc2efd7251a13bf3ae51b8.docx` | `TOC \o "3-9" \t "Heading 1,1,Heading 2,2,ActHead 1,1,ActHead` | **없다** | 13 | 359 | 0 | 0 | 0 | ㉠ `\h` 가 없다 |
| 27 | `05_external/data/pandoc/repo/test/docx/0_level_headers.docx` | `TOC \o "1-6" \t "Heading 0,8,Heading 7,1,Heading 8,2,Heading` | **없다** | 3 | 38 | 0 | 0 | 0 | ㉠ `\h` 가 없다 |
| 28 | `05_external/data/pandoc/repo/test/docx/0_level_headers.docx` | `TOC \c "Figure"` | **없다** | 1 | 34 | 0 | 0 | 0 | ㉠ `\h` 가 없다 |
| 29 | `05_external/data/pandoc/repo/test/docx/0_level_headers.docx` | `TOC \c "Table"` | **없다** | 1 | 34 | 0 | 0 | 0 | ㉠ `\h` 가 없다 |
| 30 | `05_external/data/pandoc/repo/test/docx/nested_anchors_in_header.docx` | `TOC \o "1-3" \h \z \u` | 예 | 4 | 213 | 4 | 4 | 0 | 옛 눈이 본다 |
| 31 | `05_external/data/pandoc/repo/test/docx/pageref.docx` | `TOC \o "1-3" \u` | **없다** | 2 | 13 | 0 | 0 | 0 | ㉠ `\h` 가 없다 |

## 읽기 실패

- `05_external/data/pandoc/repo/test/docx/alternate_document_path.docx` — KeyError: "There is no item named 'word/document.xml' in the archive"
