# -*- coding: utf-8 -*-
"""Q-111 — "출력에 닿는 문서" 를 **전체 변환 바이트**로 다시 센다. 측정 전용.

`q111_pages.py` 는 `materialize._carry_pages` 의 투영으로 출력 변화를 센다.
그 투영이 맞는지 여기서 `__main__.convert` 의 Markdown 바이트를 견주어 본다.
변형은 `pages.refine` 을 감싸 끼운다(끝나면 되돌린다) — 사본 파일은 그대로다.

    python3 -B q111_render.py --src <사본/03_src> --tree <해시> \\
        <경로 목록> <q111_docs.jsonl> <출력 .txt>

견주는 것: 변형마다 바이트가 다른 문서의 **집합**과 투영이 바뀐 문서의 집합.
같은 입력을 기준으로 두 번 돌려 바이트가 같은지(결정성)도 본다.

분모: 목록 가운데 `q111_docs.jsonl` 에 읽힌 것으로 남은 문서. 견주는 것은
Markdown 바이트뿐이다 — 미디어는 쪽 계산과 무관하므로 보지 않는다.

**"출력에 닿는 문서 수" 는 여기 바이트 수가 정답이다.** 투영은 넘치게 센다 —
표식이 출력에 나오지 않는 블록(F-66)에서 경계가 옮겨지면 투영만 바뀐다.
"""

import sys

from q111_common import take_src

SRC, TREE, ARGV = take_src(sys.argv)

import io  # noqa: E402
import json  # noqa: E402
import zipfile  # noqa: E402

import q111_common as C  # noqa: E402

C.check_import(SRC)

from word2md import __main__ as MAIN  # noqa: E402
from word2md import parse  # noqa: E402
from word2md.dla import heights as H  # noqa: E402
from word2md.dla import pages as PG  # noqa: E402

import q111_pages as QP  # noqa: E402

ORIG_REFINE = PG.refine
STATE = {"titlepg": [], "evenodd": False}


def wrap(key):
    """변형 `key` 의 `refine`. 원래 `refine` 을 바뀐 함수 아래서 부른다."""
    def refine(doc, bounds, scale):
        titlepg = STATE["titlepg"]
        if len(titlepg) != len(doc.sections):
            titlepg = [False] * len(doc.sections)
        evenodd = STATE["evenodd"]
        if key in ("max", "default", "max_all", "max_notb", "perpage"):
            hf, _ = QP.hf_heights(doc, scale, parse._RELS)
        if key == "perpage":
            limits = [QP.m1_limits(s, hf[i])
                      for i, s in enumerate(doc.sections)]
            pages1, _ = QP.refine_per_page(doc, bounds, scale, limits,
                                           titlepg, evenodd)
            base = ORIG_REFINE(doc, bounds, scale)
            return pages1, base[1], base[2]
        frames_fn = em_fn = None
        use = scale
        if key in ("max", "default", "max_all", "max_notb"):
            mode = "max" if key == "max_notb" else key
            made = [QP.m1_frame(s, hf[i], mode, titlepg[i], evenodd,
                                key != "max_notb")[0]
                    for i, s in enumerate(doc.sections)]
            frames_fn = QP.frames_from(made)
        elif key.startswith("x"):
            em_fn = QP.scaled_em(float(key[1:]))
        elif key == "A1.0":
            use = QP.dataclasses.replace(scale, ambiguous=1.0)
        try:
            if frames_fn is not None:
                H.frames = frames_fn
            if em_fn is not None:
                H.em_ratio = em_fn
            return ORIG_REFINE(doc, bounds, use)
        finally:
            H.frames = QP.ORIG_FRAMES
            H.em_ratio = QP.ORIG_EM
    return refine


def render(path, key):
    if key == "base":
        return MAIN.convert(path)[0]
    PG.refine = wrap(key)
    try:
        return MAIN.convert(path)[0]
    finally:
        PG.refine = ORIG_REFINE


KEYS = (("max", "m1"), ("default", "m1"), ("perpage", "m1"),
        ("max_all", "m1"), ("max_notb", "m1"),
        ("x0.9", "m3"), ("x0.95", "m3"), ("x1.05", "m3"), ("x1.1", "m3"),
        ("A1.0", "m3"))


def main():
    if len(ARGV) != 4:
        raise SystemExit("쓰는 법: q111_render.py --src S --tree T 목록 "
                         "docs.jsonl 출력")
    paths = C.read_paths(ARGV[1])
    with io.open(ARGV[2], encoding="utf-8") as handle:
        recs = {r["path"]: r for r in (json.loads(l) for l in handle)
                if "path" in r and "error" not in r}
    bytes_diff = {key: set() for key, _ in KEYS}
    nondet = []
    done = 0
    for path in paths:
        if path not in recs:
            continue
        with zipfile.ZipFile(path) as zf:
            STATE["titlepg"] = C.title_pages(zf)
            STATE["evenodd"] = C.evenodd(zf)
        base = render(path, "base")
        if render(path, "base") != base:
            nondet.append(recs[path]["name"])
        for key, _ in KEYS:
            if render(path, key) != base:
                bytes_diff[key].add(recs[path]["name"])
        done += 1
    lines = ["# Q-111 전체 변환 대조 — 묶음 해시 %s" % TREE,
             "문서 %d · 기준 두 번 돌려 바이트가 다른 문서 %d %s"
             % (done, len(nondet), nondet)]
    for key, group in KEYS:
        proj = {r["name"] for r in recs.values()
                if r[group][key]["changed"] > 0}
        lines.append("  %-8s 바이트가 다른 문서 %3d · 투영이 바뀐 문서 %3d · "
                     "집합 같음 %s%s"
                     % (key, len(bytes_diff[key]), len(proj),
                        bytes_diff[key] == proj,
                        "" if bytes_diff[key] == proj else
                        " · 바이트만 %s · 투영만 %s"
                        % (sorted(bytes_diff[key] - proj),
                           sorted(proj - bytes_diff[key]))))
    with open(ARGV[3], "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
