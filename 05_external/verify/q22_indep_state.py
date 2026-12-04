# -*- coding: utf-8 -*-
"""Q-22 검증 · 갈래 여섯의 **독립 재계산**.

`n4_rest` 의 `ahead` · `_numbered` · `bare_out` 을 **쓰지 않는다.** 같은
규칙을 명세에서 다시 적어 내 코드로 센다 — 보고서의 549 · 39 · 1 · 60 이
그 규칙에서 정말 나오는지 보기 위한 것이다.

Markdown 은 제품 **CLI** 로 만든다 (출력 자체는 제품의 것이다). 세는
논리만 독립이다.

    규칙 (`q22_numloss.measure` 의 갈래 차례를 명세로 다시 적은 것)
    1. 라벨 글자가 비었다            → (가)
    2. 라벨에 `*` · `` ` `` · `_`    → 측정 불가 (비교가 성립 안 함)
    3. 꼬리(공백·강조 뗀 글자)가 10자 미만 → 측정 불가 (조각이 모자라다)
    4. 꼬리 앞 10자가 출력에 없다    → 측정 불가 (꼬리가 출력에 없다)
    5. 그 밖                         → 출력에서 자리를 찾았다

쓰기: python3 -I 05_external/verify/q22_indep_state.py --paths <목록> \
          --md-cache <디렉터리>
"""

from __future__ import annotations

import argparse
import collections
import os
import re
import subprocess
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import q22_indep_census as C                                # noqa: E402

W = C.W
PLACE = C.PLACE

# 제품이 출력에서 하는 글자 정규화. **글자로 적는다** (AGENTS §6.5)
NORMALIZE = {"−": "-", "“": '"', "”": '"',
             "‘": "'", "’": "'", " ": " "}
EMPH = re.compile(r"\*\*|[*`_]")
SPACE = re.compile(r"\s+")
STRIPPED = ("*", "`", "_")
MIN_FRAG = 10


def bare(text: str) -> str:
    """공백과 강조 표시를 뗀 글자."""
    for old, new in NORMALIZE.items():
        text = text.replace(old, new)
    return EMPH.sub("", SPACE.sub("", text))


def para_text(para) -> str:
    """문단의 평문. `w:t` 만 잇는다 — `w:tab`·`w:br` 은 글자가 없다.

    `w:delText`(지운 글자)는 뺀다. `mc:Fallback` 아래와 **중첩**
    `w:txbxContent` 도 뺀다 (`ir0.text_of` 와 같은 범위).
    """
    out = []

    def walk(node, depth):
        for child in list(node):
            tag = child.tag
            if tag in (C.MC + "Fallback", C.MC2 + "Fallback"):
                continue
            if tag == W + "txbxContent":
                continue            # 글상자는 **따로** 문단으로 센다
            if tag == W + "p" and depth:
                continue            # 안쪽 문단은 그 문단의 글자다
            if tag == W + "t":
                out.append(child.text or "")
                continue
            if tag == W + "delText":
                continue
            walk(child, depth + 1)

    walk(para, 0)
    return "".join(out)


def label_of(fmt: str, lvl_text: str) -> str:
    """라벨의 **성질**만 본다 — 비었는가 · 강조 글자가 들었는가.

    값(번호)은 카운터가 필요하므로 세지 않는다. `%n` 은 숫자 한 자로
    바꿔 둔다 (강조 글자 판정에만 쓴다).
    """
    if fmt == "bullet":
        return lvl_text
    if fmt == "none" or not lvl_text:
        return ""
    return PLACE.sub("1", lvl_text)


def markdown(src: str, cache: str, seat: int) -> str:
    """제품 CLI 로 Markdown 을 만든다. 이미 있으면 다시 만들지 않는다."""
    out = os.path.join(cache, "doc%04d.md" % seat)
    if not os.path.exists(out):
        env = dict(os.environ, PYTHONPATH="03_src")
        got = subprocess.run(
            [sys.executable, "-m", "word2md", src, "-o", out,
             "--media", os.path.join(cache, "m%04d" % seat)],
            env=env, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        if got.returncode != 0:
            return ""
    with open(out, encoding="utf-8") as handle:
        return handle.read()


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--paths", dest="listing", required=True)
    ap.add_argument("--md-cache", dest="cache", required=True)
    args = ap.parse_args(argv)
    with open(args.listing, encoding="utf-8") as handle:
        todo = [one.strip() for one in handle if one.strip()]
    os.makedirs(args.cache, exist_ok=True)

    state = collections.Counter()
    docs = collections.defaultdict(set)
    rows = []
    for seat, src in enumerate(todo, 1):
        try:
            zf = zipfile.ZipFile(src)
        except BaseException:                               # noqa: BLE001
            continue
        with zf:
            doc = C.xml_of(zf, "word/document.xml")
            if doc is None:
                continue
            styles = C.style_numbering(C.xml_of(zf, "word/styles.xml"))
            nums, _a = C.numbering_defs(C.xml_of(zf, "word/numbering.xml"))
            roots = [doc] + [C.xml_of(zf, one) for one in C.part_names(zf)]
        flat = None
        for root in roots:
            if root is None:
                continue
            for para in C.paragraphs(root):
                num = para.find(W + "pPr/" + W + "numPr")
                num_id = ilvl = None
                if num is not None:
                    got = num.find(W + "numId")
                    lvl = num.find(W + "ilvl")
                    num_id = got.get(W + "val", "") if got is not None else ""
                    ilvl = lvl.get(W + "val") if lvl is not None else None
                else:
                    style = para.find(W + "pPr/" + W + "pStyle")
                    if style is not None:
                        got = styles.get(style.get(W + "val"))
                        if got is not None:
                            num_id, ilvl = got
                if num_id is None or num_id in ("", "0"):
                    continue
                levels = nums.get(num_id)
                if levels is None:
                    continue
                here = levels.get(int(ilvl or 0))
                if here is None:
                    continue
                fmt, lvl_text = here
                label = label_of(fmt, lvl_text)
                tail = bare(para_text(para))
                if not label:
                    key = "(가) 라벨이 비었다"
                elif any(one in label for one in STRIPPED):
                    key = "측정 불가 — 라벨에 강조 글자"
                elif len(tail) < MIN_FRAG:
                    key = "측정 불가 — 꼬리 10자 미만"
                else:
                    if flat is None:
                        flat = bare(markdown(src, args.cache, seat))
                    key = ("출력에서 자리를 찾았다"
                           if tail[:MIN_FRAG] in flat
                           else "측정 불가 — 꼬리가 출력에 없다")
                state[key] += 1
                docs[key].add(src)
                rows.append((src, key, tail[:28]))

    print("# 갈래 여섯의 독립 재계산 (n4_rest 를 쓰지 않는다)")
    print()
    print("   %-36s %6s %6s" % ("갈래", "건수", "문서"))
    for key, num in state.most_common():
        print("   %-36s %6d %6d" % (key, num, len(docs[key])))
    print("   %-36s %6d" % ("합", sum(state.values())))
    print()
    out = [one for one in rows if one[1] == "측정 불가 — 꼬리가 출력에 없다"]
    seen = collections.Counter(os.path.basename(one[0])[:20] for one in out)
    print("## 꼬리가 출력에 없는 자리의 문서별 수")
    for key, num in seen.most_common():
        print("   %-24s %6d" % (key, num))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
