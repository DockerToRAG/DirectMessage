# -*- coding: utf-8 -*-
"""I8(잎 보존)을 **계측기 결함을 중화하고** 다시 잰다.

`04_check/emitted.py:_flat` 의 `_MATH` 는 `\\$[^$\\n]*\\$` 다. 달러 금액이
한 줄에 둘 있으면 **그 사이 글자를 수식으로 보고 지운다.** 실측:
`finance_019` 의 `| $220 million | $655 million |` 이 `|655million|` 이
되어 잎 44 개가 거짓으로 어긋났다.

4 케이스 코퍼스에는 달러 금액이 없어서 이 결함이 드러난 적이 없다.

두 번째 결함도 같은 함수에 있다. `_flat` 은 `**` · `` ` `` · `\|` 같은
Emitter 표기를 지우지만 **인용 표지 `>` 는 지우지 않는다.** 인용 블록의
문단 경계에서 `>` 가 글자 사이에 남아 잎이 끊긴다. 실측: `d70ca03f…`
(상원 회의록)의 `body[160]` 은 511자 잎인데 출력에 **전부 순서대로 있고**
문단 경계의 `>>` 때문에 어긋남으로 세졌다.

**`04_check/emitted.py` 를 고치지 않는다** (과제 규칙 3). 여기서 변형을
만들어 세 값을 **나란히** 낸다.

또 하나를 가른다 — 어긋남에는 두 가지가 있다.

    없음      출력 어디에도 없다            → 글자를 잃었다
    순서      있는데 커서보다 앞에 있다     → 순서가 뒤집혔다

## 세는 갈래 — **손실 쪽만** (AGENTS.md §6.6)

0번(없음)과 순서 어긋남은 센다. **2번 이상(중복)은 세지 않는다** —
부분열로 보므로 같은 글자가 두 번 나가도 첫 자리에서 맞고 커서가 넘어간다.
계측기 결함을 중화해도 **그 빈자리는 그대로 남는다.**
"""

from __future__ import annotations

import importlib.util
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import parse                                   # noqa: E402


def _emitted():
    path = os.path.join(ROOT, "04_check", "emitted.py")
    spec = importlib.util.spec_from_file_location("check_emitted", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


_QUOTE = re.compile(r"^\s*>+\s?", re.M)


def measure(em, src: str, markdown: str, block_math_only: bool,
            strip_quote: bool = False) -> dict:
    saved = em._MATH
    if block_math_only:
        em._MATH = re.compile(r"\$\$.*?\$\$")
    if strip_quote:
        markdown = _QUOTE.sub("", markdown)
    try:
        doc, labels, result, leaves = em._leaves(parse.parse(src))
        del doc, labels, result
        page = em._flat(markdown)
        cursor = {"body": 0, "notes": 0}
        absent, disorder = [], []
        for family, path, body in leaves:
            where = page.find(body, cursor[family])
            if where < 0:
                (disorder if page.find(body) >= 0 else absent).append(
                    [path, body[:70]])
                continue
            cursor[family] = where + len(body)
    finally:
        em._MATH = saved
    return {"leaves": len(leaves), "absent": absent, "disorder": disorder}


def main(argv) -> int:
    em = _emitted()
    from word2md.__main__ import convert                    # noqa: PLC0415
    rows = []
    print("%-26s %6s  %-16s %-16s %s"
          % ("문서", "잎", "원래 계측기", "$$ 만 수식", "+ 인용표지 제거"))
    for src in argv:
        name = os.path.basename(src)
        try:
            markdown, _ = convert(src)
        except BaseException as exc:                        # noqa: BLE001
            print("%-26s  변환 실패 %s" % (name[:26], type(exc).__name__))
            continue
        old = measure(em, src, markdown, False)
        new = measure(em, src, markdown, True)
        fix = measure(em, src, markdown, True, strip_quote=True)
        rows.append({"src": name, "leaves": old["leaves"],
                     "old": {"absent": len(old["absent"]),
                             "disorder": len(old["disorder"])},
                     "new": {"absent": len(new["absent"]),
                             "disorder": len(new["disorder"])},
                     "fix": {"absent": len(fix["absent"]),
                             "disorder": len(fix["disorder"])},
                     "absent_examples": fix["absent"][:8],
                     "disorder_examples": fix["disorder"][:8]})
        print("%-26s %6d  없음%-3d 순서%-4d  없음%-3d 순서%-4d  없음%-3d 순서%-3d"
              % (name[:26], old["leaves"], len(old["absent"]),
                 len(old["disorder"]), len(new["absent"]),
                 len(new["disorder"]), len(fix["absent"]),
                 len(fix["disorder"])))
    dest = os.path.join(ROOT, "05_external", "results", "i8.json")
    json.dump(rows, open(dest, "w", encoding="utf-8"), ensure_ascii=False,
              indent=1)
    print("→", os.path.relpath(dest, ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
