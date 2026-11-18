# -*- coding: utf-8 -*-
"""문서 묶음을 `probe_one.py` 에 하나씩 태운다. 문서당 60 초 상한.

**별도 프로세스로 돌린다.** 믿을 수 없는 입력이므로(과제 규칙 5) 한 문서가
죽거나 멈춰도 나머지가 돌아야 한다. 같은 프로세스 안에서 `signal.alarm`
으로 끊으면 세그폴트나 C 수준 무한 루프를 못 끊는다.

    python3 05_external/tools/run_probe.py <결과.jsonl> <docx>...
    python3 05_external/tools/run_probe.py <결과.jsonl> --list <목록파일>
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
WORKER = os.path.join(HERE, "probe_one.py")
LIMIT = 60                                        # 초. 과제 명세


def run(src: str) -> dict:
    start = time.monotonic()
    try:
        proc = subprocess.run(
            [sys.executable, "-I", WORKER, src, "--roundtrip", "--leaves"],
            capture_output=True, timeout=LIMIT, cwd=ROOT,
            env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
    except subprocess.TimeoutExpired:
        return {"src": os.path.basename(src), "ok": False,
                "stage": "TIMEOUT", "error": "60초 초과",
                "wall": LIMIT, "violations": []}
    wall = round(time.monotonic() - start, 2)
    text = proc.stdout.decode("utf-8", "replace").strip()
    if proc.returncode != 0 or not text:
        return {"src": os.path.basename(src), "ok": False,
                "stage": "CRASH",
                "error": "종료코드 %d · %s" % (
                    proc.returncode,
                    proc.stderr.decode("utf-8", "replace")[-200:].strip()),
                "wall": wall, "violations": []}
    try:
        out = json.loads(text.splitlines()[-1])
    except ValueError:
        return {"src": os.path.basename(src), "ok": False,
                "stage": "CRASH", "error": "출력이 JSON 이 아니다: %s"
                % text[:160], "wall": wall, "violations": []}
    out["wall"] = wall
    out["path"] = src
    return out


def main(argv) -> int:
    dest, rest = argv[0], argv[1:]
    if rest and rest[0] == "--list":
        with open(rest[1], encoding="utf-8") as handle:
            paths = [line.strip() for line in handle if line.strip()]
    else:
        paths = rest
    done = 0
    with open(dest, "w", encoding="utf-8") as out:
        for path in paths:
            row = run(path)
            out.write(json.dumps(row, ensure_ascii=False) + "\n")
            out.flush()
            done += 1
            mark = "ok" if row.get("ok") else row.get("stage")
            print("[%4d/%4d] %-10s %s" % (done, len(paths), mark,
                                          os.path.basename(path)[:60]),
                  flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
