# -*- coding: utf-8 -*-
"""문서 하나를 단계별로 통과시키고 결과를 JSON 한 줄로 낸다.

**이 파일은 05_external/ 밖을 수정하지 않는다.** `03_src/word2md` 와
`04_check/*.py` 는 **불러 쓰기만** 한다 (과제 규칙 1·3).

단계 이름은 실제 구조를 쓴다 (`02_docs/spec/materialize.md` §1 의
`IR₀ → DLA(라벨) → IR₁(평면) → Materialize → 트리 → Emitter`):

    Parse(IR0)               parse.parse
    Label(DLA)               dla.pipeline.run(skip=("DR",))
    Flatten(dla/refined.py)  DR 패스 — dla.pipeline.run() 전체
    Materialize              materialize.apply
    IR1                      ir1.tree.build
    Emit                     emit.render
    Extract(main.py convert) 미디어 바이트 회수

부모가 60 초 상한으로 죽인다. 여기서는 시간을 재기만 한다.

    python3 05_external/tools/probe_one.py <docx> [--roundtrip] [--leaves]

## 세는 갈래 — **손실 쪽만** (AGENTS.md §6.6)

I8 과 **같은 눈**이다 — 0번(손실)만 보고 1번과 **2번 이상(중복)은 세지
않는다.** 그러므로 이 줄의 수로 중복을 말할 수 없다.
"""

from __future__ import annotations

import importlib.util
import json
import os
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import emit, materialize, parse                 # noqa: E402
from word2md.dla import pipeline, walk                       # noqa: E402
from word2md.ir1 import tree                                 # noqa: E402

STAGES = ("Parse(IR0)", "Label(DLA)", "Flatten(dla/refined.py)",
          "Materialize", "IR1", "Emit", "Extract(main.py convert)")


def _check(name):
    """`04_check/<name>.py` 를 **그 파일에서** 읽어 온다.

    번호로 시작하는 디렉터리는 import 문에 쓸 수 없다 (AGENTS.md §3).
    `04_check/output.py` 가 `08_output/emit.py` 에 쓰는 것과 같은 방법이다.
    """
    path = os.path.join(ROOT, "04_check", name + ".py")
    spec = importlib.util.spec_from_file_location("check_" + name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _brief(exc: BaseException) -> str:
    frames = traceback.extract_tb(exc.__traceback__)
    where = ""
    for frame in reversed(frames):
        if "word2md" in frame.filename:
            where = "%s:%d" % (os.path.basename(frame.filename), frame.lineno)
            break
    return "%s: %s @%s" % (type(exc).__name__, str(exc)[:160], where)


def probe(src: str, want_roundtrip: bool, want_leaves: bool) -> dict:
    out = {"src": os.path.basename(src),
           "bytes": os.path.getsize(src),
           "ok": False, "stage": None, "error": None,
           "secs": {}, "counts": {}, "violations": []}

    def timed(stage, fn):
        start = time.monotonic()
        value = fn()
        out["secs"][stage] = round(time.monotonic() - start, 3)
        return value

    try:
        doc = timed("Parse(IR0)", lambda: parse.parse(src))
        out["stage"] = "Label(DLA)"
        timed("Label(DLA)", lambda: pipeline.run(doc, skip=("DR",)))
        out["stage"] = "Flatten(dla/refined.py)"
        labels = timed("Flatten(dla/refined.py)", lambda: pipeline.run(doc))
        out["stage"] = "Materialize"
        result = timed("Materialize",
                       lambda: materialize.apply(labels.refined, labels.tables,
                                                 walk.tables(doc)))
        out["stage"] = "IR1"
        built = timed("IR1", lambda: tree.build(result.nodes))
        out["stage"] = "Emit"
        rendered = timed("Emit", lambda: emit.render(doc, labels, result))
        out["stage"] = "Extract(main.py convert)"

        def _media():
            blobs = {}
            for target, name in rendered.media:
                blob = parse.part(src, target)
                if blob is not None:
                    blobs[name] = blob
            return blobs
        blobs = timed("Extract(main.py convert)", _media)
    except BaseException as exc:                      # noqa: BLE001
        if out["stage"] is None:
            out["stage"] = "Parse(IR0)"
        out["error"] = _brief(exc)
        return out

    out["stage"] = None
    out["ok"] = True
    out["counts"] = {
        "refined": len(labels.refined),
        "moves": len(result.moves),
        "tree_nodes": len(list(built.nodes())),
        "md_chars": len(rendered.markdown),
        "media_listed": len(rendered.media),
        "media_bytes_back": len(blobs),
    }

    # σ 재구성 — materialize.check 가 빈 문자열이면 일치
    sigma = materialize.check(labels.refined, result)
    if sigma:
        out["violations"].append(["sigma", sigma[:200]])
    # 그림 목록 대 실제 바이트
    if len(rendered.media) != len(blobs):
        out["violations"].append(
            ["media", "목록 %d개 · 회수 %d개"
             % (len(rendered.media), len(blobs))])

    if want_roundtrip:
        rt = _check("roundtrip")
        try:
            got, want = rt.tally(doc), rt.source(src)
            lost = {k: [want[k], got[k]]
                    for k in ("문단", "표", "셀", "글자", "Drawing", "Chart",
                              "계열", "차트점", "Math", "Sdt")
                    if got[k] != want[k]}
            out["roundtrip"] = lost
            if lost:
                out["violations"].append(["roundtrip", json.dumps(
                    lost, ensure_ascii=False)[:200]])
        except BaseException as exc:                  # noqa: BLE001
            out["roundtrip_error"] = _brief(exc)

    if want_leaves:
        em = _check("emitted")
        try:
            import io
            import contextlib
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                seen, lost = em._check(out["src"], src, rendered.markdown)
            out["leaves"] = [seen, lost]
            if lost:
                out["violations"].append(["I8", "잎 %d개 중 %d개 어긋남"
                                          % (seen, lost)])
        except BaseException as exc:                  # noqa: BLE001
            out["leaves_error"] = _brief(exc)

    return out


def main(argv) -> int:
    src = argv[0]
    print(json.dumps(probe(src, "--roundtrip" in argv, "--leaves" in argv),
                     ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
