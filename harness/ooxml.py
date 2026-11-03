"""OOXML 패키지 취급 — zip(.docx)과 풀어놓은 디렉터리를 동등하게 다룬다.

이 프로젝트의 워크플로는 README 대로 `unzip file.docx -d out` 이므로, 변환기는
**디렉터리**를 입력으로 받을 수 있어야 한다. 그래서 하네스도 두 형태를 모두
같은 인터페이스로 읽는다.

동시에 커밋된 디렉터리(`00_test/L1_naive/`)가 원본 docx 와 **어긋날 수 있다**는
위험이 있다. 공백만 다른 pretty-print 는 정상이지만 내용이 달라지면 분석과
채점이 서로 다른 문서를 보게 된다. `drift()` 가 그것을 잡는다.
"""

from __future__ import annotations

import hashlib
import os
import posixpath
import xml.etree.ElementTree as ET
import zipfile
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
WP = "{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
EMU_PER_PX = 914400 / 96.0
DECORATIVE_PX = 40  # 규약: 렌더 40px 미만은 장식 이미지로 보고 제거


class Package:
    """.docx(zip) 또는 풀어놓은 디렉터리에 대한 공통 접근자."""

    def __init__(self, path: str):
        self.path = path
        self.is_zip = zipfile.is_zipfile(path) and not os.path.isdir(path)

    def read(self, name: str) -> bytes:
        if self.is_zip:
            with zipfile.ZipFile(self.path) as z:
                return z.read(name)
        with open(os.path.join(self.path, *name.split("/")), "rb") as fh:
            return fh.read()

    def names(self) -> List[str]:
        if self.is_zip:
            with zipfile.ZipFile(self.path) as z:
                return sorted(n for n in z.namelist() if not n.endswith("/"))
        out = []
        for root, _, files in os.walk(self.path):
            for f in files:
                if f == ".DS_Store":
                    continue
                rel = os.path.relpath(os.path.join(root, f), self.path)
                out.append(rel.replace(os.sep, "/"))
        return sorted(out)

    def exists(self, name: str) -> bool:
        try:
            self.read(name)
            return True
        except (KeyError, OSError):
            return False


def canon(data: bytes):
    """공백을 무시한 XML 정규형. pretty-print 차이를 지우고 내용만 남긴다."""
    def walk(e):
        return (e.tag,
                tuple(sorted(e.attrib.items())),
                (e.text or "").strip(),
                tuple(walk(c) for c in e))
    return walk(ET.fromstring(data))


def drift(a: str, b: str) -> List[str]:
    """두 패키지의 내용 차이. 공백/포맷 차이는 무시하고 실제 내용만 본다."""
    pa, pb = Package(a), Package(b)
    na, nb = set(pa.names()), set(pb.names())
    out = ["%s: 한쪽에만 있음" % n for n in sorted(na ^ nb)]
    for name in sorted(na & nb):
        da, db = pa.read(name), pb.read(name)
        if da == db:
            continue
        if name.endswith(".xml") or name.endswith(".rels"):
            try:
                if canon(da) == canon(db):
                    continue  # 들여쓰기만 다름 — 정상
            except ET.ParseError:
                pass
        out.append("%s: 내용 불일치" % name)
    return out


@dataclass
class ImageAsset:
    order: int              # 문서 등장 순서 (0-base)
    rid: str
    target: str             # word/media/<sha1>.png
    width_px: float
    height_px: float
    sha256: str
    nbytes: int
    expected_name: str = ""  # golden.md 가 참조하는 파일명
    decorative: bool = False

    @property
    def label(self) -> str:
        return self.expected_name or ("장식 이미지 #%d" % (self.order + 1))


def images(src: str, golden_names: Optional[List[str]] = None) -> List[ImageAsset]:
    """문서 등장 순서대로 임베드 이미지를 뽑는다.

    golden 이 참조하는 파일명을 넘기면 순서대로 매칭한다. 렌더 40px 미만은
    장식으로 분류해 매칭 대상에서 빼는데, 규약상 본문에서 제거되므로 golden
    에는 등장하지 않기 때문이다.
    """
    pkg = Package(src)
    rels = {r.get("Id"): r.get("Target")
            for r in ET.fromstring(pkg.read("word/_rels/document.xml.rels"))}
    body = ET.fromstring(pkg.read("word/document.xml")).find(W + "body")

    out: List[ImageAsset] = []
    for i, dr in enumerate(body.iter(W + "drawing")):
        node = dr.find(WP + "inline")
        if node is None:
            node = dr.find(WP + "anchor")
        if node is None:
            continue
        ext = node.find(WP + "extent")
        blip = node.find(".//" + A + "blip")
        if ext is None or blip is None:
            continue
        rid = blip.get(R + "embed")
        target = posixpath.normpath(posixpath.join("word", rels[rid]))
        data = pkg.read(target)
        w_px, h_px = int(ext.get("cx")) / EMU_PER_PX, int(ext.get("cy")) / EMU_PER_PX
        out.append(ImageAsset(
            order=i, rid=rid, target=target, width_px=w_px, height_px=h_px,
            sha256=hashlib.sha256(data).hexdigest(), nbytes=len(data),
            decorative=max(w_px, h_px) < DECORATIVE_PX,
        ))

    if golden_names:
        keep = [a for a in out if not a.decorative]
        for asset, name in zip(keep, golden_names):
            asset.expected_name = name
    return out


@dataclass
class AssetAudit:
    expected: int = 0          # golden 이 요구하는 이미지 수 (장식 제외)
    recovered: int = 0         # 원본 바이트와 sha256 이 일치한 수
    missing: List[str] = None
    reencoded: int = 0         # 파일은 있으나 바이트가 다름 (재인코딩/크롭)
    decorative_emitted: int = 0  # 제거했어야 할 장식 이미지를 내보낸 수
    files_found: int = 0

    def __post_init__(self):
        if self.missing is None:
            self.missing = []

    @property
    def score(self) -> float:
        return round(self.recovered / self.expected, 4) if self.expected else 1.0


def audit_media(outdir: str, assets: List[ImageAsset]) -> AssetAudit:
    """변환기가 떨군 이미지 파일을 원본 바이트와 대조한다.

    features.md 가 media/*.png 를 '변환기가 추출한 결과와 대조용'으로 규정하므로,
    마크다운만 채점해서는 이 계약을 검증할 수 없다.
    """
    by_hash: Dict[str, ImageAsset] = {a.sha256: a for a in assets}
    wanted = [a for a in assets if not a.decorative]
    audit = AssetAudit(expected=len(wanted))

    seen = set()
    if os.path.isdir(outdir):
        for root, _, files in os.walk(outdir):
            for f in files:
                if os.path.splitext(f)[1].lower() not in (".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp"):
                    continue
                audit.files_found += 1
                with open(os.path.join(root, f), "rb") as fh:
                    h = hashlib.sha256(fh.read()).hexdigest()
                hit = by_hash.get(h)
                if hit is None:
                    audit.reencoded += 1
                elif hit.decorative:
                    audit.decorative_emitted += 1
                else:
                    seen.add(hit.sha256)

    audit.recovered = len(seen)
    audit.missing = [a.label for a in wanted if a.sha256 not in seen]
    return audit


def unzip(docx: str, dest: str) -> str:
    """docx 를 dest 에 푼다. 이미 최신이면 건너뛴다."""
    stamp = os.path.join(dest, ".stamp")
    src_mtime = os.path.getmtime(docx)
    if os.path.exists(stamp):
        with open(stamp) as fh:
            if fh.read().strip() == str(src_mtime):
                return dest
    if os.path.isdir(dest):
        import shutil
        shutil.rmtree(dest)
    os.makedirs(dest, exist_ok=True)
    with zipfile.ZipFile(docx) as z:
        z.extractall(dest)
    with open(stamp, "w") as fh:
        fh.write(str(src_mtime))
    return dest
