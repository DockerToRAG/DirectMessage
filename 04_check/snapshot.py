# -*- coding: utf-8 -*-
"""IR₀ 스냅샷 — 전사가 조용히 바뀌지 않는지 본다.

## 두 겹으로 둔다

**전체 JSON 3문서** — 차이를 **읽을 수 있게** 하기 위한 것이다. 해시만 두면
"바뀌었다" 는 알고 "무엇이" 는 모른다. 기능이 겹치지 않게 골랐다:

    04_원가_에너지_분석     차트 · 다수준 범주 캐시 · 셀 안의 차트
    02_품질불량_분석보고서   차트 · caption 스타일
    L2_math_spec          블록/인라인 수식 · 표 셀 안의 수식

**해시 10문서** — 전부 덮기 위한 것이다. 전체 JSON 은 10문서에 1.7 MB 라
저장소를 부풀린다. 해시는 `SHA-256` 64 글자다.

## 갱신

    PYTHONPATH=03_src python3 04_check/snapshot.py --update

**스냅샷이 틀렸다고 판단되면 갱신하기 전에 왜 바뀌었는지 적는다.** 통과를
목적으로 갱신하면 전사 회귀를 놓친다 — 스냅샷의 유일한 쓸모가 그것이다.
"""

from __future__ import annotations

import dataclasses
import glob
import hashlib
import os
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import parse, serialize                   # noqa: E402

HERE = os.path.join(ROOT, "04_check", "snapshots")
MANIFEST = os.path.join(HERE, "hashes.txt")

# 전체 JSON 을 두는 문서. 기능이 겹치지 않게 골랐다 (머리말 참조)
#
# **NFC 로 정규화해서 비교한다.** macOS 파일명은 NFD 이고 파이썬 문자열 상수는
# NFC 라 그냥 비교하면 한글 이름이 안 맞는다 — 실측으로 겪었다.
FULL = tuple(unicodedata.normalize("NFC", x) for x in
             ("04_원가_에너지_분석", "02_품질불량_분석보고서", "L2_math_spec"))


def _docs():
    found = glob.glob(os.path.join(ROOT, "00_test", "**", "*.docx"),
                      recursive=True)
    return sorted(p for p in found
                  if not os.path.basename(p).startswith("~$"))


def _case(path: str) -> str:
    return unicodedata.normalize("NFC",
                                 os.path.basename(path)[:-len(".docx")])


def _render(path: str) -> str:
    """IR₀ JSON. **`source`(파일 이름)는 NFC 로 고쳐 찍는다** (Q-32).

    `source` 는 디스크의 이름 바이트 그대로다(`parse`). 같은 문서도 macOS
    작업 트리에서는 NFD 로, `git archive` · 워크트리 사본에서는 NFC 로 풀려
    바이트가 다르다 — 전사가 바뀐 것이 아닌데 스냅샷이 빨간불이 된다. 케이스
    이름(`_case`)을 NFC 로 고치는 것과 같은 까닭이다.
    """
    doc = parse.parse(path)
    doc = dataclasses.replace(
        doc, source=unicodedata.normalize("NFC", doc.source))
    return serialize.to_json(doc)


def _update() -> int:
    lines = []
    for path in _docs():
        case = _case(path)
        text = _render(path)
        digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
        lines.append("%s  %s" % (digest, case))
        if case in FULL:
            with open(os.path.join(HERE, case + ".ir0.json"), "w",
                      encoding="utf-8", newline="\n") as handle:
                handle.write(text)
            print("  전체  %s" % case)
        else:
            print("  해시  %s" % case)
    with open(MANIFEST, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(lines) + "\n")
    print("스냅샷 %d개 갱신" % len(lines))
    return 0


def main(argv) -> int:
    if "--update" in argv:
        return _update()
    if not os.path.exists(MANIFEST):
        print("스냅샷이 없다. --update 로 만든다")
        return 1
    with open(MANIFEST, "r", encoding="utf-8") as handle:
        want = dict(reversed(line.split("  ", 1))
                    for line in handle.read().splitlines() if line)
    bad = 0
    for path in _docs():
        case = _case(path)
        text = _render(path)
        digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
        if case not in want:
            print("  %-26s 스냅샷 없음" % case[:26])
            bad += 1
            continue
        if want[case] != digest:
            print("  %-26s **다름**  %s → %s"
                  % (case[:26], want[case][:12], digest[:12]))
            bad += 1
            full = os.path.join(HERE, case + ".ir0.json")
            if os.path.exists(full):
                with open(full, "r", encoding="utf-8") as handle:
                    old = handle.read().splitlines()
                new = text.splitlines()
                for n, (a, b) in enumerate(zip(old, new), 1):
                    if a != b:
                        print("     첫 차이 %d행: %r → %r"
                              % (n, a.strip()[:40], b.strip()[:40]))
                        break
                else:
                    print("     줄 수 %d → %d" % (len(old), len(new)))
            continue
        print("  %-26s 같음" % case[:26])
    print()
    print("스냅샷: %s" % ("전부 같음" if not bad else "**%d개 다름**" % bad))
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
