# -*- coding: utf-8 -*-
"""Q-76 · `TOC` 캐시 읽기의 **옛 눈과 새 눈을 나란히** 놓는다 (D-97 · F-59).

읽기 도구 **두 벌을 파일 경로로 받아** 같은 경로 목록에 돌리고, 사다리와
자리 집합을 한 표에 둔다. 옛 값을 지우지 않는 것이 이 도구의 일이다.

- **옛 눈** — 항목을 `w:hyperlink` 이고 앵커가 `_Toc` 으로 시작하는 것으로
  찾는다 (`q65_cache.py` 의 2026-12-06 **앞** 판)
- **새 눈** — `TOC` 필드의 **결과 구역**이라는 자리로 찾는다 (규칙 P)

**어느 파일을 읽었는지 sha256 으로 찍는다** — 경로는 사람마다 다르지만
해시는 같다.

자리는 `(문서, 앵커)` 쌍이다. 오라클로 쓸 수 있는 자리(`번호 있음 ∧ 가름
확인`)를 두 눈에서 각각 모아

- 옛에만 있는 자리 — **잃은 자리**. 0 이어야 한다
- 두 눈에 다 있는 자리 — **겹침**
- 새에만 있는 자리 — **새로 드러난 자리**. 전수로 찍는다

를 센다. 끝값은 언제나 0 이다 — **측정 도구이고 판정하지 않는다.**

사용법:

    git show <커밋>:05_external/tools/q65_cache.py > /tmp/q65_old.py
    python3 -I 05_external/tools/q76_sides.py \\
        --old /tmp/q65_old.py --new 05_external/tools/q65_cache.py \\
        --paths 05_external/results/Q64_paths.txt
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import sys


def load(name: str, path: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def sha256(path: str) -> str:
    with open(path, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def gather(module, paths):
    """`(문서마다 요약, 자리 사전, 읽기 실패)`.

    자리 사전은 `(문서, 앵커) → 항목` 이고 **오라클로 쓸 수 있는 항목만**
    담는다 (`번호 있음 ∧ 가름 확인`).
    """
    rows = []
    sites = {}
    dup = 0
    broken = []
    for docx in paths:
        try:
            got, marks, fields = module.read(docx)
        except Exception as exc:                      # noqa: BLE001
            broken.append((docx, "%s: %s" % (type(exc).__name__, exc)))
            continue
        rows.append(module.summarize(docx, got, marks, fields))
        for one in got:
            if not (one["number"] and one["check"] == "가름 확인"):
                continue
            key = (docx, one["anchor"])
            if key in sites:
                dup += 1
            sites[key] = one
    return rows, sites, dup, broken


def total(rows, key):
    return sum(one[key] for one in rows)


def report(old_path: str, new_path: str, paths):
    old = load("q65_old", old_path)
    new = load("q65_new", new_path)
    old_rows, old_sites, old_dup, old_broken = gather(old, paths)
    new_rows, new_sites, new_dup, new_broken = gather(new, paths)
    old_have = [one for one in old_rows if one["entries"]]
    new_have = [one for one in new_rows if one["entries"]]

    out = []
    out.append("# Q-76 · `TOC` 캐시 — **옛 눈과 새 눈을 나란히** (F-59)")
    out.append("")
    out.append("| 눈 | 읽은 파일 sha256 |")
    out.append("|---|---|")
    out.append("| 옛 (`w:hyperlink` ∧ `_Toc` 앵커) | `%s` |" % sha256(old_path))
    out.append("| 새 (규칙 P — `TOC` 결과 구역) | `%s` |" % sha256(new_path))
    out.append("")
    out.append("| 칸 | **옛** | **새** |")
    out.append("|---|---:|---:|")
    out.append("| 분모 — 목록의 경로 | %d | %d |" % (len(paths), len(paths)))
    out.append("| 읽은 문서 | %d | %d |" % (len(old_rows), len(new_rows)))
    out.append("| 읽기 실패 | %d | %d |"
               % (len(old_broken), len(new_broken)))
    out.append("| `TOC` 선언이 있는 문서 | %d | %d |"
               % (len([one for one in old_rows if one["toc_fields"]]),
                  len([one for one in new_rows if one["toc_fields"]])))
    out.append("| **캐시가 있는 문서** | %d | %d |"
               % (len(old_have), len(new_have)))
    out.append("| 선언은 있는데 캐시가 **비었다** | %d | %d |"
               % (len([one for one in old_rows
                       if one["toc_fields"] and not one["entries"]]),
                  len([one for one in new_rows
                       if one["toc_fields"] and not one["entries"]])))
    for label, key in (("캐시 항목 합", "entries"),
                       ("번호를 가진 항목 합", "numbered"),
                       ("**오라클로 쓸 수 있는 항목** (번호 ∧ 가름 확인)",
                        "cand"),
                       ("가름 확인 항목 합", "confirmed"),
                       ("번호가 본문 글자다", "typed"),
                       ("어긋남", "skew"),
                       ("확인 불가", "unconfirmed")):
        out.append("| %s | %d | %d |"
                   % (label, total(old_have, key), total(new_have, key)))
    out.append("| **오라클 자리가 하나 이상인 문서** | %d | %d |"
               % (len([one for one in old_have if one["cand"]]),
                  len([one for one in new_have if one["cand"]])))
    out.append("| 같은 `(문서, 앵커)` 를 **두 번 센 자리** | %d | %d |"
               % (old_dup, new_dup))
    out.append("")

    out.append("## 문서마다 — 캐시 항목과 오라클 자리 (옛 · 새)")
    out.append("")
    out.append("| 문서 | 항목 **옛** | 항목 **새** | 오라클 **옛** "
               "| 오라클 **새** |")
    out.append("|---|---:|---:|---:|---:|")
    by_doc_old = {}
    by_doc_new = {}
    for (docx, _anchor) in old_sites:
        by_doc_old[docx] = by_doc_old.get(docx, 0) + 1
    for (docx, _anchor) in new_sites:
        by_doc_new[docx] = by_doc_new.get(docx, 0) + 1
    old_entries = {one["docx"]: one["entries"] for one in old_rows}
    new_entries = {one["docx"]: one["entries"] for one in new_rows}
    live = sorted({docx for docx in set(old_entries) | set(new_entries)
                   if old_entries.get(docx) or new_entries.get(docx)},
                  key=lambda one: (-by_doc_new.get(one, 0),
                                   -new_entries.get(one, 0), one))
    for docx in live:
        out.append("| `%s` | %d | %d | %d | %d |"
                   % (docx, old_entries.get(docx, 0),
                      new_entries.get(docx, 0),
                      by_doc_old.get(docx, 0), by_doc_new.get(docx, 0)))
    out.append("| **합** | %d | %d | %d | %d |"
               % (total(old_have, "entries"), total(new_have, "entries"),
                  len(old_sites), len(new_sites)))
    out.append("")

    lost = sorted(set(old_sites) - set(new_sites))
    both = sorted(set(old_sites) & set(new_sites))
    fresh = sorted(set(new_sites) - set(old_sites))
    out.append("## 자리 집합")
    out.append("")
    out.append("| 칸 | 수 |")
    out.append("|---|---:|")
    out.append("| 옛 자리 | %d |" % len(old_sites))
    out.append("| 새 자리 | %d |" % len(new_sites))
    out.append("| **겹침** | %d |" % len(both))
    out.append("| **옛에만 있다 — 잃은 자리** | %d |" % len(lost))
    out.append("| **새에만 있다 — 새로 드러난 자리** | %d |" % len(fresh))
    out.append("")
    out.append("겹친 자리에서 **캐시가 말하는 번호가 같은가**도 센다 — 같은"
               " 자리를 두 눈이 다르게 읽으면 그것이 더 큰 일이다.")
    out.append("")
    same = [key for key in both
            if old_sites[key]["number"] == new_sites[key]["number"]]
    out.append("| 칸 | 수 |")
    out.append("|---|---:|")
    out.append("| 겹친 자리에서 **번호 글자가 같다** | %d |" % len(same))
    out.append("| 겹친 자리에서 **번호 글자가 다르다** | %d |"
               % (len(both) - len(same)))
    out.append("")
    if len(both) != len(same):
        out.append("### 겹쳤는데 번호가 다른 자리")
        out.append("")
        out.append("| 문서 | 앵커 | 옛 | 새 |")
        out.append("|---|---|---|---|")
        for key in both:
            if old_sites[key]["number"] != new_sites[key]["number"]:
                out.append("| `%s` | `%s` | `%s` | `%s` |"
                           % (key[0], key[1], old_sites[key]["number"],
                              new_sites[key]["number"]))
        out.append("")
    if lost:
        out.append("### 잃은 자리 — 전수")
        out.append("")
        out.append("| 문서 | 앵커 | 옛 번호 | 옛 제목 |")
        out.append("|---|---|---|---|")
        for key in lost:
            one = old_sites[key]
            out.append("| `%s` | `%s` | `%s` | %s |"
                       % (key[0], key[1], one["number"],
                          one["title"][:48].replace("|", "\\|")))
        out.append("")
    out.append("### 새로 드러난 자리 — 전수")
    out.append("")
    out.append("| # | 문서 | 앵커 | 캐시 번호 | 제목 | 꼴 |")
    out.append("|---:|---|---|---|---|---|")
    in_order = sorted(fresh, key=lambda k: (k[0], new_sites[k]["order"]))
    for index, key in enumerate(in_order, 1):
        one = new_sites[key]
        out.append("| %d | `%s` | `%s` | `%s` | %s | %s |"
                   % (index, key[0], key[1], one["number"],
                      one["title"][:48].replace("|", "\\|"),
                      one.get("shape", "-")))
    if old_broken or new_broken:
        out.append("")
        out.append("## 읽기 실패")
        out.append("")
        for docx, why in old_broken:
            out.append("- 옛 `%s` — %s" % (docx, why))
        for docx, why in new_broken:
            out.append("- 새 `%s` — %s" % (docx, why))
    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--old", required=True)
    ap.add_argument("--new", required=True)
    ap.add_argument("--paths", required=True)
    args = ap.parse_args(argv)
    with open(args.paths, encoding="utf-8") as handle:
        paths = [one.rstrip("\n") for one in handle if one.strip()]
    sys.stdout.write(report(args.old, args.new, paths))
    return 0


if __name__ == "__main__":
    sys.exit(main())
