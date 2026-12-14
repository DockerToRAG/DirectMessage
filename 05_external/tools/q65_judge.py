# -*- coding: utf-8 -*-
"""Q-65 · 제품의 번호 라벨을 **`TOC` 결과 캐시**에 대본다.

캐시 읽기는 `q65_cache.py` 가 하고 **제품을 import 하지 않는다.** 이 파일은
제품 라벨과 견주는 자리이므로 제품을 쓴다 — **어느 쪽이 제품인지 열 이름에
적는다.**

## 어느 제품을 읽는가

`--product 이름=<03_src 경로>` 로 **인자로 받는다.** 작업 트리를 읽지
않는다 — 같은 트리에서 남이 `03_src` 를 변이하고 있을 수 있다
(`SUPERVISOR.md` §4). `git archive <커밋> 03_src` 로 꺼낸 사본을 겨눈다.

출력 머리에는 사본의 **묶음 해시**(git 의 tree 객체 규칙으로 다시 센 값 —
`git rev-parse <커밋>:03_src` 와 같다)를 적고, 적재한 파일의 자리는
**표준오류로만** 찍는다 — 자리를 결과에 박으면 남이 바이트로 다시 낼 수
없다 (`SUPERVISOR.md` §4-2). 적재한 `numbers.py` 가 사본 밖에서 왔으면
멈춘다 — 해시가 적재한 제품을 말하게 한다.

여럿을 주면 하나씩 `sys.modules` 에서 `word2md` 를 지우고 다시 적재한다 —
한 번 돌려 전·후를 한 표에 놓는다.

## 짝 맞추기 — **책갈피로** 한다

캐시 항목의 앵커는 본문 제목 문단의 `w:bookmarkStart/@w:name` 이다. 제품
쪽도 `ir0.Paragraph.bookmarks` 에 그 이름을 들고 있으므로 **이름으로 짝을
맞춘다.** 제목 글자로 맞추지 않는다 — `'Introduction'` 이 여덟 번 나온다.

**앵커 이름을 앞머리로 고르지 않는다** (2026-12-06 · Q-76 · F-59). `_Toc`
은 Word 의 관례일 뿐 규격이 아니고, 구글 문서는 `_yoe6vf8d9e6t` 꼴을 쓴다.
제품 쪽 책갈피를 앞머리로 걸러내면 그런 문서의 자리가 **"라벨 없음" 으로
분모에서 떨어진다.** 그래서 **이름을 전부 담고** 캐시가 말한 앵커로만
찾는다. 어느 항목을 캐시로 보는가는 `q65_cache.py` 의 **규칙 P** 가 정한다
— 이 파일은 그 읽기를 import 해서 쓰고 자기 구현을 두지 않는다.

## (다) 어느 결함이 그 값에 들어 있는가 — **변이 실험으로** 가른다

방향만으로는 가를 수 없다. **변이를 넣고 값이 움직이는지** 본다.

| 변이 | 무엇을 바꾸는가 | 어느 결함 쪽인가 |
|---|---|---|
| **NB** | 글자 없는 문단이 **카운터를 쓰지 않는다** | **F-54** |
| **SH** | 카운터를 `numId` 가 아니라 **`abstractNumId` 마다** 둔다 | **F-51** |

변이는 **모래상자 사본**에 넣는다 — 저장소의 제품을 고치지 않는다. `--split
기준,NB,SH` 로 제품 이름 셋을 주면 자리마다 "어느 결함이 값에 들어 있는가"
를 찍는다. 값이 움직이지 않으면 그 결함은 그 자리에 **없다.**

## 판정 — 성분 열로 견준다

번호 글자에서 **숫자 뭉치**를 차례로 꺼내 열을 만든다 (`6.4` → `[6, 4]`).

| 조건 | 판정 |
|---|---|
| 열이 같다 | **같다** |
| 성분 수가 다르다 | **못 가름** |
| 다른 성분의 부호가 **한 방향**이고 우리 값이 작다 | **내려감** — F-51 쪽 |
| 다른 성분의 부호가 **한 방향**이고 우리 값이 크다 | **올라감** — F-54 쪽 |
| 부호가 섞였다 | **못 가름** |

**못 가름을 분모에서 빼지 않는다.**

## 분모를 줄이지 않는다

캐시 항목 전체에서 판정 가능한 항목까지 **사다리로 찍는다** (F-47 의 눈 —
비율만 적으면 분모가 조용히 줄어도 보이지 않는다).

## §6.6 — 이 도구는 **출력 횟수를 세지 않는다**

묻는 것은 **값의 옳음**이고 글자가 몇 번 나갔는가(0번 손실 · 1번 · 2번 이상
중복)를 세지 않는다. 다만 **캐시가 번호를 말하는데 우리 라벨이 없거나 빈**
자리는 따로 센다 — 그것은 값이 아니라 **없음**이다.

사용법:

    python3 -I 05_external/tools/q65_judge.py \
        --product pre=/tmp/pre/03_src --product post=/tmp/post/03_src \
        --docx 05_external/data/au_gov/dtf_annual_2024-25.docx

끝값은 언제나 0 이다 — **측정 도구이고 판정하지 않는다.**
"""

from __future__ import annotations

import argparse
import hashlib
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import q65_cache as Q                                      # noqa: E402

DIGITS = re.compile(r"[0-9]+")


def _purge():
    for name in sorted(sys.modules):
        if name == "word2md" or name.startswith("word2md."):
            del sys.modules[name]


def tree_hash(path: str) -> str:
    """디렉터리의 git tree 객체 해시 — `git rev-parse <커밋>:<경로>` 와 같다.

    `q135_cases.py` 의 것과 같다. 파일은 `blob <길이>\\0<바이트>` 의 SHA-1 이고
    디렉터리는 항목 `<모드> <이름>\\0<해시 20바이트>` 를 이름 차례(디렉터리
    이름은 끝에 `/` 를 붙여 견준다)로 이은 것의 SHA-1 이다. `__pycache__` 는
    import 가 만드는 것이라 뺀다.
    """
    entries = []
    for name in os.listdir(path):
        if name == "__pycache__":
            continue
        full = os.path.join(path, name)
        if os.path.isdir(full):
            entries.append((name + "/", b"40000", name,
                            bytes.fromhex(tree_hash(full))))
            continue
        with open(full, "rb") as handle:
            data = handle.read()
        mode = b"100755" if os.stat(full).st_mode & 0o100 else b"100644"
        entries.append((name, mode, name,
                        hashlib.sha1(b"blob %d\0" % len(data) + data).digest()))
    entries.sort(key=lambda entry: entry[0].encode("utf-8"))
    body = b"".join(mode + b" " + name.encode("utf-8") + b"\0" + digest
                    for _, mode, name, digest in entries)
    return hashlib.sha1(b"tree %d\0" % len(body) + body).hexdigest()


def product_labels(src: str, docx: str):
    """제품 하나로 `(책갈피 이름 → 라벨 글자, 적재한 파일)` 을 낸다."""
    _purge()
    sys.path.insert(0, src)
    try:
        from word2md import parse                          # noqa: PLC0415
        from word2md.dla import numbers, walk              # noqa: PLC0415
        where = numbers.__file__
        if not os.path.realpath(where).startswith(
                os.path.realpath(src) + os.sep):
            raise SystemExit("word2md 가 %s 밖에서 왔다: %s" % (src, where))
        doc = parse.parse(docx)
        sites = walk.paragraphs(doc)
        labels = numbers.label(doc, sites)
        by_path = {site.path: site for site in sites}
        out = {}
        for one in labels:
            site = by_path.get(one.path)
            if site is None:
                continue
            for mark in site.para.bookmarks:
                name = getattr(mark, "name", "")
                if not name:
                    continue
                out.setdefault(name, []).append({
                    "text": one.text, "path": one.path,
                    "num_id": one.num_id, "ilvl": one.ilvl,
                    "body": site.para.text,
                })
        return out, where
    finally:
        if sys.path and sys.path[0] == src:
            sys.path.pop(0)
        _purge()


def parts_of(text: str):
    return [int(one) for one in DIGITS.findall(text or "")]


def verdict(ours: str, theirs: str):
    """`(판정, 우리 성분, Word 성분)`."""
    mine = parts_of(ours)
    word = parts_of(theirs)
    if not mine or not word:
        return "못 가름", mine, word
    if len(mine) != len(word):
        return "못 가름", mine, word
    signs = {(a > b) - (a < b) for a, b in zip(mine, word)}
    signs.discard(0)
    if not signs:
        return "같다", mine, word
    if signs == {-1}:
        return "내려감", mine, word
    if signs == {1}:
        return "올라감", mine, word
    return "못 가름", mine, word


def which(base: str, blank: str, sib: str, cache: str):
    """어느 결함이 **그 값에 들어 있는가.** 변이가 값을 움직이면 들어 있다.

    `blank` 은 **글자 없는 문단이 카운터를 쓰지 않게** 한 변이(F-54 쪽),
    `sib` 은 **카운터를 `abstractNumId` 마다 두게** 한 변이(F-51 쪽)의 값이다.
    값이 움직이지 않으면 그 결함은 이 자리에 **들어 있지 않다.**
    """
    moved_blank = blank != base
    moved_sib = sib != base
    if base == cache:
        if moved_blank and moved_sib:
            return "맞다 — 두 결함이 서로를 지웠다"
        if moved_blank or moved_sib:
            return "맞다 — 한 결함이 값에 들어 있다"
        return "맞다 — 어느 변이도 움직이지 않는다"
    if moved_blank and moved_sib:
        return "틀리다 — 둘 다 들어 있다"
    if moved_blank:
        return "틀리다 — F-54 만 들어 있다"
    if moved_sib:
        return "틀리다 — F-51 만 들어 있다"
    return "틀리다 — 못 가름 (어느 변이도 움직이지 않는다)"


_SPLIT_ORDER = (
    "맞다 — 어느 변이도 움직이지 않는다",
    "맞다 — 한 결함이 값에 들어 있다",
    "맞다 — 두 결함이 서로를 지웠다",
    "틀리다 — F-54 만 들어 있다",
    "틀리다 — F-51 만 들어 있다",
    "틀리다 — 둘 다 들어 있다",
    "틀리다 — 못 가름 (어느 변이도 움직이지 않는다)",
)


def _split_section(by_anchor, have_all, got, split):
    """(다) 남은 어긋남을 두 결함으로 가른다. 변이 실험이 근거다."""
    if not split:
        return []
    base, blank, sib = split
    for name in (base, blank, sib):
        if name not in got:
            raise ValueError("--split 이 가리킨 제품이 없다: %s" % name)
    out = ["## (다) 남은 어긋남을 두 결함으로 가른다 — **변이 실험**", ""]
    out.append("| 쓰는 것 | 제품 이름 |")
    out.append("|---|---|")
    out.append("| 기준 | `%s` |" % base)
    out.append("| 변이 **빈 문단이 카운터를 안 쓴다** (F-54 쪽) | `%s` |" % blank)
    out.append("| 변이 **카운터를 `abstractNumId` 마다 둔다** (F-51 쪽) | `%s` |"
               % sib)
    out.append("")
    counts = {key: 0 for key in _SPLIT_ORDER}
    rows = []
    for anchor in have_all:
        one = by_anchor[anchor][0]
        kind = which(got[base][anchor][0]["text"],
                     got[blank][anchor][0]["text"],
                     got[sib][anchor][0]["text"], one["number"])
        counts[kind] += 1
        rows.append((one["order"], anchor, one["number"], kind))
    out.append("| 칸 | 수 |")
    out.append("|---|---:|")
    out.append("| **판정 분모** | %d |" % len(have_all))
    for key in _SPLIT_ORDER:
        out.append("| %s | %d |" % (key, counts[key]))
    out.append("")
    out.append("| # | 앵커 | **Word 캐시** | 가름 |")
    out.append("|---:|---|---|---|")
    for order, anchor, number, kind in sorted(rows):
        out.append("| %d | `%s` | `%s` | %s |" % (order, anchor, number, kind))
    out.append("")
    return out


def run(docx: str, products, split=None):
    rows, _marks, _fields = Q.read(docx)
    got = {}
    where = {}
    for name, src in products:
        got[name], where[name] = product_labels(src, docx)

    out = []
    out.append("# Q-65 · `TOC` 캐시 대조 — `%s`" % docx)
    out.append("")
    out.append("출력 횟수(0번·1번·2번 이상)를 세지 않는다 — **값의 옳음**만 본다.")
    out.append("")
    out.append("| 제품 | `03_src` 묶음 해시 |")
    out.append("|---|---|")
    for name, src in products:
        out.append("| `%s` | `%s` |" % (name, tree_hash(src)))
        sys.stderr.write("적재 %s — %s\n" % (name, where[name]))
    out.append("")

    # ── 사다리 ───────────────────────────────────────────────────────
    by_anchor = {}
    # 앵커를 정하지 못한 항목은 앵커로 모을 수 없다 — 한 칸에 뭉쳐 다른
    # 항목을 가리므로 **따로 센다**. 짝이 없어 판정 후보도 될 수 없다
    anchorless = [one for one in rows if not one["anchor"]]
    rows = [one for one in rows if one["anchor"]]
    for one in rows:
        by_anchor.setdefault(one["anchor"], []).append(one)
    clash = sorted(key for key, val in by_anchor.items()
                   if len({(x["number"], x["check"]) for x in val}) > 1)
    cand = [val[0] for key, val in sorted(by_anchor.items())
            if val[0]["number"] and val[0]["check"] == "가름 확인"]
    names = [one["anchor"] for one in cand]
    have_all = [one for one in names
                if all(got[n].get(one) and got[n][one][0]["text"]
                       for n, _s in products)]
    missing = [one for one in names if one not in have_all]

    out.append("## 분모 사다리")
    out.append("")
    out.append("| 칸 | 수 |")
    out.append("|---|---:|")
    out.append("| 캐시 항목 (규칙 P) | %d |" % (len(rows) + len(anchorless)))
    out.append("| 앵커를 **정하지 못한** 항목 | %d |" % len(anchorless))
    out.append("| 서로 다른 앵커 | %d |" % len(by_anchor))
    out.append("| 같은 앵커가 서로 다른 번호를 말한다 | %d |" % len(clash))
    out.append("| 번호를 가진 앵커 | %d |"
               % len([1 for _k, v in by_anchor.items() if v[0]["number"]]))
    out.append("| **번호 있음 ∧ 가름 확인** = 판정 후보 | %d |" % len(cand))
    out.append("| 그 가운데 **모든 제품이 라벨을 냈다** = 판정 분모 | %d |"
               % len(have_all))
    out.append("| 라벨이 **없거나 비었다** (값이 아니라 없음이다) | %d |"
               % len(missing))
    out.append("")

    # ── 제품마다 맞은 수 ────────────────────────────────────────────
    out.append("## 제품마다 — 판정 분모 %d 에 대해" % len(have_all))
    out.append("")
    out.append("| 제품 | 같다 | 내려감 | 올라감 | 못 가름 |")
    out.append("|---|---:|---:|---:|---:|")
    tally = {}
    for name, _src in products:
        counts = {"같다": 0, "내려감": 0, "올라감": 0, "못 가름": 0}
        for anchor in have_all:
            ours = got[name][anchor][0]["text"]
            kind, _m, _w = verdict(ours, by_anchor[anchor][0]["number"])
            counts[kind] += 1
        tally[name] = counts
        out.append("| `%s` | %d | %d | %d | %d |"
                   % (name, counts["같다"], counts["내려감"],
                      counts["올라감"], counts["못 가름"]))
    out.append("")

    out.extend(_split_section(by_anchor, have_all, got, split))

    # ── 항목마다 ────────────────────────────────────────────────────
    head = ["#", "앵커", "제목", "**Word 캐시**"]
    for name, _src in products:
        head.append("제품 `%s`" % name)
    for name, _src in products:
        head.append("판정 `%s`" % name)
    out.append("## 항목마다")
    out.append("")
    out.append("| " + " | ".join(head) + " |")
    out.append("|" + "---|" * len(head))
    order = 0
    for anchor, val in sorted(by_anchor.items(),
                              key=lambda kv: kv[1][0]["order"]):
        one = val[0]
        order += 1
        line = ["%d" % order, "`%s`" % anchor,
                one["title"][:40].replace("|", "\\|"),
                ("`%s`" % one["number"]) if one["number"] else "**(없다)**"]
        for name, _src in products:
            rec = got[name].get(anchor)
            line.append(("`%s`" % rec[0]["text"]) if rec and rec[0]["text"]
                        else "**(라벨 없음)**")
        for name, _src in products:
            rec = got[name].get(anchor)
            if not (one["number"] and one["check"] == "가름 확인"):
                line.append("-")
            elif not (rec and rec[0]["text"]):
                line.append("라벨 없음")
            else:
                kind, _m, _w = verdict(rec[0]["text"], one["number"])
                line.append(kind)
        out.append("| " + " | ".join(line) + " |")

    if clash:
        out.append("")
        out.append("## 같은 앵커가 서로 다른 번호를 말한다")
        out.append("")
        for anchor in clash:
            out.append("- `%s` — %s" % (anchor, " · ".join(
                repr(x["number"]) for x in by_anchor[anchor])))

    if missing:
        out.append("")
        out.append("## 판정 후보인데 라벨이 없거나 빈 앵커")
        out.append("")
        for anchor in missing:
            out.append("- `%s` %r — %s" % (
                anchor, by_anchor[anchor][0]["title"][:48],
                " · ".join("%s=%r" % (n, (got[n].get(anchor) or [{}])[0]
                                      .get("text")) for n, _s in products)))
    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--product", action="append", default=[],
                    help="이름=<03_src 경로>")
    ap.add_argument("--docx", required=True)
    ap.add_argument("--split", default="",
                    help="기준,빈문단변이,형제변이 — 제품 이름 셋")
    args = ap.parse_args(argv)
    products = []
    for one in args.product:
        name, _, src = one.partition("=")
        if not src:
            ap.error("--product 는 이름=<경로> 꼴이다")
        products.append((name, os.path.abspath(src)))
    if not products:
        ap.error("--product 가 하나는 필요하다")
    split = None
    if args.split:
        split = [one.strip() for one in args.split.split(",")]
        if len(split) != 3:
            ap.error("--split 은 이름 셋이다")
    sys.stdout.write(run(args.docx, products, split))
    return 0


if __name__ == "__main__":
    sys.exit(main())
