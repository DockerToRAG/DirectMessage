# 측정 도구 동결 — `tools-v1`

`05_external/REPORT.md` 와 `05_external/DEFECTS.md` 의 **모든 수치는 아래
해시의 도구로 낸 것이다.**

## 왜 동결하는가

**채점기를 결과를 본 뒤에 네 번 고쳤다.** 수정마다 사유는 타당했지만
(`DEFECTS.md` §5-2), 네 번째 수정 하나로 같은 입력의 값이 25.0% → 105.5%
로 바뀌었다. 결과를 보고 채점기를 고치는 일을 계속하면 **어느 수치도 믿을
수 없다.**

그래서 이 시점에서 고정한다. 이후 도구를 고치면

1. 사유를 이 파일에 **추가로** 적는다 (지우지 않는다)
2. 해시를 갱신하고 **영향받는 수치를 다시 낸다**
3. 보고서에 "`tools-v1` 의 값" 과 "고친 뒤의 값" 을 **나란히** 둔다

## 해시 (sha256)

기준 시각: 2026-11-18

| 파일 | 줄 | sha256 |
|---|---:|---|
| `determinism.py` | 56 | `1ade0976ffa6beb1d5f69ae7ffdda3098ac23fd9b484b8e752dbdfcaf54e4542` |
| `fetch_corpus.py` | 100 | `7e66a6cf16268bfa89176584b1eaaa22978b762abc03db9aa4a269c2f495944b` |
| `first_signal.py` | 81 | `e7d36fd715381f35ed98587937d7eafd029ac82b40986ed7cdf9325a9840d247` |
| `footnote_shift.py` | 102 | `153946fc710a7fc37803a783c1b228360822b3eda18bd7da986e95e7e28309b1` |
| `i8.py` | 115 | `3c284dba032afe0e14fab66887c44f8323bbb8a14550f454c1d1302c10d59c98` |
| `lost_images.py` | 99 | `f59434e32f749573c70082968a7361ed465cf759ff209140346d827ea5fa97ea` |
| `probe_one.py` | 171 | `2045cd42af16c81cbce3d7a8f98c7ce81dccca82f5f00b1bee1b4e35ecfc8e7d` |
| `run_harness.py` | 88 | `efb9f2dec65c98173e55a4e371129f6cddcb5c20dce25d271a3d2f51d8c60ea5` |
| `run_invariants.py` | 87 | `609ebe1079a122d0e2db0c2ef487dcfaeadfa2c439ee2308678b88871d1245d6` |
| `run_order.py` | 76 | `eae8916295396b2c6baacec67f6c8c8b375d0881acc2342e4c59ffa22057af88` |
| `run_probe.py` | 79 | `e47d932f93eed2b4ca7851babe854c66b671a89e7029b3ec7e509e2dbd194039` |
| `sample_corpus.py` | 78 | `81283956fe9a37aff06e08f97eca1cf62bde05bf336b1a435c441581ed2376f8` |
| `score_b.py` | 233 | `675e0108e36726bcdcf41bdbc605f0fd40049f9f2f2e43b6195f765019181b46` |
| `score_coarse.py` | 108 | `f70fcf1a206e2062e5fb363150dcb7ed9e9c8d32bd7a5367db25d7ab451a1bb9` |
| `summarize_c.py` | 103 | `f96562e6c75d7c5dd2ec53a48171549b6b1a055c0a6add7c22a4f0d8633afe73` |
| `table_census.py` | 80 | `c97b22bb038992da4b2b4a8da5a2f35bc51692c33e97678e776ab2f5dcec71f8` |
| `toc_promote.py` | 100 | `90f02859fb7ce6fc864a6f30daac0c7b6e4f001970c8ed644092d67cd748d18e` |
| `triage.py` | 74 | `3bbb972fa66202535a64b4c444112d8e977a26ccc79bb5517dad69e3b4d6fc39` |
| `why_lost.py` | 71 | `bbf4722e7d5cdaeab5dab64fc2c105b0ab90d1ad8bc16d8b516ad781e41908b6` |

## 수치가 의존하는 외부 상태

| | 값 |
|---|---|
| 표본 씨앗 (`sample_corpus.py:SEED`) | `20261118` |
| docx-corpus 메타데이터 | `train-00000-of-00001.parquet` · 63,572,941 바이트 · 736,706 행 |
| pandoc 저장소 | `jgm/pandoc` `main` (shallow · sparse `test/docx`) |
| BizDocBench | `DocSlicer/BizDocBench` `main` |
| 설치된 pandoc | 2.12 (pandoc-types 1.22) |
| python | 3.13.5 |
| 변환기 커밋 | `f834e27` (`rewrite-styled`) — 이 과제에서 **고치지 않았다** |

## 분모 규약

도구가 받은 **파일 수**와 **측정한 문서 수**를 구별한다.

| 집합 | 파일 | 측정 가능 | 빠진 이유 |
|---|---:|---:|---|
| A (pandoc `test/docx`) | 93 | **92** | `alternate_document_path.docx` 변환 실패 (D-11) |
| A 중 정답지가 있는 것 | 79 | 77 | `.native` 짝이 있고 gfm 변환이 된 것. **하네스 점수의 분모** |
| B (BizDocBench DOCX) | 9 | **7** | HTTP 403 · 404 |
| C (docx-corpus 표본) | 205 요청 → 디스크 203 | **200** | 받기 실패 5 · 받은 것 중 잘린 파일 3 |

**`203` 이 보이면 그것은 디스크 파일 수다.** 측정값의 분모는 `200` 이다.
`79` 가 보이면 정답지가 있는 부분집합이고, 강건성 측정의 분모는 `92` 다.

도구는 `파일 N개 · 잰 것 M개 · 재지 못한 것 K개` 를 함께 찍는다
(`first_signal.py` · `run_invariants.py` · `run_order.py`). 그렇지 않은
도구의 출력은 이 표로 환산해 읽는다.

---

## 추가 기록 (동결 이후)

**규약대로 지우지 않고 더한다.**

### 2026-11-18 · `decide.py` 추가

| 파일 | 줄 | sha256 |
|---|---:|---|
| `decide.py` | 165 | `06085fe9b3fadbcc83f83ee181030fc1bf181ab96c95912fcb784f478cb14cb1` |

**왜 더했나**: `DEFECTS.md` §7 의 결정 항목 네 개가 `[미실행]` 로 남아 있어
**결정할 수 없는 상태**였다. 이 도구는 D-9 · D-10 · D-2 · D-12 의 근거만
센다 — 조건식을 복제하지 않고 `dla/tables.py` · `dla/headings.py` 의 공개
함수를 바깥에서 다시 평가한다.

**기존 수치에 영향 없음.** 이 도구는 새 측정만 낸다. `tools-v1` 의 값은
하나도 바뀌지 않았다.

### 2026-11-18 · `first_signal.py` 분모 분리

`tools-v1` 해시에 **이미 반영돼 있다** (동결 전 수정). 기록만 남긴다.

| 수치 | 앞선 판 | 고친 뒤 | 사유 |
|---|---|---|---|
| A | 28 / **79** | **38 / 92** | `79` 는 정답지를 만든 부분집합이고 이 측정에 정답지는 필요 없다 |
| C | 31 / **203** | **31 / 200** | `203` 은 디스크 파일 수. 받기가 잘린 3 개를 뺀다 |

도구가 이제 `파일 N개 · 잰 것 M개 · 재지 못한 것 K개` 를 함께 찍는다.

### 2026-11-19 · 변환기가 바뀌었다 — 수치를 다시 냈다

`tools-v1` 의 수치는 변환기 `f834e27` 의 것이다. D-27 · D-28 · D-30 으로
행동이 바뀌었으므로 **같은 도구로 같은 300문서를 다시 돌렸다.**

| | `f834e27` | `2c3bf24` (D-27·D-28) |
|---|---|---|
| 표 `data` | 355 | **408** |
| 표 `abstract` | 41 | **0** |
| 표 `degenerate_row` | 167 | 154 |
| I6 위반 문서 | 25 | **14** |
| I1′ · I2 · I4 위반 문서 | 21 · 20 · 20 | 21 · 20 · 20 |
| 탐침 — 성공 · I8 · roundtrip · σ · media | 299 · 17 · 64 · 2 · 1 | **전부 동일** |

**보고서에 두 값을 나란히 적었다** (`DEFECTS.md` §고친 뒤 재측정).
`REPORT.md` 의 수치는 `f834e27` 기준임을 그 문서 머리에 적어 둔다.

### 2026-11-19 · 도구 둘 추가 · 둘 은퇴

| 파일 | 줄 | sha256 |
|---|---:|---|
| `d12_gates.py` | 160 | `ca91c3e36063ad08ab4e987ad2c5d71649e286b467308786cef613b83507e527` |
| `dc_title.py` | 170 | `dcf8e06aed8daf106e346ff26912415fbeda2c52e95b4683be7c188eaf5d049a` |
| `decide.py` | 156 | `a74f335d1791436380ee44afa6c9eed57196b58386fc4a3609ee7f710a0b1a99` |
| `first_signal.py` | 86 | `94ba9e919c7083aece140f734f12d8abbdeaa99854adb244c0aba5fb7a840a68` |

**추가**

- `d12_gates.py` — F-12 반증 관문 7종 시험. 기준은 `D12_CRITERION.md` 에
  **측정 전에** 적었다
- `dc_title.py` — `dc:title` 대체 신호 시험. 기준은
  `DC_TITLE_CRITERION.md` 에 **측정 전에** 적었다

**은퇴** (재는 대상이 코드에서 사라졌다)

- `first_signal.py` — D-30 이 `site.path == first` 를 없앴다. 지금
  돌리면 어디서도 0 이 나온다. 남겨 두는 이유는 **D-30 의 근거가 이
  도구의 출력**이기 때문이다
- `decide.py` 의 D-9 · D-12 갈래 — D-27 이 `filled_rows()` 를, D-30 이
  `첫 문단` 신호를 없앴다. D-10 · D-2 갈래는 그대로 돈다. 없어진 함수를
  부르면 죽으므로 `hasattr` 로 방어했다

**두 도구의 호출을 맞췄다.** `is_candidate` 의 `first` 매개변수가 D-30
으로 사라져 둘이 깨졌다. 수치를 바꾸는 수정이 아니다 — 호출 모양만
맞췄고, 두 도구가 내던 과거 수치는 `DEFECTS.md` 와 두 기준 문서에 있다.

### 2026-11-23 · `abstract_regrade.py` · `abstract_reconcile.py` 추가

| 파일 | 줄 | sha256 |
|---|---:|---|
| `abstract_regrade.py` | 215 | `d6f45e2cd687bc321ab649cab3595955e4bee64d26e191ca862e54071d14e03c` |
| `abstract_reconcile.py` | 120 | `14a58be692b3f98b2734252edcab2cf9e7a71a8881f51e955f2e4072f93abd3b` |

**왜 더했나**: `D-28` 의 근거였던 "41건 중 진짜 요약 박스 0건" 이 **눈으로
가른 값**이었다. 그 기준을 `sample body[5]` 에 적용하면 키-값 표가 되는데,
문서와 함께 들어온 답안은 그것을 `## Abstract` + 본문이라고 적는다. 기준이
답안 있는 유일한 표를 틀리게 가르므로 **0 이 기준의 산물인지** 가렸다.

기준은 `05_external/ABSTRACT_CRITERION.md` 에 **측정 전에** 적었고 결과를
그 문서에 덧붙였다.

`abstract_reconcile.py` 는 `41` 과 `43` 의 차이만 설명한다 — 측정 커밋
`f834e27` 이 D-27 **앞**이어서 `filled == 1` 분기가 표 2개를 먼저
집어갔기 때문이다. **D-28 의 `41 · 20문서 · 0/15/26` 이 한 자리도
틀리지 않고 재현된다.**

**기존 수치에 영향 없음.** `tools-v1` 의 값은 하나도 바뀌지 않았다.
삭제된 세 함수(`_paragraphs` · `_one_cell_outweighs_rest` ·
`_holds_a_section` · `filled_rows`)는 `91db7a2^` 과 `f834e27` 에서 그대로
옮겨 적었고, 살아 있는 함수는 `dla/tables.py` 에서 불러 썼다.

### 2026-11-23 · `page_census.py` 추가

| 파일 | 줄 | sha256 |
|---|---:|---|
| `page_census.py` | 290 | `22595d6c3e47cc92b4d006e1f1b775b3779b6bf9c3ae27e36528db0d2312989d` |

**왜 더했나**: 쪽 번호 `[Page_n]` 작업의 0 단계 측정이다. 세려는 것의
일부(`w:lastRenderedPageBreak` · `sectPr` 의 자리)를 지금 `parse.py` 가
버리므로 **원문 OOXML 을 직접** 읽는다. 결과는
`05_external/PAGE_CENSUS.md`, 기준은 `05_external/PAGE_CRITERION.md`.

**기존 수치에 영향 없음.** 새 측정만 낸다.

### 2026-11-23 · `page_census.py` **정정** · `convert_hashes.py` 추가

| 파일 | 줄 | sha256 |
|---|---:|---|
| `page_census.py` (2판) | 374 | `19a29caa74293cbbec0af7f0d3006d2827ff337c3437451f6af793e2ad21709b` |
| `convert_hashes.py` | 58 | `1992f9c1fb0c331e25291cbd69fae4a423e5c02d74e72b459782276de5a3140e` |

**`page_census.py` 를 왜 고쳤나**: 첫 판의 §2 가 분포를
`sorted(off)[:14]` 로 잘라 **양수 꼬리를 숨겼다.** 가장 음수인 14 칸만
보여서 "어긋남이 거의 전부 음수(캐시가 모자람)" 로 읽혔는데, 실제로는
**양수 24 문서(18.2퍼센트)** 가 있고 최대가 **`+657`** 이다 — 2 쪽 문서에
캐시 658 개다. 절단을 없애고 방향 집계 · 양쪽 극단 · 양수 전체 목록을
내게 했다. **§5(한 block 이 걸친 쪽 수)를 새로 더했다** — 쪽 번호를
범위로 두는 설계의 근거다.

첫 판의 수치 중 **§1 · §3 · §4 는 바뀌지 않았다.** §2 만 다시 읽어야
한다. `PAGE_CENSUS.md` 와 `PAGE_CRITERION.md` 에 정정을 적었다.

**`convert_hashes.py` 를 왜 더했나**: 2 단계가 "출력이 바뀌지 않는다" 를
주장하는데 우리 코퍼스는 캐시가 2 개뿐이라 표본이 너무 작다. 외부
314 문서는 2,522 개를 들고 있고 위험한 자리가 거기 있다. 출력을 저장하지
않고 **해시만** 떠서 변경 전/후를 견준다 (`determinism.py` 규약).

**기존 수치에 영향 없음** — `tools-v1` 의 값은 바뀌지 않았다.

### 2026-11-23 · `page_offsets.py` 추가

| 파일 | 줄 | sha256 |
|---|---:|---|
| `page_offsets.py` | 194 | `2952ffef47f38252f21f953d190d1266cecff36349421d4988376e5778f2e036` |

**왜 더했나**: `04_check/roundtrip.py` 는 `page_marks` 의 **개수**와
불변식만 본다. **값**을 지키는 것은 동결 스냅샷뿐이고 `00_test` 전체의
캐시가 **2 개**다 — offset 을 한 칸 밀어 두는 변이를 코퍼스로는 잡을 수
없다. 3 단계가 offset 으로 쪽을 자르기 시작하면 그 표본으로 부족하다.

이 도구는 XML 에서 `(text, marks)` 를 **독립으로 다시 계산**한다.
`parse.py` 를 부르지 않고 `ir0.Paragraph.text` 의 담김 규칙을 옮겨 적었다
— 기댓값을 제품 코드에서 유도하지 않는다는 규약(AGENTS.md §6.5)이
검사기에도 적용된다.

    315 문서 · 캐시 2,524 개 · 어긋난 문서 **0 개**

**변이 실험으로 검증했다** (제품 파일을 고치지 않고 `parse._inlines` 를
메모리에서만 감쌌다).

| 변이 | 결과 |
|---|---|
| 변이 없음 | 통과 |
| `offset +1` | **잡는다** (5 문서) |
| `offset` 전부 버림 | **잡는다** (5 문서) |
| 문단의 첫 개만 남김 | **잡는다** (2 문서) |
| 순서 뒤집기 | **잡는다** (2 문서) |

마지막 둘은 처음에 안 잡혔다 — 표본에 **문단 하나에 캐시가 둘 이상인
문서**가 없었기 때문이다. 그런 문서를 넣고 다시 재서 확인했다.

**기존 수치에 영향 없음** — `tools-v1` 의 값은 바뀌지 않았다.

### 2026-11-23 · `page_verdict.py` 추가

| 파일 | 줄 | sha256 |
|---|---:|---|
| `page_verdict.py` | 195 | `21d765376f6e83a0ce8f00ef6d8814739ce4d9e8fc42c01ede64dcd5274145c1` |

**왜 더했나**: 계획 §커밋 4 가 요구한 보고다 — provenance 분포 · CE 와 τ 의
분포 · V 에서의 판정 · 2 차 지표 · 쪽 수 불일치 · 번호 건너뜀 · `A` 등급
민감도. 제품 코드를 바꾸지 않고 `pipeline.run` 과 `pages.refine` 을 부른다.

**결과가 추정기에 불리하다.** 캐시 있는 113 문서 중 `CE < τ` 가 **3 개**
이고 V(49 문서)에서 **1 개**다. 그래서 `PAGE_CRITERION.md` §6 의 ③("둘이
다르면 캐시를 의심한다")을 **쓰지 않는다.** 자세한 것은 그 문서의 "결과"
절에 적었다.

**V 가 66 → 49 로 줄었다** — 정의 차이다. 66 은 원문 캐시 **개수**로,
49 는 `P₀` 의 **머리 경계** 수로 센 것이다. 문단·표 중간의 캐시(2,522 중
1,033)는 block 경계가 아니다.

**기존 수치에 영향 없음** — `tools-v1` 의 값은 바뀌지 않았다.
