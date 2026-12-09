# -*- coding: utf-8 -*-
"""한 문서의 항목 사다리 표식을 **문서 순서로 늘어놓는다** (D-110 · Q-81 §10).

감독이 작업자의 어긋남 판정을 눈으로 확인하는 데 쓴 도구다. 세지 않고
**보여 준다** — 실패를 만들지 않는 출력 도구이고 검사가 아니다.

재는 방향: **문단 머리에 사다리 꼴이 오는 자리만** 찍는다.
  - 찍지 않는 것: 문단 중간의 표식 · `w:numPr` 로만 번호가 붙은 문단
    (글자가 없으므로 꼴로 잡히지 않는다) · 표 칸 안의 중첩 깊이
  - 따라서 이 도구의 출력은 **중첩 구조가 아니라 등장 순서**다.
    D-110 이 적은 대로 등장 순서는 중첩이 아니다 — 이 도구로
    "어긋났다" 를 결론낼 수 없고, 작업자의 판정을 **열어 보는** 데만 쓴다

쓰는 법:  python3 -I 05_external/tools/q81_ladder_seq.py <문서.docx>
"""
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
HAN = "가나다라마바사아자차카타파하"
STEP = [
    ("1.", re.compile(r"^\s*\d+\.(?!\d)\s")),
    ("가.", re.compile(r"^\s*[" + HAN + r"]\.\s")),
    ("1)", re.compile(r"^\s*\d+\)\s")),
    ("가)", re.compile(r"^\s*[" + HAN + r"]\)\s")),
    ("(1)", re.compile(r"^\s*\(\d+\)\s")),
    ("(가)", re.compile(r"^\s*\([" + HAN + r"]\)\s")),
]


def main():
    if len(sys.argv) != 2:
        sys.stderr.write(__doc__)
        return 2
    with zipfile.ZipFile(sys.argv[1]) as zf:
        root = ET.fromstring(zf.read("word/document.xml"))
    count = 0
    for para in root.iter(W + "p"):
        text = "".join(node.text or "" for node in para.iter(W + "t"))
        for name, pattern in STEP:
            if pattern.match(text):
                count += 1
                print("%4d  %-4s  %s" % (count, name, text.strip()[:58]))
                break
    print("--- 사다리 꼴 자리 %d개 ---" % count)
    return 0


if __name__ == "__main__":
    sys.exit(main())
