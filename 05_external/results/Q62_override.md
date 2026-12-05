# Q-62 · `w:startOverride` 와 형제 카운터 (F-51)

## 0. 분모 — 받은 경로 전수

| | 값 |
|---|---:|
| 받은 경로 | 325 |
| 연 경로 | 325 |
| `numbering.xml` 이 있는 경로 | 200 |
| `w:num` 선언 | 2462 |
| `w:lvlOverride` 선언 | 754 |

## 1. ㉠ 선언 — `w:startOverride`

| | 선언 | 경로 |
|---|---:|---:|
| `w:startOverride` | 707 | 32 |
| 그중 `w:lvl` 과 **함께** 있는 것 | 0 | 0 |
| 그중 가리킨 `ilvl` 이 추상 정의에 **없는** 것 | 36 | 1 |

## 2. ㉡·㉢ 쓰임과 잇는 자리

| | 값 | 경로 |
|---|---:|---:|
| ㉡ 쓰인 `startOverride` 선언 | 32 | — |
| 형제 `numId` 가 있는 `startOverride` 선언 | 366 | — |
| **㉢ 잇는 자리** | **15** | **5** |

### ㉢ 전수

| 경로 | 재시작 자리 | A | 수준 | 값 | 라벨(앞) | 뒤 자리 | B | 라벨(뒤) |
|---|---|---|---:|---:|---|---|---|---|
| `05_external/data/docx-corpus/files/385891e38537e960441e499f465a27131a867cb7cbad5c00c7fc79714bb621dd.docx` | `body[90]` | 43 | 0 | 1 | `1.` | `body[92]` | 26 | `3.` |
| `05_external/data/docx-corpus/files/385891e38537e960441e499f465a27131a867cb7cbad5c00c7fc79714bb621dd.docx` | `body[95]` | 42 | 0 | 1 | `1.` | `body[96]` | 26 | `4.` |
| `05_external/data/docx-corpus/files/b718caa5122a1b4dbe4fa4f43f098c71e4255bb90a9f701be9d52c2662170bf1.docx` | `body[104]` | 14 | 0 | 1 | `1)` | `body[136]` | 4 | `3)` |
| `05_external/data/docx-corpus/files/b718caa5122a1b4dbe4fa4f43f098c71e4255bb90a9f701be9d52c2662170bf1.docx` | `body[148]` | 15 | 0 | 1 | `1)` | `body[154]` | 4 | `4)` |
| `05_external/data/docx-corpus/files/b718caa5122a1b4dbe4fa4f43f098c71e4255bb90a9f701be9d52c2662170bf1.docx` | `body[182]` | 16 | 0 | 1 | `1)` | `body[194]` | 4 | `5)` |
| `05_external/data/docx-corpus/files/b718caa5122a1b4dbe4fa4f43f098c71e4255bb90a9f701be9d52c2662170bf1.docx` | `body[224]` | 17 | 0 | 1 | `1)` | `body[241]` | 4 | `8)` |
| `05_external/data/docx-corpus/files/b718caa5122a1b4dbe4fa4f43f098c71e4255bb90a9f701be9d52c2662170bf1.docx` | `body[257]` | 19 | 0 | 1 | `(1)` | `body[285]` | 18 | `(7)` |
| `05_external/data/docx-corpus/files/b718caa5122a1b4dbe4fa4f43f098c71e4255bb90a9f701be9d52c2662170bf1.docx` | `body[353]` | 22 | 0 | 1 | `1)` | `body[360]` | 4 | `9)` |
| `05_external/data/docx-corpus/files/b718caa5122a1b4dbe4fa4f43f098c71e4255bb90a9f701be9d52c2662170bf1.docx` | `body[363]` | 33 | 0 | 1 | `(1)` | `body[442]` | 18 | `(9)` |
| `05_external/data/docx-corpus/files/b718caa5122a1b4dbe4fa4f43f098c71e4255bb90a9f701be9d52c2662170bf1.docx` | `body[493]` | 31 | 0 | 1 | `1)` | `body[508]` | 4 | `10)` |
| `05_external/data/docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef.docx` | `body[312]` | 18 | 0 | 1 | `1.` | `body[313]` | 13 | `5.` |
| `05_external/data/docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef.docx` | `body[389]` | 16 | 0 | 1 | `1.` | `body[415]` | 13 | `9.` |
| `05_external/data/docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef.docx` | `body[414]` | 21 | 0 | 1 | `1.` | `body[415]` | 13 | `9.` |
| `05_external/data/docx-corpus/files/f6e3d1e4a6f8c67bb73a9f05a1d50fc6b3f7584925dc2efd7251a13bf3ae51b8.docx` | `body[147]` | 18 | 3 | 1 | `(a)` | `body[148]` | 15 | `(d)` |
| `05_external/data/pandoc/repo/test/docx/lists_restart_8367.docx` | `body[7]` | 2 | 0 | 1 | `1.` | `body[8]` | 1 | `4.` |

## 3. §6.6 세 갈래 — 라벨 글자

표지 치환은 `q58_numshape.measure` 를 그대로 쓴다.

`startOverride` 선언이 있는 경로 — 분모 719라벨 · 32경로
| 출력 횟수 | 라벨 | 경로 |
|---|---:|---:|
| 0번(손실) | 235 | 3 |
| 1번(정상) | 484 | 22 |
| 2번 이상(중복) | 0 | 0 |

㉢ 잇는 자리가 있는 경로 — 분모 287라벨 · 5경로
| 출력 횟수 | 라벨 | 경로 |
|---|---:|---:|
| 0번(손실) | 0 | 0 |
| 1번(정상) | 287 | 5 |
| 2번 이상(중복) | 0 | 0 |

## 4. §6.6 세 갈래 — 문단 글자 (㉢ 경로)

같은 글자를 가진 문단을 **묶어** 센다. 분모는 묶음이다. 중화 전·후를 **나란히** 찍는다 — 머리말의 M-1·M-2·M-3.

| 출력 횟수 | 글자 묶음 (중화 전) | 경로 | 글자 묶음 (M-1·2·3 중화) | 경로 |
|---|---:|---:|---:|---:|
| 0번(손실) | 354 | 4 | 37 | 4 |
| 1번(정상) | 1018 | 5 | 1333 | 5 |
| 2번 이상(중복) | 188 | 5 | 189 | 5 |
| **분모** | **1560** | **5** | **1559** | **5** |

0번 칸에 든 `0 < 출력 < 문단`(묶음 안에 못 나간 것이 있다) — 중화 전 4 · 중화 후 4

## 5. ㉢ 경로마다의 문단 글자 (M-1·2·3 중화)

| 경로 | 0번 | 1번 | 2번 이상 | 분모 |
|---|---:|---:|---:|---:|
| `385891e38537e960441e499f465a27131a867cb7cbad5c00c7fc79714bb621dd.docx` | 5 | 155 | 38 | 198 |
| `b718caa5122a1b4dbe4fa4f43f098c71e4255bb90a9f701be9d52c2662170bf1.docx` | 14 | 316 | 55 | 385 |
| `e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef.docx` | 3 | 619 | 63 | 685 |
| `f6e3d1e4a6f8c67bb73a9f05a1d50fc6b3f7584925dc2efd7251a13bf3ae51b8.docx` | 15 | 237 | 32 | 284 |
| `lists_restart_8367.docx` | 0 | 6 | 1 | 7 |
