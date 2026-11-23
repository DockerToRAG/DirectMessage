# -*- coding: utf-8 -*-
"""표본의 `.docx` 를 내려받는다. **받은 것은 믿지 않는다** (과제 규칙 5).

- 저장 이름은 **메타데이터의 `id`**(sha256 문자열)다. 원본 `filename` 을
  쓰면 경로 조작(`../`)과 이름 충돌이 들어온다
- 전용 디렉터리 `data/docx-corpus/files/` 아래에만 쓴다
- 응답 크기 상한 64 MB. 받기 상한 120 초
- **`curl` 로 받는다.** `urllib` 은 이 호스트(Cloudflare)와 TLS 협상이
  깨진다 — 실측으로 205 건 전부 `TLSV1_ALERT_PROTOCOL_VERSION` 이었다
- **`--http1.1` 을 준다.** 주지 않으면 205 건 중 5 건이 실패한다
  (`curl:92` HTTP/2 스트림 오류 1 · `curl:28` 시간 초과 2 ·
  `curl:35` TLS 1 … 2). 실측: 다섯 건 전부 `--http1.1 --retry 2` 로
  받힌다. 시간 초과로 끊긴 파일은 **64 KiB 의 배수에서 잘려** 있었고
  zip 의 중앙 디렉터리(`PK\x05\x06`)가 없었다
- 받은 뒤 `triage.py` 로 매크로·암호화를 가른다. 그 안에서 아무것도
  실행하지 않는다

    python3 05_external/tools/fetch_corpus.py
"""

from __future__ import annotations

import json
import os
import sys
import time
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.dirname(os.path.dirname(HERE))
DATA = os.path.join(ROOT, "05_external", "data", "docx-corpus")
FILES = os.path.join(DATA, "files")

import triage                                              # noqa: E402

CAP = 64 * 1024 * 1024
TIMEOUT = 300
# 일반적인 클라이언트 이름만 보낸다. 사용자나 프로젝트를 식별하는 것은
# 외부로 내보내지 않는다.
AGENT = "Mozilla/5.0 (compatible; corpus-fetch/1.0)"


def rows():
    out = []
    with open(os.path.join(DATA, "sample.txt"), encoding="utf-8") as handle:
        for line in handle:
            if line.startswith("#") or not line.strip():
                continue
            ident, kind, lang, words, url = line.rstrip("\n").split("\t")
            out.append({"id": ident, "type": kind, "language": lang,
                        "word_count": int(words), "url": url})
    return out


def fetch(url: str, dest: str) -> str:
    try:
        proc = subprocess.run(
            ["curl", "-sL", "--http1.1", "--retry", "2",
             "--max-time", str(TIMEOUT),
             "--max-filesize", str(CAP), "-A", AGENT,
             "-o", dest, "-w", "%{http_code}", url],
            capture_output=True, timeout=TIMEOUT + 30)
    except subprocess.TimeoutExpired:
        return "timeout"
    if proc.returncode != 0:
        return "curl:%d" % proc.returncode
    code = proc.stdout.decode("ascii", "replace").strip()
    if code != "200":
        return "http:%s" % code
    if not os.path.exists(dest) or not os.path.getsize(dest):
        return "empty"
    return "ok"


def main() -> int:
    os.makedirs(FILES, exist_ok=True)
    items = rows()
    log = []
    tally = {}
    for i, item in enumerate(items, 1):
        dest = os.path.join(FILES, item["id"] + ".docx")
        if os.path.exists(dest) and os.path.getsize(dest):
            state = "cached"
        else:
            state = fetch(item["url"], dest)
            time.sleep(0.2)                     # 같은 호스트에 몰아치지 않는다
        verdict = triage.triage(dest) if state in ("ok", "cached") else "-"
        if state in ("ok", "cached") and verdict != "ok":
            state = verdict
        item["fetch"] = state
        log.append(item)
        tally[state] = tally.get(state, 0) + 1
        print("[%3d/%3d] %-14s %-6s %-14s %s"
              % (i, len(items), state, item["language"], item["type"],
                 item["id"][:16]), flush=True)
    with open(os.path.join(DATA, "fetch_log.json"), "w",
              encoding="utf-8") as out:
        json.dump(log, out, ensure_ascii=False, indent=1)
    print()
    print("결과:", tally)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
