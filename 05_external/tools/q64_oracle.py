# -*- coding: utf-8 -*-
"""Q-64 · **Word 는 번호 붙은 빈 문단을 어떻게 내는가** — 두 오라클.

## 오라클 ①: Word 평문 정답 (`pc_productivity_vol3`)

Q-58 이 만든 Word "일반 텍스트" 저장 파일이다. 그 문서에 번호가 붙은 빈
문단이 있으면 정답 파일에 **번호만 있는 줄**이 있는지 보면 된다.
**그 꼴이 0건이면 오라클이 없다** — 명세 해석으로 메우지 않는다.

## 오라클 ②: 문서 안에 **Word 가 적어 둔 목차 캐시**

`TOC` 필드의 결과 구역은 Word 가 **자기가 그린 제목 줄을 글자로 적어 둔
것**이다. 번호 매기기가 붙은 제목이면 그 번호도 거기에 글자로 들어간다.
그래서 캐시는 "Word 가 그 제목을 어떻게 냈는가" 에 대한 **문서 자신의
증언**이다.

빈 제목 문단에 `_Toc…` 책갈피가 있으면 캐시에서 같은 이름을 가리키는
하이퍼링크를 찾아 그 글자를 읽는다.

| 캐시가 | 뜻 |
|---|---|
| 번호만 있는 항목이 있다 | Word 는 번호를 냈다 |
| 그 책갈피가 캐시에 없다 | Word 도 그 줄을 목차에 내지 않았다 |
| 목차 캐시가 없다 | **오라클이 없다** |

목차는 Word 가 `\\o`·`\\t` 로 고른 수준만 담으므로 **캐시에 없다는 것이
"화면에 없다" 는 뜻은 아니다.** 이 한계를 결론에 함께 적는다.

**제품을 import 하지 않는다** — `q64_xml` 만 쓰고 그 파일도 독립이다.

    python3 -I 05_external/tools/q64_oracle.py --docx <문서> [--truth <정답>]

끝값은 언제나 0 이다 — **측정 도구이고 판정하지 않는다.**
"""

from __future__ import annotations

import argparse
import os
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import q64_xml as X                                        # noqa: E402

W = X.W
# 번호만 있는 줄. 숫자와 `.`·`)`·공백만으로 이루어진 줄이다.
# CommonMark 가 아니라 **Word 평문이 그 줄에 무엇을 적었는가**를 묻는다
ONLY_NUMBER = re.compile(r"^[\s ]*([0-9]+(?:[.)][0-9]*)*[.)]?)"
                         r"[\s ]*$")


def toc_cache(docx):
    """목차 캐시. `anchor` → 그 항목의 글자 목록. 없으면 빈 사전."""
    with zipfile.ZipFile(docx) as archive:
        root = ET.fromstring(archive.read("word/document.xml"))
    out = {}
    for link in root.iter(W + "hyperlink"):
        anchor = link.get(W + "anchor", "")
        if not anchor:
            continue
        text = "".join(node.text or "" for node in link.iter(W + "t"))
        out.setdefault(anchor, []).append(text)
    return out


def blanks(docx):
    """번호 선언이 걸렸고 `w:t` 가 빈 문단. `(기록, 책갈피 이름들)`."""
    rows, _summary = X.census(docx)
    out = []
    with zipfile.ZipFile(docx) as archive:
        root = ET.fromstring(archive.read("word/document.xml"))
    names = {}
    for node in root.iter(W + "bookmarkStart"):
        names[node.get(W + "id", "")] = node.get(W + "name", "")
    # 문단별 책갈피 이름은 다시 순회해 모은다 — census 는 수만 센다
    drops = [0]
    blocks = []
    body = root.find(W + "body")
    X._build(body, blocks, drops)                          # noqa: SLF001
    sites = []
    X._walk(blocks, "body", sites, {}, drops)              # noqa: SLF001
    marks = {}
    for path, elem, _ctx in sites:
        marks[path] = [node.get(W + "name", "")
                       for node in elem.iter(W + "bookmarkStart")]
    for one in rows:
        nid = one["eff_numId"]
        # `numId 0` 은 OOXML 이 **번호 없음**으로 쓰는 값이다 — 라벨이 없다
        if nid is None or nid in ("", "0"):
            continue
        if one["wt"].strip():
            continue
        out.append((one, [x for x in marks.get(one["path"], [])
                          if x.startswith("_Toc")]))
    return out, marks


def run(docx, truth=""):
    out = []
    out.append("# Q-64 · Word 는 번호 붙은 빈 문단을 어떻게 내는가")
    out.append("")
    out.append("| | 값 |")
    out.append("|---|---|")
    out.append("| 문서 | `%s` |" % docx)
    mine, _marks = blanks(docx)
    cache = toc_cache(docx)
    out.append("| 번호 선언이 걸렸고 `w:t` 가 빈 문단 | %d |" % len(mine))
    out.append("| 목차 캐시의 `_Toc` 항목 | %d |"
               % len([k for k in cache if k.startswith("_Toc")]))

    out.append("")
    out.append("## 오라클 ② — 목차 캐시")
    out.append("")
    if not cache:
        out.append("목차 캐시가 **없다.** 이 오라클로는 답할 수 없다.")
    else:
        out.append("| 경로 | `_Toc` 책갈피 | 캐시에 있는가 | 캐시의 글자 |")
        out.append("|---|---|---|---|")
        for one, toc in mine:
            found = []
            for name in toc:
                for text in cache.get(name, ()):
                    found.append(text)
            out.append("| `%s` | %s | %s | %s |"
                       % (one["path"], " · ".join(toc) or "(없다)",
                          "있다" if found else "없다",
                          " · ".join(repr(x) for x in found) or "-"))
        out.append("")
        out.append("### 캐시 가운데 **번호만 있는 항목**")
        out.append("")
        out.append("| 책갈피 | 글자 |")
        out.append("|---|---|")
        hit = 0
        for name in sorted(cache):
            for text in cache[name]:
                if ONLY_NUMBER.match(text) and text.strip():
                    hit += 1
                    out.append("| `%s` | %r |" % (name, text))
        if not hit:
            out.append("| (없다) | - |")
        out.append("")
        out.append("번호만 있는 캐시 항목 **%d개**." % hit)
        out.append("")
        out.append("### 캐시 전수 — 번호가 보이는가")
        out.append("")
        for name in sorted(cache):
            for text in cache[name]:
                out.append("- `%s` %r" % (name, text[:96]))

    out.append("")
    out.append("## 오라클 ② 보강 — 캐시의 번호를 **문서 순서로** 늘어놓는다")
    out.append("")
    out.append("번호 선언이 걸린 제목 문단을 문서 순서로 적고, 그 문단의")
    out.append("`_Toc` 책갈피가 캐시에 있으면 **캐시가 적은 글자**를 붙인다.")
    out.append("캐시 글자의 머리 숫자가 **Word 가 그 제목에 준 번호**다.")
    out.append("빈 문단이 번호를 썼다면 뒤 제목의 번호가 그만큼 밀린다 —")
    out.append("밀렸는지는 **차례를 보면** 안다.")
    out.append("")
    rows, _summary = X.census(docx)
    marks = {}
    with zipfile.ZipFile(docx) as archive:
        root = ET.fromstring(archive.read("word/document.xml"))
    drops = [0]
    blocks = []
    X._build(root.find(W + "body"), blocks, drops)         # noqa: SLF001
    sites = []
    X._walk(blocks, "body", sites, {}, drops)              # noqa: SLF001
    for path, elem, _ctx in sites:
        marks[path] = [node.get(W + "name", "")
                       for node in elem.iter(W + "bookmarkStart")
                       if (node.get(W + "name") or "").startswith("_Toc")]
    out.append("| # | 경로 | 글자 | `w:t` 길이 | 캐시 글자 |")
    out.append("|---:|---|---|---:|---|")
    seen = 0
    for one in rows:
        nid = one["eff_numId"]
        if nid is None or nid in ("", "0"):
            continue
        if not (one["style_name"] or "").lower().startswith("heading"):
            continue
        found = []
        for name in marks.get(one["path"], ()):
            found.extend(cache.get(name, ()))
        seen += 1
        out.append("| %d | `%s` | %r | %d | %s |"
                   % (seen, one["path"], one["wt"][:34], len(one["wt"]),
                      " · ".join(repr(x[:44]) for x in found) or "**(캐시에"
                      " 없다)**"))

    out.append("")
    out.append("## 오라클 ① — Word 평문 정답")
    out.append("")
    if not truth:
        out.append("정답 파일을 주지 않았다.")
        return "\n".join(out) + "\n"
    raw = open(truth, "rb").read()
    # Q-58 이 쟀다 — 맥 Word 의 "일반 텍스트" 기본값은 Mac Roman + CR 이다
    data = raw.decode("mac-roman")
    lines = [one for one in re.split(r"[\r\n]+", data)]
    only = [one for one in lines if ONLY_NUMBER.match(one) and one.strip()]
    out.append("| | 값 |")
    out.append("|---|---:|")
    out.append("| 정답 파일 | `%s` |" % truth)
    out.append("| 줄 (빈 줄 포함) | %d |" % len(lines))
    out.append("| **번호만 있는 줄** | %d |" % len(only))
    out.append("| 그 문서의 번호 붙은 빈 문단 | %d |" % len(mine))
    out.append("")
    if only:
        out.append("번호만 있는 줄 보기:")
        for one in only[:20]:
            out.append("- %r" % one)
    else:
        out.append("번호만 있는 줄이 **0개**다.")
    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--docx", required=True)
    ap.add_argument("--truth", default="")
    args = ap.parse_args(argv)
    sys.stdout.write(run(args.docx, args.truth))
    return 0


if __name__ == "__main__":
    sys.exit(main())
