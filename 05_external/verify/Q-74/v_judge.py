"""검증자의 독립 판정기 — 제품을 import 하지 않는다.

캐시: 원문 `word/document.xml` 의 `w:hyperlink/@w:anchor` 가 걸린 문단에서
      번호와 제목 글자를 뗀다 (`zipfile` + `xml.etree`).
우리 값: 제품이 **낸 마크다운 바이트**에서 제목 줄의 번호를 읽는다.
짝: 캐시 순서와 출력 순서가 **둘 다 문서 순서**이므로 제목 글자로
    **앞으로만 가는** 정렬을 한다 (같은 제목이 여러 번 나오는 것에 안전하다).

사용: python3 -I v_judge.py <docx> <md>
"""
import re
import sys
import unicodedata
import zipfile
import xml.etree.ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
NUM = re.compile(r"^[0-9]+(?:\.[0-9]+)*$")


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


def norm(s):
    s = unicodedata.normalize("NFC", s)
    s = s.replace(" ", " ").replace("‑", "-")
    s = re.sub(r"\\([\\`*_{}\[\]()#+\-.!|~<>])", r"\1", s)   # md 탈출 되돌림
    s = re.sub(r"[*_`]", "", s)                              # 강조 표식
    s = re.sub(r"\s+", " ", s)
    return s.strip().lower()


def cache_entries(docx):
    root = ET.fromstring(zipfile.ZipFile(docx).read("word/document.xml"))
    rows = []
    for p in root.iter(W + "p"):
        anchors = [h.get(W + "anchor") for h in p.iter(W + "hyperlink")
                   if h.get(W + "anchor")]
        if not anchors:
            continue
        txt = para_text(p).replace(" ", " ")
        parts = [x for x in re.split(r"\t", txt) if x.strip()]
        if not parts:
            continue
        head = parts[0].strip()
        m = re.match(r"^([0-9]+(?:\.[0-9]+)*)[\.\)]?\s*(.*)$", head)
        if m and NUM.match(m.group(1)):
            num = m.group(1)
            rest = m.group(2).strip()
            title = rest if rest else (parts[1].strip() if len(parts) > 1 else "")
        else:
            num = ""
            title = head
        rows.append((anchors[0], num, title))
    return rows


def md_headings(md):
    rows = []
    for i, ln in enumerate(open(md, encoding="utf-8"), 1):
        m = re.match(r"^(#{1,6})\s+(.*?)\s*$", ln)
        if not m:
            continue
        body = m.group(2)
        mm = re.match(r"^([0-9]+(?:\.[0-9]+)*)[\.\)]?\s+(.*)$", body)
        if mm:
            rows.append((i, len(m.group(1)), mm.group(1), mm.group(2)))
        else:
            rows.append((i, len(m.group(1)), "", body))
    return rows


def main():
    docx, md = sys.argv[1], sys.argv[2]
    cache = cache_entries(docx)
    heads = md_headings(md)
    numbered = [r for r in cache if r[1]]
    j = 0
    same = down = up = other = unmatched = 0
    rows = []
    for anchor, num, title in cache:
        if not num:
            continue
        key = norm(title)
        k = j
        hit = None
        while k < len(heads):
            if norm(heads[k][3]) == key:
                hit = k
                break
            k += 1
        if hit is None:
            unmatched += 1
            rows.append((anchor, num, "(짝 없음)", "못 맞춤", title))
            continue
        j = hit + 1
        ours = heads[hit][2]
        if ours == num:
            same += 1
            verdict = "같다"
        else:
            a = [int(x) for x in num.split(".")] if num else []
            b = [int(x) for x in ours.split(".")] if ours else []
            if len(a) != len(b):
                other += 1
                verdict = "못 가름"
            else:
                d = [y - x for x, y in zip(a, b)]
                if all(x <= 0 for x in d):
                    down += 1
                    verdict = "내려감"
                elif all(x >= 0 for x in d):
                    up += 1
                    verdict = "올라감"
                else:
                    other += 1
                    verdict = "섞임"
            rows.append((anchor, num, ours, verdict, title))
    print("# %s" % docx)
    print("캐시 항목 %d · 번호 있는 항목 %d" % (len(cache), len(numbered)))
    print("판정: 같다 %d · 내려감 %d · 올라감 %d · 못가름 %d · 짝없음 %d"
          % (same, down, up, other, unmatched))
    print("점수: %d/%d" % (same, len(numbered)))
    for r in rows:
        print("  %-20s 캐시=%-8s 우리=%-8s %s  %s" % r)


if __name__ == "__main__":
    main()
