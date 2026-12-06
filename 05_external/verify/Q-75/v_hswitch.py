# -*- coding: utf-8 -*-
"""검증 전용 — 코퍼스에서 **`TOC` 지시의 `\\h` 유무**와 캐시 꼴을 센다.

제품도 `q65_cache.py` 도 쓰지 않는다 (`zipfile` + `xml.etree`).
`TOC` 의 **자기 지시**만 읽는다 — 결과 구역 안의 `PAGEREF \\h` 를 섞지 않도록
`separate` 앞 · 둥지 깊이 1 의 `instrText` 만 모은다.

세 갈래를 같은 표에 찍는다 (§6.6 의 눈을 분류에 쓴다):
  · 캐시 항목이 **하이퍼링크 꼴**로 보이는 수
  · **런 꼴**로만 보이는 수 (= `q65_cache.py` 가 0 으로 읽는 꼴)
  · 결과 구역이 **비어 있는** 수
"""
import io, os, re, sys, zipfile
import xml.etree.ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
ROOT = "/Users/minssu_kim/Desktop/word2md"
paths = [l.strip() for l in io.open(ROOT + "/05_external/results/Q64_paths.txt",
                                    encoding="utf-8") if l.strip()]

rows = []
broken = []
for rel in paths:
    try:
        z = zipfile.ZipFile(os.path.join(ROOT, rel))
        body = ET.fromstring(z.read("word/document.xml")).find(W + "body")
    except Exception as e:
        broken.append(rel)
        continue
    depth = 0
    cur = []              # 칸마다 [지시, 결과인가, TOC인가, 링크수, 글자수]
    toc = []
    for node in body.iter():
        tag = node.tag
        if tag == W + "fldChar":
            v = node.get(W + "fldCharType")
            if v == "begin":
                depth += 1
                cur.append(["", False, False, 0, 0])
            elif v == "separate":
                if cur:
                    cur[-1][1] = True
            elif v == "end":
                if cur:
                    one = cur.pop()
                    if one[2]:
                        toc.append(one)
                depth = max(0, depth - 1)
            continue
        if tag == W + "instrText":
            if cur and not cur[-1][1]:
                cur[-1][0] += node.text or ""
                if re.match(r"\s*TOC\b", cur[-1][0]):
                    cur[-1][2] = True
            continue
        if tag == W + "hyperlink":
            for one in cur:
                if one[1] and one[2]:
                    one[3] += 1
            continue
        if tag == W + "t":
            for one in cur:
                if one[1] and one[2]:
                    one[4] += len(node.text or "")
    if not toc:
        continue
    for one in toc:
        rows.append((rel, one[0].strip(), one[3], one[4]))

docs = {}
for rel, instr, links, chars in rows:
    d = docs.setdefault(rel, {"fields": 0, "noh": 0, "h": 0,
                              "links": 0, "chars": 0})
    d["fields"] += 1
    if re.search(r"\\h\b", instr):
        d["h"] += 1
    else:
        d["noh"] += 1
    d["links"] += links
    d["chars"] += chars

print("목록 %d · 읽기 실패 %d · `TOC` 선언이 있는 문서 %d · 선언 수 %d"
      % (len(paths), len(broken), len(docs), len(rows)))
print()
print("| 문서 | TOC 선언 | `\\h` 있음 | **`\\h` 없음** | 결과 링크 | 결과 글자 | 꼴 |")
print("|---|---:|---:|---:|---:|---:|---|")
cnt = {"하이퍼링크 꼴": 0, "런 꼴 (q65 가 0 으로 읽는다)": 0, "결과 비었다": 0}
noh_docs = []
for rel in sorted(docs):
    d = docs[rel]
    if d["links"]:
        shape = "하이퍼링크 꼴"
    elif d["chars"]:
        shape = "런 꼴 (q65 가 0 으로 읽는다)"
    else:
        shape = "결과 비었다"
    cnt[shape] += 1
    if d["noh"]:
        noh_docs.append((rel, shape))
    print("| `%s` | %d | %d | **%d** | %d | %d | %s |"
          % (rel.split("/")[-1][:46], d["fields"], d["h"], d["noh"],
             d["links"], d["chars"], shape))
print()
print("꼴별 문서 수: " + " · ".join("%s %d" % (k, v) for k, v in cnt.items()))
print()
print("**`\\h` 없는 `TOC` 선언을 가진 문서 %d개**" % len(noh_docs))
for rel, shape in noh_docs:
    print("  · %s — %s" % (rel, shape))
