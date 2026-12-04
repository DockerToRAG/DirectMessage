# -*- coding: utf-8 -*-
"""받은 파일을 **열어 보기 전에** 분류한다 (과제 규칙 5).

    skip:macro      `.docm`/`.dotm`, 또는 zip 안에 `vbaProject.bin`
    skip:encrypted  OLE 복합문서(`EncryptedPackage`) 또는 zip 이 아님
    skip:notdocx    zip 이지만 본문 파트가 없다 — **이름이 아니라 관계로**
                    찾는다. `alternate_document_path.docx` 는 본문이
                    `word/document2.xml` 인 정상 문서이고, 이름으로 보면
                    오분류된다 (실측)
    ok              나머지

여기서는 **읽기만** 한다. 내려받은 디렉터리 안에서 아무것도 실행하지 않는다.
"""

from __future__ import annotations

import json
import os
import sys
import zipfile

OLE = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"
OFFICE_DOC = ("officeDocument", "/officeDocument")


def z_read(path: str) -> bytes:
    """루트 관계 파트. 없으면 빈 바이트."""
    try:
        with zipfile.ZipFile(path) as z:
            return z.read("_rels/.rels")
    except (KeyError, zipfile.BadZipFile, OSError):
        return b""


def _main_part(names, rels: bytes) -> bool:
    """본문 파트를 **관계 타입**으로 찾는다 (`roundtrip.py` 와 같은 원칙)."""
    if b"officeDocument" in rels:
        return True
    return "word/document.xml" in names


def triage(path: str) -> str:
    ext = os.path.splitext(path)[1].lower()
    if ext in (".docm", ".dotm"):
        return "skip:macro"
    try:
        with open(path, "rb") as handle:
            head = handle.read(8)
    except OSError as exc:
        return "skip:unreadable(%s)" % type(exc).__name__
    if head.startswith(OLE):
        return "skip:encrypted"          # 암호화 docx 는 OLE 포장으로 온다
    if not head.startswith(b"PK"):
        return "skip:notzip"
    try:
        with zipfile.ZipFile(path) as z:
            names = set(z.namelist())
    except (zipfile.BadZipFile, OSError):
        return "skip:badzip"
    if any(n.endswith("vbaProject.bin") for n in names):
        return "skip:macro"
    if not _main_part(names, z_read(path)):
        return "skip:notdocx"
    return "ok"


def main(argv) -> int:
    rows = [{"path": p, "verdict": triage(p)} for p in argv]
    print(json.dumps(rows, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
