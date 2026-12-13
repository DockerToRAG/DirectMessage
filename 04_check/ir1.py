# -*- coding: utf-8 -*-
"""IR₁ 동결 — **최종 순서와 묶음 구조가 조용히 바뀌지 않는지 본다.**

`04_check/labels.py` 가 DLA 의 라벨을 지키고, 이 검사는 **Materialize 를
거친 뒤의 트리**를 지킨다. 층이 다르고 바뀌는 이유도 다르다.

```
labels.py   case | path | tag | detail | attrs        DLA 산출물
ir1.py      case | 깊이 | 종류 | path | attrs          **순서와 구조**
```

## 담는 것과 담지 않는 것

**담는다** — 트리 순회 순서, 묶음 깊이, 묶음 종류, 경로, 그리고 Materialize 가
붙인 `attrs`.

**담지 않는다** — `tag`·`detail`·DLA 가 붙인 `attrs`. 그것은 `labels.py` 의
일이다. 여기 넣으면 DLA 가 바뀔 때마다 이 스냅샷이 같이 흔들려 **무엇이
바뀌었는지** 가 흐려진다. `labels.py` 가 `text` 를 뺀 것과 같은 이유다.

글자도 담지 않는다 — 보존은 [I1′](../02_docs/spec/invariants.md#i1)의 일이다.

## 이 검사가 잡는 것

I1′ 은 "기록된 이동만큼만 순서가 달라졌다" 를 본다. 기록을 **함께** 바꾸면
I1′ 은 통과한다. 이 스냅샷은 그때 **결과가 달라졌다는 사실**을 보여 준다.

실측으로 그 자리가 있었다 — 묶음이 캡션을 셀보다 앞으로 끼워 넣던 결함은
글자 수가 같아서 개수 비교로 보이지 않았다. 순서를 전문으로 들고 있으면
`git diff` 가 한 줄씩 보여 준다.

## 합성 증인 — 목록 깊이 (D-142)

스냅샷은 `00_test` 에 있는 꼴만 지키고 묶음의 `level` 은 담지 않는다.
거기 있는 목록에서 `ilvl` 그대로 중첩한 트리와 깊이로 중첩한 트리의 모양이
같으면, 중첩 규칙이 바뀌어도 스냅샷은 초록이다. 그래서 `ilvl` 열과 기대
깊이 열을 **글자로 적은** 증인을 함께 둔다 — 제품 코드에서 유도하지
않는다 (AGENTS §6.5). 깊이는 그 항목을 담은 `list` 묶음의 수에서 1 을 뺀
값이다.

## 합성 증인 — 배치 표 해체는 M 이 한다 (D-145)

풀리는 표(D-91 로 풀리는 퇴화 표 · 격자 · 키-값 표)는 IR₁ 에서 **표가
아니다** — 표 묶음을 만들지 않고 칸의 내용을 바깥 열에 펼친다. 그래서 그
안의 제목이 **문서 절**을 열고, 그 절은 표 뒤의 본문까지 담는다. 표로 남는
표는 그대로 표 묶음이고 칸 안의 제목은 **절을 열지 않는 잎**이다 (D-129 —
절은 문서 본문에서만 열린다). 표 노드 자신은 자리 표시 잎으로 남는다 (잎
불변식).

행 묶음(D-18 · D-73)은 바깥 열에 놓인다. **글자 있는 제목을 담은 행은 행
묶음이 되지 않는다** — 본문 제목은 절을 열어야 하는데 행 한 줄 안에서는 열
수 없다. 기댓값은 **글자로 적는다** — 제품 코드에서 유도하지 않는다.

## 합성 증인 — 가장자리 전폭 행 꺼내기도 M 이 한다 (D-146)

데이터 표의 맨 앞 · 맨 뒤 전폭 행(R1 계획의 `r1_cut`)은 IR₁ 에서 **표 밖**
이다. 꺼낸 행의 칸 내용은 표 묶음 앞 · 뒤에 원래 순서대로 놓이고, 표
묶음에는 남는 행만 남는다. 그래서 **문단 하나뿐인 꺼낸 행의 제목**은 바깥
열에서 **본문 절**을 열고, 그 절은 표의 나머지와 표 뒤의 본문까지 담는다.
문단이 여럿인 꺼낸 행은 행 묶음 하나로 남고 그 안의 제목은 절을 열지 않는다
(F-30 의 "칸에 문단이 하나일 때만 제목").

잎 순서(I1′ (c))를 지키려고 **표 노드와 앞 캡션**은 앞 토막을 꺼냈을 때
표 묶음 앞에 놓이고, **버리는 행**(`r1_drop`)은 꺼낸 행과 표 가장자리
사이에 있을 때만 함께 나간다 — 나머지는 지금처럼 표 묶음 안에 남는다.
꺼낸 행이 없는 표(버리는 행만 있는 표)는 그대로다. 기댓값은 **글자로
적는다** — 제품 코드에서 유도하지 않는다.

## 구조 변형 기록 ↔ 트리 (D-141 보류)

Materialize 는 순서를 바꾸지 않는 구조 변형을 `Result.reshapes` 에 적는다 —
**무엇을**(표 경로 · 행) · **어떻게**(종류) · **왜**(까닭). 출력은 그 기록을
읽지 않는다. 이 검사가 ㉠ 스냅샷에 기록을 싣고 ㉡ 트리와 견준다.

    unwrap     표 노드에 **표 묶음이 없다** ⟺ 그 표의 `unwrap` 기록이 있다
    edge_row   표 묶음이 있는 표에서, 그 표 칸의 잎이 **표 묶음 밖**에 있는
    split      행의 집합 = 그 표의 `edge_row` · `split` 기록의 행 집합.
               기록된 행의 잎이 표 묶음 안에 있으면 안 된다
    조각       표 묶음의 수 = `split` 기록의 수 + 1. 나뉜 표의 조각은 담는
               행을 밝히고(`rows`), 조각의 행은 겹치지 않고 차례이며 기록된
               행이 아니다. 칸 잎은 자기 행을 밝힌 조각 안에 있다. 나누지
               않은 표 묶음은 행을 밝히지 않는다
    box_group  상자 묶음(머리 = 닻 문단 경로)의 수 = 그 닻의 `box_group`
               기록의 수 = 1 (D-138). 상자 사실(`box` — IR₀ 의 닻 · 상자
               번호)이 있는 잎은 그 닻 · 번호의 상자 안에 있고, 상자 밖에
               있다면 대상과 짝지은 캡션이다 (㉠). 닻과 다른 컨테이너로 옮겨진
               잎(M4 의 중첩 표)은 상자 사실이 없는 것으로 본다 (㉡)

어긋나면 빨간불이다 — 기록 없이 변형된 표(표 묶음이 없는 표 노드 · 표 묶음
밖의 행)와, 기록이 있는데 트리가 변형하지 않은 표를 함께 잡는다. 파트(머리말
· 꼬리말 · 각주)는 내보내지 않고 묶지도 않으므로 보지 않는다.

**합성 증인**은 위 두 증인의 태그 열(D-145 · D-146)과 아래 나누기 · 글상자
증인의 태그 열(D-130 · D-138)에 기록을 매겨 기댓값을 **글자로** 적는다 — 푸는
갈래 가운데 둘(격자 · 정렬용)과, 꺼낸 행 · 함께 나가는 버리는 행 · 표 묶음에
남는 버리는 행(기록하지 않는다) · 나누는 묶음 둘 · 상자 묶음 셋을 덮는다.
`00_test` 에서 센 기록 수는 이 검사가 종류별로 찍는다.

## 합성 증인 — 글상자 묶기는 M 이 한다 (D-138)

닻 문단 하나에 붙은 상자 블록은 IR₁ 에서 **상자 묶음**(`box_group` · 머리 =
닻 문단) 하나이고 그 아래 **상자**(`box` · 머리 = 첫 member)가 XML 순서로
하나씩이다. 상자 안의 목록은 상자 안에서 묶는다. 캡션 짝짓기가 먼저이므로
상자 안 캡션이 상자 밖의 닻 그림을 가리키면 그림 묶음에 들고 상자를 떠난다
(㉠). 닻과 다른 컨테이너로 옮겨진 잎(M4 의 중첩 표)은 상자 밖이다 (㉡). 칸
안의 닻도 칸 안에서 묶는다. 기댓값은 **글자로 적는다** — 제품 코드에서
유도하지 않는다.

## 합성 증인 — 표 나누기는 M 이 한다 (D-130)

나누는 표(R1 계획의 `r1_split`)는 IR₁ 에서 **표 묶음 여럿**이다. 조각은
담는 행을 밝히고(잎이 없는 행도), 나누는 행은 조각 사이에 꺼낸 행과 같은
꼴로 놓인다 — 절을 여는 제목 하나뿐이면 그 잎(본문 제목 · 뒤의 조각까지
절이 담는다), 그 밖은 행 묶음. 표 노드와 앞 캡션은 첫 조각에 있다. 기댓값은
**글자로 적는다** — 제품 코드에서 유도하지 않는다.

## 병합 원형 (D-136 · Q-98)

M 은 표 묶음에 **병합 원형**을 싣는다 — 표로 내는 행 · 논리 열 수 · 원점 칸
+ 덮는 범위 (`tree.Layout`). 스냅샷은 표 묶음 줄 아래에 원형 요약 한 줄
(`(원형)` — 행 · 열 · 원형 수)과 **자리 둘 이상을 덮는** 원형 한 줄씩
(`(병합)`)을 담는다. 자리 하나를 덮는 원형(병합이 아닌 칸)은 수만 센다.

합성 증인은 표 하나다 — 가로 병합 · 세로 병합 · 사이 전폭 행 · 그림 칸
아래 이어짐 · 꺼내는 가장자리 행. 원형은 **그림 칸 아래와 전폭 행의 모든
열을 덮는다** — 그 자리를 비우거나(D-39) 글자를 한 번만 내는 것(D-141)은
ℓ 이다. 꺼내는 행은 표로 내는 행이 아니다. 기댓값은 **글자로 적는다.**

## 갱신

    PYTHONPATH=03_src python3 04_check/ir1.py --update

**갱신할 때는 어느 규칙이 왜 바뀌었는지 커밋 메시지에 적는다.** 적지 못하면
바꾸지 않는다.

사용법:

    PYTHONPATH=03_src python3 04_check/ir1.py
"""

from __future__ import annotations

import collections
import glob
import os
import re
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import ir0, materialize, parse             # noqa: E402
from word2md.dla import pipeline, refined, tables, walk  # noqa: E402
from word2md.ir1 import tree                            # noqa: E402

FROZEN = os.path.join(ROOT, "04_check", "snapshots", "ir1.order.txt")

# Materialize 가 붙이는 `attrs`. DLA 의 것은 `labels.py` 가 지킨다.
MINE = ("anchor", "origin_number", "origin_seq", "origin_row", "origin_col",
        "ref_to")

# 목록 깊이 증인 (D-142) — `(ilvl 열, 기대 깊이 열)`. **글자로 적는다.**
# 셋째 줄이 기각된 읽기(앞 항목 깊이 + 1 로만 자르기)를 가른다 — 그 읽기는
# 둘째 항목을 첫째의 자식으로 만든다
DEPTH_WITNESS = (
    ((1, 0, 1), (0, 0, 1)),
    ((0, 2, 1), (0, 1, 1)),
    ((1, 1, 0), (0, 0, 0)),
)


# 배치 표 해체 증인 (D-145) — `(경로, 태그, 수준, 부모, 표 표시)`. 문서 순서다.
#
#     body[1]  격자          — 풀린다. 칸 안 제목 `나` 가 문서 절을 연다
#     body[3]  퇴화 · unwrap — 풀린다. 제목을 담은 0행은 행 묶음이 아니고
#                              제목 `다` 가 문서 절을 연다. 1행은 행 묶음이다
#     body[4]  데이터 표     — 표로 남는다. 칸 안 제목 `라` 는 절을 열지 않는
#                              잎이다 (D-129 — 태그는 그대로)
#     body[6]  퇴화 · unwrap 없음 — 표로 남는다 (선·음영·머리가 있는 퇴화 표)
UNWRAP_NODES = (
    ("body[0]", "heading", "1", "body", ()),
    ("body[1]", "table", "grid", "body", ()),
    ("body[1].r0c0[0]", "heading", "2", "body[1].r0c0", ()),
    ("body[1].r0c0[1]", "text", "", "body[1].r0c0", ()),
    ("body[2]", "text", "", "body", ()),
    ("body[3]", "table", "degenerate_col", "body",
     (("row_join", "1"), ("row_pipe", "1"), ("unwrap", "1"))),
    ("body[3].r0c0[0]", "heading", "3", "body[3].r0c0", ()),
    ("body[3].r1c0[0]", "text", "", "body[3].r1c0", ()),
    ("body[4]", "table", "data", "body", ()),
    ("body[4].r0c0[0]", "heading", "3", "body[4].r0c0", ()),
    ("body[4].r0c0[1]", "text", "", "body[4].r0c0", ()),
    ("body[5]", "text", "", "body", ()),
    ("body[6]", "table", "degenerate_row", "body", ()),
    ("body[6].r0c0[0]", "text", "", "body[6].r0c0", ()),
)
# 기대 트리 — `_walk` 와 같은 꼴의 `(깊이, 종류, 경로)` 열. **글자로 적는다.**
# `나` 의 절이 표 뒤의 `body[2]` 부터 끝까지 담는다 — 칸 끝에서 닫히지 않는다
UNWRAP_EXPECT = (
    (0, "[section]", "body[0]"),
    (1, "node", "body[0]"),
    (1, "node", "body[1]"),
    (1, "[section]", "body[1].r0c0[0]"),
    (2, "node", "body[1].r0c0[0]"),
    (2, "node", "body[1].r0c0[1]"),
    (2, "node", "body[2]"),
    (2, "node", "body[3]"),
    (2, "[section]", "body[3].r0c0[0]"),
    (3, "node", "body[3].r0c0[0]"),
    (3, "[row]", "body[3].r1"),
    (4, "node", "body[3].r1c0[0]"),
    (3, "[table]", "body[4]"),
    (4, "node", "body[4]"),
    (4, "node", "body[4].r0c0[0]"),
    (4, "node", "body[4].r0c0[1]"),
    (3, "node", "body[5]"),
    (3, "[table]", "body[6]"),
    (4, "node", "body[6]"),
    (4, "node", "body[6].r0c0[0]"),
)


# 가장자리 전폭 행 꺼내기 증인 (D-146) — `(경로, 태그, 수준, 부모, 표 표시)`.
#
#     body[1]  데이터 표 · 6행 — r0 버림 · r1 꺼냄(제목 `나` 하나) · r2 버림 ·
#              r3 본문 · r4 꺼냄(문단 둘 · 그 하나가 제목 `다`) · r5 버림
#     body[3]  데이터 표 · 버리는 행만 있다 — 그대로 표 묶음이다
CUT_NODES = (
    ("body[0]", "heading", "1", "body", ()),
    ("body[1]", "table", "data", "body",
     (("r1_cut", "1,4"), ("r1_drop", "0,2,5"))),
    ("body[1].r0c0[0]", "artifact", "", "body[1].r0c0", ()),
    ("body[1].r1c0[0]", "heading", "2", "body[1].r1c0", ()),
    ("body[1].r2c0[0]", "artifact", "", "body[1].r2c0", ()),
    ("body[1].r3c0[0]", "text", "", "body[1].r3c0", ()),
    ("body[1].r3c1[0]", "text", "", "body[1].r3c1", ()),
    ("body[1].r4c0[0]", "heading", "3", "body[1].r4c0", ()),
    ("body[1].r4c0[1]", "text", "", "body[1].r4c0", ()),
    ("body[1].r5c0[0]", "artifact", "", "body[1].r5c0", ()),
    ("body[2]", "text", "", "body", ()),
    ("body[3]", "table", "data", "body", (("r1_drop", "0"),)),
    ("body[3].r0c0[0]", "artifact", "", "body[3].r0c0", ()),
    ("body[3].r1c0[0]", "text", "", "body[3].r1c0", ()),
)
# 기대 트리 — `(깊이, 종류, 경로)` 열. **글자로 적는다.**
#
#     r0 · r1   꺼낸 행 r1 앞의 버리는 행 r0 은 함께 나간다 · 표 노드도 앞에
#     `나`      본문 절을 연다 (수준 2 > 1) — 표의 나머지 · 꼬리 행 · 표 뒤
#               본문 · 다음 표까지 담는다
#     r2        꺼낸 행 r1 **뒤**의 버리는 행 — 표 묶음에 남는다
#     r4        문단이 둘이라 행 묶음 — 제목 `다` 는 절을 열지 않는다
#     r5        꺼낸 행 r4 뒤의 버리는 행 — 함께 나간다
CUT_EXPECT = (
    (0, "[section]", "body[0]"),
    (1, "node", "body[0]"),
    (1, "node", "body[1]"),
    (1, "[row]", "body[1].r0"),
    (2, "node", "body[1].r0c0[0]"),
    (1, "[section]", "body[1].r1c0[0]"),
    (2, "node", "body[1].r1c0[0]"),
    (2, "[table]", "body[1]"),
    (3, "node", "body[1].r2c0[0]"),
    (3, "node", "body[1].r3c0[0]"),
    (3, "node", "body[1].r3c1[0]"),
    (2, "[row]", "body[1].r4"),
    (3, "node", "body[1].r4c0[0]"),
    (3, "node", "body[1].r4c0[1]"),
    (2, "[row]", "body[1].r5"),
    (3, "node", "body[1].r5c0[0]"),
    (2, "node", "body[2]"),
    (2, "[table]", "body[3]"),
    (3, "node", "body[3]"),
    (3, "node", "body[3].r0c0[0]"),
    (3, "node", "body[3].r1c0[0]"),
)


# 구조 변형 기록 증인 (D-141 보류) — 위 두 태그 열에 매겨질 기록.
# `(표 경로, 종류, 까닭, 행)` 이고 문서 순서다. **글자로 적는다.**
#
#     UNWRAP_NODES  body[1] 격자 · body[3] 정렬용 퇴화 표 — 풀린다.
#                   body[4] 데이터 표 · body[6] 표로 남는 퇴화 표 — 기록 없음
#     CUT_NODES     body[1] r0 · r1 · r4 · r5 — 표 묶음 밖. r2 는 남는다 (버리는
#                   행이지만 트리가 바꾸지 않았다). body[3] 버리는 행만 — 기록 없음
#
# 퇴화 표의 갈래는 DLA 가 적은 사유다 — 태그 열에 없으므로 라벨로 준다
UNWRAP_WHY = (("body[3]", "(나) 정렬용"),)
UNWRAP_RESHAPES = (
    ("body[1]", "unwrap", "grid", ()),
    ("body[3]", "unwrap", "(나) 정렬용", ()),
)
CUT_RESHAPES = (
    ("body[1]", "edge_row", "D-48 규칙 1", (0,)),
    ("body[1]", "edge_row", "D-48 규칙 1", (1,)),
    ("body[1]", "edge_row", "D-48 규칙 1", (4,)),
    ("body[1]", "edge_row", "D-48 규칙 1", (5,)),
)

# 표 나누기 증인 (D-130) — `(경로, 태그, 수준, 부모, 표 표시)`.
#
#     body[2]  데이터 표 · 8행 — r0~r2 첫 조각 · r3 나눔(제목 `나` 하나) ·
#              r4 둘째 조각 · r5 나눔(문단 둘) · r6 잎 없는 행 · r7 — r6 · r7
#              이 셋째 조각이다. 앞 캡션 `body[1]` 은 첫 조각에 든다
SPLIT_NODES = (
    ("body[0]", "heading", "1", "body", ()),
    ("body[1]", "caption", "table", "body", ()),
    ("body[2]", "table", "data", "body",
     (("r1_rows", "8"), ("r1_split", "3,5"))),
    ("body[2].r0c0[0]", "text", "", "body[2].r0c0", ()),
    ("body[2].r0c1[0]", "text", "", "body[2].r0c1", ()),
    ("body[2].r1c0[0]", "text", "", "body[2].r1c0", ()),
    ("body[2].r1c1[0]", "text", "", "body[2].r1c1", ()),
    ("body[2].r2c0[0]", "text", "", "body[2].r2c0", ()),
    ("body[2].r2c1[0]", "text", "", "body[2].r2c1", ()),
    ("body[2].r3c0[0]", "heading", "2", "body[2].r3c0", ()),
    ("body[2].r4c0[0]", "text", "", "body[2].r4c0", ()),
    ("body[2].r4c1[0]", "text", "", "body[2].r4c1", ()),
    ("body[2].r4c2[0]", "text", "", "body[2].r4c2", ()),
    ("body[2].r5c0[0]", "text", "", "body[2].r5c0", ()),
    ("body[2].r5c0[1]", "text", "", "body[2].r5c0", ()),
    ("body[2].r7c0[0]", "text", "", "body[2].r7c0", ()),
    ("body[2].r7c1[0]", "text", "", "body[2].r7c1", ()),
    ("body[3]", "text", "", "body", ()),
)
# 기대 트리 — `(깊이, 종류, 경로)` 열. **글자로 적는다.**
#
#     `나`   본문 절을 연다 (수준 2 > 1) — 둘째 · 셋째 조각과 표 뒤 본문을 담는다
#     r5     문단이 둘이라 행 묶음 — 조각 사이에 놓인다
SPLIT_EXPECT = (
    (0, "[section]", "body[0]"),
    (1, "node", "body[0]"),
    (1, "[table]", "body[2]"),
    (2, "node", "body[1]"),
    (2, "node", "body[2]"),
    (2, "node", "body[2].r0c0[0]"),
    (2, "node", "body[2].r0c1[0]"),
    (2, "node", "body[2].r1c0[0]"),
    (2, "node", "body[2].r1c1[0]"),
    (2, "node", "body[2].r2c0[0]"),
    (2, "node", "body[2].r2c1[0]"),
    (1, "[section]", "body[2].r3c0[0]"),
    (2, "node", "body[2].r3c0[0]"),
    (2, "[table]", "body[2]"),
    (3, "node", "body[2].r4c0[0]"),
    (3, "node", "body[2].r4c1[0]"),
    (3, "node", "body[2].r4c2[0]"),
    (2, "[row]", "body[2].r5"),
    (3, "node", "body[2].r5c0[0]"),
    (3, "node", "body[2].r5c0[1]"),
    (2, "[table]", "body[2]"),
    (3, "node", "body[2].r7c0[0]"),
    (3, "node", "body[2].r7c1[0]"),
    (2, "node", "body[3]"),
)
# 캡션이 가리키는 표 — 표 캡션은 표 앞에서 짝을 짓는다
SPLIT_TARGET = (("body[1]", "body[2]"),)
# 조각마다 밝힌 행 — 표 묶음 차례. r6 은 잎이 없어도 셋째 조각에 든다
SPLIT_ROWS = ((0, 1, 2), (4,), (6, 7))
SPLIT_RESHAPES = (
    ("body[2]", "split", "D-130", (3,)),
    ("body[2]", "split", "D-130", (5,)),
)

# 글상자 묶음 증인 (D-138) — `(경로, 태그, 수준, 부모, 표 표시, 상자)`.
# 상자는 IR₀ 의 `(닻 문단 경로, 상자 번호)` 다. 문서 순서다.
#
#     body[0]  닻 그림. 상자 ① 의 캡션 `body[1]` 이 이 그림을 가리킨다 (㉠)
#     상자 ①   캡션 · 문단 / 상자 ② 번호 항목 둘 (같은 numId — 상자 안 목록)
#     body[6]  닻 문단 — 상자 하나 · 데이터 표 `body[7]` (칸 글자 하나)
#     body[9]  데이터 표 — 칸 닻 `body[9].r0c0[0]` 의 상자: 표 `[1]`(M4 가
#              바깥 표 뒤로 꺼냈다 — 부모가 `body` 다 · ㉡) · 빈 문단 `[2]`
BOX_NODES = (
    ("body[0]", "figure", "", "body", (), ()),
    ("body[1]", "caption", "figure", "body", (), ("body[0]", "0")),
    ("body[2]", "text", "", "body", (), ("body[0]", "0")),
    ("body[3]", "list_item", "ordered", "body",
     (("lvl", "0"), ("num_id", "7")), ("body[0]", "1")),
    ("body[4]", "list_item", "ordered", "body",
     (("lvl", "0"), ("num_id", "7")), ("body[0]", "1")),
    ("body[5]", "text", "", "body", (), ()),
    ("body[6]", "text", "", "body", (), ()),
    ("body[7]", "table", "data", "body", (), ("body[6]", "0")),
    ("body[7].r0c0[0]", "text", "", "body[7].r0c0", (), ()),
    ("body[8]", "text", "", "body", (), ()),
    ("body[9]", "table", "data", "body", (), ()),
    ("body[9].r0c0[0]", "text", "", "body[9].r0c0", (), ()),
    ("body[9].r0c0[2]", "artifact", "", "body[9].r0c0", (),
     ("body[9].r0c0[0]", "0")),
    ("body[9].r0c0[1]", "table", "data", "body", (),
     ("body[9].r0c0[0]", "0")),
)
BOX_TARGET = (("body[1]", "body[0]"),)
# 기대 트리 — `(깊이, 종류, 경로)` 열. **글자로 적는다.**
#
#     body[0] · body[1]   그림 묶음 — 캡션은 상자를 떠났다 (㉠)
#     상자 ②              번호 항목 둘이 상자 안의 목록 하나다
#     body[9].r0c0[1]     상자 밖 — 바깥 표 뒤의 표 묶음이다 (㉡)
BOX_EXPECT = (
    (0, "[figure]", "body[0]"),
    (1, "node", "body[0]"),
    (1, "node", "body[1]"),
    (0, "[box_group]", "body[0]"),
    (1, "[box]", "body[2]"),
    (2, "node", "body[2]"),
    (1, "[box]", "body[3]"),
    (2, "[list]", "body[3]"),
    (3, "node", "body[3]"),
    (3, "node", "body[4]"),
    (0, "node", "body[5]"),
    (0, "node", "body[6]"),
    (0, "[box_group]", "body[6]"),
    (1, "[box]", "body[7]"),
    (2, "[table]", "body[7]"),
    (3, "node", "body[7]"),
    (3, "node", "body[7].r0c0[0]"),
    (0, "node", "body[8]"),
    (0, "[table]", "body[9]"),
    (1, "node", "body[9]"),
    (1, "node", "body[9].r0c0[0]"),
    (1, "[box_group]", "body[9].r0c0[0]"),
    (2, "[box]", "body[9].r0c0[2]"),
    (3, "node", "body[9].r0c0[2]"),
    (0, "[table]", "body[9].r0c0[1]"),
    (1, "node", "body[9].r0c0[1]"),
)
# 상자의 번호 — 상자 묶음 차례
BOX_NUMBERS = (("0", "1"), ("0",), ("0",))
BOX_RESHAPES = (
    ("body[0]", "box_group", "D-138", ()),
    ("body[6]", "box_group", "D-138", ()),
    ("body[9].r0c0[0]", "box_group", "D-138", ()),
)

# 병합 원형 증인 (D-136 · Q-98) — 격자 3열 표 하나. `(글자, gridSpan, vMerge,
# 그림)` 을 행마다 적는다. R1 계획은 `r1_cut=0` · `r1_keep=4` 다.
#
#     r0  T(3칸)                    가장자리 전폭 행 — 꺼낸다 · 원형 밖이다
#     r1  A(2칸) | B                 가로 병합 — A 가 논리 열 둘을 덮는다
#     r2  C(시작) | D | E             세로 병합 — C 가 r2 · r3 을 덮는다
#     r3  (이어짐) | F | G
#     r4  M(3칸)                    사이 전폭 행 — 원형은 세 열을 덮는다.
#                                   글자를 한 번만 내는 것은 ℓ 이다 (D-141)
#     r5  P(시작 · 그림) | H | I       그림 칸 아래 이어짐 — 원형은 덮는다.
#     r6  (이어짐) | J | K              비워 두는 것은 ℓ 이다 (D-39 예외)
MERGE_ROWS = (
    (("T", 3, "", False),),
    (("A", 2, "", False), ("B", 1, "", False)),
    (("C", 1, "restart", False), ("D", 1, "", False), ("E", 1, "", False)),
    (("", 1, "continue", False), ("F", 1, "", False), ("G", 1, "", False)),
    (("M", 3, "", False),),
    (("P", 1, "restart", True), ("H", 1, "", False), ("I", 1, "", False)),
    (("", 1, "continue", False), ("J", 1, "", False), ("K", 1, "", False)),
)
MERGE_PLAN = (("r1_cut", "0"), ("r1_keep", "4"))
# 기대 원형 — `(표로 내는 행, 논리 열 수, ((원점, (첫 행, 끝 행), (첫 열,
# 끝 열 + 1)), …))`. 차례는 행 우선으로 처음 나온 자리다. **글자로 적는다**
MERGE_EXPECT = ((1, 2, 3, 4, 5, 6), 3, (
    ("body[0].r1c0", (1, 1), (0, 2)),
    ("body[0].r1c1", (1, 1), (2, 3)),
    ("body[0].r2c0", (2, 3), (0, 1)),
    ("body[0].r2c1", (2, 2), (1, 2)),
    ("body[0].r2c2", (2, 2), (2, 3)),
    ("body[0].r3c1", (3, 3), (1, 2)),
    ("body[0].r3c2", (3, 3), (2, 3)),
    ("body[0].r4c0", (4, 4), (0, 3)),
    ("body[0].r5c0", (5, 6), (0, 1)),
    ("body[0].r5c1", (5, 5), (1, 2)),
    ("body[0].r5c2", (5, 5), (2, 3)),
    ("body[0].r6c1", (6, 6), (1, 2)),
    ("body[0].r6c2", (6, 6), (2, 3)),
))

# 칸 경로 — `body[5].r2c0` → (`body[5]`, 2). 마지막 `.r` 에서 끊는다
_CELL = re.compile(r"^(.*)\.r(\d+)c\d+$")


def _docs():
    found = glob.glob(os.path.join(ROOT, "00_test", "**", "*.docx"),
                      recursive=True)
    return sorted(p for p in found
                  if not os.path.basename(p).startswith("~$"))


def _case(path: str) -> str:
    return unicodedata.normalize("NFC",
                                 os.path.basename(path)[:-len(".docx")])


def _mine(node) -> str:
    found = [(key, value) for key, value in node.attrs if key in MINE]
    return ",".join("%s=%s" % kv for kv in found) or "-"


def _span(rows) -> str:
    """조각이 밝힌 행 — 이어진 것은 `a-b` 로. 나누지 않은 묶음은 `-`."""
    if not rows:
        return "-"
    runs = []
    for row in rows:
        if runs and runs[-1][1] + 1 == row:
            runs[-1][1] = row
        else:
            runs.append([row, row])
    return "rows=" + ",".join("%d" % a if a == b else "%d-%d" % (a, b)
                              for a, b in runs)


def _laid(layout, head, depth, case, out):
    """병합 원형 줄 (D-136). 표로 내는 행 · 논리 열 수 · 원형 수를 한 줄에,
    그리고 **자리 둘 이상을 덮는** 원형을 한 줄씩 — 자리 하나를 덮는 원형
    (병합이 아닌 칸)은 수만 센다."""
    out.append("%s | %d | (원형) | %s | %s · 열 %d · 원형 %d"
               % (case, depth, head, _span(layout.lines), layout.width,
                  len(layout.merges)))
    for one in layout.merges:
        tall = one.rows[1] - one.rows[0] + 1
        wide = one.cols[1] - one.cols[0]
        if tall * wide < 2:
            continue
        out.append("%s | %d | (병합) | %s | rows=%s · cols=%s"
                   % (case, depth, one.origin,
                      "%d-%d" % one.rows if tall > 1 else one.rows[0],
                      "%d-%d" % (one.cols[0], one.cols[1] - 1)
                      if wide > 1 else one.cols[0]))


def _walk(group, depth, case, out):
    for member in group.members:
        if isinstance(member, tree.Group):
            out.append("%s | %d | [%s] | %s | %s"
                       % (case, depth, member.kind, member.head,
                          _span(member.rows)))
            if member.layout is not None:
                _laid(member.layout, member.head, depth + 1, case, out)
            _walk(member, depth + 1, case, out)
        else:
            out.append("%s | %d | node | %s | %s"
                       % (case, depth, member.path, _mine(member)))


def _depths(group, inside, out):
    """목록 항목마다 **담은 `list` 묶음의 수 − 1** 을 문서 순서로."""
    for member in group.members:
        if isinstance(member, tree.Group):
            _depths(member, inside + (member.kind == "list"), out)
        elif member.tag == "list_item":
            out.append(inside - 1)
    return out


def _witness():
    """목록 깊이 증인 (D-142). 어긋난 줄을 돌려준다.

    한 목록(`numId` 하나)의 본문 항목 열을 `tree.build` 에 넣고, 나온
    트리에서 항목마다 깊이를 읽는다.
    """
    bad = []
    for ilvl, want in DEPTH_WITNESS:
        nodes = tuple(
            refined.Node(path="body[%d]" % index, tag="list_item",
                         detail="ordered", parent="body",
                         attrs=(("lvl", str(level)), ("num_id", "1")))
            for index, level in enumerate(ilvl))
        got = tuple(_depths(tree.build(nodes), 0, []))
        if got != want:
            bad.append("ilvl %s → 깊이 %s (기대 %s)"
                       % (list(ilvl), list(got), list(want)))
    return bad


def _shape(group, depth, out):
    """트리를 `(깊이, 종류, 경로)` 열로 — `_walk` 와 같은 순회다."""
    for member in group.members:
        if isinstance(member, tree.Group):
            out.append((depth, "[%s]" % member.kind, member.head))
            _shape(member, depth + 1, out)
        else:
            out.append((depth, "node", member.path))
    return out


def _nodes(rows, targets=()):
    """증인의 `(경로, 태그, 수준, 부모, 표 표시[, 상자])` 열을 태그 열로.

    `targets` 는 `(캡션 경로, 대상 경로)` 쌍이다."""
    aim = dict(targets)
    return tuple(
        refined.Node(path=row[0], tag=row[1], detail=row[2], parent=row[3],
                     text="" if row[1] == "table" else row[0],
                     target=aim.get(row[0], ""), attrs=row[4],
                     box=row[5] if len(row) > 5 else ())
        for row in rows)


def _tree_witness(rows, expect, targets=()):
    """합성 태그 열을 `tree.build` 에 넣어 기대 트리와 견준다. 어긋난 줄."""
    nodes = _nodes(rows, targets)
    got = tuple(_shape(tree.build(nodes), 0, []))
    if got == expect:
        return []
    bad = []
    for index in range(max(len(got), len(expect))):
        left = expect[index] if index < len(expect) else None
        right = got[index] if index < len(got) else None
        if left != right:
            bad.append("%d줄 — 기대 %s · 실제 %s" % (index + 1, left, right))
    return bad


def _unwrap_witness():
    """배치 표 해체 증인 (D-145). 어긋난 줄을 돌려준다."""
    return _tree_witness(UNWRAP_NODES, UNWRAP_EXPECT)


def _cut_witness():
    """가장자리 전폭 행 꺼내기 증인 (D-146). 어긋난 줄을 돌려준다."""
    return _tree_witness(CUT_NODES, CUT_EXPECT)


def _split_witness():
    """표 나누기 증인 (D-130). 어긋난 줄을 돌려준다 — 트리 모양과 조각의 행."""
    bad = _tree_witness(SPLIT_NODES, SPLIT_EXPECT, SPLIT_TARGET)
    got = tuple(group.rows for group
                in tree.build(_nodes(SPLIT_NODES, SPLIT_TARGET)).walk()
                if group.kind == "table")
    if got != SPLIT_ROWS:
        bad.append("조각의 행 %s (기대 %s)" % (got, SPLIT_ROWS))
    return bad


def _box_witness():
    """글상자 묶음 증인 (D-138). 어긋난 줄을 돌려준다 — 트리 모양과 상자 번호."""
    bad = _tree_witness(BOX_NODES, BOX_EXPECT, BOX_TARGET)
    got = tuple(tuple(box.detail for box in group.members) for group
                in tree.build(_nodes(BOX_NODES, BOX_TARGET)).walk()
                if group.kind == "box_group")
    if got != BOX_NUMBERS:
        bad.append("상자 번호 %s (기대 %s)" % (got, BOX_NUMBERS))
    return bad


def _merge_witness():
    """병합 원형 증인 (D-136). 어긋난 줄을 돌려준다.

    격자 3열 표 하나를 IR₀ 로 짓고 태그 열과 함께 Materialize 에 넣어, 표
    묶음이 실은 원형(표로 내는 행 · 논리 열 수 · 원점 + 덮는 범위)을 글자로
    적은 기댓값과 견준다.
    """
    rows = []
    for line in MERGE_ROWS:
        cells = []
        for text, span, merge, picture in line:
            inlines = (ir0.Run(text=text),) if text else ()
            if picture:
                inlines += (ir0.Drawing(rid="rId1",
                                        target="word/media/image1.png"),)
            cells.append(ir0.Cell(blocks=(ir0.Paragraph(inlines=inlines),),
                                  grid_span=span, v_merge=merge))
        rows.append(ir0.Row(cells=tuple(cells)))
    table = ir0.Table(rows=tuple(rows),
                      grid=tuple(ir0.Length() for _ in range(3)))
    nodes = [refined.Node(path="body[0]", tag="table", detail="data",
                          parent="body", attrs=MERGE_PLAN)]
    for r, line in enumerate(MERGE_ROWS):
        for c, (text, _, _, _) in enumerate(line):
            nodes.append(refined.Node(
                path="body[0].r%dc%d[0]" % (r, c), tag="text",
                container="cell", parent="body[0].r%dc%d" % (r, c),
                text=text))
    site = walk.TableSite(table=table, path="body[0]", nested=False)
    done = materialize.apply(tuple(nodes), (), (site,))
    found = [group for group in done.tree.walk() if group.kind == "table"]
    if len(found) != 1:
        return ["표 묶음 %d개 (기대 1)" % len(found)]
    layout = getattr(found[0], "layout", None)
    if layout is None:
        return ["표 묶음에 원형이 없다 (기대 %s)" % (MERGE_EXPECT,)]
    got = (layout.lines, layout.width,
           tuple((one.origin, one.rows, one.cols) for one in layout.merges))
    if got == MERGE_EXPECT:
        return []
    bad = []
    if got[:2] != MERGE_EXPECT[:2]:
        bad.append("행 · 열 %s (기대 %s)" % (got[:2], MERGE_EXPECT[:2]))
    for index in range(max(len(got[2]), len(MERGE_EXPECT[2]))):
        left = MERGE_EXPECT[2][index] if index < len(MERGE_EXPECT[2]) else None
        right = got[2][index] if index < len(got[2]) else None
        if left != right:
            bad.append("원형 %d — 기대 %s · 실제 %s" % (index + 1, left, right))
    return bad


def _own_box(node):
    """그 잎의 IR₀ 상자 `(닻, 번호)` — 닻과 같은 컨테이너에 있을 때만 (㉡)."""
    if node.box and node.box[0].rsplit("[", 1)[0] == node.parent:
        return tuple(node.box)
    return ()


def _reshape_bad(root, reshapes):
    """구조 변형 기록 ↔ 트리 (D-141 보류). 어긋난 자리를 줄로 — 비면 맞다.

    트리를 걸으며 잎마다 **담은 표 묶음의 머리**를 모은다. 파트는 걷지 않는다
    — 묶지도 내보내지도 않는다.

        unwrap     표 노드에 표 묶음이 없다 ⟺ `unwrap` 기록이 있다
        행         표 묶음이 있는 표의 칸 잎(부모가 `표.rNcM`)이 표 묶음 밖에
                   있는 행 = 기록된 행. 기록된 행의 잎은 표 묶음 안에 없다
    """
    held = collections.defaultdict(list)     # 표 경로 → 그 표의 표 묶음
    leaves = []                              # (잎, 담은 표 묶음 {머리: 묶음})
    boxed = []                               # (잎, 담은 상자, 바로 위 묶음 종류)
    shelves = collections.Counter()          # 상자 묶음 머리 → 수

    def visit(group, heads, box=()):
        for member in group.members:
            if not isinstance(member, tree.Group):
                leaves.append((member, heads))
                boxed.append((member, box, group.kind))
                continue
            if member.kind == "part":
                continue
            if member.kind == "table":
                held[member.head].append(member)
                visit(member, dict(heads, **{member.head: member}), box)
            elif member.kind == "box_group":
                shelves[member.head] += 1
                for one in member.members:
                    visit(one, heads, (member.head, one.detail))
            else:
                visit(member, heads, box)

    visit(root, {})
    unwrap = {one.path for one in reshapes if one.kind == "unwrap"}
    moved = collections.defaultdict(set)
    for one in reshapes:
        if one.kind in ("edge_row", "split"):
            moved[one.path].update(one.rows)

    bad = []
    seen = set()
    for node, _ in leaves:
        if node.tag != "table":
            continue
        seen.add(node.path)
        if node.path not in held and node.path not in unwrap:
            bad.append("%s — 표 묶음이 없는데 unwrap 기록이 없다" % node.path)
        if node.path in held and node.path in unwrap:
            bad.append("%s — unwrap 기록이 있는데 표 묶음이 있다" % node.path)
    for path in sorted(unwrap - seen):
        bad.append("%s — unwrap 기록이 가리키는 표 노드가 트리에 없다" % path)

    outside = collections.defaultdict(set)
    inside = collections.defaultdict(set)
    for node, heads in leaves:
        found = _CELL.match(node.parent)
        if found is None or found.group(1) not in held:
            continue                         # 풀린 표의 칸 — unwrap 이 덮는다
        owner, row = found.group(1), int(found.group(2))
        (inside if owner in heads else outside)[owner].add(row)
    for owner in sorted(set(outside) | set(moved)):
        if outside[owner] != moved[owner]:
            bad.append("%s — 표 묶음 밖의 행 %s ≠ 기록된 행 %s"
                       % (owner, sorted(outside[owner]),
                          sorted(moved[owner])))
        both = inside[owner] & moved[owner]
        if both:
            bad.append("%s — 기록된 행 %s 의 잎이 표 묶음 안에 있다"
                       % (owner, sorted(both)))

    # 조각 — 나누기 기록 하나에 표 묶음 하나가 는다 (D-130)
    splits = collections.Counter(one.path for one in reshapes
                                 if one.kind == "split")
    for owner in sorted(held):
        groups = held[owner]
        if len(groups) != splits[owner] + 1:
            bad.append("%s — 표 묶음 %d개 ≠ 나누기 기록 %d개 + 1"
                       % (owner, len(groups), splits[owner]))
        if not splits[owner]:
            if any(group.rows for group in groups):
                bad.append("%s — 나누지 않은 표 묶음이 행을 밝힌다" % owner)
            continue
        flat = [row for group in groups for row in group.rows]
        if any(not group.rows for group in groups):
            bad.append("%s — 행을 밝히지 않은 조각이 있다" % owner)
        if flat != sorted(set(flat)):
            bad.append("%s — 조각의 행이 겹치거나 차례가 아니다 %s"
                       % (owner, [list(group.rows) for group in groups]))
        if set(flat) & moved[owner]:
            bad.append("%s — 조각이 기록된 행 %s 을 담는다"
                       % (owner, sorted(set(flat) & moved[owner])))
    for node, heads in leaves:
        found = _CELL.match(node.parent)
        if found is None or found.group(1) not in heads:
            continue
        group = heads[found.group(1)]
        if group.rows and int(found.group(2)) not in group.rows:
            bad.append("%s — 조각 %s 이 밝히지 않은 행의 잎이다"
                       % (node.path, _span(group.rows)))

    # 상자 묶음 (D-138) — 닻 하나에 기록 하나 · 상자 묶음 하나
    told = collections.Counter(one.path for one in reshapes
                               if one.kind == "box_group")
    for anchor in sorted(set(told) | set(shelves)):
        if told[anchor] != 1 or shelves[anchor] != 1:
            bad.append("%s — 상자 묶음 %d개 · box_group 기록 %d개 (기대 1 · 1)"
                       % (anchor, shelves[anchor], told[anchor]))
    for node, box, above in boxed:
        own = _own_box(node)
        if box and own and own != box:
            bad.append("%s — 상자 %s 에 든 잎의 IR₀ 상자는 %s 다"
                       % (node.path, box, own))
        if own and not box and not (node.tag == "caption"
                                    and above in ("figure", "table")):
            bad.append("%s — IR₀ 상자 %s 의 잎이 상자 밖에 있다"
                       % (node.path, own))
    return bad


def _record_witness():
    """구조 변형 기록 증인 (D-141 보류). 어긋난 줄을 돌려준다.

    두 태그 열에서 Materialize 가 매기는 기록을 글자로 적은 기댓값과 견주고,
    그 기록을 `tree.build` 의 트리와 대조한다.
    """
    bad = []
    for name, rows, why, want, targets in (
            ("D-145", UNWRAP_NODES, UNWRAP_WHY, UNWRAP_RESHAPES, ()),
            ("D-146", CUT_NODES, (), CUT_RESHAPES, ()),
            ("D-130", SPLIT_NODES, (), SPLIT_RESHAPES, SPLIT_TARGET),
            ("D-138", BOX_NODES, (), BOX_RESHAPES, BOX_TARGET)):
        nodes = _nodes(rows, targets)
        labels = tuple(tables.TableLabel(path=path, kind="", source="",
                                         evidence="", unwrap_why=reason)
                       for path, reason in why)
        made = materialize._reshapes(nodes, labels)
        got = tuple((one.path, one.kind, one.why, one.rows) for one in made)
        if got != want:
            bad.append("%s 태그 열 — 기록 %s (기대 %s)" % (name, got, want))
        bad.extend("%s 태그 열 — %s" % (name, line)
                   for line in _reshape_bad(tree.build(nodes), made))
    return bad


def _rows(one) -> str:
    return "r" + ",".join(str(row) for row in one.rows) if one.rows else "-"


def _render(bad=None, count=None) -> str:
    """스냅샷 글. `bad` 를 주면 기록 ↔ 트리 어긋남을, `count` 를 주면
    종류별 기록 수를 담는다 — 문서를 한 번만 읽으려고 같은 걸음에서 센다."""
    out = []
    for path in _docs():
        case = _case(path)
        doc = parse.parse(path)
        labels = pipeline.run(doc)
        done = materialize.apply(labels.refined, labels.tables,
                                 walk.tables(doc),
                                 pages=labels.pages1)
        for move in done.moves:
            out.append("%s | move | %s | %d → %d | %s"
                       % (case, move.id, move.before, move.after,
                          move.reason))
        for one in done.reshapes:
            out.append("%s | reshape | %s | %s | %s | %s"
                       % (case, one.path, _rows(one), one.kind, one.why))
        if bad is not None:
            bad.extend("%s %s" % (case, line)
                       for line in _reshape_bad(done.tree, done.reshapes))
        if count is not None:
            count.update(one.kind for one in done.reshapes)
        _walk(done.tree, 0, case, out)
    return "\n".join(out) + "\n"


def _update() -> int:
    text = _render()
    with open(FROZEN, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    print("IR₁ 스냅샷 갱신 — %d줄" % len(text.splitlines()))
    print("**어느 규칙이 왜 바뀌었는지 커밋 메시지에 적는다.**")
    return 0


def main(argv) -> int:
    if "--update" in argv:
        return _update()
    bad = _witness()
    if bad:
        print("목록 깊이 증인 (D-142) — **어긋남 %d/%d줄**"
              % (len(bad), len(DEPTH_WITNESS)))
        for line in bad:
            print("   " + line)
    else:
        print("목록 깊이 증인 (D-142) — 맞음 %d/%d줄"
              % (len(DEPTH_WITNESS), len(DEPTH_WITNESS)))
    unwrap = _unwrap_witness()
    if unwrap:
        print("배치 표 해체 증인 (D-145) — **어긋남 %d줄** (기대 %d줄)"
              % (len(unwrap), len(UNWRAP_EXPECT)))
        for line in unwrap:
            print("   " + line)
    else:
        print("배치 표 해체 증인 (D-145) — 맞음 %d/%d줄"
              % (len(UNWRAP_EXPECT), len(UNWRAP_EXPECT)))
    cut = _cut_witness()
    if cut:
        print("가장자리 전폭 행 꺼내기 증인 (D-146) — **어긋남 %d줄** (기대 %d줄)"
              % (len(cut), len(CUT_EXPECT)))
        for line in cut:
            print("   " + line)
    else:
        print("가장자리 전폭 행 꺼내기 증인 (D-146) — 맞음 %d/%d줄"
              % (len(CUT_EXPECT), len(CUT_EXPECT)))
    split = _split_witness()
    if split:
        print("표 나누기 증인 (D-130) — **어긋남 %d줄** (기대 %d줄 · 조각 %d)"
              % (len(split), len(SPLIT_EXPECT), len(SPLIT_ROWS)))
        for line in split:
            print("   " + line)
    else:
        print("표 나누기 증인 (D-130) — 맞음 %d/%d줄 · 조각 %d"
              % (len(SPLIT_EXPECT), len(SPLIT_EXPECT), len(SPLIT_ROWS)))
    boxes = _box_witness()
    if boxes:
        print("글상자 묶음 증인 (D-138) — **어긋남 %d줄** (기대 %d줄 · 상자 묶음 %d)"
              % (len(boxes), len(BOX_EXPECT), len(BOX_NUMBERS)))
        for line in boxes:
            print("   " + line)
    else:
        print("글상자 묶음 증인 (D-138) — 맞음 %d/%d줄 · 상자 묶음 %d"
              % (len(BOX_EXPECT), len(BOX_EXPECT), len(BOX_NUMBERS)))
    merges = _merge_witness()
    if merges:
        print("병합 원형 증인 (D-136) — **어긋남 %d줄** (기대 원형 %d개)"
              % (len(merges), len(MERGE_EXPECT[2])))
        for line in merges:
            print("   " + line)
    else:
        print("병합 원형 증인 (D-136) — 맞음 · 행 %d · 논리 열 %d · 원형 %d개"
              % (len(MERGE_EXPECT[0]), MERGE_EXPECT[1], len(MERGE_EXPECT[2])))
    want = (len(UNWRAP_RESHAPES) + len(CUT_RESHAPES) + len(SPLIT_RESHAPES)
            + len(BOX_RESHAPES))
    record = _record_witness()
    if record:
        print("구조 변형 기록 증인 (D-141 보류) — **어긋남 %d줄** (기대 기록 %d개)"
              % (len(record), want))
        for line in record:
            print("   " + line)
    else:
        print("구조 변형 기록 증인 (D-141 보류) — 맞음 · 기록 %d개 · 트리 대조 맞음"
              % want)
    found = []
    count = collections.Counter()
    new = _render(found, count).splitlines()
    kinds = " · ".join("%s %d" % (kind, count[kind])
                       for kind in materialize.RESHAPES)
    if found:
        print("구조 변형 기록 ↔ 트리 (D-141 보류) — 00_test %d문서 · 기록 %s "
              "· **어긋남 %d건**" % (len(_docs()), kinds, len(found)))
        for line in found[:12]:
            print("   " + line)
    else:
        print("구조 변형 기록 ↔ 트리 (D-141 보류) — 00_test %d문서 · 기록 %s "
              "· 어긋남 0" % (len(_docs()), kinds))
    bad = bad + unwrap + cut + split + boxes + merges + record + found
    if not os.path.exists(FROZEN):
        print("IR₁ 스냅샷이 없다. --update 로 만든다")
        return 1
    with open(FROZEN, "r", encoding="utf-8") as handle:
        old = handle.read().splitlines()
    if old == new:
        print("IR₁ 동결 — 같음 (%d줄, %d문서)" % (len(new), len(_docs())))
        return 1 if bad else 0

    print("IR₁ 동결 — **다름** (%d줄 → %d줄)" % (len(old), len(new)))
    shown = 0
    for index in range(max(len(old), len(new))):
        left = old[index] if index < len(old) else "(없음)"
        right = new[index] if index < len(new) else "(없음)"
        if left == right:
            continue
        shown += 1
        if shown <= 12:
            print("   %d행" % (index + 1))
            print("      전 %s" % left)
            print("      후 %s" % right)
    if shown > 12:
        print("   … 외 %d행" % (shown - 12))
    print()
    print("다른 줄 %d개" % shown)
    print("**어느 규칙이 왜 바뀌었는지 적는다.** 적지 못하면 바꾸지 않는다.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
