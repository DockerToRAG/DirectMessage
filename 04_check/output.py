# -*- coding: utf-8 -*-
"""산출물 최신성 — **커밋된 `08_output/` 이 지금 코드의 출력과 같은가.**

## 왜 필요했는가

`08_output/*.dla.txt` 세 개가 `dla-v1.2`(Quote 라벨) 이후 **갱신되지 않은
채로 커밋돼 있었다.** 아무 검사도 그것을 보지 않았다.

```text
labels.py   Λ 스냅샷을 본다        — 04_check/snapshots/ 를 본다
golden.py   정답지와 대조한다      — 08_output/md/ 를 **입력으로** 쓴다
emitted.py  I8 을 본다            — 그 자리에서 다시 만들어 쓴다
```

`golden.py` 가 `08_output/md/` 를 **입력으로** 쓰는 것이 함정이었다. 산출물이
낡으면 채점이 **낡은 출력을 채점**하고, 그래도 통과한다. 검토용 산출물과
검사 입력이 같은 자리에 있으면 이 사각지대가 생긴다. 그 뒤 `golden.py` 도
그 자리에서 변환한다 — 어떤 검사도 이 산출물을 입력으로 쓰지 않는다 (D-23).

## 저장소에는 없다 (D-26)

이 산출물은 **추적하지 않는다.** 기밀 표시가 있는 픽스처의 전문이 Markdown
과 PNG 로 공개되는 것을 막기 위해서다. 그래서 이 검사는 **산출물이 하나도
없으면 통과**한다 — 복제한 사람에게는 검사할 대상이 없고, 없는 것이 정상이기
때문이다.

하나라도 있으면 전부 대조한다. 반쯤 만들다 만 상태는 **낡은 것과 같으므로**
그대로 실패시킨다.

## 어떻게 보는가

생성 함수를 **직접 불러** 그 자리에서 만든 것과 커밋된 파일을 바이트로
견준다. 임시 디렉터리에 쓰지 않는다 — 쓰지 않으면 치울 것도 없고, 쓰기
과정이 결과에 끼어들 자리도 없다.

```text
08_output/<이름>.dla.txt          08_output/emit.py 의 render()
08_output/md/<이름>/<이름>.md     word2md.__main__.convert() 의 첫째
08_output/md/<이름>/media/*       convert() 의 둘째 (바이트)
```

**남는 파일도 본다.** `.docx` 가 지워졌는데 산출물이 남아 있으면 그것도
낡음이다.

    PYTHONPATH=03_src python3 04_check/output.py
"""

from __future__ import annotations

import glob
import importlib.util
import os
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md.__main__ import convert                   # noqa: E402

HERE = os.path.join(ROOT, "08_output")


def _dump():
    """`08_output/emit.py` 를 **그 파일에서** 읽어 온다.

    모듈 이름을 `word2md.emit` 과 다르게 준다 — 같은 이름이면 서로를 덮는다.
    """
    spec = importlib.util.spec_from_file_location(
        "dla_dump", os.path.join(HERE, "emit.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _docs():
    """`08_output/emit.py` 와 **같은 규칙**으로 찾는다 (`00_test/**/*.docx`)."""
    out = []
    for path in sorted(glob.glob(os.path.join(ROOT, "00_test", "**",
                                              "*.docx"), recursive=True)):
        if os.path.basename(path).startswith("~$"):
            continue
        case = unicodedata.normalize("NFC",
                                     os.path.basename(path))[:-len(".docx")]
        out.append((case, path))
    return out


def _same(path: str) -> str:
    """경로를 **NFC 로 맞춘다.** 비교에만 쓴다.

    macOS 의 파일시스템은 한글 이름을 NFD 로 돌려주고 우리가 만드는 경로는
    NFC 다. 정규화하지 않으면 같은 파일이 **남는 파일**로 보고된다 — 실측으로
    한글 이름 5 개가 전부 오탐이었다.
    """
    return unicodedata.normalize("NFC", path)


def _read(path: str, binary: bool = False):
    if not os.path.exists(path):
        return None
    with open(path, "rb" if binary else "r",
              encoding=None if binary else "utf-8") as handle:
        return handle.read()


def main(argv=()) -> int:
    dump = _dump()
    docs = _docs()
    stale = []
    seen = set()
    present = 0

    print("%-28s %-10s %-10s %s" % ("문서", "dla.txt", "md", "media"))
    for case, path in docs:
        marks = []

        want = dump.render(path)
        here = os.path.join(HERE, case + ".dla.txt")
        seen.add(_same(here))
        got = _read(here)
        if got is None:
            marks.append("없음")
            stale.append("%s.dla.txt 가 없다" % case)
        elif got != want:
            present += 1
            marks.append("**다름**")
            stale.append("%s.dla.txt 가 지금 코드의 출력과 다르다" % case)
        else:
            present += 1
            marks.append("같음")

        text, blobs = convert(path)
        here = os.path.join(HERE, "md", case, case + ".md")
        seen.add(_same(here))
        got = _read(here)
        if got is None:
            marks.append("없음")
            stale.append("md/%s/%s.md 가 없다" % (case, case))
        elif got != text:
            present += 1
            marks.append("**다름**")
            stale.append("md/%s/%s.md 가 지금 코드의 출력과 다르다"
                         % (case, case))
        else:
            present += 1
            marks.append("같음")

        bad = 0
        for name, blob in sorted(blobs.items()):
            here = os.path.join(HERE, "md", case, os.path.basename(name))
            if os.path.sep not in name:
                here = os.path.join(HERE, "md", case, name)
            else:
                here = os.path.join(HERE, "md", case, *name.split("/"))
            seen.add(_same(here))
            if _read(here, binary=True) != blob:
                bad += 1
                stale.append("md/%s/%s 의 바이트가 다르다" % (case, name))
        marks.append("%d개%s" % (len(blobs), " **%d 다름**" % bad if bad
                                else ""))
        print("%-28s %-10s %-10s %s" % (case[:28], marks[0], marks[1],
                                        marks[2]))

    # **남는 파일.** `.docx` 가 지워졌는데 산출물이 남은 경우다
    found = set(glob.glob(os.path.join(HERE, "*.dla.txt")))
    found |= set(p for p in glob.glob(os.path.join(HERE, "md", "**", "*"),
                                      recursive=True) if os.path.isfile(p))
    extra = sorted(p for p in found if _same(p) not in seen)
    for path in extra:
        stale.append("%s 는 어느 문서의 산출물도 아니다"
                     % os.path.relpath(path, ROOT))

    print()
    if not present:
        # **하나도 없다.** 저장소에 두지 않기로 했으므로(D-26) 이것이 정상이다
        print("산출물이 없다 — 저장소에 두지 않는다 (D-26).")
        print("검토하려면 `sh 08_output/regen.sh && sh 08_output/regen_md.sh`")
        return 0
    if not stale:
        print("산출물 %d문서 · 낡은 자리 0" % len(docs))
        return 0
    print("── 낡은 자리 ──")
    for line in stale:
        print("   %s" % line)
    print()
    print("**낡은 산출물은 사람이 낡은 출력을 검토하게 한다** — 어떤 검사도")
    print("`08_output/` 을 입력으로 쓰지 않는다 (D-23 · `golden.py` 도 그 자리에서")
    print("변환한다). `sh 08_output/regen.sh && sh 08_output/regen_md.sh` 로 다시 만든다.")
    print("낡은 자리 %d" % len(stale))
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
