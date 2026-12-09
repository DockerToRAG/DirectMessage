# -*- coding: utf-8 -*-
"""`(n)` 꼴 자리가 **목록 표식인가**를 센다 (D-110 · Q-81 §10).

사다리의 다섯째 단계 `(1)` 을 글자꼴로 집으면 전화번호와 평가 등급이
목록이 된다. 그 오염의 크기를 재는 도구다.

잣대: **목록 표식이면 1 에서 시작해 +1 로 오르는 런을 이룬다.**
런에서 벗어난 자리를 "고아" 로 센다. 전화번호 꼴과 값 > 50 은
고아의 **부분집합**으로 따로 찍는다 — 고아의 원인을 보이기 위한 것이고
이 둘을 더해도 고아가 되지 않는다.

재는 방향 (§6.6):
  - **양쪽을 같은 표에 찍는다** — 런에 속한 자리와 런 밖 자리를 모두
    세고, 한쪽이 0 이어도 칸을 비우지 않는다
  - **세지 않는 것**: `w:numPr` 로 번호가 붙어 글자에 `(n)` 이 없는
    문단. 그런 자리는 이 도구에 보이지 않으므로 **분모는 "꼴로 잡히는
    자리" 이고 "목록 자리 전체" 가 아니다**
  - 런 잣대는 **하한**이다. `(1) (2) (3)` 꼴로 오르는 전화번호 목록이
    있으면 깨끗한 런으로 보인다. 즉 이 도구는 오염을 **적게** 센다

쓰는 법:  python3 -I 05_external/tools/q81_paren_contam.py <경로목록.txt>
"""
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
PAREN = re.compile(r"^\s*\((\d+)\)\s")
PHONE = re.compile(r"^\s*\(\d{3}\)\s*\d{3}[-‐-―]\d{4}")
BIG = 50


def sites(path):
    """문단 머리가 `(n)` 인 자리를 문서 순서로 돌려준다."""
    try:
        with zipfile.ZipFile(path) as zf:
            root = ET.fromstring(zf.read("word/document.xml"))
    except Exception:
        return None
    found = []
    for para in root.iter(W + "p"):
        text = "".join(node.text or "" for node in para.iter(W + "t"))
        match = PAREN.match(text)
        if match:
            found.append((int(match.group(1)), bool(PHONE.match(text))))
    return found


def main():
    if len(sys.argv) != 2:
        sys.stderr.write(__doc__)
        return 2
    paths = [line.strip() for line in open(sys.argv[1]) if line.strip()]
    total = in_run = orphan = phone = big = 0
    docs_any = docs_clean = 0
    for path in paths:
        found = sites(path)
        if not found:
            continue
        docs_any += 1
        expect = 1
        bad = 0
        for value, is_phone in found:
            total += 1
            if is_phone:
                phone += 1
            if value > BIG:
                big += 1
            if value == expect:
                in_run += 1
                expect += 1
            elif value == 1:
                in_run += 1
                expect = 2
            else:
                orphan += 1
                bad += 1
                expect = 1
        if bad == 0:
            docs_clean += 1
    if not total:
        print("`(n)` 꼴 자리가 0 이다 — 분모가 없다")
        return 0
    print("=== `(n)` 자리 오염 (꼴이 나온 문서 %d / 받은 경로 %d) ==="
          % (docs_any, len(paths)))
    print("  전체 자리            %6d" % total)
    print("  오름차순 런에 속한다  %6d   (%.1f%%)"
          % (in_run, 100.0 * in_run / total))
    print("  런 밖 (고아)         %6d   (%.1f%%)"
          % (orphan, 100.0 * orphan / total))
    print("    그중 전화번호 꼴    %6d" % phone)
    print("    그중 값 > %-2d       %6d" % (BIG, big))
    print("  고아가 0 인 문서      %6d / %d" % (docs_clean, docs_any))
    return 0


if __name__ == "__main__":
    sys.exit(main())
