"""검증자의 독립 코드 — TOC 결과 캐시를 원문에서 직독한다.

제품(03_src)을 import 하지 않는다. zipfile + xml.etree 만 쓴다.
한 TOC 항목 = `w:hyperlink w:anchor` 가 걸린 문단. 그 문단의 평문에서
맨 앞 번호꼴(`1` · `2.3` · `A.1`)을 떼고 나머지에서 제목 글자를 뽑는다.

출력: TSV  anchor \t 번호 \t 제목
"""
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def para_text(p):
    out = []
    for node in p.iter():
        if node.tag == W + "t":
            out.append(node.text or "")
        elif node.tag == W + "tab":
            out.append("\t")
        elif node.tag in (W + "br", W + "cr"):
            out.append("\n")
    return "".join(out)


def main(path):
    z = zipfile.ZipFile(path)
    root = ET.fromstring(z.read("word/document.xml"))
    rows = []
    for p in root.iter(W + "p"):
        anchors = [h.get(W + "anchor") for h in p.iter(W + "hyperlink")
                   if h.get(W + "anchor")]
        if not anchors:
            continue
        txt = para_text(p)
        # 항목 글자: "2.2\tSummary …\t12"  또는 "2.2 Summary … 12"
        m = re.match(r"^\s*([0-9A-Za-z]+(?:\.[0-9A-Za-z]+)*)[\.\)]?[\t ]+(.*)$",
                     txt)
        if not m:
            rows.append((anchors[0], "", txt.strip()))
            continue
        num, rest = m.group(1), m.group(2)
        # 꼬리의 쪽 번호와 점선을 떼낸다
        rest = re.split(r"\t", rest)[0]
        rest = re.sub(r"[\s\.]*[0-9ivxlc]+\s*$", "", rest).strip()
        rows.append((anchors[0], num, rest))
    for a, n, t in rows:
        print("%s\t%s\t%s" % (a, n, t))


if __name__ == "__main__":
    main(sys.argv[1])
