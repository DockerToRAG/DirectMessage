# -*- coding: utf-8 -*-
"""Λ 동결 — **DLA v1 의 라벨이 조용히 바뀌지 않는지 본다.**

`04_check/snapshot.py` 가 IR₀ 전사를 지키듯, 이 검사는 **DLA 의 산출물**을
지킨다. 둘은 층이 다르고 갱신 정책도 다르다.

## 왜 전문을 두는가

해시만 두면 "바뀌었다" 는 알고 **"무엇이"** 는 모른다. Λ 는 934 줄이라
전문을 그대로 두어도 저장소를 부풀리지 않고, `git diff` 가 바뀐 라벨을
한 줄씩 보여 준다. 그것이 이 검사의 유일한 쓸모다.

## 담는 것

    case | path | tag | detail | attrs

`text` 는 담지 않는다. 글자 보존은 [I1](../02_docs/spec/invariants.md#i1)의
일이고, 여기 넣으면 전사가 바뀔 때마다 Λ 스냅샷이 같이 흔들려 **무엇이
바뀌었는지** 가 다시 흐려진다.

`attrs` 를 담는 이유는 Λ 집계가 `attrs` 를 포함하기 때문이다. 태그만 담으면
`with_text` 639 건 같은 변화가 스냅샷을 그대로 통과한다.

## 갱신 — **Emitter 출력에서 발견된 결함으로만**

`dla-v1` 태그 시점으로 동결했다. 이후 DLA 를 바꾸는 근거는 하나뿐이다:
**Emitter 가 낸 Markdown 에서 결함이 관측되는 것.**

"더 나아 보여서" 나 "이 문서에서는 이게 맞아서" 로 바꾸지 않는다. 그렇게
바꾸기 시작하면 동결의 의미가 사라지고, 라벨이 문서마다 조금씩 손질된다.

    PYTHONPATH=03_src python3 04_check/labels.py --update

갱신할 때는 **어느 Emitter 출력의 어느 결함 때문인지** 를 커밋 메시지에
적는다. 적지 못하면 바꾸지 않는다.

사용법:

    PYTHONPATH=03_src python3 04_check/labels.py
"""

from __future__ import annotations

import glob
import os
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import parse                                # noqa: E402
from word2md.dla import pipeline                         # noqa: E402

# 파일 이름에 버전을 박지 않는다 — 동결 지점은 **git 태그**가 말한다
# (`dla-v1` · `dla-v1.1` …). 이름에 버전을 두면 태그가 올라갈 때마다 이름이
# 거짓이 되거나 파일이 늘어난다.
FROZEN = os.path.join(ROOT, "04_check", "snapshots", "dla.labels.txt")


def _docs():
    found = glob.glob(os.path.join(ROOT, "00_test", "**", "*.docx"),
                      recursive=True)
    return sorted(p for p in found
                  if not os.path.basename(p).startswith("~$"))


def _case(path: str) -> str:
    return unicodedata.normalize("NFC",
                                 os.path.basename(path)[:-len(".docx")])


def _render() -> str:
    """Λ 전문을 문서 순서로. 결정적이다."""
    lines = []
    for path in _docs():
        case = _case(path)
        for node in pipeline.run(parse.parse(path)).refined:
            lines.append("%s | %s | %s | %s | %s"
                         % (case, node.path, node.tag, node.detail or "-",
                            ",".join("%s=%s" % kv for kv in node.attrs)
                            or "-"))
    return "\n".join(lines) + "\n"


def _update() -> int:
    text = _render()
    with open(FROZEN, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    print("Λ 스냅샷 갱신 — %d줄" % len(text.splitlines()))
    print("**커밋 메시지에 어느 Emitter 출력의 어느 결함 때문인지 적는다.**")
    return 0



def _tuned() -> None:
    """**과적합 노출을 한자리에 모은다.**

    규칙이 어느 픽스처를 보고 만들어졌는지는 모듈마다 `TUNED_ON` 에 적혀
    있다. 모듈별로 흩어 두면 **한 픽스처가 여러 규칙의 근거로 올라온 것**이
    보이지 않는다 — 그때가 일반 규칙이 아니라 그 픽스처의 사본을 쓰고 있다는
    신호이고, 그것을 보는 것이 이 표의 유일한 쓸모다.
    """
    # **모듈 목록을 손으로 적으면 새 모듈이 조용히 빠진다** — `pages`
    # 가 그렇게 빠져 있었고 `sample` 이 떠받치는 자리가 다섯인데 셋으로
    # 보였다 (Q-07 이 찾았다). 그래서 `dla/` 를 훑어 `TUNED_ON` 을 가진
    # 모듈을 **전부** 모은다
    import importlib                                        # noqa: PLC0415
    import pkgutil                                          # noqa: PLC0415
    from word2md import dla                                 # noqa: PLC0415
    books = []
    for info in sorted(pkgutil.iter_modules(dla.__path__),
                       key=lambda one: one.name):
        module = importlib.import_module("word2md.dla." + info.name)
        got = getattr(module, "TUNED_ON", None)
        if got:
            books.append((info.name, got))
    count = {}
    print("── tuned_on — 어느 픽스처를 보고 만든 규칙인가 ──")
    for where, book in books:
        for rule in sorted(book):
            print("   %-10s %-26s %s"
                  % (where, rule, " · ".join(book[rule])))
            for one in book[rule]:
                count[one] = count.get(one, 0) + 1
    heavy = sorted(k for k in count if count[k] >= 2)
    print()
    if heavy:
        print("   **규칙 둘 이상의 근거가 된 픽스처**")
        for one in heavy:
            print("      %-26s %d개 규칙" % (one, count[one]))
        print("   한 픽스처가 여러 규칙을 떠받치면 그 규칙들은 **서로 독립이")
        print("   아니다.** 그 문서가 바뀌면 함께 흔들린다")
    else:
        print("   규칙 둘 이상의 근거가 된 픽스처 없음")


def main(argv) -> int:
    if "--update" in argv:
        return _update()
    if not os.path.exists(FROZEN):
        print("Λ 스냅샷이 없다. --update 로 만든다")
        return 1
    with open(FROZEN, "r", encoding="utf-8") as handle:
        old = handle.read().splitlines()
    new = _render().splitlines()

    if old == new:
        print("Λ 동결 — 같음 (%d줄, %d문서)" % (len(new), len(_docs())))
        print()
        _tuned()
        return 0

    before = {line.split(" | ")[0] + "|" + line.split(" | ")[1]: line
              for line in old}
    after = {line.split(" | ")[0] + "|" + line.split(" | ")[1]: line
             for line in new}
    gone = sorted(set(before) - set(after))
    born = sorted(set(after) - set(before))
    moved = sorted(k for k in set(before) & set(after)
                   if before[k] != after[k])

    print("Λ 동결 — **다름** (%d줄 → %d줄)" % (len(old), len(new)))
    for key in moved[:12]:
        print("   변경 %s" % key)
        print("      %s" % before[key])
        print("      %s" % after[key])
    for key in gone[:6]:
        print("   사라짐 %s" % key)
    for key in born[:6]:
        print("   생김   %s" % key)
    total = len(moved) + len(gone) + len(born)
    if total > 24:
        print("   … 외 %d건" % (total - 24))
    print()
    print("Λ 변경 %d건 (변경 %d · 사라짐 %d · 생김 %d)"
          % (total, len(moved), len(gone), len(born)))
    print("**DLA 는 Emitter 출력에서 발견된 결함으로만 바꾼다.** 근거가 있으면")
    print("`--update` 로 갱신하고 커밋 메시지에 그 결함을 적는다.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
