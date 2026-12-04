# 표 테두리 — 실효 값과 **칸 사이 경계의 충돌 해소**

## 근거

| 무엇 | 어디 |
|---|---|
| `w:tcBorders` 와 충돌 해소 | **ISO/IEC 29500-1 §17.4.66** `tcBorders` |
| Office 구현 노트 (가중치·순서·색) | **MS-OI29500 2.1.169** |
| 조건부 서식의 종류 우선 | ECMA-376 — `w:tblStylePr` 의 적용 순서 |
| 글자 폭 | UAX #11 EAW (D-32) |

이 문서가 생기기 전까지 저장소에는 **층 합성만** 적혀 있었다
(`01_requirements.md` RQ-RD-06). 칸 사이 경계를 맞댄 두 칸이 서로 다르게
선언했을 때 누가 이기는지가 없어서, T1b-0·T1b-1 은 `OR`·`AND` 두 해석을
나란히 재고 "명세에 없다" 고 보고했다. **이 문서가 그 빈자리를 채운다.**

## 1. 칸 하나의 실효 테두리 — 층 합성 (RQ-RD-06, 지금 층을 유지한다)

뒤의 층이 앞의 층을 덮는다.

    ① 표 스타일 전체       w:style/w:tblPr/w:tblBorders  (w:basedOn 사슬)
    ② 표 스타일 조건부     w:tblStylePr — w:tblLook 이 켜 둔 종류만.
                           종류 순서는 ECMA-376 이 정한다 (wholeTable <
                           band1Vert < band2Vert < band1Horz < band2Horz <
                           firstCol < lastCol < firstRow < lastRow <
                           nwCell < neCell < swCell < seCell)
    ③ 표의 직접 지정       w:tbl/w:tblPr/w:tblBorders  (insideH·insideV 포함)
    ④ 칸의 직접 지정       w:tc/w:tcPr/w:tcBorders

`nil` 과 `none` 을 **여기서는** 같게 본다 (RQ-RD-06). 둘의 차이는 §3 의
충돌 해소에서만 뜻을 갖는다.

**이 순서를 바꾸지 않는다** — `sample body[5]` 로 확인된 순서다. 스타일 `a6`
(`Table Grid`)이 여섯 변을 `single` 로 주고 표가 여섯 변을 `none` 으로 덮고
칸 선언이 0개여서 **보이는 선 없음**이 된다.

## 2. `w:tblCellSpacing` 이 0 이 아니면 **충돌이 없다**

칸 사이가 떨어져 있으므로 한 구간을 두 칸이 맞대지 않는다. **칸 테두리와
바깥 테두리를 모두 표시한다.** 충돌 해소를 하지 않는다.

실측: 본문 661표 가운데 `tblCellSpacing ≠ 0` 인 표는 **0개**다. 이 가지는
코퍼스에서 한 번도 발화하지 않았다.

## 3. 충돌 해소 — 맞댄 두 칸의 선언이 다를 때

`A` 를 위(왼) 칸의 그 변, `B` 를 아래(오른) 칸의 맞은편 변이라 한다.

### 3-1. `none` 과 `nil` 을 가른다

| A | B | 결과 |
|---|---|---|
| `none` (또는 선언 없음) | 선 | **B 를 표시** — 맞은편 테두리를 표시한다 |
| **`nil`** | 선 | **테두리 없음** — `nil` 이 이긴다 |
| `none` | `none` | 없음 |
| `nil` | 무엇이든 | 없음 |

`none` 은 "나는 선을 주지 않는다" 이고 `nil` 은 "여기에 선이 없다" 다. 앞의
것은 맞은편에 양보하고 뒤의 것은 맞은편을 지운다.

### 3-2. 둘 다 선이면 **가중치**로 가른다

    가중치 = 굵기(w:sz, 1/8 pt) × 선 번호
    `dotted` · `dashed` 는 가중치 **1** 이다 (굵기와 무관)

선 번호 (MS-OI29500 2.1.169)

| 종류 | 번호 | 종류 | 번호 |
|---|---:|---|---:|
| `single` | 1 | `thinThickSmallGap` | 11 |
| `thick` | 2 | `thickThinSmallGap` | 12 |
| `double` | 3 | `thinThickThinSmallGap` | 13 |
| `dotted` | — (가중치 1) | `thinThickMediumGap` | 14 |
| `dashed` | — (가중치 1) | `thickThinMediumGap` | 15 |
| `dotDash` | 8 | `thinThickThinMediumGap` | 16 |
| `dotDotDash` | 9 | `thinThickLargeGap` | 17 |
| `triple` | 10 | `thickThinLargeGap` | 18 |
| | | `thinThickThinLargeGap` | 19 |
| | | `wave` | 20 |
| | | `doubleWave` | 21 |
| | | `dashSmallGap` | 22 |
| | | `dashDotStroked` | 23 |
| | | `threeDEmboss` | 24 |
| | | `threeDEngrave` | 25 |
| | | `outset` | 26 |
| | | `inset` | 27 |

**번호 4~7 은 적지 않는다.** `dotted`·`dashed` 가 그 구간에 들어가지만 둘은
가중치가 1 로 고정이므로 번호가 쓰이지 않고, 남는 두 자리를 **추측으로 메우지
않는다.** 표에 없는 종류를 만나면 **그 사실을 보고한다** (측정 도구가
`모르는 종류` 로 센다).

### 3-3. 가중치가 같으면 **선 종류 순서**

    single > thick > double > dotted > dashed > dotDash > dotDotDash
           > triple > thinThickSmallGap > … > inset

### 3-4. 종류도 같으면 **색이 어두운 쪽**

    ① R + B + 2G 가 작은 쪽
    ② 같으면 B + 2G 가 작은 쪽
    ③ 같으면 G 가 작은 쪽

`w:color="auto"` 는 검정(`000000`)으로 본다 — Word 의 기본값이다.

### 3-5. 그래도 같으면

두 선언이 **같은 선**이므로 어느 쪽을 골라도 같다. 측정 도구는 뒤의
층(칸)을 쓴다.

## 4. 이 규칙이 닿는 자리

지금은 **측정 도구**만 쓴다 (`05_external/tools/blayer.py`). 제품 코드는
표 전체에 선이 있는가(`AGENTS.md` §4 의 실효 테두리)를 `D1` 에서 보고,
구간 단위 선은 아직 읽지 않는다. 제품 코드에 넣는 것은 별개의 결정이다.
