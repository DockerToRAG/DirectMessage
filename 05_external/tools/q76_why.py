# -*- coding: utf-8 -*-
"""Q-76 · `TOC` 캐시를 **옛 눈이 왜 못 보았나**를 선언마다 가른다 (F-59).

옛 눈은 항목을 **`w:hyperlink` 이고 앵커가 `_Toc` 으로 시작하는 것**으로
찾았다. 그 눈이 0 을 내는 까닭이 **둘**이고 하나만 고치면 나머지는 그대로
0 이다. 이 도구는 둘을 **선언마다(필드마다)** 가른다.

| 까닭 | 무엇 |
|---|---|
| **㉠** | `TOC` 지시에 **`\\h` 가 없다** → Word 가 항목을 하이퍼링크로 싸지 않는다 |
| **㉡** | 결과 구역에 하이퍼링크는 있는데 **앵커가 `_Toc` 으로 시작하지 않는다** |
| **결과 없음** | 결과 구역에 글자가 없다 → Word 가 캐시를 **그린 적이 없다**. 이것은 도구의 눈이 아니라 문서의 상태다 |
| **옛 눈이 본다** | `_Toc` 앵커를 가진 하이퍼링크가 있다 |

**이어 붙인 글자를 쪼개지 않는다.** 문서 전체의 `w:instrText` 를 이어 붙여
`TOC` 로 쪼개면 **다른 필드의 `\\h` 를 주워 온다** — 한 문서에 선언이 둘이고
하나만 `\\h` 가 없으면 섞인다. 그래서 `w:fldChar` 의 `begin`·`separate`·
`end` 를 **구간으로 따라가** 선언마다 자기 지시만 모은다.

**`q65_cache.py` 를 import 하지 않는다** — `zipfile` + `xml.etree` 뿐이다.
고친 도구와 **독립으로** 같은 자리를 세는 것이 이 파일의 값이다.

사용법:

    python3 -I 05_external/tools/q76_why.py --paths <목록 파일>

경로는 **목록 파일**에서 읽는다 — 코퍼스에 공백 든 파일명이 있다.
끝값은 언제나 0 이다 — **측정 도구이고 판정하지 않는다.**
"""

from __future__ import annotations

import argparse
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
TOC_PREFIX = "_Toc"
TOC_INSTR = re.compile(r"^\s*TOC\b", re.IGNORECASE)

REASONS = ("옛 눈이 본다", "㉠ `\\h` 가 없다",
           "㉡ 앵커가 `_Toc` 이 아니다",
           "`\\h` 는 있는데 하이퍼링크가 0", "결과 없음")


def has_h(instr: str) -> bool:
    """`\\h` 스위치가 있는가 — **낱말로** 본다.

    글자로 찾으면 다른 스위치의 값(`\\t "… \\h …"`) 안에 있는 것을 주워 온다.
    """
    return any(word == "\\h" for word in (instr or "").split())


def scan(path: str):
    """문서 하나. `(선언 목록, 문서 전체의 `_Toc` 하이퍼링크 수)`."""
    root = ET.fromstring(zipfile.ZipFile(path).read("word/document.xml"))
    body = root.find(W + "body")
    node_root = body if body is not None else root
    all_toc_links = len([one for one in node_root.iter(W + "hyperlink")
                         if (one.get(W + "anchor") or "")
                         .startswith(TOC_PREFIX)])
    decls = []
    stack = []
    seen_para = set()

    def walk(node, para):
        here = para
        tag = node.tag
        if tag == W + "p":
            here = node
        elif tag == W + "fldChar":
            kind = node.get(W + "fldCharType", "")
            if kind == "begin":
                stack.append({"instr": "", "state": "pre", "decl": None})
            elif kind == "separate" and stack:
                stack[-1]["state"] = "result"
            elif kind == "end" and stack:
                stack.pop()
            return
        elif tag == W + "instrText":
            if stack:
                stack[-1]["instr"] += node.text or ""
                if TOC_INSTR.match(stack[-1]["instr"]) \
                        and stack[-1]["decl"] is None:
                    stack[-1]["decl"] = {
                        "docx": path, "seq": len(decls) + 1,
                        "field": stack[-1], "paras": 0, "chars": 0,
                        "links": 0, "toc_links": 0, "other_links": 0,
                        "bare_links": 0}
                    decls.append(stack[-1]["decl"])
            return
        elif tag == W + "fldSimple":
            instr = node.get(W + "instr") or ""
            seat = {"instr": instr, "state": "result", "decl": None}
            if TOC_INSTR.match(instr):
                seat["decl"] = {"docx": path, "seq": len(decls) + 1,
                                "field": seat, "paras": 0, "chars": 0,
                                "links": 0, "toc_links": 0,
                                "other_links": 0, "bare_links": 0}
                decls.append(seat["decl"])
            stack.append(seat)
            for child in node:
                walk(child, here)
            stack.pop()
            return
        inside = [one for one in stack
                  if one["decl"] is not None and one["state"] == "result"]
        if inside:
            decl = inside[0]["decl"]
            if tag == W + "hyperlink":
                anchor = node.get(W + "anchor") or ""
                decl["links"] += 1
                if not anchor:
                    decl["bare_links"] += 1
                elif anchor.startswith(TOC_PREFIX):
                    decl["toc_links"] += 1
                else:
                    decl["other_links"] += 1
            elif tag == W + "t":
                text = node.text or ""
                decl["chars"] += len(text)
                if text.strip() and here is not None \
                        and (decl["seq"], id(here)) not in seen_para:
                    seen_para.add((decl["seq"], id(here)))
                    decl["paras"] += 1
        for child in node:
            walk(child, here)

    walk(node_root, None)
    return decls, all_toc_links


def reason(decl) -> str:
    if decl["toc_links"]:
        return "옛 눈이 본다"
    if not decl["chars"]:
        return "결과 없음"
    if not has_h(decl["field"]["instr"]):
        return "㉠ `\\h` 가 없다"
    if decl["links"]:
        return "㉡ 앵커가 `_Toc` 이 아니다"
    return "`\\h` 는 있는데 하이퍼링크가 0"


def doc_reason(reasons) -> str:
    """문서 하나의 까닭. 선언마다 다르면 **섞임**이라고 적는다."""
    kinds = sorted({one for one in reasons if one != "결과 없음"})
    if not kinds:
        return "결과 없음"
    if len(kinds) == 1:
        return kinds[0]
    return "섞임 — " + " · ".join(kinds)


def report(paths):
    out = []
    out.append("# Q-76 · 옛 눈이 `TOC` 캐시를 왜 못 보았나 — **선언마다**")
    out.append("")
    out.append("까닭이 **둘**이다 (F-59). 선언마다 가른다 — 이어 붙인 지시를"
               " 쪼개지 않는다.")
    out.append("")
    docs = []
    broken = []
    for path in paths:
        try:
            decls, all_links = scan(path)
        except Exception as exc:                      # noqa: BLE001
            broken.append((path, "%s: %s" % (type(exc).__name__, exc)))
            continue
        if not decls:
            continue
        docs.append((path, decls, all_links))
    tally = {key: 0 for key in REASONS}
    doc_tally = {}
    for _path, decls, _all_links in docs:
        for one in decls:
            tally[reason(one)] += 1
    out.append("| 칸 | 값 |")
    out.append("|---|---:|")
    out.append("| 분모 — 목록의 경로 | %d |" % len(paths))
    out.append("| 읽기 실패 | %d |" % len(broken))
    out.append("| `TOC` 선언이 있는 문서 | %d |" % len(docs))
    out.append("| `TOC` 선언 수 | %d |"
               % sum(len(one[1]) for one in docs))
    for key in REASONS:
        out.append("| 선언 — %s | %d |" % (key, tally[key]))
    out.append("")
    out.append("## 문서마다 — 옛 눈이 센 `_Toc` 하이퍼링크와 까닭")
    out.append("")
    out.append("`옛 눈의 분자` 는 **문서 전체**의 `_Toc` 하이퍼링크 수다"
               " (결과 구역 밖도 센다) — 옛 도구가 항목으로 세던 것이 그것이다.")
    out.append("")
    out.append("| 문서 | 선언 | `\\h` 있다 | 결과 구역 문단 | 구역 안 링크 "
               "| `_Toc` | 다른 앵커 | 앵커 없음 | **옛 눈의 분자** | 까닭 |")
    out.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---|")
    for path, decls, all_links in sorted(docs):
        kind = doc_reason([reason(one) for one in decls])
        doc_tally[kind] = doc_tally.get(kind, 0) + 1
        out.append("| `%s` | %d | %d | %d | %d | %d | %d | %d | **%d** | %s |"
                   % (path, len(decls),
                      len([one for one in decls
                           if has_h(one["field"]["instr"])]),
                      sum(one["paras"] for one in decls),
                      sum(one["links"] for one in decls),
                      sum(one["toc_links"] for one in decls),
                      sum(one["other_links"] for one in decls),
                      sum(one["bare_links"] for one in decls),
                      all_links, kind))
    out.append("")
    out.append("| 문서 까닭 | 수 |")
    out.append("|---|---:|")
    for key in sorted(doc_tally):
        out.append("| %s | %d |" % (key, doc_tally[key]))
    out.append("")
    out.append("## 선언마다 — 전수")
    out.append("")
    out.append("| # | 문서 | 지시 | `\\h` | 결과 문단 | 결과 글자 "
               "| 링크 | `_Toc` | 다른 | 까닭 |")
    out.append("|---:|---|---|---|---:|---:|---:|---:|---:|---|")
    index = 0
    for path, decls, _all_links in sorted(docs):
        for one in decls:
            index += 1
            instr = (one["field"]["instr"] or "").strip()
            out.append("| %d | `%s` | `%s` | %s | %d | %d | %d | %d | %d "
                       "| %s |"
                       % (index, path, instr[:60].replace("|", "\\|"),
                          "예" if has_h(instr) else "**없다**",
                          one["paras"], one["chars"], one["links"],
                          one["toc_links"], one["other_links"],
                          reason(one)))
    if broken:
        out.append("")
        out.append("## 읽기 실패")
        out.append("")
        for path, why in broken:
            out.append("- `%s` — %s" % (path, why))
    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--paths", required=True)
    args = ap.parse_args(argv)
    with open(args.paths, encoding="utf-8") as handle:
        paths = [one.rstrip("\n") for one in handle if one.strip()]
    sys.stdout.write(report(paths))
    return 0


if __name__ == "__main__":
    sys.exit(main())
