# -*- coding: utf-8 -*-
"""하네스를 **케이스마다 단독으로** 돌리고 JSON 을 모은다.

`harness/` 는 수정하지 않는다 (과제 규칙 3). CLI 를 그대로 부른다.

두 가지를 래퍼가 맡는다.

1. `--json` 은 케이스마다 **덮어쓴다.** 전체 실행이 끝나면 마지막 케이스
   하나만 남는다. 케이스마다 읽어서 모은다.
2. 케이스가 출력 디렉터리를 공유하면 이미지 점수가 서로를 덮는다
   (AGENTS.md §7). 케이스마다 출력을 비운다.

    python3 05_external/tools/run_harness.py <픽스처> <결과.json> <엔진>
"""

from __future__ import annotations

import glob
import json
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
LIMIT = 120          # 하네스는 풀기·채점까지 하므로 변환 60 초보다 넉넉히


def cases(fixtures: str):
    out = []
    for docx in sorted(glob.glob(os.path.join(fixtures, "*.docx"))):
        stem = os.path.splitext(os.path.basename(docx))[0]
        if os.path.exists(os.path.join(fixtures, stem + ".golden.md")):
            out.append(stem)
    return out


def main(argv) -> int:
    fixtures, dest, engine = argv[0], argv[1], argv[2]
    outdir = os.path.join(os.path.dirname(dest),
                          "_out_" + os.path.basename(dest).split(".")[0])
    tmp = os.path.join(outdir, "_case.json")
    rows = []
    names = cases(fixtures)
    for i, case in enumerate(names, 1):
        shutil.rmtree(outdir, ignore_errors=True)
        os.makedirs(outdir, exist_ok=True)
        start = time.monotonic()
        try:
            proc = subprocess.run(
                [sys.executable, "-m", "harness", "-c", case, "-e", engine,
                 "--fixtures", fixtures, "--out", outdir, "--json", tmp],
                capture_output=True, timeout=LIMIT, cwd=ROOT,
                env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
            err = None if proc.returncode == 0 else (
                "종료코드 %d · %s" % (proc.returncode,
                                   proc.stderr.decode("utf-8", "replace")
                                   [-300:].strip()))
        except subprocess.TimeoutExpired:
            err = "TIMEOUT %ds" % LIMIT
        wall = round(time.monotonic() - start, 2)
        row = {"case": case, "engine": engine, "wall": wall, "error": err}
        if err is None and os.path.exists(tmp):
            with open(tmp, encoding="utf-8") as handle:
                got = json.load(handle)
            got_engines = [e for e in got.get("engines", [])
                           if e.get("engine") == engine]
            if got_engines:
                row["scores"] = got_engines[0].get("scores")
                row["stats"] = got_engines[0].get("stats")
                row["engine_error"] = got_engines[0].get("error")
        rows.append(row)
        mark = "ok" if row.get("scores") else "**실패**"
        print("[%3d/%3d] %-8s %-46s %s"
              % (i, len(names), mark, case[:46],
                 "" if row.get("scores") is None else
                 "%.3f" % row["scores"].get("overall", -1)), flush=True)
    shutil.rmtree(outdir, ignore_errors=True)
    with open(dest, "w", encoding="utf-8") as handle:
        json.dump(rows, handle, ensure_ascii=False, indent=1)
    print("→ %s (%d건)" % (dest, len(rows)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
