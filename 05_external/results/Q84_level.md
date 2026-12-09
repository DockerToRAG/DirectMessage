# Q-84 — 제목 **수준** 전수 측정

제품 사본의 묶음 해시: `dc7ad9134c6bed7156a533752c64a84e75ec3ffa`
읽은 문서 **350** · 읽지 못한 것 **1**

**분모**: 겨눈 목록 `05_external/results/Q81_paths.txt` (md5 가 같은 사본을 하나로 줄인 것이다 · F-65)

**이 도구가 재는 방향**: 값(수준)이다 — 글자의 출력 횟수를 세지 않는다. 값에 대해서는 **얕다·깊다·같다** 셋을 같은 표에 둔다 (AGENTS.md §6.6). **사람 눈에 맞는가는 묻지 않는다** (카드 §0)

- 읽지 못했다 — 05_external/data/pandoc/fixtures/alternate_document_path.docx — ValueError: word/document.xml 이 없다: 05_external/data/pandoc/fixtures/alternate_document_path.docx

## 0. 자기 확인 — 틀리면 **측정 도구를 먼저 의심한다** (F-38)

| 칸 | 참값 | 실측 |
|---|---|---|
| 문서 안 `tier − level + 1` 이 모두 같은가 | 어긋난 문서 0 | **0** |
| `min(level) == 1` 인가 (M4-5 자기 확인) | 어긋난 문서 0 | **0** |


### 이음 확인 (M5 가 쓰는 문서만)

| 칸 | 수 |
|---|---|
| 이은 본문 직속 문단 | 17081 |
| 글자가 같다 | 17081 |
| 글자가 다르다 | 0 |
| 독립 쪽에 그 색인이 없다 | 0 |

## 1. M1 — `base` 와 눈금의 흔들림

분모 = 제목이 하나 이상인 문서 **253** (제목이 0개인 문서 **97** · 읽은 문서 **350** · 제목 자리 **8628**)

### M1-1 · 문서별 `base` 분포

| `base` | 문서 | 비율 |
|---|---|---|
| -1 | 20 | 7.91% |
| 0 | 219 | 86.56% |
| 1 | 11 | 4.35% |
| 2 이상 | 3 | 1.19% |
| **합** | 253 |  |

### M1-2 · `base ≠ 0` 인 문서

| 칸 | 수 | 비율 |
|---|---|---|
| `base ≠ 0` 문서 | **34** | 13.44% |
| `base == 0` 문서 | 219 | 86.56% |

### M1-3 · `base` 를 정한 자리(`tier == base`)의 근거

한 문서에 근거가 둘 이상일 수 있으므로 문서 수의 합은 분모를 넘을 수 있다.

| 근거 | 자리 | 문서 |
|---|---|---|
| ① 문단outlineLvl | 76 | 20 |
| ② 스타일outlineLvl | 259 | 63 |
| ③ w:name heading N | 7 | 2 |
| ④ Title | 39 | 20 |
| ⑤ 번호세그먼트 | 328 | 49 |
| ⑥ 번호없음 | 2644 | 188 |
| **합** | 3353 |  |

## 2. M2 — 같은 선언이 **여러 수준**을 받는가

`(tier, 근거)` 칸 **26** · 그 가운데 **여러 `level`** 을 받은 칸 **13** · 그 칸의 자리 **8296** / 제목 자리 **8628** (96.15%)

### M2-1 · `(tier, 근거)` → `level` 분포 (칸 전부)

| tier | 근거 | 받은 `level` (수) | 다른 `level` 수 | 자리 |
|---|---|---|---|---|
| 0 | ① 문단outlineLvl | 1:66 · 2:17 | 2 | 83 |
| 1 | ① 문단outlineLvl | 2:21 · 3:9 | 2 | 30 |
| 2 | ① 문단outlineLvl | 1:8 · 3:9 · 4:4 | 3 | 21 |
| 3 | ① 문단outlineLvl | 1:2 · 4:30 · 5:1 | 3 | 33 |
| 4 | ① 문단outlineLvl | 5:5 · 6:1 | 2 | 6 |
| 5 | ① 문단outlineLvl | 6:1 | 1 | 1 |
| 6 | ① 문단outlineLvl | 7:1 | 1 | 1 |
| 7 | ① 문단outlineLvl | 9:5 | 1 | 5 |
| 8 | ① 문단outlineLvl | 9:2 | 1 | 2 |
| 0 | ② 스타일outlineLvl | 1:245 · 2:103 | 2 | 348 |
| 1 | ② 스타일outlineLvl | 1:13 · 2:638 · 3:197 | 3 | 848 |
| 2 | ② 스타일outlineLvl | 2:5 · 3:380 · 4:243 | 3 | 628 |
| 3 | ② 스타일outlineLvl | 4:338 · 5:153 | 2 | 491 |
| 4 | ② 스타일outlineLvl | 1:1 · 5:2545 · 6:26 | 3 | 2572 |
| 5 | ② 스타일outlineLvl | 6:66 | 1 | 66 |
| 6 | ② 스타일outlineLvl | 7:5 | 1 | 5 |
| 7 | ② 스타일outlineLvl | 8:4 · 9:2 | 2 | 6 |
| 8 | ② 스타일outlineLvl | 9:13 | 1 | 13 |
| 0 | ③ w:name heading N | 1:7 | 1 | 7 |
| 2 | ③ w:name heading N | 3:8 | 1 | 8 |
| 3 | ③ w:name heading N | 4:9 | 1 | 9 |
| -1 | ④ Title | 1:39 | 1 | 39 |
| 0 | ⑤ 번호세그먼트 | 1:328 · 2:29 | 2 | 357 |
| 1 | ⑤ 번호세그먼트 | 2:144 | 1 | 144 |
| 2 | ⑤ 번호세그먼트 | 3:32 | 1 | 32 |
| 0 | ⑥ 번호없음 | 1:2644 · 2:229 | 2 | 2873 |

### M2-2 · `heading N`(③) 이 받은 `level`

| `heading N` 의 N | 받은 `level` (수) | 다른 `level` 수 | 자리 |
|---|---|---|---|
| 1 | 1:7 | 1 | 7 |
| 3 | 3:8 | 1 | 8 |
| 4 | 4:9 | 1 | 9 |

## 3. M3 — **추론이 선언의 눈금을 끌어내리는가**

분모 = 제목이 하나 이상인 문서 **253** · 그 가운데 선언 제목이 0개여서 견줄 수 없는 문서 **130**

| 칸 | 값 |
|---|---|
| **M3-1** `base_둘다 < base_선언만` 인 문서 | **20** |
| — 상위 1문서를 뺀 뒤 | **19** |
| **M3-2** 밀린 선언 제목 자리 | **168** |
| — 상위 1문서를 뺀 뒤 | **102** |

### M3-3 · 끌어내린 추론 제목의 근거

| 근거 | 자리 |
|---|---|
| ① 문단outlineLvl | 0 |
| ② 스타일outlineLvl | 0 |
| ③ w:name heading N | 0 |
| ④ Title | 0 |
| ⑤ 번호세그먼트 | 67 |
| ⑥ 번호없음 | 117 |
| **합** | 184 |

### M3-4 · 그 문서에 `Title`(④)이 함께 있는가

| 칸 | 문서 |
|---|---|
| `Title` 이 있다 | 0 |
| `Title` 이 없다 | 20 |

### M3 에 든 문서 전부

| 문서 | `base_둘다` | `base_선언만` | 밀린 칸 | 선언 제목 자리 | 끌어내린 자리 | 근거 | `Title` |
|---|---|---|---|---|---|---|---|
| 05_external/data/docx-corpus/files/b5de15e4a6fb00a0092a85e3ba9d40113f707a5f00725372f9307c5362825357.docx | 0 | 1 | 1 | 66 | 97 | ⑤ 번호세그먼트×65 · ⑥ 번호없음×32 | 없다 |
| 05_external/data/docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef.docx | 0 | 1 | 1 | 55 | 22 | ⑥ 번호없음×22 | 없다 |
| 05_external/data/docx-corpus/files/b4942b5b461390250c459607433b9d08cdf0ee6b9a68e091956326c7131c0a3e.docx | 0 | 1 | 1 | 8 | 4 | ⑥ 번호없음×4 | 없다 |
| 05_external/data/docx-corpus/files/18ba82c96de0e05bc386259d830810b39f1954c32e27d233de8e94a365a33bfc.docx | 0 | 2 | 2 | 7 | 22 | ⑤ 번호세그먼트×1 · ⑥ 번호없음×21 | 없다 |
| 05_external/data/docx-corpus/files/bb62067c9f5cf121cad86b85ad09141d7d98e062b0e6495471527b6e7a8b2505.docx | 0 | 1 | 1 | 5 | 6 | ⑥ 번호없음×6 | 없다 |
| 05_external/data/docx-corpus/files/ee29578b85ef26c7c80dc5e5a22c16c40e7fac60acbcb7c5cac33bda98952907.docx | 0 | 1 | 1 | 5 | 1 | ⑥ 번호없음×1 | 없다 |
| 05_external/data/docx-corpus/files/43e0fe2175cfbe176e8ab55f8f5848c37d2ae724b2f8fc6959d0f493fb983b83.docx | 0 | 2 | 2 | 4 | 3 | ⑥ 번호없음×3 | 없다 |
| 05_external/data/docx-corpus/files/b8f3950d0b66624c95df3a42d7400bb088d04fc3f3660d689e6369314ce12a6f.docx | 0 | 4 | 4 | 4 | 1 | ⑤ 번호세그먼트×1 | 없다 |
| 05_external/data/pandoc/repo/test/docx/golden/custom_style_preserve.docx | 0 | 1 | 1 | 2 | 2 | ⑥ 번호없음×2 | 없다 |
| 05_external/data/pandoc/repo/test/docx/golden/links.docx | 0 | 1 | 1 | 2 | 3 | ⑥ 번호없음×3 | 없다 |
| 05_external/data/docx-corpus/files/06e81d54488de26e85451215c16a5f56045c9953be15ded97e7d552a89f6e700.docx | 0 | 6 | 6 | 1 | 1 | ⑥ 번호없음×1 | 없다 |
| 05_external/data/docx-corpus/files/537d0696b188c8745fd7573dd7315f49e4e4cf07c624261e2e345bbdc9978194.docx | 0 | 1 | 1 | 1 | 4 | ⑥ 번호없음×4 | 없다 |
| 05_external/data/docx-corpus/files/89de609ec1772bb96a54bc3a9bc9552779c55bccb984702fbd6810a9ebdaa7c8.docx | 0 | 2 | 2 | 1 | 3 | ⑥ 번호없음×3 | 없다 |
| 05_external/data/docx-corpus/files/97fa04b54f35c0865a9d0947a880167b7f8e74c4d8141503bc4f5e676f4d5002.docx | 0 | 1 | 1 | 1 | 4 | ⑥ 번호없음×4 | 없다 |
| 05_external/data/docx-corpus/files/dc388899988415e73828f8f7d918eb24a0529583b58b40035c2f68174236d81f.docx | 0 | 1 | 1 | 1 | 2 | ⑥ 번호없음×2 | 없다 |
| 05_external/data/docx-corpus/files/e07c4d6468750e91446ecd0672a85ea7d694735ed6e90759e4ffecf7b7d19bfb.docx | 0 | 1 | 1 | 1 | 3 | ⑥ 번호없음×3 | 없다 |
| 05_external/data/pandoc/fixtures/block_quotes.docx | 0 | 1 | 1 | 1 | 1 | ⑥ 번호없음×1 | 없다 |
| 05_external/data/pandoc/repo/test/docx/golden/block_quotes.docx | 0 | 1 | 1 | 1 | 3 | ⑥ 번호없음×3 | 없다 |
| 05_external/data/pandoc/repo/test/docx/golden/lists.docx | 0 | 1 | 1 | 1 | 1 | ⑥ 번호없음×1 | 없다 |
| 05_external/data/pandoc/repo/test/docx/golden/notes.docx | 0 | 1 | 1 | 1 | 1 | ⑥ 번호없음×1 | 없다 |

## 4. M4 — 수준 건너뜀 (오라클이 필요 없다)

분모 셋을 **모두** 적는다 — 어느 것으로 재도 보이게 한다.

| 칸 | 값 |
|---|---|
| 읽은 문서 | 350 |
| 제목이 하나 이상인 문서 | 253 |
| 제목이 **둘 이상**인 문서 (건너뜀이 생길 수 있는 자리) | 189 |
| **M4-1** 건너뜀 자리 (앞 제목보다 2 이상 깊다) | **931** |
| **M4-2** 건너뜀이 하나 이상인 문서 | **39** |
| — / 읽은 문서 | 11.14% |
| — / 제목 ≥1 문서 | 15.42% |
| — / 제목 ≥2 문서 | 20.63% |
| **M4-3** 건너뜀 폭의 최대 | **8** |

### M4-3 · 건너뜀 폭의 분포

| 폭 | 자리 |
|---|---|
| +2 | 223 |
| +3 | 97 |
| +4 이상 | 611 |
| **합** | 931 |

### M4-4 · 건너뜀 자리(깊어진 쪽)의 근거

| 근거 | 자리 |
|---|---|
| ① 문단outlineLvl | 26 |
| ② 스타일outlineLvl | 898 |
| ③ w:name heading N | 1 |
| ④ Title | 0 |
| ⑤ 번호세그먼트 | 6 |
| ⑥ 번호없음 | 0 |
| **합** | 931 |

### M4-1 · 문서별 건너뜀 횟수

| 건너뜀 횟수 | 문서 |
|---|---|
| 0 | 214 |
| 1 | 16 |
| 2 | 6 |
| 3 | 1 |
| 4 | 1 |
| 5 | 2 |
| 6 | 1 |
| 8 | 1 |
| 10 | 2 |
| 14 | 1 |
| 15 | 1 |
| 22 | 1 |
| 30 | 1 |
| 33 | 1 |
| 34 | 1 |
| 39 | 1 |
| 167 | 1 |
| 498 | 1 |

### M4-5 · 두 읽기를 **둘 다** 적는다

카드 표는 "첫 제목이 `level 1` 이 아닌 문서" 로, 카드 본문은 "최솟값 자리는 반드시 `1`" 로 적혀 있다. **다른 것을 묻는 두 문장**이므로 둘 다 낸다 — 선을 고치지 않는다.

| 읽기 | 값 | 뜻 |
|---|---|---|
| (가) `min(level) != 1` 인 문서 (자기 확인) | **0** | `base` 정의상 **0 이어야 한다** |
| (나) **문서 순서상 첫** 제목의 `level != 1` 인 문서 | **21** | 0 이 아닐 수 있다 — 문서가 깊은 수준에서 시작한다 |

| 첫 제목의 `level` | 문서 |
|---|---|
| 2 | 18 |
| 3 | 2 |
| 5 | 1 |
| **합** | 21 |

## 5. M5 — 오라클: `\o` 로 모은 목차 캐시의 `toc N`

`\o` 는 **윤곽 수준**으로 모으므로 `toc N` 이 계층의 N 이다. `\t` 는 목차의 **보임 수준**이라 계층 오라클이 아니다 (Q-79 가 확정했다). 그래서 분모를 **`\o` 선언이 있는 문서**로 좁힌다.

### M5-0 · **먼저 분모를 적는다**

| 칸 | 값 |
|---|---|
| `\o` 선언이 있는 문서 | **16** |
| — `\o` 만 | 13 |
| — `\o` + `\t` | 3 |
| 그 문서의 캐시 항목 | 631 |
| **오라클이 스스로 어긋난 블록** (한 블록이 `toc N` 을 둘 이상 받았다) | **5** |
| — 그 블록이 받은 자리 | 10 |

문서별 — 오라클이 스스로 어긋난 자리

| 문서 | 선언 꼴 | 캐시 항목 | 오라클이 서는 자리 | 스스로 어긋난 블록 | 그 자리 |
|---|---|---|---|---|---|
| 05_external/data/au_gov/dgs_annual_2024-25.docx | `\o` 만 | 183 | 31 | 0 | 0 |
| 05_external/data/au_gov/dtf_model_report_p1.docx | `\o` + `\t` | 30 | 25 | 5 | 10 |
| 05_external/data/au_gov/ga_technical_148546.docx | `\o` 만 | 51 | 34 | 0 | 0 |
| 05_external/data/docx-corpus/files/2711f7c963873a0daf9662c74788935278dd1e571ef8525c83fba0602e215fdc.docx | `\o` 만 | 19 | 19 | 0 | 0 |
| 05_external/data/docx-corpus/files/55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx | `\o` 만 | 38 | 38 | 0 | 0 |
| 05_external/data/docx-corpus/files/79d8711a86e34c821ccafcea7a24117f60108bda7246055964b5b6f3e8805a82.docx | `\o` 만 | 39 | 34 | 0 | 0 |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 82 | 81 | 0 | 0 |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 74 | 74 | 0 | 0 |
| 05_external/data/docx-corpus/files/b5de15e4a6fb00a0092a85e3ba9d40113f707a5f00725372f9307c5362825357.docx | `\o` 만 | 40 | 40 | 0 | 0 |
| 05_external/data/docx-corpus/files/df3968f8a62828dc566b2ada0a9f0167a2fa1a871004af71fbe566ffd030e84d.docx | `\o` 만 | 8 | 8 | 0 | 0 |
| 05_external/data/docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef.docx | `\o` 만 | 38 | 38 | 0 | 0 |
| 05_external/data/docx-corpus/files/eda830930f8f833d881fbc2aafb7eb0fcd73953ce54002b9f65a9c9238c36050.docx | `\o` 만 | 5 | 0 | 0 | 0 |
| 05_external/data/docx-corpus/files/f6e3d1e4a6f8c67bb73a9f05a1d50fc6b3f7584925dc2efd7251a13bf3ae51b8.docx | `\o` + `\t` | 13 | 0 | 0 | 0 |
| 05_external/data/pandoc/fixtures/0_level_headers.docx | `\o` + `\t` | 5 | 3 | 0 | 0 |
| 05_external/data/pandoc/fixtures/nested_anchors_in_header.docx | `\o` 만 | 4 | 4 | 0 | 0 |
| 05_external/data/pandoc/fixtures/pageref.docx | `\o` 만 | 2 | 2 | 0 | 0 |

| 캐시 항목의 갈래 | 항목 |
|---|---|
| 오라클이 선다 | 431 |
| ⑤ 수준이 없다 (`toc N` 이 아니다) | 190 |
| 못 이었다 — 앵커가 없거나 여럿 | 5 |
| 못 이었다 — 책갈피가 없다 | 0 |
| 못 이었다 — 이음 글자가 다르다 | 0 |
| 못 이었다 — 본문 직속 밖 | 5 |
| 못 이었다 — 글상자 안 | 0 |
| — `못 이었다` 소계 | 10 |
| **합** | 631 |

### 분모 = `\o` 선언 전부 — **오라클이 서는 자리 431**

#### M5-a · **절대값** (세 갈래를 같은 표에 둔다)

| 갈래 | 자리 | / 오라클이 서는 자리 |
|---|---|---|
| 같다 | 351 | 81.44% |
| 우리가 얕다 | 0 | 0.00% |
| 우리가 깊다 | 22 | 5.10% |
| 우리는 제목이 아니다 | 58 | 13.46% |
| **합** | 431 |  |

| 어긋남의 두 셈 | 값 | 분모 | 비율 |
|---|---|---|---|
| 넓은 셈 (제목 아님까지 어긋남) | 80 | 431 | 18.56% |
| 좁은 셈 (제목으로 낸 자리만) | 22 | 373 | 5.90% |

`toc N` → 우리 `level` 교차표

| `toc N` | 우리 `level` | 자리 |
|---|---|---|
| 1 | 1 | 29 |
| 1 | 2 | 9 |
| 2 | 2 | 154 |
| 2 | 3 | 11 |
| 3 | 3 | 84 |
| 4 | 4 | 13 |
| 5 | 5 | 48 |
| 6 | 6 | 7 |
| 7 | 7 | 3 |
| 8 | 9 | 2 |
| 9 | 9 | 13 |

#### M5-a′ (덧붙임) · **`base` 정규화 전**의 눈금 `tier + 1` 로 다시 잰다

카드의 세 칸(M5-0·M5-a·M5-b) **밖**이고 **기준 판정에 쓰지 않는다.** 카드 §5 의 2×2 표(`base` 만 문제인가 · 계층 판정 자체인가)를 **추론 없이** 가르기 위한 칸이다 — `tier + 1` 은 `base == 0` 일 때 받을 `level` 이다.

| 갈래 | 자리 | / 오라클이 서는 자리 |
|---|---|---|
| 같다 | 368 | 85.38% |
| 우리가 얕다 | 5 | 1.16% |
| 우리가 깊다 | 0 | 0.00% |
| 우리는 제목이 아니다 | 58 | 13.46% |
| **합** | 431 |  |

#### M5-b · **상대 관계** (눈금 옮김에 영향받지 않는다)

오라클이 **더 깊다**고 말하는 두 자리에서 우리도 더 깊은가. 쌍을 세울 수 없는 자리 **58** (우리가 제목으로 내지 않았다).

| 갈래 | 쌍 (모든 쌍) | 비율 | 쌍 (이웃 쌍) |
|---|---|---|---|
| 우리도 깊다 | 2411 | 98.37% | 101 |
| 우리는 같다 | 40 | 1.63% | 0 |
| 우리는 얕다 | 0 | 0.00% | 0 |
| **합** | 2451 |  | 101 |

오라클이 **같다**고 말하는 쌍 (따로 센다 — 위 분모에 넣지 않는다)

| 갈래 | 쌍 |
|---|---|
| 우리도 같다 | 4695 |
| 우리는 다르다 | 55 |
| **합** | 4750 |

#### 어긋남의 두 셈 — M5-b

| 칸 | 값 | 분모 | 비율 |
|---|---|---|---|
| M5-b 어긋남 (같다 + 얕다) | 40 | 2451 | 1.63% |
| — 뒤집힌 것만 (얕다) | 0 | 2451 | 0.00% |

### 분모 = `\o` 만 — **오라클이 서는 자리 403**

#### M5-a · **절대값** (세 갈래를 같은 표에 둔다)

| 갈래 | 자리 | / 오라클이 서는 자리 |
|---|---|---|
| 같다 | 346 | 85.86% |
| 우리가 얕다 | 0 | 0.00% |
| 우리가 깊다 | 0 | 0.00% |
| 우리는 제목이 아니다 | 57 | 14.14% |
| **합** | 403 |  |

| 어긋남의 두 셈 | 값 | 분모 | 비율 |
|---|---|---|---|
| 넓은 셈 (제목 아님까지 어긋남) | 57 | 403 | 14.14% |
| 좁은 셈 (제목으로 낸 자리만) | 0 | 346 | 0.00% |

`toc N` → 우리 `level` 교차표

| `toc N` | 우리 `level` | 자리 |
|---|---|---|
| 1 | 1 | 29 |
| 2 | 2 | 149 |
| 3 | 3 | 84 |
| 4 | 4 | 13 |
| 5 | 5 | 48 |
| 6 | 6 | 7 |
| 7 | 7 | 3 |
| 9 | 9 | 13 |

#### M5-a′ (덧붙임) · **`base` 정규화 전**의 눈금 `tier + 1` 로 다시 잰다

카드의 세 칸(M5-0·M5-a·M5-b) **밖**이고 **기준 판정에 쓰지 않는다.** 카드 §5 의 2×2 표(`base` 만 문제인가 · 계층 판정 자체인가)를 **추론 없이** 가르기 위한 칸이다 — `tier + 1` 은 `base == 0` 일 때 받을 `level` 이다.

| 갈래 | 자리 | / 오라클이 서는 자리 |
|---|---|---|
| 같다 | 346 | 85.86% |
| 우리가 얕다 | 0 | 0.00% |
| 우리가 깊다 | 0 | 0.00% |
| 우리는 제목이 아니다 | 57 | 14.14% |
| **합** | 403 |  |

#### M5-b · **상대 관계** (눈금 옮김에 영향받지 않는다)

오라클이 **더 깊다**고 말하는 두 자리에서 우리도 더 깊은가. 쌍을 세울 수 없는 자리 **57** (우리가 제목으로 내지 않았다).

| 갈래 | 쌍 (모든 쌍) | 비율 | 쌍 (이웃 쌍) |
|---|---|---|---|
| 우리도 깊다 | 2321 | 100.00% | 95 |
| 우리는 같다 | 0 | 0.00% | 0 |
| 우리는 얕다 | 0 | 0.00% | 0 |
| **합** | 2321 |  | 95 |

오라클이 **같다**고 말하는 쌍 (따로 센다 — 위 분모에 넣지 않는다)

| 갈래 | 쌍 |
|---|---|
| 우리도 같다 | 4601 |
| 우리는 다르다 | 0 |
| **합** | 4601 |

#### 어긋남의 두 셈 — M5-b

| 칸 | 값 | 분모 | 비율 |
|---|---|---|---|
| M5-b 어긋남 (같다 + 얕다) | 0 | 2321 | 0.00% |
| — 뒤집힌 것만 (얕다) | 0 | 2321 | 0.00% |

## 6. M3 × M5 교차 — **오라클이 M3 문서에서 무엇을 말하는가**

카드의 다섯 측정 **밖**이고 **기준 판정에 쓰지 않는다.** M3 이 잡은 문서에 오라클이 서면, 두 눈금 가운데 **어느 쪽이 맞는지**를 기계로 물을 수 있다 — `지금 눈금`(`base_둘다`)과 `선언만 눈금`(`base_선언만`)을 같은 자리에 둘 다 대어 본다.

M3 문서 **20** · `\o` 오라클 문서 **16** · **둘 다에 든 문서 2**

| 문서 | 선언 꼴 | `base_둘다` | `base_선언만` | 지금 같다 | 지금 어긋남 | 선언만 같다 | 선언만 어긋남 | 제목 아님 |
|---|---|---|---|---|---|---|---|---|
| 05_external/data/docx-corpus/files/b5de15e4a6fb00a0092a85e3ba9d40113f707a5f00725372f9307c5362825357.docx | `\o` 만 | 0 | 1 | 40 | 0 | 0 | 40 | 0 |
| 05_external/data/docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef.docx | `\o` 만 | 0 | 1 | 38 | 0 | 0 | 38 | 0 |

| 눈금 | 같다 | 어긋남 |
|---|---|---|
| 지금 눈금 (`base_둘다`) | 78 | 0 |
| 선언만 눈금 (`base_선언만`) | 0 | 78 |
| — 우리가 제목으로 내지 않은 자리 (어느 쪽에도 넣지 않는다) | 0 | 0 |

**M3 문서 가운데 오라클이 서지 않는 것이 18** 이다 — 위 표는 그 18문서에 대해 **아무 말도 하지 않는다.**

### 오라클이 선 자리 전부 (`\o` 선언 문서)

| 문서 | 선언 꼴 | 항목순 | 앵커 | `toc N` | 블록 | 우리 `level` | 우리 `tier` | 우리 근거 | 제목 글자 |
|---|---|---|---|---|---|---|---|---|---|
| 05_external/data/pandoc/fixtures/0_level_headers.docx | `\o` + `\t` | 1 | _Toc489519126 | 8 | body[8] | 9 | 7 | ② 스타일outlineLvl | FIGURES |
| 05_external/data/pandoc/fixtures/0_level_headers.docx | `\o` + `\t` | 2 | _Toc489519127 | 8 | body[11] | 9 | 7 | ② 스타일outlineLvl | TABLES |
| 05_external/data/pandoc/fixtures/0_level_headers.docx | `\o` + `\t` | 3 | _Toc489519128 | 1 | body[15] | 2 | 0 | ② 스타일outlineLvl | Introduction |
| 05_external/data/docx-corpus/files/df3968f8a62828dc566b2ada0a9f0167a2fa1a871004af71fbe566ffd030e84d.docx | `\o` 만 | 1 | _Toc89239028 | 5 | body[27] | 5 | 4 | ② 스타일outlineLvl | Name |
| 05_external/data/docx-corpus/files/df3968f8a62828dc566b2ada0a9f0167a2fa1a871004af71fbe566ffd030e84d.docx | `\o` 만 | 2 | _Toc89239029 | 5 | body[29] | 5 | 4 | ② 스타일outlineLvl | Commencement |
| 05_external/data/docx-corpus/files/df3968f8a62828dc566b2ada0a9f0167a2fa1a871004af71fbe566ffd030e84d.docx | `\o` 만 | 3 | _Toc89239030 | 5 | body[35] | 5 | 4 | ② 스타일outlineLvl | Authority |
| 05_external/data/docx-corpus/files/df3968f8a62828dc566b2ada0a9f0167a2fa1a871004af71fbe566ffd030e84d.docx | `\o` 만 | 4 | _Toc89239031 | 5 | body[40] | 5 | 4 | ② 스타일outlineLvl | Schedules |
| 05_external/data/docx-corpus/files/df3968f8a62828dc566b2ada0a9f0167a2fa1a871004af71fbe566ffd030e84d.docx | `\o` 만 | 5 | _Toc89239032 | 6 | body[42] | 6 | 5 | ② 스타일outlineLvl | Schedule 1—Amendments |
| 05_external/data/docx-corpus/files/df3968f8a62828dc566b2ada0a9f0167a2fa1a871004af71fbe566ffd030e84d.docx | `\o` 만 | 6 | _Toc89239033 | 9 | body[44] | 9 | 8 | ② 스타일outlineLvl | Autonomous Sanctions Regulations 2011 |
| 05_external/data/docx-corpus/files/df3968f8a62828dc566b2ada0a9f0167a2fa1a871004af71fbe566ffd030e84d.docx | `\o` 만 | 7 | _Toc89239041 | 9 | body[190] | 9 | 8 | ② 스타일outlineLvl | Customs (Prohibited Exports) Regulations |
| 05_external/data/docx-corpus/files/df3968f8a62828dc566b2ada0a9f0167a2fa1a871004af71fbe566ffd030e84d.docx | `\o` 만 | 8 | _Toc89239042 | 9 | body[197] | 9 | 8 | ② 스타일outlineLvl | Migration Regulations 1994 |
| 05_external/data/au_gov/dtf_model_report_p1.docx | `\o` + `\t` | 1 | _Toc199167700 | 1 | body[80] | 2 | 0 | ② 스타일outlineLvl | Introduction |
| 05_external/data/au_gov/dtf_model_report_p1.docx | `\o` + `\t` | 2 | _Toc199167701 | 2 | body[82] | 3 | 1 | ② 스타일outlineLvl | Legislative background |
| 05_external/data/au_gov/dtf_model_report_p1.docx | `\o` + `\t` | 3 | _Toc199167702 | 2 | body[84] | 3 | 1 | ② 스타일outlineLvl | Financial accountability and reporting |
| 05_external/data/au_gov/dtf_model_report_p1.docx | `\o` + `\t` | 4 | _Toc199167703 | 2 | body[110] | 3 | 1 | ② 스타일outlineLvl | Reporting structure of the State of Vict |
| 05_external/data/au_gov/dtf_model_report_p1.docx | `\o` + `\t` | 5 | _Toc199167704 | 2 | body[127] | 3 | 1 | ② 스타일outlineLvl | Basis of each financial publication |
| 05_external/data/au_gov/dtf_model_report_p1.docx | `\o` + `\t` | 6 | _Toc199167705 | 2 | body[132] | 3 | 1 | ② 스타일outlineLvl | The Model report – Purpose and scope |
| 05_external/data/au_gov/dtf_model_report_p1.docx | `\o` + `\t` | 7 | _Toc199167706 | 2 | body[147] | (제목 아님) | — | — | How to use the Model report |
| 05_external/data/au_gov/dtf_model_report_p1.docx | `\o` + `\t` | 8 | _Toc199167707 | 1 | body[159] | 2 | 0 | ② 스타일outlineLvl | Setting the scene |
| 05_external/data/au_gov/dtf_model_report_p1.docx | `\o` + `\t` | 9 | _Toc199167708 | 2 | body[160] | 3 | 1 | ② 스타일outlineLvl | A model to assist with public sector fin |
| 05_external/data/au_gov/dtf_model_report_p1.docx | `\o` + `\t` | 10 | _Toc199167709 | 2 | body[182] | 3 | 1 | ② 스타일outlineLvl | Setting out the disclosures and guidance |
| 05_external/data/au_gov/dtf_model_report_p1.docx | `\o` + `\t` | 11 | _Toc199167710 | 2 | body[188] | 3 | 1 | ② 스타일outlineLvl | Structure of the Model report and disclo |
| 05_external/data/au_gov/dtf_model_report_p1.docx | `\o` + `\t` | 12 | _Toc199167711 | 2 | body[205] | 3 | 1 | ② 스타일outlineLvl | Source references |
| 05_external/data/au_gov/dtf_model_report_p1.docx | `\o` + `\t` | 13 | _Toc199167712 | 2 | body[213] | 3 | 1 | ② 스타일outlineLvl | The design and printing of annual report |
| 05_external/data/au_gov/dtf_model_report_p1.docx | `\o` + `\t` | 14 | _Toc199156549 | 1 | body[219] | 2 | 0 | ② 스타일outlineLvl | Department of Technology –  Model Report |
| 05_external/data/au_gov/dtf_model_report_p1.docx | `\o` + `\t` | 15 | _Toc199156550 | 1 | body[245] | 2 | 0 | ② 스타일outlineLvl | Section 1: Year in review |
| 05_external/data/au_gov/dtf_model_report_p1.docx | `\o` + `\t` | 16 | _Toc199156551 | 1 | body[502] | 2 | 0 | ② 스타일outlineLvl | Section 2: Governance and organisational |
| 05_external/data/au_gov/dtf_model_report_p1.docx | `\o` + `\t` | 17 | _Toc199156552 | 1 | body[591] | 2 | 0 | ② 스타일outlineLvl | Section 3: Workforce data |
| 05_external/data/au_gov/dtf_model_report_p1.docx | `\o` + `\t` | 18 | _Toc199156553 | 1 | body[651] | 2 | 0 | ② 스타일outlineLvl | Section 4: Other disclosures |
| 05_external/data/au_gov/dtf_model_report_p1.docx | `\o` + `\t` | 19 | _Toc199156554 | 1 | body[1093] | 2 | 0 | ② 스타일outlineLvl | Disclosure index |
| 05_external/data/au_gov/dtf_model_report_p1.docx | `\o` + `\t` | 25 | _Toc208394350 | 2 | body[235] | 3 | 1 | ② 스타일outlineLvl | Declaration in report of operations |
| 05_external/data/au_gov/dtf_model_report_p1.docx | `\o` + `\t` | 26 | _Toc65769754 | 2 | body[245] | 2 | 0 | ② 스타일outlineLvl | Section 1: Year in review |
| 05_external/data/au_gov/dtf_model_report_p1.docx | `\o` + `\t` | 27 | _Toc65769755 | 2 | body[502] | 2 | 0 | ② 스타일outlineLvl | Section 2: Governance and organisational |
| 05_external/data/au_gov/dtf_model_report_p1.docx | `\o` + `\t` | 28 | _Toc65769756 | 2 | body[591] | 2 | 0 | ② 스타일outlineLvl | Section 3: Workforce data |
| 05_external/data/au_gov/dtf_model_report_p1.docx | `\o` + `\t` | 29 | _Toc65769757 | 2 | body[651] | 2 | 0 | ② 스타일outlineLvl | Section 4: Other disclosures |
| 05_external/data/au_gov/dtf_model_report_p1.docx | `\o` + `\t` | 30 | _Toc65769758 | 2 | body[1093] | 2 | 0 | ② 스타일outlineLvl | Disclosure index |
| 05_external/data/au_gov/ga_technical_148546.docx | `\o` 만 | 1 | _Toc135996764 | 1 | body[37] | 1 | 0 | ② 스타일outlineLvl | Introduction |
| 05_external/data/au_gov/ga_technical_148546.docx | `\o` 만 | 2 | _Toc135996765 | 2 | body[38] | 2 | 1 | ② 스타일outlineLvl | Purpose |
| 05_external/data/au_gov/ga_technical_148546.docx | `\o` 만 | 3 | _Toc135996766 | 2 | body[40] | 2 | 1 | ② 스타일outlineLvl | Background |
| 05_external/data/au_gov/ga_technical_148546.docx | `\o` 만 | 4 | _Toc135996767 | 3 | body[41] | 3 | 2 | ② 스타일outlineLvl | Natural Hydrogen and New Energy |
| 05_external/data/au_gov/ga_technical_148546.docx | `\o` 만 | 5 | _Toc135996768 | 3 | body[46] | 3 | 2 | ② 스타일outlineLvl | Use of Earth Observation Data for Explor |
| 05_external/data/au_gov/ga_technical_148546.docx | `\o` 만 | 6 | _Toc135996769 | 3 | body[49] | 3 | 2 | ② 스타일outlineLvl | Australian Context |
| 05_external/data/au_gov/ga_technical_148546.docx | `\o` 만 | 7 | _Toc135996770 | 1 | body[55] | 1 | 0 | ② 스타일outlineLvl | Method |
| 05_external/data/au_gov/ga_technical_148546.docx | `\o` 만 | 8 | _Toc135996771 | 2 | body[56] | 2 | 1 | ② 스타일outlineLvl | Study Area |
| 05_external/data/au_gov/ga_technical_148546.docx | `\o` 만 | 9 | _Toc135996772 | 2 | body[60] | 2 | 1 | ② 스타일outlineLvl | Characteristics for the identification o |
| 05_external/data/au_gov/ga_technical_148546.docx | `\o` 만 | 10 | _Toc135996773 | 2 | body[65] | 2 | 1 | ② 스타일outlineLvl | Input Data |
| 05_external/data/au_gov/ga_technical_148546.docx | `\o` 만 | 11 | _Toc135996774 | 3 | body[68] | 3 | 2 | ② 스타일outlineLvl | DEA Waterbodies and Water Observations |
| 05_external/data/au_gov/ga_technical_148546.docx | `\o` 만 | 12 | _Toc135996775 | 3 | body[73] | 3 | 2 | ② 스타일outlineLvl | DEA – Fractional Vegetation Cover |
| 05_external/data/au_gov/ga_technical_148546.docx | `\o` 만 | 13 | _Toc135996776 | 3 | body[78] | 3 | 2 | ② 스타일outlineLvl | Geoscience Australia Surface Hydrology P |
| 05_external/data/au_gov/ga_technical_148546.docx | `\o` 만 | 14 | _Toc135996777 | 2 | body[80] | 2 | 1 | ② 스타일outlineLvl | Feature Extraction |
| 05_external/data/au_gov/ga_technical_148546.docx | `\o` 만 | 15 | _Toc135996778 | 3 | body[84] | 3 | 2 | ② 스타일outlineLvl | Step 1: Run the DEA Waterbodies script o |
| 05_external/data/au_gov/ga_technical_148546.docx | `\o` 만 | 16 | _Toc135996779 | 3 | body[96] | 3 | 2 | ② 스타일outlineLvl | Step 2: Clean Polygons |
| 05_external/data/au_gov/ga_technical_148546.docx | `\o` 만 | 17 | _Toc135996780 | 3 | body[99] | 3 | 2 | ② 스타일outlineLvl | Step 3: Extract vegetation cover and wet |
| 05_external/data/au_gov/ga_technical_148546.docx | `\o` 만 | 18 | _Toc135996781 | 3 | body[102] | 3 | 2 | ② 스타일outlineLvl | Step 4: Filter Polygons |
| 05_external/data/au_gov/ga_technical_148546.docx | `\o` 만 | 19 | _Toc135996782 | 3 | body[107] | 3 | 2 | ② 스타일outlineLvl | Step 5: Calculate area, perimeter and th |
| 05_external/data/au_gov/ga_technical_148546.docx | `\o` 만 | 20 | _Toc135996783 | 3 | body[112] | 3 | 2 | ② 스타일outlineLvl | Step 6: Calculate spatial statistics |
| 05_external/data/au_gov/ga_technical_148546.docx | `\o` 만 | 21 | _Toc135996784 | 1 | body[122] | 1 | 0 | ② 스타일outlineLvl | Results |
| 05_external/data/au_gov/ga_technical_148546.docx | `\o` 만 | 22 | _Toc135996785 | 3 | body[123] | 3 | 2 | ② 스타일outlineLvl | WA ‘SCDs’ |
| 05_external/data/au_gov/ga_technical_148546.docx | `\o` 만 | 23 | _Toc135996786 | 3 | body[146] | 3 | 2 | ② 스타일outlineLvl | Trip Area 1 |
| 05_external/data/au_gov/ga_technical_148546.docx | `\o` 만 | 24 | _Toc135996787 | 3 | body[159] | 3 | 2 | ② 스타일outlineLvl | Trip Area 2 |
| 05_external/data/au_gov/ga_technical_148546.docx | `\o` 만 | 25 | _Toc135996788 | 1 | body[175] | 1 | 0 | ② 스타일outlineLvl | Discussion |
| 05_external/data/au_gov/ga_technical_148546.docx | `\o` 만 | 26 | _Toc135996789 | 2 | body[177] | 2 | 1 | ② 스타일outlineLvl | Criteria for refining circular features. |
| 05_external/data/au_gov/ga_technical_148546.docx | `\o` 만 | 27 | _Toc135996790 | 3 | body[185] | 3 | 2 | ② 스타일outlineLvl | Observed surface depressions |
| 05_external/data/au_gov/ga_technical_148546.docx | `\o` 만 | 28 | _Toc135996791 | 3 | body[188] | 3 | 2 | ② 스타일outlineLvl | Absence of vegetation |
| 05_external/data/au_gov/ga_technical_148546.docx | `\o` 만 | 29 | _Toc135996792 | 3 | body[193] | 3 | 2 | ② 스타일outlineLvl | Clustering / Organisation into periodic  |
| 05_external/data/au_gov/ga_technical_148546.docx | `\o` 만 | 30 | _Toc135996793 | 3 | body[196] | 3 | 2 | ② 스타일outlineLvl | Shape |
| 05_external/data/au_gov/ga_technical_148546.docx | `\o` 만 | 31 | _Toc135996794 | 3 | body[200] | 3 | 2 | ② 스타일outlineLvl | Further refinement |
| 05_external/data/au_gov/ga_technical_148546.docx | `\o` 만 | 32 | _Toc135996795 | 3 | body[205] | 3 | 2 | ② 스타일outlineLvl | Limitations |
| 05_external/data/au_gov/ga_technical_148546.docx | `\o` 만 | 33 | _Toc135996796 | 3 | body[214] | 3 | 2 | ② 스타일outlineLvl | Recommendations for future work |
| 05_external/data/au_gov/ga_technical_148546.docx | `\o` 만 | 34 | _Toc135996797 | 1 | body[229] | 1 | 0 | ② 스타일outlineLvl | References |
| 05_external/data/docx-corpus/files/79d8711a86e34c821ccafcea7a24117f60108bda7246055964b5b6f3e8805a82.docx | `\o` 만 | 1 | _Toc149639110 | 1 | body[57] | 1 | 0 | ② 스타일outlineLvl | Список сокращений |
| 05_external/data/docx-corpus/files/79d8711a86e34c821ccafcea7a24117f60108bda7246055964b5b6f3e8805a82.docx | `\o` 만 | 2 | _Toc149639111 | 1 | body[122] | 1 | 0 | ② 스타일outlineLvl | Термины и определения |
| 05_external/data/docx-corpus/files/79d8711a86e34c821ccafcea7a24117f60108bda7246055964b5b6f3e8805a82.docx | `\o` 만 | 3 | _Toc149639112 | 1 | body[130] | 1 | 0 | ② 스타일outlineLvl | 1. Краткая информация |
| 05_external/data/docx-corpus/files/79d8711a86e34c821ccafcea7a24117f60108bda7246055964b5b6f3e8805a82.docx | `\o` 만 | 4 | _Toc149639113 | 2 | body[131] | 2 | 1 | ② 스타일outlineLvl | 1.1. Определение |
| 05_external/data/docx-corpus/files/79d8711a86e34c821ccafcea7a24117f60108bda7246055964b5b6f3e8805a82.docx | `\o` 만 | 5 | _Toc149639114 | 2 | body[133] | 2 | 1 | ② 스타일outlineLvl | 1.2. Этиология и патогенез |
| 05_external/data/docx-corpus/files/79d8711a86e34c821ccafcea7a24117f60108bda7246055964b5b6f3e8805a82.docx | `\o` 만 | 6 | _Toc149639115 | 2 | body[150] | 2 | 1 | ② 스타일outlineLvl | 1.3. Эпидемиология |
| 05_external/data/docx-corpus/files/79d8711a86e34c821ccafcea7a24117f60108bda7246055964b5b6f3e8805a82.docx | `\o` 만 | 7 | _Toc149639116 | 2 | body[161] | 2 | 1 | ② 스타일outlineLvl | 1.4. Кодирование по МКБ - 10 |
| 05_external/data/docx-corpus/files/79d8711a86e34c821ccafcea7a24117f60108bda7246055964b5b6f3e8805a82.docx | `\o` 만 | 8 | _Toc149639117 | 2 | body[167] | 2 | 1 | ② 스타일outlineLvl | 1.5. Классификация |
| 05_external/data/docx-corpus/files/79d8711a86e34c821ccafcea7a24117f60108bda7246055964b5b6f3e8805a82.docx | `\o` 만 | 9 | _Toc149639118 | 2 | body[175] | 2 | 1 | ② 스타일outlineLvl | 1.6. Клиническая картина |
| 05_external/data/docx-corpus/files/79d8711a86e34c821ccafcea7a24117f60108bda7246055964b5b6f3e8805a82.docx | `\o` 만 | 10 | _Toc149639119 | 1 | body[185] | 1 | 0 | ② 스타일outlineLvl | 2. Диагностика |
| 05_external/data/docx-corpus/files/79d8711a86e34c821ccafcea7a24117f60108bda7246055964b5b6f3e8805a82.docx | `\o` 만 | 11 | _Toc149639120 | 2 | body[186] | 2 | 1 | ② 스타일outlineLvl | 2.1. Жалобы и анамнез |
| 05_external/data/docx-corpus/files/79d8711a86e34c821ccafcea7a24117f60108bda7246055964b5b6f3e8805a82.docx | `\o` 만 | 12 | _Toc149639121 | 3 | body[192] | 3 | 2 | ② 스타일outlineLvl | 2.1.1. Клинические признаки опийного абс |
| 05_external/data/docx-corpus/files/79d8711a86e34c821ccafcea7a24117f60108bda7246055964b5b6f3e8805a82.docx | `\o` 만 | 13 | _Toc149639122 | 3 | body[210] | 3 | 2 | ② 스타일outlineLvl | 2.1.2. Клинические признаки синдрома отм |
| 05_external/data/docx-corpus/files/79d8711a86e34c821ccafcea7a24117f60108bda7246055964b5b6f3e8805a82.docx | `\o` 만 | 14 | _Toc149639123 | 3 | body[222] | 3 | 2 | ② 스타일outlineLvl | 2.1.3. Клинические признаки синдрома отм |
| 05_external/data/docx-corpus/files/79d8711a86e34c821ccafcea7a24117f60108bda7246055964b5b6f3e8805a82.docx | `\o` 만 | 15 | _Toc149639124 | 3 | body[239] | 3 | 2 | ② 스타일outlineLvl | 2.1.4. Клинические признаки синдрома отм |
| 05_external/data/docx-corpus/files/79d8711a86e34c821ccafcea7a24117f60108bda7246055964b5b6f3e8805a82.docx | `\o` 만 | 16 | _Toc149639125 | 3 | body[260] | 3 | 2 | ② 스타일outlineLvl | 2.1.5. Клинические признаки синдрома отм |
| 05_external/data/docx-corpus/files/79d8711a86e34c821ccafcea7a24117f60108bda7246055964b5b6f3e8805a82.docx | `\o` 만 | 17 | _Toc149639126 | 3 | body[267] | 3 | 2 | ② 스타일outlineLvl | 2.1.6. Клинические признаки синдрома отм |
| 05_external/data/docx-corpus/files/79d8711a86e34c821ccafcea7a24117f60108bda7246055964b5b6f3e8805a82.docx | `\o` 만 | 18 | _Toc149639127 | 2 | body[281] | 2 | 1 | ② 스타일outlineLvl | 2.2. Физикальное обследование |
| 05_external/data/docx-corpus/files/79d8711a86e34c821ccafcea7a24117f60108bda7246055964b5b6f3e8805a82.docx | `\o` 만 | 19 | _Toc149639128 | 2 | body[289] | 2 | 1 | ② 스타일outlineLvl | 2.3. Лабораторная диагностика |
| 05_external/data/docx-corpus/files/79d8711a86e34c821ccafcea7a24117f60108bda7246055964b5b6f3e8805a82.docx | `\o` 만 | 20 | _Toc149639129 | 2 | body[308] | 2 | 1 | ② 스타일outlineLvl | 2.4. Инструментальная диагностика |
| 05_external/data/docx-corpus/files/79d8711a86e34c821ccafcea7a24117f60108bda7246055964b5b6f3e8805a82.docx | `\o` 만 | 21 | _Toc149639130 | 2 | body[321] | 2 | 1 | ② 스타일outlineLvl | 2.5. Иная диагностика |
| 05_external/data/docx-corpus/files/79d8711a86e34c821ccafcea7a24117f60108bda7246055964b5b6f3e8805a82.docx | `\o` 만 | 22 | _Toc149639131 | 1 | body[323] | 1 | 0 | ② 스타일outlineLvl | 3. Лечение |
| 05_external/data/docx-corpus/files/79d8711a86e34c821ccafcea7a24117f60108bda7246055964b5b6f3e8805a82.docx | `\o` 만 | 23 | _Toc149639132 | 2 | body[324] | 2 | 1 | ② 스타일outlineLvl | 3.1. Консервативное лечение |
| 05_external/data/docx-corpus/files/79d8711a86e34c821ccafcea7a24117f60108bda7246055964b5b6f3e8805a82.docx | `\o` 만 | 24 | _Toc149639133 | 3 | body[325] | 3 | 2 | ② 스타일outlineLvl | 3.1.1. Общие вопросы лечения синдрома от |
| 05_external/data/docx-corpus/files/79d8711a86e34c821ccafcea7a24117f60108bda7246055964b5b6f3e8805a82.docx | `\o` 만 | 25 | _Toc149639134 | 3 | body[358] | 3 | 2 | ② 스타일outlineLvl | 3.1.2. Частные вопросы терапии синдрома  |
| 05_external/data/docx-corpus/files/79d8711a86e34c821ccafcea7a24117f60108bda7246055964b5b6f3e8805a82.docx | `\o` 만 | 26 | _Toc149639135 | 3 | body[493] | 3 | 2 | ② 스타일outlineLvl | 3.1.3. Психотерапия при абстинентном син |
| 05_external/data/docx-corpus/files/79d8711a86e34c821ccafcea7a24117f60108bda7246055964b5b6f3e8805a82.docx | `\o` 만 | 27 | _Toc149639136 | 3 | body[497] | 3 | 2 | ② 스타일outlineLvl | 3.1.4. Оценка эффективности и безопаснос |
| 05_external/data/docx-corpus/files/79d8711a86e34c821ccafcea7a24117f60108bda7246055964b5b6f3e8805a82.docx | `\o` 만 | 28 | _Toc149639137 | 2 | body[516] | 2 | 1 | ② 스타일outlineLvl | 3.2. Хирургическое лечение |
| 05_external/data/docx-corpus/files/79d8711a86e34c821ccafcea7a24117f60108bda7246055964b5b6f3e8805a82.docx | `\o` 만 | 29 | _Toc149639138 | 2 | body[518] | 2 | 1 | ② 스타일outlineLvl | 3.3. Иное лечение |
| 05_external/data/docx-corpus/files/79d8711a86e34c821ccafcea7a24117f60108bda7246055964b5b6f3e8805a82.docx | `\o` 만 | 30 | _Toc149639139 | 1 | body[520] | 1 | 0 | ② 스타일outlineLvl | 4. Реабилитация |
| 05_external/data/docx-corpus/files/79d8711a86e34c821ccafcea7a24117f60108bda7246055964b5b6f3e8805a82.docx | `\o` 만 | 31 | _Toc149639140 | 1 | body[523] | 1 | 0 | ② 스타일outlineLvl | 5. Профилактика и диспансерное наблюдени |
| 05_external/data/docx-corpus/files/79d8711a86e34c821ccafcea7a24117f60108bda7246055964b5b6f3e8805a82.docx | `\o` 만 | 32 | _Toc149639141 | 1 | body[528] | 1 | 0 | ② 스타일outlineLvl | 6. Организация медицинской помощи |
| 05_external/data/docx-corpus/files/79d8711a86e34c821ccafcea7a24117f60108bda7246055964b5b6f3e8805a82.docx | `\o` 만 | 33 | _Toc149639142 | 1 | body[547] | 1 | 0 | ② 스타일outlineLvl | Критерии оценки качества медицинской пом |
| 05_external/data/docx-corpus/files/79d8711a86e34c821ccafcea7a24117f60108bda7246055964b5b6f3e8805a82.docx | `\o` 만 | 34 | _Toc149639143 | 1 | body[587] | 1 | 0 | ② 스타일outlineLvl | Список литературы |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 1 | _Toc152998944 | 1 | body[111] | 1 | 0 | ② 스타일outlineLvl | Schedule 2—Provisions with respect to th |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 2 | _Toc152998945 | 2 | body[112] | 2 | 1 | ② 스타일outlineLvl | Subclass 010—Bridging A |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 3 | _Toc152998953 | 2 | body[267] | 2 | 1 | ② 스타일outlineLvl | Subclass 020—Bridging B |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 4 | _Toc152998964 | 2 | body[406] | 2 | 1 | ② 스타일outlineLvl | Subclass 030—Bridging C |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 5 | _Toc152998976 | 2 | body[520] | 2 | 1 | ② 스타일outlineLvl | Subclass 040—Bridging (Prospective Appli |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 6 | _Toc152998984 | 2 | body[555] | 2 | 1 | ② 스타일outlineLvl | Subclass 041—Bridging (Nonapplicant) |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 7 | _Toc152998992 | 2 | body[584] | 2 | 1 | ② 스타일outlineLvl | Subclass 050—Bridging (General) |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 8 | _Toc152999034 | 2 | body[958] | 2 | 1 | ② 스타일outlineLvl | Subclass 051—Bridging (Protection Visa A |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 9 | _Toc152999047 | 2 | body[1045] | 2 | 1 | ② 스타일outlineLvl | Subclass 060—Bridging F |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 10 | _Toc152999062 | 2 | body[1126] | 2 | 1 | ② 스타일outlineLvl | Subclass 070—Bridging (Removal Pending) |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 11 | _Toc152999076 | 2 | body[1191] | 2 | 1 | ② 스타일outlineLvl | Subclass 100—Partner |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 12 | _Toc152999092 | 2 | body[1331] | 2 | 1 | ② 스타일outlineLvl | Subclass 101—Child |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 13 | _Toc152999114 | 2 | body[1440] | 2 | 1 | ② 스타일outlineLvl | Subclass 102—Adoption |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 14 | _Toc152999138 | 2 | body[1564] | 2 | 1 | ② 스타일outlineLvl | Subclass 103—Parent |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 15 | _Toc152999165 | 2 | body[1722] | 2 | 1 | ② 스타일outlineLvl | Subclass 114—Aged Dependent Relative |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 16 | _Toc152999187 | 2 | body[1802] | 2 | 1 | ② 스타일outlineLvl | Subclass 115—Remaining Relative |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 17 | _Toc152999210 | 2 | body[1888] | 2 | 1 | ② 스타일outlineLvl | Subclass 116—Carer |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 18 | _Toc152999231 | 2 | body[1963] | 2 | 1 | ② 스타일outlineLvl | Subclass 117—Orphan Relative |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 19 | _Toc152999292 | 2 | body[2294] | 2 | 1 | ② 스타일outlineLvl | Subclass 151—Former Resident |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 20 | _Toc152999322 | 2 | body[2437] | 2 | 1 | ② 스타일outlineLvl | Subclass 155—Five Year Resident Return |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 21 | _Toc152999329 | 2 | body[2500] | 2 | 1 | ② 스타일outlineLvl | Subclass 157—Three Month Resident Return |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 22 | _Toc152999337 | 2 | body[2543] | 2 | 1 | ② 스타일outlineLvl | Subclass 159—Provisional Resident Return |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 23 | _Toc152999357 | 2 | body[2624] | 2 | 1 | ② 스타일outlineLvl | Subclass 160—Business Owner (Provisional |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 24 | _Toc152999385 | 2 | body[2739] | 2 | 1 | ② 스타일outlineLvl | Subclass 161—Senior Executive (Provision |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 25 | _Toc152999412 | 2 | body[2844] | 2 | 1 | ② 스타일outlineLvl | Subclass 162—Investor (Provisional) |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 26 | _Toc152999439 | 2 | body[2968] | 2 | 1 | ② 스타일outlineLvl | Subclass 163—State/Territory Sponsored B |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 27 | _Toc152999465 | 2 | body[3069] | 2 | 1 | ② 스타일outlineLvl | Subclass 164—State/Territory Sponsored S |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 28 | _Toc152999491 | 2 | body[3173] | 2 | 1 | ② 스타일outlineLvl | Subclass 165—State/Territory Sponsored I |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 29 | _Toc152999518 | 2 | body[3298] | 2 | 1 | ② 스타일outlineLvl | Subclass 173—Contributory Parent (Tempor |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 30 | _Toc152999547 | 2 | body[3441] | 2 | 1 | ② 스타일outlineLvl | Subclass 186—Employer Nomination Scheme |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 31 | _Toc152999577 | 2 | body[3633] | 2 | 1 | ② 스타일outlineLvl | Subclass 187—Regional Sponsored Migratio |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 32 | _Toc152999602 | 2 | body[3789] | 2 | 1 | ② 스타일outlineLvl | Subclass 188—Business Innovation and Inv |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 33 | _Toc152999659 | 2 | body[4126] | 2 | 1 | ② 스타일outlineLvl | Subclass 189—Skilled—Independent |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 34 | _Toc152999679 | 2 | body[4234] | 2 | 1 | ② 스타일outlineLvl | Subclass 190—Skilled—Nominated |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 35 | _Toc152999694 | 2 | body[4310] | 2 | 1 | ② 스타일outlineLvl | Subclass 191—Permanent Residence (Skille |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 36 | _Toc152999708 | 2 | body[4393] | 2 | 1 | ② 스타일outlineLvl | Subclass 200—Refugee |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 37 | _Toc152999728 | 2 | body[4510] | 2 | 1 | ② 스타일outlineLvl | Subclass 201—Incountry Special Humanitar |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 38 | _Toc152999748 | 2 | body[4627] | 2 | 1 | ② 스타일outlineLvl | Subclass 202—Global Special Humanitarian |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 39 | _Toc152999772 | 2 | body[4771] | 2 | 1 | ② 스타일outlineLvl | Subclass 203—Emergency Rescue |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 40 | _Toc152999791 | 2 | body[4861] | 2 | 1 | ② 스타일outlineLvl | Subclass 204—Woman at Risk |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 41 | _Toc152999812 | 2 | body[4960] | 2 | 1 | ② 스타일outlineLvl | Subclass 300—Prospective Marriage |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 42 | _Toc152999844 | 2 | body[5082] | 2 | 1 | ② 스타일outlineLvl | Subclass 309—Partner (Provisional) |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 43 | _Toc152999869 | 2 | body[5227] | 2 | 1 | ② 스타일outlineLvl | Subclass 400—Temporary Work (Short Stay  |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 44 | _Toc152999892 | 2 | body[5342] | 2 | 1 | ② 스타일outlineLvl | Subclass 403—Temporary Work (Internation |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 45 | _Toc152999930 | 2 | body[5582] | 2 | 1 | ② 스타일outlineLvl | Subclass 405—Investor Retirement |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 46 | _Toc152999957 | 2 | body[5743] | 2 | 1 | ② 스타일outlineLvl | Subclass 407—Training |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 47 | _Toc152999982 | 2 | body[5861] | 2 | 1 | ② 스타일outlineLvl | Subclass 408—Temporary Activity |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 48 | _Toc153000017 | 2 | body[6279] | 2 | 1 | ② 스타일outlineLvl | Subclass 410—Retirement |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 49 | _Toc153000028 | 2 | body[6356] | 2 | 1 | ② 스타일outlineLvl | Subclass 417—Working Holiday |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 50 | _Toc153000038 | 2 | body[6452] | 2 | 1 | ② 스타일outlineLvl | Subclass 444—Special Category |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 51 | _Toc153000041 | 2 | body[6469] | 2 | 1 | ② 스타일outlineLvl | Subclass 445—Dependent Child |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 52 | _Toc153000061 | 2 | body[6556] | 2 | 1 | ② 스타일outlineLvl | Subclass 449—Humanitarian Stay (Temporar |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 53 | _Toc153000075 | 2 | body[6613] | 2 | 1 | ② 스타일outlineLvl | Subclass 461—New Zealand Citizen Family  |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 54 | _Toc153000088 | 2 | body[6677] | 2 | 1 | ② 스타일outlineLvl | Subclass 462—Work and Holiday |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 55 | _Toc153000112 | 2 | body[6800] | 2 | 1 | ② 스타일outlineLvl | Subclass 476—Skilled—Recognised Graduate |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 56 | _Toc153000132 | 2 | body[6892] | 2 | 1 | ② 스타일outlineLvl | Subclass 482—Temporary Skill Shortage |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 57 | _Toc153000165 | 2 | body[7038] | 2 | 1 | ② 스타일outlineLvl | Subclass 485—Temporary Graduate |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 58 | _Toc153000194 | 2 | body[7264] | 2 | 1 | ② 스타일outlineLvl | Subclass 489—Skilled—Regional (Provision |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 59 | _Toc153000219 | 2 | body[7429] | 2 | 1 | ② 스타일outlineLvl | Subclass 491—Skilled Work Regional (Prov |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 60 | _Toc153000235 | 2 | body[7527] | 2 | 1 | ② 스타일outlineLvl | Subclass 494—Skilled Employer Sponsored  |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 61 | _Toc153000265 | 2 | body[7709] | 2 | 1 | ② 스타일outlineLvl | Subclass 500—Student |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 62 | _Toc153000287 | 2 | body[7865] | 2 | 1 | ② 스타일outlineLvl | Subclass 590—Student Guardian |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 63 | _Toc153000307 | 2 | body[7967] | 2 | 1 | ② 스타일outlineLvl | Subclass 600—Visitor |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 64 | _Toc153000342 | 2 | body[8142] | 2 | 1 | ② 스타일outlineLvl | Subclass 601—Electronic Travel Authority |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 65 | _Toc153000353 | 2 | body[8182] | 2 | 1 | ② 스타일outlineLvl | Subclass 602—Medical Treatment |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 66 | _Toc153000374 | 2 | body[8353] | 2 | 1 | ② 스타일outlineLvl | Subclass 651—eVisitor |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 67 | _Toc153000382 | 2 | body[8384] | 2 | 1 | ② 스타일outlineLvl | Subclass 676—Tourist |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 68 | _Toc153000398 | 2 | body[8484] | 2 | 1 | ② 스타일outlineLvl | Subclass 771—Transit |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 69 | _Toc153000410 | 2 | body[8520] | 2 | 1 | ② 스타일outlineLvl | Subclass 773—Border |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 70 | _Toc153000428 | 2 | body[8718] | 2 | 1 | ② 스타일outlineLvl | Subclass 785—Temporary Protection |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 71 | _Toc153000441 | 2 | body[8813] | 2 | 1 | ② 스타일outlineLvl | Subclass 786—Temporary (Humanitarian Con |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 72 | _Toc153000452 | 2 | body[8861] | 2 | 1 | ② 스타일outlineLvl | Subclass 790—Safe Haven Enterprise |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 73 | _Toc153000465 | 2 | body[8951] | 2 | 1 | ② 스타일outlineLvl | Subclass 800—Territorial Asylum |
| 05_external/data/docx-corpus/files/a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e5451892172.docx | `\o` 만 | 74 | _Toc153000477 | 2 | body[8998] | 2 | 1 | ② 스타일outlineLvl | Subclass 801—Partner |
| 05_external/data/docx-corpus/files/55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx | `\o` 만 | 1 | _Toc150524924 | 5 | body[67] | 5 | 4 | ② 스타일outlineLvl | Short title |
| 05_external/data/docx-corpus/files/55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx | `\o` 만 | 2 | _Toc150524925 | 5 | body[69] | 5 | 4 | ② 스타일outlineLvl | Commencement |
| 05_external/data/docx-corpus/files/55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx | `\o` 만 | 3 | _Toc150524926 | 5 | body[71] | 5 | 4 | ② 스타일outlineLvl | Interpretation |
| 05_external/data/docx-corpus/files/55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx | `\o` 만 | 4 | _Toc150524927 | 5 | body[140] | 5 | 4 | ② 스타일outlineLvl | Certain legislation relating to Australi |
| 05_external/data/docx-corpus/files/55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx | `\o` 만 | 5 | _Toc150524928 | 5 | body[146] | 5 | 4 | ② 스타일outlineLvl | Act to operate notwithstanding anything  |
| 05_external/data/docx-corpus/files/55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx | `\o` 만 | 6 | _Toc150524929 | 5 | body[148] | 5 | 4 | ② 스타일outlineLvl | Applications for review of decisions |
| 05_external/data/docx-corpus/files/55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx | `\o` 만 | 7 | _Toc150524930 | 5 | body[172] | 5 | 4 | ② 스타일outlineLvl | Applications for review of conduct relat |
| 05_external/data/docx-corpus/files/55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx | `\o` 만 | 8 | _Toc150524931 | 5 | body[196] | 5 | 4 | ② 스타일outlineLvl | Applications in respect of failures to m |
| 05_external/data/docx-corpus/files/55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx | `\o` 만 | 9 | _Toc150524932 | 5 | body[207] | 5 | 4 | ② 스타일outlineLvl | Jurisdiction of Federal Court and Federa |
| 05_external/data/docx-corpus/files/55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx | `\o` 만 | 10 | _Toc150524933 | 5 | body[211] | 5 | 4 | ② 스타일outlineLvl | Limitation of jurisdiction of State cour |
| 05_external/data/docx-corpus/files/55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx | `\o` 만 | 11 | _Toc150524934 | 5 | body[229] | 5 | 4 | ② 스타일outlineLvl | Limitation of jurisdiction to review rel |
| 05_external/data/docx-corpus/files/55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx | `\o` 만 | 12 | _Toc150524935 | 5 | body[249] | 5 | 4 | ② 스타일outlineLvl | Limitation of jurisdiction to review rel |
| 05_external/data/docx-corpus/files/55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx | `\o` 만 | 13 | _Toc150524936 | 5 | body[261] | 5 | 4 | ② 스타일outlineLvl | Rights conferred by this Act to be addit |
| 05_external/data/docx-corpus/files/55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx | `\o` 만 | 14 | _Toc150524937 | 5 | body[271] | 5 | 4 | ② 스타일outlineLvl | Manner of making applications |
| 05_external/data/docx-corpus/files/55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx | `\o` 만 | 15 | _Toc150524938 | 5 | body[303] | 5 | 4 | ② 스타일outlineLvl | Application to be made a party to a proc |
| 05_external/data/docx-corpus/files/55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx | `\o` 만 | 16 | _Toc150524939 | 5 | body[308] | 5 | 4 | ② 스타일outlineLvl | Reasons for decision may be obtained |
| 05_external/data/docx-corpus/files/55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx | `\o` 만 | 17 | _Toc150524940 | 5 | body[335] | 5 | 4 | ② 스타일outlineLvl | Certain information not required to be d |
| 05_external/data/docx-corpus/files/55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx | `\o` 만 | 18 | _Toc150524941 | 5 | body[350] | 5 | 4 | ② 스타일outlineLvl | Certification by AttorneyGeneral concern |
| 05_external/data/docx-corpus/files/55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx | `\o` 만 | 19 | _Toc150524942 | 5 | body[363] | 5 | 4 | ② 스타일outlineLvl | Stay of proceedings—Federal Court |
| 05_external/data/docx-corpus/files/55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx | `\o` 만 | 20 | _Toc150524943 | 5 | body[370] | 5 | 4 | ② 스타일outlineLvl | Stay of proceedings—Federal Circuit and  |
| 05_external/data/docx-corpus/files/55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx | `\o` 만 | 21 | _Toc150524944 | 5 | body[375] | 5 | 4 | ② 스타일outlineLvl | Powers of the Federal Court and the Fede |
| 05_external/data/docx-corpus/files/55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx | `\o` 만 | 22 | _Toc150524945 | 5 | body[389] | 5 | 4 | ② 스타일outlineLvl | Change in person holding, or performing  |
| 05_external/data/docx-corpus/files/55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx | `\o` 만 | 23 | _Toc150524946 | 5 | body[398] | 5 | 4 | ② 스타일outlineLvl | Intervention by AttorneyGeneral |
| 05_external/data/docx-corpus/files/55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx | `\o` 만 | 24 | _Toc150524947 | 5 | body[402] | 5 | 4 | ② 스타일outlineLvl | Transfer of proceedings to Federal Circu |
| 05_external/data/docx-corpus/files/55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx | `\o` 만 | 25 | _Toc150524948 | 5 | body[425] | 5 | 4 | ② 스타일outlineLvl | Act not to apply in relation to certain  |
| 05_external/data/docx-corpus/files/55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx | `\o` 만 | 26 | _Toc150524949 | 5 | body[434] | 5 | 4 | ② 스타일outlineLvl | Act to apply in relation to certain Nort |
| 05_external/data/docx-corpus/files/55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx | `\o` 만 | 27 | _Toc150524950 | 5 | body[438] | 5 | 4 | ② 스타일outlineLvl | Regulations may amend Schedule 3 |
| 05_external/data/docx-corpus/files/55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx | `\o` 만 | 28 | _Toc150524951 | 5 | body[443] | 5 | 4 | ② 스타일outlineLvl | Regulations |
| 05_external/data/docx-corpus/files/55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx | `\o` 만 | 29 | _Toc150524952 | 1 | body[446] | 1 | 0 | ② 스타일outlineLvl | Schedule 1—Classes of decisions that are |
| 05_external/data/docx-corpus/files/55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx | `\o` 만 | 30 | _Toc150524953 | 1 | body[556] | 1 | 0 | ② 스타일outlineLvl | Schedule 2—Classes of decisions that are |
| 05_external/data/docx-corpus/files/55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx | `\o` 만 | 31 | _Toc150524954 | 1 | body[631] | 1 | 0 | ② 스타일outlineLvl | Schedule 3—State, ACT and NT Acts, and p |
| 05_external/data/docx-corpus/files/55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx | `\o` 만 | 32 | _Toc150524955 | 5 | body[635] | 5 | 4 | ② 스타일outlineLvl | What this Schedule does |
| 05_external/data/docx-corpus/files/55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx | `\o` 만 | 33 | _Toc150524956 | 5 | body[638] | 5 | 4 | ② 스타일outlineLvl | State, ACT and NT Acts, and parts of suc |
| 05_external/data/docx-corpus/files/55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx | `\o` 만 | 34 | _Toc150524957 | 2 | body[658] | (제목 아님) | — | — | Endnotes |
| 05_external/data/docx-corpus/files/55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx | `\o` 만 | 35 | _Toc150524958 | 3 | body[659] | (제목 아님) | — | — | Endnote 1—About the endnotes |
| 05_external/data/docx-corpus/files/55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx | `\o` 만 | 36 | _Toc150524959 | 3 | body[679] | (제목 아님) | — | — | Endnote 2—Abbreviation key |
| 05_external/data/docx-corpus/files/55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx | `\o` 만 | 37 | _Toc150524960 | 3 | body[683] | (제목 아님) | — | — | Endnote 3—Legislation history |
| 05_external/data/docx-corpus/files/55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx | `\o` 만 | 38 | _Toc150524961 | 3 | body[689] | (제목 아님) | — | — | Endnote 4—Amendment history |
| 05_external/data/docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef.docx | `\o` 만 | 1 | _Toc520371264 | 2 | body[1] | 2 | 1 | ② 스타일outlineLvl | Contents |
| 05_external/data/docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef.docx | `\o` 만 | 2 | _Toc520371265 | 2 | body[45] | 2 | 1 | ② 스타일outlineLvl | Foreword |
| 05_external/data/docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef.docx | `\o` 만 | 3 | _Toc520371266 | 2 | body[57] | 2 | 1 | ② 스타일outlineLvl | Introduction |
| 05_external/data/docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef.docx | `\o` 만 | 4 | _Toc520371267 | 3 | body[62] | 3 | 2 | ② 스타일outlineLvl | Performance framework |
| 05_external/data/docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef.docx | `\o` 만 | 5 | _Toc520371268 | 3 | body[70] | 3 | 2 | ② 스타일outlineLvl | Strategic guidance |
| 05_external/data/docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef.docx | `\o` 만 | 6 | _Toc520371269 | 3 | body[76] | 3 | 2 | ② 스타일outlineLvl | Financial sustainability of the NDIS |
| 05_external/data/docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef.docx | `\o` 만 | 7 | _Toc520371270 | 2 | body[78] | 2 | 1 | ② 스타일outlineLvl | Purpose |
| 05_external/data/docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef.docx | `\o` 만 | 8 | _Toc520371271 | 3 | body[79] | 3 | 2 | ② 스타일outlineLvl | Our purpose – the why |
| 05_external/data/docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef.docx | `\o` 만 | 9 | _Toc520371272 | 3 | body[81] | 3 | 2 | ② 스타일outlineLvl | Our purpose – the how |
| 05_external/data/docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef.docx | `\o` 만 | 10 | _Toc520371273 | 3 | body[93] | 3 | 2 | ② 스타일outlineLvl | Who benefits |
| 05_external/data/docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef.docx | `\o` 만 | 11 | _Toc520371274 | 2 | body[101] | 2 | 1 | ② 스타일outlineLvl | Values |
| 05_external/data/docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef.docx | `\o` 만 | 12 | _Toc520371275 | 2 | body[115] | 2 | 1 | ② 스타일outlineLvl | Background to the NDIS and NDIA |
| 05_external/data/docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef.docx | `\o` 만 | 13 | _Toc520371276 | 3 | body[116] | 3 | 2 | ② 스타일outlineLvl | Scheme overview |
| 05_external/data/docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef.docx | `\o` 만 | 14 | _Toc520371277 | 3 | body[125] | 3 | 2 | ② 스타일outlineLvl | A scheme based on insurance principles |
| 05_external/data/docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef.docx | `\o` 만 | 15 | _Toc520371278 | 3 | body[136] | 3 | 2 | ② 스타일outlineLvl | NDIA overview |
| 05_external/data/docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef.docx | `\o` 만 | 16 | _Toc520371279 | 3 | body[166] | 3 | 2 | ② 스타일outlineLvl | What the NDIA has achieved and the oppor |
| 05_external/data/docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef.docx | `\o` 만 | 17 | _Toc520371280 | 2 | body[204] | 2 | 1 | ② 스타일outlineLvl | Environment |
| 05_external/data/docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef.docx | `\o` 만 | 18 | _Toc520371281 | 3 | body[206] | 3 | 2 | ② 스타일outlineLvl | Competitive Market of Providers |
| 05_external/data/docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef.docx | `\o` 만 | 19 | _Toc520371282 | 3 | body[211] | 3 | 2 | ② 스타일outlineLvl | Organisations that receive Information,  |
| 05_external/data/docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef.docx | `\o` 만 | 20 | _Toc520371283 | 3 | body[218] | 3 | 2 | ② 스타일outlineLvl | State and territory governments |
| 05_external/data/docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef.docx | `\o` 만 | 21 | _Toc520371284 | 3 | body[222] | 3 | 2 | ② 스타일outlineLvl | DSS |
| 05_external/data/docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef.docx | `\o` 만 | 22 | _Toc520371285 | 3 | body[224] | 3 | 2 | ② 스타일outlineLvl | NDIS Quality and Safeguards Commission |
| 05_external/data/docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef.docx | `\o` 만 | 23 | _Toc520371286 | 3 | body[228] | 3 | 2 | ② 스타일outlineLvl | DHS |
| 05_external/data/docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef.docx | `\o` 만 | 24 | _Toc520371287 | 2 | body[231] | 2 | 1 | ② 스타일outlineLvl | Aspirations, Goals and Achievements |
| 05_external/data/docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef.docx | `\o` 만 | 25 | _Toc520371288 | 3 | body[234] | 3 | 2 | ② 스타일outlineLvl | Aspiration 1: A quality experience and o |
| 05_external/data/docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef.docx | `\o` 만 | 26 | _Toc520371289 | 3 | body[260] | 3 | 2 | ② 스타일outlineLvl | Aspiration 2: A growing and competitive  |
| 05_external/data/docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef.docx | `\o` 만 | 27 | _Toc520371290 | 3 | body[300] | 3 | 2 | ② 스타일outlineLvl | Aspiration 3: A financially sustainable  |
| 05_external/data/docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef.docx | `\o` 만 | 28 | _Toc520371291 | 3 | body[327] | 3 | 2 | ② 스타일outlineLvl | Aspiration 4: A high-performing NDIA |
| 05_external/data/docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef.docx | `\o` 만 | 29 | _Toc520371292 | 2 | body[342] | 2 | 1 | ② 스타일outlineLvl | Performance metrics and targets |
| 05_external/data/docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef.docx | `\o` 만 | 30 | _Toc520371293 | 2 | body[369] | 2 | 1 | ② 스타일outlineLvl | Risk governance |
| 05_external/data/docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef.docx | `\o` 만 | 31 | _Toc520371294 | 3 | body[372] | 3 | 2 | ② 스타일outlineLvl | Approach to risk management |
| 05_external/data/docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef.docx | `\o` 만 | 32 | _Toc520371295 | 3 | body[377] | 3 | 2 | ② 스타일outlineLvl | Risk management governance |
| 05_external/data/docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef.docx | `\o` 만 | 33 | _Toc520371296 | 3 | body[383] | 3 | 2 | ② 스타일outlineLvl | Risk management framework |
| 05_external/data/docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef.docx | `\o` 만 | 34 | _Toc520371297 | 3 | body[387] | 3 | 2 | ② 스타일outlineLvl | Strategic risks |
| 05_external/data/docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef.docx | `\o` 만 | 35 | _Toc520371298 | 3 | body[398] | 3 | 2 | ② 스타일outlineLvl | Risk appetite |
| 05_external/data/docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef.docx | `\o` 만 | 36 | _Toc520371299 | 2 | body[412] | 2 | 1 | ② 스타일outlineLvl | Appendix 1: Insurance principles |
| 05_external/data/docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef.docx | `\o` 만 | 37 | _Toc520371300 | 2 | body[420] | 2 | 1 | ② 스타일outlineLvl | Appendix 2: Scheme and NDIA expenditure  |
| 05_external/data/docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef.docx | `\o` 만 | 38 | _Toc520371301 | 2 | body[428] | 2 | 1 | ② 스타일outlineLvl | Appendix 3: Glossary |
| 05_external/data/pandoc/fixtures/nested_anchors_in_header.docx | `\o` 만 | 1 | _Toc459979384 | 1 | body[1] | 1 | 0 | ② 스타일outlineLvl | Short instructions |
| 05_external/data/pandoc/fixtures/nested_anchors_in_header.docx | `\o` 만 | 2 | _Toc459979385 | 1 | body[5] | 1 | 0 | ② 스타일outlineLvl | Some instructions |
| 05_external/data/pandoc/fixtures/nested_anchors_in_header.docx | `\o` 만 | 3 | _Toc459979386 | 2 | body[7] | 2 | 1 | ② 스타일outlineLvl | Remote folder or longlonglonglonglong fi |
| 05_external/data/pandoc/fixtures/nested_anchors_in_header.docx | `\o` 만 | 4 | _Toc459979387 | 2 | body[9] | 2 | 1 | ② 스타일outlineLvl | Remote folder or longlonglonglonglong fi |
| 05_external/data/docx-corpus/files/b5de15e4a6fb00a0092a85e3ba9d40113f707a5f00725372f9307c5362825357.docx | `\o` 만 | 1 | _Toc177224075 | 2 | body[67] | 2 | 1 | ② 스타일outlineLvl | Part 1—Preliminary |
| 05_external/data/docx-corpus/files/b5de15e4a6fb00a0092a85e3ba9d40113f707a5f00725372f9307c5362825357.docx | `\o` 만 | 2 | _Toc177224076 | 5 | body[69] | 5 | 4 | ② 스타일outlineLvl | Short title |
| 05_external/data/docx-corpus/files/b5de15e4a6fb00a0092a85e3ba9d40113f707a5f00725372f9307c5362825357.docx | `\o` 만 | 3 | _Toc177224077 | 5 | body[71] | 5 | 4 | ② 스타일outlineLvl | Commencement |
| 05_external/data/docx-corpus/files/b5de15e4a6fb00a0092a85e3ba9d40113f707a5f00725372f9307c5362825357.docx | `\o` 만 | 4 | _Toc177224078 | 5 | body[77] | 5 | 4 | ② 스타일outlineLvl | Schedule(s) |
| 05_external/data/docx-corpus/files/b5de15e4a6fb00a0092a85e3ba9d40113f707a5f00725372f9307c5362825357.docx | `\o` 만 | 5 | _Toc177224079 | 2 | body[79] | 2 | 1 | ② 스타일outlineLvl | Part 2—Compensation payments for North K |
| 05_external/data/docx-corpus/files/b5de15e4a6fb00a0092a85e3ba9d40113f707a5f00725372f9307c5362825357.docx | `\o` 만 | 6 | _Toc177224080 | 5 | body[81] | 5 | 4 | ② 스타일outlineLvl | Definitions |
| 05_external/data/docx-corpus/files/b5de15e4a6fb00a0092a85e3ba9d40113f707a5f00725372f9307c5362825357.docx | `\o` 만 | 7 | _Toc177224081 | 5 | body[100] | 5 | 4 | ② 스타일outlineLvl | Eligibility for compensation payment |
| 05_external/data/docx-corpus/files/b5de15e4a6fb00a0092a85e3ba9d40113f707a5f00725372f9307c5362825357.docx | `\o` 만 | 8 | _Toc177224082 | 5 | body[113] | 5 | 4 | ② 스타일outlineLvl | Amount of compensation payment |
| 05_external/data/docx-corpus/files/b5de15e4a6fb00a0092a85e3ba9d40113f707a5f00725372f9307c5362825357.docx | `\o` 만 | 9 | _Toc177224083 | 5 | body[115] | 5 | 4 | ② 스타일outlineLvl | Claims |
| 05_external/data/docx-corpus/files/b5de15e4a6fb00a0092a85e3ba9d40113f707a5f00725372f9307c5362825357.docx | `\o` 만 | 10 | _Toc177224084 | 5 | body[119] | 5 | 4 | ② 스타일outlineLvl | Determination of claims |
| 05_external/data/docx-corpus/files/b5de15e4a6fb00a0092a85e3ba9d40113f707a5f00725372f9307c5362825357.docx | `\o` 만 | 11 | _Toc177224085 | 5 | body[122] | 5 | 4 | ② 스타일outlineLvl | Death of eligible person |
| 05_external/data/docx-corpus/files/b5de15e4a6fb00a0092a85e3ba9d40113f707a5f00725372f9307c5362825357.docx | `\o` 만 | 12 | _Toc177224086 | 5 | body[125] | 5 | 4 | ② 스타일outlineLvl | Application of certain provisions of the |
| 05_external/data/docx-corpus/files/b5de15e4a6fb00a0092a85e3ba9d40113f707a5f00725372f9307c5362825357.docx | `\o` 만 | 13 | _Toc177224087 | 5 | body[129] | 5 | 4 | ② 스타일outlineLvl | Recovery of overpayments |
| 05_external/data/docx-corpus/files/b5de15e4a6fb00a0092a85e3ba9d40113f707a5f00725372f9307c5362825357.docx | `\o` 만 | 14 | _Toc177224088 | 5 | body[131] | 5 | 4 | ② 스타일outlineLvl | Exemption from income tax |
| 05_external/data/docx-corpus/files/b5de15e4a6fb00a0092a85e3ba9d40113f707a5f00725372f9307c5362825357.docx | `\o` 만 | 15 | _Toc177224089 | 5 | body[133] | 5 | 4 | ② 스타일outlineLvl | Assets test |
| 05_external/data/docx-corpus/files/b5de15e4a6fb00a0092a85e3ba9d40113f707a5f00725372f9307c5362825357.docx | `\o` 만 | 16 | _Toc177224090 | 5 | body[138] | 5 | 4 | ② 스타일outlineLvl | Appropriation of Consolidated Revenue Fu |
| 05_external/data/docx-corpus/files/b5de15e4a6fb00a0092a85e3ba9d40113f707a5f00725372f9307c5362825357.docx | `\o` 만 | 17 | _Toc177224091 | 6 | body[141] | 6 | 5 | ② 스타일outlineLvl | Schedule 1—Indexation of above general r |
| 05_external/data/docx-corpus/files/b5de15e4a6fb00a0092a85e3ba9d40113f707a5f00725372f9307c5362825357.docx | `\o` 만 | 18 | _Toc177224092 | 9 | body[143] | 9 | 8 | ② 스타일outlineLvl | Veterans’ Entitlements Act 1986 |
| 05_external/data/docx-corpus/files/b5de15e4a6fb00a0092a85e3ba9d40113f707a5f00725372f9307c5362825357.docx | `\o` 만 | 19 | _Toc177224093 | 6 | body[177] | 6 | 5 | ② 스타일outlineLvl | Schedule 2—Defence Force Income Support  |
| 05_external/data/docx-corpus/files/b5de15e4a6fb00a0092a85e3ba9d40113f707a5f00725372f9307c5362825357.docx | `\o` 만 | 20 | _Toc177224094 | 7 | body[178] | 7 | 6 | ② 스타일outlineLvl | Part 1—Amendment of the Veterans’ Entitl |
| 05_external/data/docx-corpus/files/b5de15e4a6fb00a0092a85e3ba9d40113f707a5f00725372f9307c5362825357.docx | `\o` 만 | 21 | _Toc177224119 | 7 | body[514] | 7 | 6 | ② 스타일outlineLvl | Part 2—Amendment of other Acts |
| 05_external/data/docx-corpus/files/b5de15e4a6fb00a0092a85e3ba9d40113f707a5f00725372f9307c5362825357.docx | `\o` 만 | 22 | _Toc177224120 | 9 | body[515] | 9 | 8 | ② 스타일outlineLvl | A New Tax System (Family Assistance) Act |
| 05_external/data/docx-corpus/files/b5de15e4a6fb00a0092a85e3ba9d40113f707a5f00725372f9307c5362825357.docx | `\o` 만 | 23 | _Toc177224121 | 9 | body[521] | 9 | 8 | ② 스타일outlineLvl | Income Tax Assessment Act 1936 |
| 05_external/data/docx-corpus/files/b5de15e4a6fb00a0092a85e3ba9d40113f707a5f00725372f9307c5362825357.docx | `\o` 만 | 24 | _Toc177224122 | 9 | body[525] | 9 | 8 | ② 스타일outlineLvl | Income Tax Assessment Act 1997 |
| 05_external/data/docx-corpus/files/b5de15e4a6fb00a0092a85e3ba9d40113f707a5f00725372f9307c5362825357.docx | `\o` 만 | 25 | _Toc177224123 | 9 | body[538] | 9 | 8 | ② 스타일outlineLvl | Social Security Act 1991 |
| 05_external/data/docx-corpus/files/b5de15e4a6fb00a0092a85e3ba9d40113f707a5f00725372f9307c5362825357.docx | `\o` 만 | 26 | _Toc177224124 | 7 | body[566] | 7 | 6 | ② 스타일outlineLvl | Part 3—Application and transitional prov |
| 05_external/data/docx-corpus/files/b5de15e4a6fb00a0092a85e3ba9d40113f707a5f00725372f9307c5362825357.docx | `\o` 만 | 27 | _Toc177224125 | 6 | body[578] | 6 | 5 | ② 스타일outlineLvl | Schedule 3—Rent assistance for war widow |
| 05_external/data/docx-corpus/files/b5de15e4a6fb00a0092a85e3ba9d40113f707a5f00725372f9307c5362825357.docx | `\o` 만 | 28 | _Toc177224126 | 9 | body[580] | 9 | 8 | ② 스타일outlineLvl | Veterans’ Entitlements Act 1986 |
| 05_external/data/docx-corpus/files/b5de15e4a6fb00a0092a85e3ba9d40113f707a5f00725372f9307c5362825357.docx | `\o` 만 | 29 | _Toc177224127 | 6 | body[627] | 6 | 5 | ② 스타일outlineLvl | Schedule 4—Funeral benefits |
| 05_external/data/docx-corpus/files/b5de15e4a6fb00a0092a85e3ba9d40113f707a5f00725372f9307c5362825357.docx | `\o` 만 | 30 | _Toc177224128 | 9 | body[629] | 9 | 8 | ② 스타일outlineLvl | Veterans’ Entitlements Act 1986 |
| 05_external/data/docx-corpus/files/b5de15e4a6fb00a0092a85e3ba9d40113f707a5f00725372f9307c5362825357.docx | `\o` 만 | 31 | _Toc177224129 | 6 | body[639] | 6 | 5 | ② 스타일outlineLvl | Schedule 5—Minesweeping and bomb/mine cl |
| 05_external/data/docx-corpus/files/b5de15e4a6fb00a0092a85e3ba9d40113f707a5f00725372f9307c5362825357.docx | `\o` 만 | 32 | _Toc177224130 | 9 | body[641] | 9 | 8 | ② 스타일outlineLvl | Veterans’ Entitlements Act 1986 |
| 05_external/data/docx-corpus/files/b5de15e4a6fb00a0092a85e3ba9d40113f707a5f00725372f9307c5362825357.docx | `\o` 만 | 33 | _Toc177224132 | 6 | body[650] | 6 | 5 | ② 스타일outlineLvl | Schedule 6—MRCArelated amendments |
| 05_external/data/docx-corpus/files/b5de15e4a6fb00a0092a85e3ba9d40113f707a5f00725372f9307c5362825357.docx | `\o` 만 | 34 | _Toc177224133 | 9 | body[652] | 9 | 8 | ② 스타일outlineLvl | Military Rehabilitation and Compensation |
| 05_external/data/docx-corpus/files/b5de15e4a6fb00a0092a85e3ba9d40113f707a5f00725372f9307c5362825357.docx | `\o` 만 | 35 | _Toc177224134 | 9 | body[661] | 9 | 8 | ② 스타일outlineLvl | Veterans’ Entitlements Act 1986 |
| 05_external/data/docx-corpus/files/b5de15e4a6fb00a0092a85e3ba9d40113f707a5f00725372f9307c5362825357.docx | `\o` 만 | 36 | _Toc177224136 | 2 | body[685] | 2 | 1 | ② 스타일outlineLvl | Endnotes |
| 05_external/data/docx-corpus/files/b5de15e4a6fb00a0092a85e3ba9d40113f707a5f00725372f9307c5362825357.docx | `\o` 만 | 37 | _Toc177224137 | 3 | body[686] | 3 | 2 | ② 스타일outlineLvl | Endnote 1—About the endnotes |
| 05_external/data/docx-corpus/files/b5de15e4a6fb00a0092a85e3ba9d40113f707a5f00725372f9307c5362825357.docx | `\o` 만 | 38 | _Toc177224138 | 3 | body[706] | 3 | 2 | ② 스타일outlineLvl | Endnote 2—Abbreviation key |
| 05_external/data/docx-corpus/files/b5de15e4a6fb00a0092a85e3ba9d40113f707a5f00725372f9307c5362825357.docx | `\o` 만 | 39 | _Toc177224139 | 3 | body[710] | 3 | 2 | ② 스타일outlineLvl | Endnote 3—Legislation history |
| 05_external/data/docx-corpus/files/b5de15e4a6fb00a0092a85e3ba9d40113f707a5f00725372f9307c5362825357.docx | `\o` 만 | 40 | _Toc177224140 | 3 | body[714] | 3 | 2 | ② 스타일outlineLvl | Endnote 4—Amendment history |
| 05_external/data/docx-corpus/files/2711f7c963873a0daf9662c74788935278dd1e571ef8525c83fba0602e215fdc.docx | `\o` 만 | 1 | _Toc182237940 | 1 | body[16] | (제목 아님) | — | — | 목차 |
| 05_external/data/docx-corpus/files/2711f7c963873a0daf9662c74788935278dd1e571ef8525c83fba0602e215fdc.docx | `\o` 만 | 2 | _Toc182237941 | 2 | body[18] | 2 | 1 | ② 스타일outlineLvl | 1. 닷패드 320 (DPA320A) 소개 |
| 05_external/data/docx-corpus/files/2711f7c963873a0daf9662c74788935278dd1e571ef8525c83fba0602e215fdc.docx | `\o` 만 | 3 | _Toc182237942 | 3 | body[19] | 3 | 2 | ② 스타일outlineLvl | 1.1 인사말 |
| 05_external/data/docx-corpus/files/2711f7c963873a0daf9662c74788935278dd1e571ef8525c83fba0602e215fdc.docx | `\o` 만 | 4 | _Toc182237943 | 3 | body[21] | 3 | 2 | ② 스타일outlineLvl | 1.2 닷패드 320 이란? |
| 05_external/data/docx-corpus/files/2711f7c963873a0daf9662c74788935278dd1e571ef8525c83fba0602e215fdc.docx | `\o` 만 | 5 | _Toc182237944 | 3 | body[29] | 3 | 2 | ② 스타일outlineLvl | 1.3. 닷패드 320 외형 |
| 05_external/data/docx-corpus/files/2711f7c963873a0daf9662c74788935278dd1e571ef8525c83fba0602e215fdc.docx | `\o` 만 | 6 | _Toc182237945 | 3 | body[50] | 3 | 2 | ② 스타일outlineLvl | 1.4 하드웨어 사양 |
| 05_external/data/docx-corpus/files/2711f7c963873a0daf9662c74788935278dd1e571ef8525c83fba0602e215fdc.docx | `\o` 만 | 7 | _Toc182237946 | 3 | body[53] | 3 | 2 | ② 스타일outlineLvl | 1.5 통신 |
| 05_external/data/docx-corpus/files/2711f7c963873a0daf9662c74788935278dd1e571ef8525c83fba0602e215fdc.docx | `\o` 만 | 8 | _Toc182237947 | 2 | body[56] | 2 | 1 | ② 스타일outlineLvl | 2. 닷패드 320 기본 기능 |
| 05_external/data/docx-corpus/files/2711f7c963873a0daf9662c74788935278dd1e571ef8525c83fba0602e215fdc.docx | `\o` 만 | 9 | _Toc182237948 | 3 | body[58] | 3 | 2 | ② 스타일outlineLvl | 2.1 닷패드 320 LED 신호 |
| 05_external/data/docx-corpus/files/2711f7c963873a0daf9662c74788935278dd1e571ef8525c83fba0602e215fdc.docx | `\o` 만 | 10 | _Toc182237949 | 3 | body[66] | 3 | 2 | ② 스타일outlineLvl | 2.2 닷패드 320의 진동 신호를 통한 장치 정보 |
| 05_external/data/docx-corpus/files/2711f7c963873a0daf9662c74788935278dd1e571ef8525c83fba0602e215fdc.docx | `\o` 만 | 11 | _Toc182237950 | 3 | body[72] | 3 | 2 | ② 스타일outlineLvl | 2.3 배터리 잔량 확인 |
| 05_external/data/docx-corpus/files/2711f7c963873a0daf9662c74788935278dd1e571ef8525c83fba0602e215fdc.docx | `\o` 만 | 12 | _Toc182237951 | 3 | body[76] | 3 | 2 | ② 스타일outlineLvl | 2.4 충전 상태 확인 |
| 05_external/data/docx-corpus/files/2711f7c963873a0daf9662c74788935278dd1e571ef8525c83fba0602e215fdc.docx | `\o` 만 | 13 | _Toc182237952 | 2 | body[79] | 2 | 1 | ② 스타일outlineLvl | 3. 닷패드 320 사용하기 |
| 05_external/data/docx-corpus/files/2711f7c963873a0daf9662c74788935278dd1e571ef8525c83fba0602e215fdc.docx | `\o` 만 | 14 | _Toc182237953 | 3 | body[81] | 3 | 2 | ② 스타일outlineLvl | 3.1 닷 캔버스와 함께 닷패드 320 사용하기 |
| 05_external/data/docx-corpus/files/2711f7c963873a0daf9662c74788935278dd1e571ef8525c83fba0602e215fdc.docx | `\o` 만 | 15 | _Toc182237954 | 3 | body[85] | 3 | 2 | ② 스타일outlineLvl | 3.2 보이스오버와 함께 닷패드 320 사용하기 |
| 05_external/data/docx-corpus/files/2711f7c963873a0daf9662c74788935278dd1e571ef8525c83fba0602e215fdc.docx | `\o` 만 | 16 | _Toc182237955 | 3 | body[89] | 3 | 2 | ② 스타일outlineLvl | 3.3 NVDA와 함께 닷패드 320 사용하기 |
| 05_external/data/docx-corpus/files/2711f7c963873a0daf9662c74788935278dd1e571ef8525c83fba0602e215fdc.docx | `\o` 만 | 17 | _Toc182237956 | 2 | body[93] | 2 | 1 | ② 스타일outlineLvl | 4. 취급 및 안전 주의사항 |
| 05_external/data/docx-corpus/files/2711f7c963873a0daf9662c74788935278dd1e571ef8525c83fba0602e215fdc.docx | `\o` 만 | 18 | _Toc182237957 | 2 | body[147] | 2 | 1 | ② 스타일outlineLvl | 5. 고객 지원 |
| 05_external/data/docx-corpus/files/2711f7c963873a0daf9662c74788935278dd1e571ef8525c83fba0602e215fdc.docx | `\o` 만 | 19 | _Toc182237958 | 2 | body[153] | 2 | 1 | ② 스타일outlineLvl | 6 제품 인증 |
| 05_external/data/pandoc/fixtures/pageref.docx | `\o` 만 | 1 | _Toc74303302 | 1 | body[3] | 1 | 0 | ② 스타일outlineLvl | Title |
| 05_external/data/pandoc/fixtures/pageref.docx | `\o` 만 | 2 | _Toc74303303 | 1 | body[4] | 1 | 0 | ② 스타일outlineLvl | Title2 |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 1 | _Toc85551925 | 1 | body[120] | 1 | 0 | ② 스타일outlineLvl | Liquid-Measuring Devices |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 2 | _Toc85551926 | 2 | body[123] | 2 | 1 | ② 스타일outlineLvl | Application |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 3 | _Toc85551927 | 3 | body[125] | (제목 아님) | — | — | General. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 4 | _Toc85551928 | 3 | body[131] | (제목 아님) | — | — | Exceptions. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 5 | _Toc85551929 | 3 | body[139] | (제목 아님) | — | — | Additional Code Requirements. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 6 | _Toc85551930 | 2 | body[140] | 2 | 1 | ② 스타일outlineLvl | Specifications |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 7 | _Toc85551931 | 3 | body[141] | 3 | 2 | ② 스타일outlineLvl | Indicating and Recording Elements and Re |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 8 | _Toc85551932 | 4 | body[142] | (제목 아님) | — | — | General. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 9 | _Toc85551933 | 4 | body[145] | (제목 아님) | — | — | Units. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 10 | _Toc85551934 | 4 | body[165] | (제목 아님) | — | — | Advancement of Indicating and Recording  |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 11 | _Toc85551935 | 4 | body[171] | 4 | 3 | ② 스타일outlineLvl | Graduations. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 12 | _Toc85551936 | 4 | body[186] | 4 | 3 | ② 스타일outlineLvl | Indicators. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 13 | _Toc85551937 | 4 | body[207] | 4 | 3 | ② 스타일outlineLvl | Additional Operating Requirements, Retai |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 14 | _Toc85551938 | 4 | body[337] | 4 | 3 | ② 스타일outlineLvl | Additional Operating Requirements, Whole |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 15 | _Toc85551939 | 3 | body[342] | 3 | 2 | ② 스타일outlineLvl | Measuring Elements. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 16 | _Toc85551940 | 4 | body[344] | (제목 아님) | — | — | Air/Vapor Elimination. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 17 | _Toc85551941 | 4 | body[352] | (제목 아님) | — | — | Provision for Sealing. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 18 | _Toc85551942 | 4 | body[361] | (제목 아님) | — | — | Directional Flow Valves. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 19 | _Toc85551943 | 4 | body[364] | 4 | 3 | ② 스타일outlineLvl | Stop Mechanism. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 20 | _Toc85551944 | 4 | body[380] | (제목 아님) | — | — | Zero-Set-Back Interlock for Retail Devic |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 21 | _Toc85551945 | 4 | body[385] | (제목 아님) | — | — | Temperature Determination – Wholesale De |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 22 | _Toc85551946 | 4 | body[391] | 4 | 3 | ② 스타일outlineLvl | Wholesale Devices Equipped with Automati |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 23 | _Toc85551947 | 4 | body[404] | (제목 아님) | — | — | Exhaustion of Supply, Lubricant Devices  |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 24 | _Toc85551948 | 3 | body[409] | 3 | 2 | ② 스타일outlineLvl | Discharge Lines and Valves. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 25 | _Toc85551949 | 4 | body[411] | (제목 아님) | — | — | Diversion of Measured Liquid. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 26 | _Toc85551950 | 4 | body[419] | (제목 아님) | — | — | Exceptions. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 27 | _Toc85551951 | 4 | body[421] | (제목 아님) | — | — | Pump-Discharge Unit. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 28 | _Toc85551952 | 4 | body[423] | (제목 아님) | — | — | Gravity-Discharge Unit. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 29 | _Toc85551953 | 4 | body[432] | (제목 아님) | — | — | Discharge Hose, Reinforcement. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 30 | _Toc85551954 | 4 | body[434] | (제목 아님) | — | — | Discharge Valve. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 31 | _Toc85551955 | 4 | body[440] | (제목 아님) | — | — | Anti-drain Means. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 32 | _Toc85551956 | 3 | body[442] | 3 | 2 | ② 스타일outlineLvl | Marking Requirements. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 33 | _Toc85551957 | 4 | body[444] | (제목 아님) | — | — | Limitation on Use. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 34 | _Toc85551958 | 4 | body[452] | (제목 아님) | — | — | Air Pressure. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 35 | _Toc85551959 | 4 | body[454] | 4 | 3 | ② 스타일outlineLvl | Wholesale Devices. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 36 | _Toc85551960 | 4 | body[460] | 4 | 3 | ② 스타일outlineLvl | Retail Devices. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 37 | _Toc85551961 | 3 | body[475] | (제목 아님) | — | — | Totalizers for Retail Dispensers. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 38 | _Toc85551962 | 2 | body[478] | 2 | 1 | ② 스타일outlineLvl | Notes |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 39 | _Toc85551963 | 3 | body[480] | 3 | 2 | ② 스타일outlineLvl | Test Liquid. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 40 | _Toc85551964 | 4 | body[482] | (제목 아님) | — | — | Type of Liquid. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 41 | _Toc85551965 | 4 | body[484] | (제목 아님) | — | — | Labeling. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 42 | _Toc85551966 | 3 | body[486] | (제목 아님) | — | — | Volume Change. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 43 | _Toc85551967 | 3 | body[488] | 3 | 2 | ② 스타일outlineLvl | Test Drafts. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 44 | _Toc85551968 | 4 | body[490] | (제목 아님) | — | — | Retail Piston-Type and Visible-Type Devi |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 45 | _Toc85551969 | 4 | body[492] | (제목 아님) | — | — | Slow-flow Meters. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 46 | _Toc85551970 | 4 | body[494] | (제목 아님) | — | — | Lubricant Devices. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 47 | _Toc85551971 | 4 | body[496] | (제목 아님) | — | — | Other Retail Devices. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 48 | _Toc85551972 | 4 | body[504] | (제목 아님) | — | — | Wholesale Devices. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 49 | _Toc85551973 | 3 | body[506] | 3 | 2 | ② 스타일outlineLvl | Testing Procedures. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 50 | _Toc85551974 | 4 | body[507] | (제목 아님) | — | — | Normal Tests. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 51 | _Toc85551975 | 4 | body[519] | (제목 아님) | — | — | Special Tests. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 52 | _Toc85551976 | 4 | body[542] | 4 | 3 | ② 스타일outlineLvl | Money-Value Computation Tests. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 53 | _Toc85551977 | 4 | body[550] | 4 | 3 | ② 스타일outlineLvl | Pour and Drain Times. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 54 | _Toc85551978 | 4 | body[554] | (제목 아님) | — | — | Verification of Linearization Factors |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 55 | _Toc85551979 | 4 | body[556] | (제목 아님) | — | — | Repeatability Tests |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 56 | _Toc85551980 | 3 | body[558] | (제목 아님) | — | — | Temperature Correction on Wholesale Devi |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 57 | _Toc85551981 | 2 | body[561] | 2 | 1 | ② 스타일outlineLvl | Tolerances |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 58 | _Toc85551982 | 3 | body[563] | (제목 아님) | — | — | Application to Underregistration and to  |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 59 | _Toc85551983 | 3 | body[565] | (제목 아님) | — | — | Tolerance Values. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 60 | _Toc85551984 | 3 | body[568] | (제목 아님) | — | — | Repeatability. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 61 | _Toc85551985 | 3 | body[571] | (제목 아님) | — | — | Automatic Temperature-Compensating Syste |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 62 | _Toc85551986 | 2 | body[578] | 2 | 1 | ② 스타일outlineLvl | User Requirements |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 63 | _Toc85551987 | 3 | body[580] | 3 | 2 | ② 스타일outlineLvl | Selection Requirements. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 64 | _Toc85551988 | 4 | body[581] | 4 | 3 | ② 스타일outlineLvl | Discharge Hose. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 65 | _Toc85551989 | 3 | body[595] | 3 | 2 | ② 스타일outlineLvl | Installation Requirements. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 66 | _Toc85551990 | 4 | body[597] | (제목 아님) | — | — | Manufacturer’s Instructions. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 67 | _Toc85551991 | 4 | body[600] | (제목 아님) | — | — | Discharge Rate. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 68 | _Toc85551992 | 4 | body[601] | (제목 아님) | — | — | Suction Head. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 69 | _Toc85551993 | 4 | body[602] | (제목 아님) | — | — | Diversion of Liquid Flow. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 70 | _Toc85551994 | 4 | body[604] | 4 | 3 | ② 스타일outlineLvl | Product Storage Identification. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 71 | _Toc85551995 | 3 | body[610] | 3 | 2 | ② 스타일outlineLvl | Use of Device. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 72 | _Toc85551996 | 4 | body[612] | (제목 아님) | — | — | Return of Indicating and Recording Eleme |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 73 | _Toc85551997 | 4 | body[616] | 4 | 3 | ② 스타일outlineLvl | Unit Price and Product Identity. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 74 | _Toc85551998 | 4 | body[630] | (제목 아님) | — | — | Computing Device. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 75 | _Toc85551999 | 4 | body[654] | (제목 아님) | — | — | Printed Ticket |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 76 | _Toc85552000 | 4 | body[657] | (제목 아님) | — | — | Steps after Dispensing. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 77 | _Toc85552001 | 4 | body[662] | (제목 아님) | — | — | Temperature Compensation, Wholesale. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 78 | _Toc85552002 | 3 | body[689] | 3 | 2 | ② 스타일outlineLvl | Maintenance Requirements. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 79 | _Toc85552003 | 4 | body[690] | (제목 아님) | — | — | Use of Adjustments. |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 80 | _Toc85552004 | 4 | body[694] | (제목 아님) | — | — | Security for Retail Motor-Fuel Devices ( |
| 05_external/data/docx-corpus/files/88556f1dbf9bbb826ddad180f8b6aa8a73a85d3618c7a922e5e4618d7d947d88.docx | `\o` 만 | 81 | _Toc85552005 | 2 | body[702] | 2 | 1 | ② 스타일outlineLvl | Liquid-Measuring Device Code Index |
| 05_external/data/au_gov/dgs_annual_2024-25.docx | `\o` 만 | 1 | _Toc210718598 | 2 | body[25] | 2 | 1 | ② 스타일outlineLvl | Responsible body’s declaration |
| 05_external/data/au_gov/dgs_annual_2024-25.docx | `\o` 만 | 2 | _Toc210718600 | 1 | body[70] | 1 | 0 | ② 스타일outlineLvl | Section 1: Year in review |
| 05_external/data/au_gov/dgs_annual_2024-25.docx | `\o` 만 | 3 | _Toc210718601 | 2 | body[87] | 2 | 1 | ② 스타일outlineLvl | Secretary’s foreword |
| 05_external/data/au_gov/dgs_annual_2024-25.docx | `\o` 만 | 4 | _Toc210718602 | 2 | body[122] | 2 | 1 | ② 스타일outlineLvl | About us |
| 05_external/data/au_gov/dgs_annual_2024-25.docx | `\o` 만 | 5 | _Toc210718635 | 2 | body[290] | 2 | 1 | ② 스타일outlineLvl | Financial summary |
| 05_external/data/au_gov/dgs_annual_2024-25.docx | `\o` 만 | 6 | _Toc210718637 | 1 | body[299] | 1 | 0 | ② 스타일outlineLvl | Section 2: Our performance |
| 05_external/data/au_gov/dgs_annual_2024-25.docx | `\o` 만 | 7 | _Toc210718638 | 2 | body[316] | 2 | 1 | ② 스타일outlineLvl | Progress towards achieving departmental  |
| 05_external/data/au_gov/dgs_annual_2024-25.docx | `\o` 만 | 8 | _Toc210718651 | 2 | body[508] | 2 | 1 | ② 스타일outlineLvl | Performance against output performance m |
| 05_external/data/au_gov/dgs_annual_2024-25.docx | `\o` 만 | 9 | _Toc210718659 | 1 | body[579] | 1 | 0 | ② 스타일outlineLvl | Section 3: Financial statements |
| 05_external/data/au_gov/dgs_annual_2024-25.docx | `\o` 만 | 10 | _Toc210718660 | 2 | body[654] | 2 | 1 | ② 스타일outlineLvl | Accountable Officer’s and Chief Financia |
| 05_external/data/au_gov/dgs_annual_2024-25.docx | `\o` 만 | 11 | _Toc210718661 | 2 | body[674] | 2 | 1 | ② 스타일outlineLvl | Independent auditor’s report |
| 05_external/data/au_gov/dgs_annual_2024-25.docx | `\o` 만 | 12 | _Toc210718662 | 2 | body[682] | 2 | 1 | ② 스타일outlineLvl | Comprehensive operating statement |
| 05_external/data/au_gov/dgs_annual_2024-25.docx | `\o` 만 | 13 | _Toc210718663 | 2 | body[690] | 2 | 1 | ② 스타일outlineLvl | Balance sheet |
| 05_external/data/au_gov/dgs_annual_2024-25.docx | `\o` 만 | 14 | _Toc210718664 | 2 | body[695] | 2 | 1 | ② 스타일outlineLvl | Cash flow statement |
| 05_external/data/au_gov/dgs_annual_2024-25.docx | `\o` 만 | 15 | _Toc210718665 | 2 | body[703] | 2 | 1 | ② 스타일outlineLvl | Statement of changes in equity |
| 05_external/data/au_gov/dgs_annual_2024-25.docx | `\o` 만 | 16 | _Toc210718734 | 1 | body[1526] | 1 | 0 | ② 스타일outlineLvl | Section 4: Other disclosures |
| 05_external/data/au_gov/dgs_annual_2024-25.docx | `\o` 만 | 17 | _Toc210718735 | 2 | body[1527] | (제목 아님) | — | — | Other financial information |
| 05_external/data/au_gov/dgs_annual_2024-25.docx | `\o` 만 | 18 | _Toc210718771 | 2 | body[1690] | 2 | 1 | ② 스타일outlineLvl | Procurement |
| 05_external/data/au_gov/dgs_annual_2024-25.docx | `\o` 만 | 19 | _Toc210718776 | 2 | body[1727] | 2 | 1 | ② 스타일outlineLvl | Environmental performance |
| 05_external/data/au_gov/dgs_annual_2024-25.docx | `\o` 만 | 20 | _Toc210718790 | 2 | body[1862] | 2 | 1 | ② 스타일outlineLvl | Statutory compliance |
| 05_external/data/au_gov/dgs_annual_2024-25.docx | `\o` 만 | 21 | _Toc210718800 | 1 | body[1945] | 1 | 0 | ② 스타일outlineLvl | Section 5: Appendices |
| 05_external/data/au_gov/dgs_annual_2024-25.docx | `\o` 만 | 22 | _Toc210718801 | 2 | body[1960] | 2 | 1 | ② 스타일outlineLvl | Appendix 1: Budget portfolio outcomes |
| 05_external/data/au_gov/dgs_annual_2024-25.docx | `\o` 만 | 23 | _Toc210718807 | 2 | body[2058] | 2 | 1 | ② 스타일outlineLvl | Appendix 2: Workforce data |
| 05_external/data/au_gov/dgs_annual_2024-25.docx | `\o` 만 | 24 | _Toc210718825 | 2 | body[2158] | 2 | 1 | ② 스타일outlineLvl | Appendix 3: Other information available  |
| 05_external/data/au_gov/dgs_annual_2024-25.docx | `\o` 만 | 25 | _Toc210718826 | 2 | body[2183] | 2 | 1 | ② 스타일outlineLvl | Appendix 4: Disclosure index |
| 05_external/data/au_gov/dgs_annual_2024-25.docx | `\o` 만 | 26 | _Toc210718827 | 2 | body[2271] | 2 | 1 | ② 스타일outlineLvl | Appendix 5: Abbreviations |
| 05_external/data/au_gov/dgs_annual_2024-25.docx | `\o` 만 | 171 | _Toc210718801 | 2 | body[1960] | 2 | 1 | ② 스타일outlineLvl | Appendix 1: Budget portfolio outcomes |
| 05_external/data/au_gov/dgs_annual_2024-25.docx | `\o` 만 | 177 | _Toc210718807 | 2 | body[2058] | 2 | 1 | ② 스타일outlineLvl | Appendix 2: Workforce data |
| 05_external/data/au_gov/dgs_annual_2024-25.docx | `\o` 만 | 181 | _Toc210718825 | 2 | body[2158] | 2 | 1 | ② 스타일outlineLvl | Appendix 3: Other information available  |
| 05_external/data/au_gov/dgs_annual_2024-25.docx | `\o` 만 | 182 | _Toc210718826 | 2 | body[2183] | 2 | 1 | ② 스타일outlineLvl | Appendix 4: Disclosure index |
| 05_external/data/au_gov/dgs_annual_2024-25.docx | `\o` 만 | 183 | _Toc210718827 | 2 | body[2271] | 2 | 1 | ② 스타일outlineLvl | Appendix 5: Abbreviations |

