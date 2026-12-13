# -*- coding: utf-8 -*-
"""`DN` 카운터 — 형제 `numId` 의 **앞 수준**을 어떻게 잇는가 (D-105 · B-08).

## 왜 합성 증인인가

`w:lvlText` 가 `%1.%3` 처럼 **자기보다 얕은 수준**을 가리키는데 그 수준을
같은 `abstractNumId` 의 **다른 `numId`** 가 올려 둔 모양이, `00_test` 20문서에
**0건**이다. 그래서 코퍼스 동결이 변이를 잡지 못한다. 기댓값을 **글자로
적은** 증인이 Red 를 만든다 (§6.5 · `once`·`fields` 와 같은 방식).

판정은 `dla/numbers.label` 한 곳이고 이 검사는 그 라벨만 읽는다.

## 증인 — 기댓값의 근거를 하나씩 적는다

| | 보는 것 | 기댓값의 근거 |
|---|---|---|
| ① | 형제가 앞 수준을 들고 있다 → **잇는다** | Word 평문 정답 — `pc_productivity_vol3 body[344]` 이 `2.1` 이다 |
| ② | `abstractNumId` 가 다르다 → **잇지 않는다** | 추상 정의가 다르면 같은 목록이 아니다 (ECMA-376 `w:abstractNum`) |
| ③ | 형제가 `w:startOverride` 를 선언했다 → **다시 시작한다** | pandoc 정답 `lists_restart_8367.native` — 두 번째 `OrderedList` 의 start 가 1 이다 |
| ④ | 형제의 **깊은** 수준도 다시 시작한다 | Word 평문 정답 — `pc_productivity_vol3 body[551]` 이 `3.1` 이다 (`3.5` 가 아니다) |
| ⑥ | `w:startOverride` 의 **값**으로 시작한다 | 아래에 **셋으로 갈라** 적는다 — 한 오라클이 세 값을 다 떠받치지 않는다 |
| ⑦ | **글자 없는 문단은 번호를 받지 않는다** — 카운터도 올리지 않는다 | Word 의 `TOC` 결과 캐시 — `dtf_annual_2024-25` 가 글자 없는 번호 문단 9개를 목차에 **담지 않고** 제목 번호가 끊김 없이 이어진다 (Q-64) |
| ⑧ | 글자 없는 문단은 **깊은 수준을 다시 시작시키지도** 않는다 | ⑦ **과 같은 정책의 따름**이다 — 번호를 받지 않은 문단은 아무 수준도 시작하지 않았다. **이 자리를 따로 말하는 오라클은 없다** |
| ⑨ | 형제 `numId` 와 **카운터를 공유한다** — 깊은 수준만 쓴 `numId` 의 `%1` 이 형제가 올려 둔 값이다 | 아래에 따로 적는다 |
| ⑩ | 글자 없는 번호 문단이 **표 칸 안**이면 카운터를 올리고 **표 밖**이면 올리지 않는다 | 아래에 따로 적는다 — **외부 오라클이 없다** |
| ⑪ | `w:startOverride` 선언은 **그 실례를 처음 쓰는 문단에서** 쓰인다 — 뒤 문단에서 다시 쓰이지 않는다 | 아래에 따로 적는다 — 근거는 **문서 자신의 `TOC` 결과 캐시**다 (F-58) |

②③ 은 **고친 규칙이 넘치지 않는지**를 지킨다. ③ 은 카운터를
`abstractNumId` 마다 두는 규칙 **하나만으로는** 초록이 되지 않는다 —
`w:startOverride` 는 "이 실례는 그 값에서" 라는 선언이고, 공유만 두면 그
선언이 형제의 번호에 묻힌다. **공유에 다시 시작 규칙이 딸려야** 셋이 함께
선다 (D-105).

**③ 은 그 선언을 *읽는가*를 묻지 못한다.** ③ 의 `w:startOverride` 값이
`w:start` 와 **같아서**, 선언을 아예 무시해도 라벨이 같다. 그래서 ⑥ 은
값을 `w:start` 와 **다르게** 둔다 — 선언을 읽지 않으면 그 자리에서
`w:start` 가 나와 어긋난다. ③ 과 ⑥ 은 **다른 물음**이다: ③ 은 형제가
이어받지 않는가, ⑥ 은 선언된 값이 그대로 나가는가.

### ⑥ 의 기댓값은 셋이고 **근거가 셋이다**

| 값 | 묻는 것 | 근거 |
|---|---|---|
| `7.` | 덮어쓴 **시작 값**이 그대로 나간다 | pandoc 정답 `lists_level_override.native` — 여섯 `OrderedList` 의 start 가 선언된 `w:startOverride` 값 그대로다 |
| `7.1` | **깊은 수준의 `%1`** 이 그 덮어쓴 값을 쓴다 | **①·②·④** 가 고정한 `%n` 규칙(D-76) — `%n` 은 그 수준의 **현재 카운터**다. **위 `.native` 는 이 자리를 말하지 않는다**: 그 문서의 `w:lvlText` 가 `%1.`·`%2.`·`%3.` 이라 깊은 수준이 얕은 수준을 **가리키지 않는다** |
| `8.` | 그 값에서 **하나씩** 오른다 | ① 과 같은 규칙 — 같은 수준이 다시 나오면 카운터가 1 오른다 |

갈라 적는 까닭: 한 오라클로 셋을 묶으면 **그 오라클을 고치는 사람이
`7.1` 도 같이 바꾼다.** 둘은 다른 사실이다.

**⑤ 는 비워 둔다** — "자기 `numId` 가 그 수준을 올린 적이 있으면 형제보다
자기 것이 이긴다" 를 묻는 자리이고, 그 기댓값이 **B-08 (나)** 에 걸려
있다 (Q-61).

### ⑨ 는 **카운터를 어디에 두는가**를 묻는다 (D-105)

③ 은 자기 `numId` 가 **그 수준을 올린 뒤**를 묻는다. ⑨ 는 **올린 적이
없는데** `%n` 이 그 수준을 가리키는 자리다.

**기댓값을 D-105 의 문장에서 손으로 끌어냈다.** 제품을 돌려 나온 글자를
옮기면 이 증인은 자명하게 초록이 되고 아무것도 지키지 않는다 (§6.5).

| | 쓰는 문장 | 어디 적혀 있나 |
|---|---|---|
| (ㄱ) | 카운터를 `numId` 마다 두지 않고 **`abstractNumId` 마다** 둔다 | D-105 |
| (ㄴ) | 자기 `numId` 가 **그 수준에** `w:startOverride` 를 선언했고 아직 쓰지 않았으면 공유 카운터를 그 값에서 다시 시작시킨다 | D-105 |
| (ㄷ) | `%n` 은 **n 번째 수준의 현재 카운터**다 | D-76 (바뀌지 않았다) |

아래 `NUMBERING` 의 선언은 `numId` 1·5 가 같은 `abstractNumId` 0 이고,
`numId` 5 는 **`ilvl 0` 에만** `w:startOverride` 7 을 선언한다. 세 문단에
(ㄱ)(ㄴ)(ㄷ)을 차례로 대면:

| 문단 | 무엇이 일어나나 | 라벨 |
|---|---|---|
| `numId` 1 · `ilvl` 0 | (ㄱ) 공유 자리의 `ilvl 0` 이 1 | `1.` |
| `numId` 1 · `ilvl` 0 | 같은 자리가 2 | `2.` |
| `numId` 5 · `ilvl` 1 | (ㄴ) 이 문단이 쓰는 수준은 `ilvl 1` 이고 `numId` 5 는 **거기에** 선언이 없다 → 다시 시작하지 않는다. `ilvl 1` 은 처음이니 1. (ㄷ) `%1` 은 **공유 자리의 `ilvl 0`**, 곧 2 | `2.1` |

그러므로 `1.` · `2.` · `2.1` 이다.

**무엇을 잡는가.** 카운터를 `numId` 마다 되돌리면 `numId` 5 의 `ilvl 0` 이
비어 자기 선언 7 이 나와 `7.1` 이 된다. (ㄴ)의 "그 수준" 을 `%n` 이
가리키는 수준까지 넓혀도 `7.1` 이 된다. 둘 다 이 증인이 Red 로 만든다.

**D-103 과의 관계 — 기댓값이 바뀐 까닭.** 전의 기댓값은 `7.1` 이었고 근거는
"자기 선언이 **형제가 올려 둔 값**을 이긴다"(D-103)였다. 그 수는 **카운터
자리가 `numId` 마다 있다**는 전제에서 나왔고, D-105 가 그 전제를 바꿨다 —
형제가 올려 둔 값이 이제 **공유 카운터 자신**이고 D-103 의 사슬도 공유
카운터를 자기 선언보다 **앞**에 두었다 — 그 뒤의 자기 선언 단계는 닿지 않아
지웠다 (F-55). 묻는 것이 "선언이 형제를 이기는가"
에서 **"형제와 카운터를 공유하는가"** 로 옮긴 것이고, 증인을 지우거나
약하게 하지 않았다 (§6.5). 이 수가 D-105 앞 어느 상태의 출력과 같아지더라도
**근거는 위 유도**다.

코퍼스에 이 모양이 **없다** — 그러므로 이 증인이 없으면 이 정책을 지키는
검사가 0종이다. 자리의 수는 Q-69·Q-71 측정 기록이 기준 커밋과 함께 가진다.

### ⑩ 은 **자리**를 묻는다 — 표 칸 안인가 (D-106)

⑦⑧ 은 글자 없는 문단이 카운터를 올리지 않는다를 묻는데, **그 문단이 전부
표 밖**이다. ⑨ 까지의 증인 여덟이 다 그렇다 — `para()` 가 `<w:p>` 를 본문에
바로 놓고 `<w:tbl>` 을 만들지 않아서다 (**F-56**). 그래서 D-106 이 들여온
**표 칸 안/밖의 갈림**을 지키는 검사가 그 여덟만으로는 **0종**이다.

⑩ 은 **한 증인이 양쪽을 말한다** — 같은 `numId`·같은 수준의 글자 없는 문단을
**표 밖에 하나, 표 칸 안에 하나** 두고, 그 뒤 문단의 번호로 두 자리의 답을
함께 읽는다.

**기댓값을 정책 문장에서 손으로 끌어냈다.** 제품을 돌려 나온 글자를 옮기면
이 증인은 자명하게 초록이 되고 아무것도 지키지 않는다 (§6.5).

| | 쓰는 문장 | 어디 적혀 있나 |
|---|---|---|
| (ㄱ) | 번호는 **글자에 붙는다** — 글자 없는 문단은 라벨을 받지 않는다 | **D-116** |
| (ㄴ) | **표 밖**의 글자 없는 번호 문단은 카운터를 올리지 않는다 | D-102 |
| (ㄷ) | **표 칸 안**의 글자 없는 번호 문단은 카운터를 올린다 | **D-106** |
| (ㄹ) | 같은 수준이 다시 나오면 카운터가 **1 오른다** | D-76 (바뀌지 않았다) |

아래 ⑩ 의 다섯 문단은 전부 `numId` 1 · `ilvl` 0 이고, 앞 셋은 **본문**,
뒤 둘은 **표 한 칸 안**이다. 차례로 (ㄱ)…(ㄹ)을 대면:

| 문단 | 자리 | 글자 | 무엇이 일어나나 | 라벨 |
|---|---|---|---|---|
| 1 | 본문 | `A` | (ㄹ) 카운터가 1 | `1.` |
| 2 | 본문 | 없음 | (ㄱ) 라벨 없음 · (ㄴ) 카운터는 1 그대로 | — |
| 3 | 본문 | `B` | (ㄹ) 카운터가 2 | `2.` |
| 4 | **표 칸** | 없음 | (ㄱ) 라벨 없음 · **(ㄷ) 카운터가 3** | — |
| 5 | **표 칸** | `C` | (ㄹ) 카운터가 4 | `4.` |

그러므로 `1.` · `2.` · `4.` 다. **`3.` 이 빠진 자리가 (ㄷ)의 지문이고**,
`2.` 가 `3.` 이 아닌 것이 (ㄴ)의 지문이다.

**무엇을 잡는가 — 두 방향 모두다.**

| 틀린 쪽 | 나오는 라벨 |
|---|---|
| (ㄷ)을 **빼면** (표 안에서도 안 올린다 · D-106 앞) | `1.` `2.` **`3.`** |
| (ㄴ)을 **버리면** (표 밖에서도 올린다 · D-102 앞) | `1.` **`3.`** **`5.`** |

**이 자리에는 외부 오라클이 없다.** D-106 이 겨눈 코퍼스 칸에 `TOC` 결과
캐시도 Word "일반 텍스트" 정답도 없다 (Q-72 가 재서 적었다). 기댓값의 근거는
**위 유도 하나**이고, 정답이 들어오면 그것이 이 유도보다 세다.

### ⑪ 은 **선언이 언제 쓰이는가**를 묻는다 (F-58)

③ 과 ⑥ 은 선언이 **쓰이는** 자리를 묻는다. ⑪ 은 그 선언이 **한 번 쓰이고
끝나는가**를 묻는다 — 같은 실례가 **뒤에 다른 수준을 쓸 때** 그 수준의
선언이 다시 발동해 형제가 올려 둔 공유 카운터를 **버리는지** 보는 자리다.

**기댓값을 정책 문장에서 손으로 끌어냈다.** 제품을 돌려 나온 글자를 옮기면
이 증인은 자명하게 초록이 되고 아무것도 지키지 않는다 (§6.5).

| | 쓰는 문장 | 어디 적혀 있나 |
|---|---|---|
| (ㄱ) | 카운터를 **`abstractNumId` 마다** 둔다 — 형제 `numId` 는 공유한다 | D-105 |
| (ㄴ) | `w:startOverride` 선언은 **그 실례를 처음 쓰는 문단에서** 쓰인다. 그 문단이 쓰는 수준에 선언이 있으면 공유 카운터의 그 수준을 버리고 그 값에서 다시 센다 | **F-58** (D-105 의 적용 범위를 고쳤다) |
| (ㄷ) | 그 뒤의 문단에서는 **어느 수준의 선언도 다시 쓰이지 않는다** | **F-58** |
| (ㄹ) | 같은 수준이 다시 나오면 카운터가 **1 오른다** · `%n` 은 n 번째 수준의 현재 카운터다 | D-76 (바뀌지 않았다) |

아래 `NUMBERING` 에서 `numId` 1 과 6 은 같은 `abstractNumId` 0 이고,
`numId` 6 은 **`ilvl 0` 과 `ilvl 1` 둘 다**에 `w:startOverride` 1 을
선언한다. 여섯 문단에 (ㄱ)…(ㄹ)을 차례로 대면:

| 문단 | 무엇이 일어나나 | 라벨 |
|---|---|---|
| `numId` 1 · `ilvl` 0 | (ㄱ) 공유 자리의 `ilvl 0` 이 1 | `1.` |
| `numId` 1 · `ilvl` 0 | (ㄹ) 같은 자리가 2 | `2.` |
| `numId` 6 · `ilvl` 0 | (ㄴ) **`numId` 6 의 첫 문단**이고 그 수준에 선언이 있다 → 공유 자리의 2 를 버리고 1 에서 다시 센다 | `1.` |
| `numId` 1 · `ilvl` 0 | (ㄹ) 공유 자리가 2 | `2.` |
| `numId` 1 · `ilvl` 1 | 깊은 수준이 처음이니 1 · (ㄹ) `%1` 은 공유 자리의 2 | `2.1` |
| `numId` 6 · `ilvl` 1 | (ㄷ) `numId` 6 의 선언은 **셋째 문단에서 이미 쓰였다** → `ilvl 1` 의 선언은 쓰이지 않고 형제가 올려 둔 1 을 이어 2 | **`2.2`** |

그러므로 `1.` · `2.` · `1.` · `2.` · `2.1` · `2.2` 다. **마지막 줄이
`2.1` 이 아닌 것**이 (ㄷ)의 지문이고, **셋째 줄이 `3.` 이 아닌 것**이
(ㄴ)의 지문이다.

**무엇을 잡는가 — 두 방향 모두다.**

| 틀린 쪽 | 나오는 라벨 |
|---|---|
| (ㄷ)을 **버리면** — 선언을 `(numId, ilvl)` 쌍마다 한 번씩 쓴다 (F-58 앞) | 마지막이 **`2.1`** |
| (ㄴ)을 **버리면** — 선언으로 다시 시작하지 않는다 | 셋째가 **`3.`** 이고 뒤가 밀린다 |

**근거는 문서 자신의 `TOC` 결과 캐시다.** Word 가 그린 목차 줄이 그 자리의
번호를 **글자로** 들고 있고, 그 글자가 "선언은 뒤 문단에서 다시 쓰이지
않는다" 쪽이다 (Q-74 가 `dtf_annual_2024-25` 에서, Q-75 가 다른 문서의
**런 꼴 캐시**에서 쟀다 — 자리의 수는 그 측정 기록이 기준 커밋과 함께
가진다).

**⑪ 은 (B) 읽기를 가르지 않는다.** "실례를 시작할 때 **선언된 모든
수준**의 override 를 함께 적용한다" 는 읽기도 이 증인에서는 같은 라벨을
낸다 — 그 갈림은 **⑨** 가 잡는다 (실측: 그 읽기를 넣은 사본에서 ⑨ 가
`2.1` 대신 `7.1` 을 내 Red 가 된다). 한 증인이 한 갈림을 말한다.

### ⑦⑧ 의 "글자가 없다"

**런 글자를 이어 붙인 평문에 공백 아닌 글자가 하나도 없는 것**이다
(`ir0.Paragraph.text`). 그림·차트·필드만 든 번호 문단이 어느 쪽인지는
**재서 정했다** — 코퍼스 331경로의 번호 붙은 문단에서 그 세 모양이 전부
0개여서 가를 필요가 없었다 (Q-69 측정). 수는 보고에 적는다.

    PYTHONPATH=03_src python3 04_check/numcount.py

끝값: 어긋남이 없으면 0, 있으면 1.
"""

from __future__ import annotations

import atexit
import os
import shutil
import sys
import tempfile
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import parse                              # noqa: E402
from word2md.dla import numbers as _numbers            # noqa: E402
from word2md.dla import walk as _walk                   # noqa: E402


def _scratch() -> str:
    """증인 `.docx` 를 쓸 임시 디렉터리. **부를 때마다 새로** 만들고 실행이
    끝나면 지운다 — 고정 자리(`w2m_*`)에 쓰면 검사 모음 두 벌을 함께 돌릴 때
    서로의 파일을 덮어 거짓 빨간불이 난다 (Q-59a C1)."""
    where = tempfile.mkdtemp(prefix="w2m_numcount_")
    atexit.register(shutil.rmtree, where, True)
    return where


# ── 기댓값. **글자로 적는다** — 제품 상수에서 유도하지 않는다 ──────────
#
# 증인 ① — `numId` 1 과 2 가 같은 `abstractNumId` 0 을 가리킨다.
# 1 이 얕은 수준을 두 번 올린 뒤 2 가 깊은 수준을 쓴다.
KIN = ("1.", "1.1", "2.", "2.1")
# 증인 ② — `numId` 3 은 `abstractNumId` 1 이다. 앞 수준을 못 봤으므로
# 자기 선언의 `w:start`(= 1)로 채운다
ALIEN = ("1.", "1.1", "2.", "1.1")
# 증인 ③ — `numId` 4 는 `abstractNumId` 0 인데 `w:startOverride` 가 1 이다.
# 형제가 2 까지 올라가 있어도 **처음부터** 센다
RESTART = ("1.", "1.1", "2.", "1.", "1.1")
# 증인 ④ — 형제가 얕은 수준을 올리면 **깊은 수준도** 처음부터다
DEEP = ("1.", "1.1", "2.", "2.1")
# 증인 ⑥ — `numId` 5 는 `abstractNumId` 0 이고 `w:startOverride` 가 **7** 이다.
# 선언된 값에서 시작하고 거기서부터 하나씩 올라간다. 깊은 수준의 `%1` 도
# 그 값을 쓴다. **7 은 `w:start`(= 1)와 다른 수여야 한다** — 같으면 선언을
# 읽지 않아도 라벨이 같아져서 묻는 것이 사라진다
VALUE = ("7.", "7.1", "8.")
# 증인 ⑦ — 가운데 문단에 글자가 없다. 그 문단은 번호를 **받지 않고**
# 라벨이 두 개만 나온다. 카운터를 올렸다면 뒤 문단이 `3.` 이 된다
BLANK = ("1.", "2.")
# 증인 ⑧ — 글자 없는 얕은 수준 문단이 깊은 수준을 다시 시작시키지 않는다.
# 시작시켰다면 마지막이 `1.1` 이 된다
BLANK_DEEP = ("1.", "1.1", "1.2")
# 증인 ⑨ — `numId` 5 가 얕은 수준을 **한 번도 올리지 않은 채** 깊은 수준을
# 쓴다. `numId` 1 이 그 얕은 수준을 2 까지 올려 두었고 둘은 **같은
# `abstractNumId`** 이므로 `%1` 은 **공유 카운터의 2** 다. `numId` 5 의
# `w:startOverride` 7 은 `ilvl 0` 의 선언이고 이 문단이 쓰는 수준이 아니므로
# 다시 시작시키지 않는다. 카운터를 `numId` 마다 두면 `7.1` 이 된다
DECLARED = ("1.", "2.", "2.1")
# 증인 ⑩ — 글자 없는 번호 문단이 **본문에 하나, 표 칸 안에 하나** 있다.
# 본문 쪽은 카운터를 올리지 않고(ㄴ) 표 칸 쪽은 올린다(ㄷ). 그래서 셋째
# 라벨이 `3.` 을 **건너뛴** `4.` 다 — 머리말 ⑩ 의 유도표가 한 줄씩 적는다
CELL_BLANK = ("1.", "2.", "4.")
# 증인 ⑪ — `numId` 6 은 `abstractNumId` 0 이고 `ilvl 0`·`ilvl 1` **둘 다**에
# `w:startOverride` 1 을 선언한다. 그 선언은 `numId` 6 의 **첫 문단**(셋째
# 줄, `ilvl 0`)에서 쓰이고 **거기서 끝난다**. 그러므로 마지막 문단(`ilvl 1`)
# 은 선언을 다시 쓰지 않고 형제 `numId` 1 이 올려 둔 깊은 수준의 값을 이어
# `2.2` 다 — 머리말 ⑪ 의 유도표가 한 줄씩 적는다. 선언을 `(numId, ilvl)`
# 쌍마다 쓰면 마지막이 `2.1` 이 되고, 아예 다시 시작하지 않으면 셋째가 `3.`
# 이 된다
SPENT = ("1.", "2.", "1.", "2.", "2.1", "2.2")

W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
HEAD = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document %s><w:body>' % W)
TAIL = "</w:body></w:document>"
TYPES = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
         '<Types xmlns="http://schemas.openxmlformats.org/package/2006/'
         'content-types"><Default Extension="xml" ContentType='
         '"application/xml"/><Override PartName="/word/document.xml" '
         'ContentType="application/vnd.openxmlformats-officedocument.'
         'wordprocessingml.document.main+xml"/></Types>')
RELS = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/'
        '2006/relationships"><Relationship Id="rId1" Type="http://schemas.'
        'openxmlformats.org/officeDocument/2006/relationships/'
        'officeDocument" Target="word/document.xml"/></Relationships>')

# 두 수준만 선언한다. 얕은 수준은 `%1.`, 깊은 수준은 `%1.%2` —
# **깊은 수준이 얕은 수준을 가리키는 것**이 이 검사가 보는 모양이다
LEVELS = ('<w:lvl w:ilvl="0"><w:start w:val="1"/>'
          '<w:numFmt w:val="decimal"/><w:lvlText w:val="%1."/></w:lvl>'
          '<w:lvl w:ilvl="1"><w:start w:val="1"/>'
          '<w:numFmt w:val="decimal"/><w:lvlText w:val="%1.%2"/></w:lvl>')
NUMBERING = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
             '<w:numbering %s>'
             '<w:abstractNum w:abstractNumId="0">%s</w:abstractNum>'
             '<w:abstractNum w:abstractNumId="1">%s</w:abstractNum>'
             '<w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num>'
             '<w:num w:numId="2"><w:abstractNumId w:val="0"/></w:num>'
             '<w:num w:numId="3"><w:abstractNumId w:val="1"/></w:num>'
             '<w:num w:numId="4"><w:abstractNumId w:val="0"/>'
             '<w:lvlOverride w:ilvl="0"><w:startOverride w:val="1"/>'
             '</w:lvlOverride></w:num>'
             '<w:num w:numId="5"><w:abstractNumId w:val="0"/>'
             '<w:lvlOverride w:ilvl="0"><w:startOverride w:val="7"/>'
             '</w:lvlOverride></w:num>'
             '<w:num w:numId="6"><w:abstractNumId w:val="0"/>'
             '<w:lvlOverride w:ilvl="0"><w:startOverride w:val="1"/>'
             '</w:lvlOverride>'
             '<w:lvlOverride w:ilvl="1"><w:startOverride w:val="1"/>'
             '</w:lvlOverride></w:num>'
             '</w:numbering>' % (W, LEVELS, LEVELS))


# 돌린 증인의 이름. 꼬리 집계가 **세어서** 찍는다 — 수를 손으로 적으면
# 증인을 보태고 그 수를 안 고치는 길이 생긴다
SEEN: list = []


def para(num_id: str, ilvl: int, body: str) -> str:
    return ('<w:p><w:pPr><w:numPr><w:ilvl w:val="%d"/>'
            '<w:numId w:val="%s"/></w:numPr></w:pPr>'
            '<w:r><w:t xml:space="preserve">%s</w:t></w:r></w:p>'
            % (ilvl, num_id, body))


def cell(*paras: str) -> str:
    """문단들을 **표 한 칸 안**에 둔다 — 한 칸짜리 표 하나.

    `para()` 는 `<w:p>` 를 본문에 바로 놓으므로 그것만으로는 `Site.in_table`
    이 참이 되는 자리를 만들 수 없다 (F-56). 이 함수가 그 자리를 만든다.
    """
    return ('<w:tbl><w:tblGrid><w:gridCol w:w="5000"/></w:tblGrid>'
            '<w:tr><w:tc>%s</w:tc></w:tr></w:tbl>' % "".join(paras))


def _block(item) -> str:
    """계획 한 항목을 XML 로. 3-짝은 문단, 글자열은 이미 만들어진 블록이다."""
    if isinstance(item, str):
        return item
    return para(*item)


def made(name: str, body: str) -> str:
    """최소 `.docx` 를 임시 자리에 쓴다. 저장소에 파일을 넣지 않는다."""
    where = _scratch()
    path = os.path.join(where, name + ".docx")
    with zipfile.ZipFile(path, "w") as handle:
        handle.writestr("[Content_Types].xml", TYPES)
        handle.writestr("_rels/.rels", RELS)
        handle.writestr("word/document.xml", HEAD + body + TAIL)
        handle.writestr("word/numbering.xml", NUMBERING)
    return path


def labels(path: str):
    """그 문서의 `DN` 라벨 글자를 문서 순서로."""
    doc = parse.parse(path)
    sites = _walk.paragraphs(doc) + _walk.parts(doc)
    return tuple(one.text for one in _numbers.label(doc, sites))


def witness(bad: list, name: str, plan: tuple, want: tuple) -> None:
    SEEN.append(name)
    got = labels(made(name, "".join(_block(one) for one in plan)))
    print("%-28s 라벨 %s" % ("증인 " + name, list(got)))
    if got != want:
        bad.append("증인 %s — 라벨이 %s 다 (기대 %s)"
                   % (name, list(got), list(want)))


def main() -> int:
    bad: list = []
    print("%-28s %s" % ("증인", "결과"))
    # ① 형제가 앞 수준을 들고 있다
    witness(bad, "① 형제 이어짐",
            (("1", 0, "A"), ("1", 1, "B"), ("1", 0, "C"), ("2", 1, "D")),
            KIN)
    # ② 다른 추상 정의는 잇지 않는다
    witness(bad, "② 다른 추상 정의",
            (("1", 0, "A"), ("1", 1, "B"), ("1", 0, "C"), ("3", 1, "D")),
            ALIEN)
    # ③ `w:startOverride` 를 선언한 형제는 다시 시작한다
    witness(bad, "③ 재시작 선언",
            (("1", 0, "A"), ("1", 1, "B"), ("1", 0, "C"),
             ("4", 0, "D"), ("4", 1, "E")),
            RESTART)
    # ④ 형제의 깊은 수준도 다시 시작한다
    witness(bad, "④ 깊은 수준 재시작",
            (("1", 0, "A"), ("2", 1, "B"), ("1", 0, "C"), ("2", 1, "D")),
            DEEP)
    # ⑥ `w:startOverride` 의 **값**으로 시작한다
    witness(bad, "⑥ 재시작 값",
            (("5", 0, "A"), ("5", 1, "B"), ("5", 0, "C")),
            VALUE)
    # ⑦ 글자 없는 문단은 번호를 받지 않는다
    witness(bad, "⑦ 글자 없는 문단",
            (("1", 0, "A"), ("1", 0, ""), ("1", 0, "C")),
            BLANK)
    # ⑧ 글자 없는 문단은 깊은 수준을 다시 시작시키지 않는다
    witness(bad, "⑧ 글자 없음 · 깊은 수준",
            (("1", 0, "A"), ("1", 1, "B"), ("1", 0, ""), ("1", 1, "C")),
            BLANK_DEEP)
    # ⑨ 형제와 카운터를 공유한다 — 깊은 수준만 쓴 `numId` 의 `%1`
    witness(bad, "⑨ 공유 카운터",
            (("1", 0, "A"), ("1", 0, "B"), ("5", 1, "C")),
            DECLARED)
    # ⑩ 표 칸 안의 글자 없는 문단은 카운터를 올린다 — 표 밖은 올리지 않는다
    witness(bad, "⑩ 표 칸 안 · 표 밖",
            (("1", 0, "A"), ("1", 0, ""), ("1", 0, "B"),
             cell(para("1", 0, ""), para("1", 0, "C"))),
            CELL_BLANK)
    # ⑪ 선언은 그 실례를 **처음 쓰는 문단에서** 쓰이고 거기서 끝난다
    witness(bad, "⑪ 선언은 실례마다 한 번",
            (("1", 0, "A"), ("1", 0, "B"), ("6", 0, "C"),
             ("1", 0, "D"), ("1", 1, "E"), ("6", 1, "F")),
            SPENT)

    print()
    if bad:
        for one in bad:
            print("  " + one)
        print("증인 %d · 어긋남 %d건" % (len(SEEN), len(bad)))
        return 1
    print("증인 %d · 어긋남 0건" % len(SEEN))
    return 0


if __name__ == "__main__":
    sys.exit(main())
