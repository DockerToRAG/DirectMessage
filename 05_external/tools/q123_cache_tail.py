"""캐시가 문서 중간에서 끊긴 문서 — 마지막 캐시 뒤 글자 비율 (측정 전용 · 원문만)."""
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def main(paths):
    rows = []
    cached_docs = 0
    for path in paths:
        try:
            z = zipfile.ZipFile(path)
            root = ET.fromstring(z.read("word/document.xml"))
            app = z.read("docProps/app.xml").decode("utf-8") if "docProps/app.xml" in z.namelist() else ""
        except Exception:
            continue
        body = root.find(W + "body")
        if body is None:
            continue
        total = 0
        after = 0
        seen = 0
        caches = 0
        # 문서 순서로 글자와 캐시를 훑는다 — 마지막 캐시 뒤 글자를 센다
        for el in body.iter():
            if el.tag == W + "lastRenderedPageBreak":
                caches += 1
                after = 0
            elif el.tag == W + "t" and el.text:
                n = len(re.sub(r"\s", "", el.text))
                total += n
                after += n
        if not caches or not total:
            continue
        cached_docs += 1
        pg = re.findall(r"<Pages>(\d+)</Pages>", app)
        rows.append((after / total, after, total, caches, int(pg[0]) if pg else None, path))
    tail = [r for r in rows if r[0] >= 0.2 and r[1] >= 10000]
    print("캐시 있는 문서 %d · 마지막 캐시 뒤 글자가 20%% 이상이면서 1만 자(약 5쪽) 이상인 문서 %d"
          % (cached_docs, len(tail)))
    print("%-6s %8s %8s %6s %8s  %s" % ("뒤비율", "뒤글자", "전체", "캐시", "<Pages>", "문서"))
    for frac, after, total, caches, pg, path in sorted(tail, reverse=True):
        print("%5.0f%% %8d %8d %6d %8s  %s" % (100 * frac, after, total, caches, pg, path.split("/")[-1][:50]))


main(sys.argv[1:])
