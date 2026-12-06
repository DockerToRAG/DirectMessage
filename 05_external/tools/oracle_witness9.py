# -*- coding: utf-8 -*-
"""증인 ⑨ 의 합성 `.docx` 를 **사람이 Word 로 열 수 있는 자리**에 쓴다.

까닭: `04_check/numcount.py` 의 증인은 임시 자리(`tempfile.gettempdir()`)에
만들어졌다 지워진다. 사용자가 Word "일반 텍스트" 로 저장해 **정답**을 만들려면
파일이 남아 있어야 한다.

**검사기가 아니다.** 아무것도 판정하지 않고 파일 하나를 쓴다. `numcount` 의
`made()`·`para()` 를 그대로 불러 쓰므로 **증인과 같은 바이트**가 나온다 —
베낀 것이 아니다.

증인 ⑨ 의 짜임 (`numcount.py` 머리말의 유도와 같다):

| 문단 | `numId` | `ilvl` | 글자 |
|---|---|---|---|
| 1 | 1 | 0 | `A` |
| 2 | 1 | 0 | `B` |
| 3 | **5** | **1** | `C` |

`numId` 1·5 는 같은 `abstractNumId` 0 이고, `numId` 5 는 **`ilvl 0` 에만**
`w:startOverride` 7 을 선언한다.

    PYTHONPATH=03_src python3 05_external/tools/oracle_witness9.py [내놓을 자리]

기본 자리는 `05_external/data/witness/` 다 (`05_external/data` 는 git 밖이다).
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "04_check"))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

import numcount  # noqa: E402  (자리를 맞춘 뒤에 불러야 한다)

# 증인 ⑨ 와 **같은 계획**이다 — `numcount.main()` 의 그 줄에서 옮겼다
PLAN = (("1", 0, "A"), ("1", 0, "B"), ("5", 1, "C"))
WANT = numcount.DECLARED


def main() -> int:
    where = (sys.argv[1] if len(sys.argv) > 1
             else os.path.join(ROOT, "05_external", "data", "witness"))
    os.makedirs(where, exist_ok=True)

    body = "".join(numcount.para(num_id, ilvl, text)
                   for num_id, ilvl, text in PLAN)
    made = numcount.made("witness9_shared_counter", body)
    out = os.path.join(where, "witness9_shared_counter.docx")
    shutil.copyfile(made, out)

    print("증인 ⑨ 를 썼다")
    print("  자리        %s" % out)
    print("  문단        %s" % " · ".join(
        "numId=%s ilvl=%d 글자=%s" % one for one in PLAN))
    print("  지금 기댓값  %s" % " ".join(WANT))
    print()
    print("Word 로 열어 **일반 텍스트(.txt)** 로 저장하고 다음 이름으로 둬라:")
    print("  %s" % os.path.join(where, "witness9_shared_counter.txt"))
    print()
    print("그 파일의 세 줄이 Word 가 낸 번호다. 지금 기댓값과 다르면")
    print("`04_check/numcount.py` 의 `DECLARED` 와 머리말의 유도를 고쳐야 한다.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
