#!/usr/bin/env python3
"""Upstage Document Parse 어댑터.

    python3 upstage_document_parse.py <docx> <out.md> [outdir]

주의: 이 스크립트는 입력 문서를 Upstage API로 **업로드**합니다. 사내 기밀
픽스처를 외부로 보내는 동작이므로, 하네스는 `--allow-network` 없이는 이
어댑터를 실행하지 않습니다.

환경변수
    UPSTAGE_API_KEY   필수
    UPSTAGE_MODEL     기본 document-parse
    UPSTAGE_OCR       auto | force (기본 auto)

산출물
    <out.md>              elements 를 문서 순서대로 이어 붙인 마크다운
    <outdir>/raw.json     원본 응답 (카테고리·좌표 분석용)
    <outdir>/media/*.png  figure 요소의 base64 크롭
"""

from __future__ import annotations

import base64
import json
import mimetypes
import os
import sys
import urllib.error
import urllib.request
import uuid

ENDPOINT = "https://api.upstage.ai/v1/document-digitization"
# 본문에서 걷어낼 카테고리. 머리말·꼬리말·페이지 번호는 F28/F29 규약상 제거 대상.
DROP = {"header", "footer"}


def _multipart(fields, files):
    boundary = "----word2md" + uuid.uuid4().hex
    body = bytearray()
    for key, val in fields:
        body += ("--%s\r\nContent-Disposition: form-data; name=\"%s\"\r\n\r\n%s\r\n"
                 % (boundary, key, val)).encode()
    for key, path in files:
        ctype = mimetypes.guess_type(path)[0] or "application/octet-stream"
        with open(path, "rb") as fh:
            data = fh.read()
        body += ("--%s\r\nContent-Disposition: form-data; name=\"%s\"; filename=\"%s\"\r\n"
                 "Content-Type: %s\r\n\r\n" % (boundary, key, os.path.basename(path), ctype)).encode()
        body += data + b"\r\n"
    body += ("--%s--\r\n" % boundary).encode()
    return bytes(body), "multipart/form-data; boundary=%s" % boundary


def main(argv):
    if len(argv) < 3:
        print(__doc__, file=sys.stderr)
        return 2
    docx, out_md = argv[1], argv[2]
    outdir = argv[3] if len(argv) > 3 else os.path.dirname(out_md) or "."

    key = os.environ.get("UPSTAGE_API_KEY")
    if not key:
        print("UPSTAGE_API_KEY 가 설정되지 않았습니다.", file=sys.stderr)
        return 2

    body, ctype = _multipart(
        [
            ("model", os.environ.get("UPSTAGE_MODEL", "document-parse")),
            ("ocr", os.environ.get("UPSTAGE_OCR", "auto")),
            ("output_formats", '["markdown", "html", "text"]'),
            ("base64_encoding", '["figure", "chart", "table"]'),
            ("coordinates", "true"),
        ],
        [("document", docx)],
    )
    req = urllib.request.Request(
        ENDPOINT, data=body,
        headers={"Authorization": "Bearer " + key, "Content-Type": ctype},
    )
    try:
        with urllib.request.urlopen(req, timeout=300) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        print("HTTP %s: %s" % (exc.code, exc.read().decode("utf-8", "replace")[:500]), file=sys.stderr)
        return 1

    os.makedirs(outdir, exist_ok=True)
    media = os.path.join(outdir, "media")
    with open(os.path.join(outdir, "raw.json"), "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=2)

    chunks, fig_no = [], 0
    for el in payload.get("elements", []):
        category = el.get("category", "")
        if category in DROP:
            continue
        md = (el.get("content") or {}).get("markdown", "")
        if category in ("figure", "chart") and el.get("base64_encoding"):
            os.makedirs(media, exist_ok=True)
            fig_no += 1
            name = "figure_%03d.png" % fig_no
            with open(os.path.join(media, name), "wb") as fh:
                fh.write(base64.b64decode(el["base64_encoding"]))
            md = "![](media/%s)" % name if not md.strip() else md
        if md.strip():
            chunks.append(md.strip())

    text = "\n\n".join(chunks) if chunks else (payload.get("content") or {}).get("markdown", "")
    os.makedirs(os.path.dirname(os.path.abspath(out_md)), exist_ok=True)
    with open(out_md, "w", encoding="utf-8") as fh:
        fh.write(text.rstrip() + "\n")

    usage = payload.get("usage", {})
    print("elements=%d pages=%s -> %s" % (len(payload.get("elements", [])), usage.get("pages"), out_md))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
