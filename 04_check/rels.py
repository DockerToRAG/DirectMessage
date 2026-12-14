# -*- coding: utf-8 -*-
"""`rels` 조회를 정답지로 잰다.

## 두 가지를 본다

**① 참조 해결률** — `rid` 가 있는 `Drawing`·`Hyperlink` 가 전부 풀리는가.
`rid` 가 없는 것은 미디어가 아니므로(실측: `sample` 의 앵커 선 도형) 분모에서
뺀다. **그림은 푼 경로가 패키지에 실제로 있어야 풀린 것이다** (Q-37) — 경로가
비었는지만 보면 모든 `Target` 을 뿌리 기준으로 푸는 변이(`word/` 가 빠진다)도
`해결 N/N` 으로 지나간다.

**② 정답지의 외부 URL** — 정답지에 적힌 `[글자](http…)` 의 URL 이 실제로
`Hyperlink.url` 로 들어왔는가. **이쪽이 본질이다** — 링크 글자와 URL 이 다르기
때문에 `rels` 없이는 복원 경로가 없다. 실측:

    L1_spec02   글자 `사내 표준 포털` → URL `https://standards.example.co.kr/…`

이미지 경로는 정답지와 직접 대조할 수 없다. 정답지가 `media/img003.jpg` 처럼
**출력용으로 이름을 바꿔 적기** 때문이고(원본은 `fig_b.jpg`), 그 이름 정책은
Emitter 소관이다. 그래서 정답지와는 해결률만 견준다. 이름의 **확장자**는
④ 의 합성 증인이 본다.

**③ `Target` 의 두 꼴이 어떻게 풀리는가** — 합성 증인 (F-40).

OPC 에서 `Target` 은 두 가지다. `/` 로 시작하면 **패키지 뿌리** 기준이고,
그렇지 않으면 그 `.rels` 를 가진 파트의 디렉터리 기준이다. 앞의 것을 상대
경로로 다루면 `base` 에 이어 붙어 **디렉터리가 겹쳐 쌓이고**(`word/word/…`),
그 파일이 없으므로 `parse` 가 **파트를 통째로 건너뛴다** (F-40).

`04_check` 는 `00_test/**/*.docx` 만 보므로(D-25) 이 꼴을 가진 문서가 코퍼스에
들었다 나가는 데 판정이 흔들려서는 안 된다. 그래서 기댓값을 **글자로 적은**
합성 증인을 둔다 (§6.5) — `once`·`fields`·`tocs` 와 같은 방식이다.

**수치는 주석에 적지 않는다.** 어느 문서에 몇 건이 있는지는 **기준 커밋과
함께** `05_external/reports/Q-27.report.md` 가 갖고, 어떤 검사가 이 결함을
잡고 못 잡는지도 같은 보고서의 **변이 실험**이 갖는다. 주석은 측정보다 오래
남는데 함께 갱신되지 않는다.

증인의 목록과 기댓값은 아래 `WITNESS` 상수와 `parts()` 가 가진다. 세는 수를
주석에 또 적지 않는다 — 두 곳에 있으면 갈라진다.

    (가) 절대 경로        `/word/footer1.xml`     → `word/footer1.xml`
    (나) 상대 경로        `footer1.xml`           → `word/footer1.xml`
    (다) 뿌리의 절대 경로  `/customXml/item1.xml`  → `customXml/item1.xml`
    (라) 바깥 링크        `TargetMode="External"` → `url` 그대로

**(나)와 (라)**가 고치면서 **지금 되는 것을 깨뜨리지 않았음**을 증언한다 —
그 둘은 고치기 전에도 초록이고, 각각을 겨눈 변이가 보고서 §4.4 에 있다.
(가)와 (나)는 **파트를 되찾는가**까지 본다 — 그것이 F-40 의 증상이다.

**④ 미디어 이름의 확장자를 무엇으로 정하는가** — 합성 증인 (F-43 · Q-41).

`Target` 의 확장자는 선언이고 바이트가 실물이다. **바이트 머리가 알려진
꼴인데 확장자가 그 꼴의 것이 아니면 그 꼴의 확장자**로 낸다. 맞으면 이름
그대로이고, 꼴을 모르면 `Target` 의 확장자 그대로다. `[Content_Types].xml`
은 보지 않는다 — 증인은 실례(F-43)처럼 `bin → image/png` 을 적어 둔다.
CLI 의 변환(`convert`)을 불러 링크와 내보낸 이름 · 바이트를 함께 본다.

    (마) `.bin`  · JPEG 머리   → `img001.jpg`
    (바) `.png`  · PNG 머리    → `img002.png`   그대로
    (사) `.bin`  · 모르는 머리  → `img003.bin`   그대로
    (아) `.jpeg` · JPEG 머리   → `img004.jpeg`  `.jpg` 로 바꾸지 않는다

번호는 내보낸 순서다. 바이트는 원문 그대로 나가야 한다 — 이름만 바뀐다.

**⑤ 본문 파트를 무엇으로 찾는가** — 합성 증인 (F-11 · Q-137).

본문 파트는 패키지 뿌리 관계(`_rels/.rels`)의 `officeDocument` 관계가
가리키는 파트다 (OPC). `word/document.xml` 은 관례의 이름일 뿐이다. 관계가
없거나 그 파트가 묶음에 없으면 관례의 이름으로 되돌아간다. 본문의 `rId` 는
**본문 파트 이름을 따른** 관계 파일(`word/_rels/main.xml.rels`)로 푼다.

묶음은 넷이 같고 **뿌리 관계만** 다르다. 본문 후보가 둘이다 — `word/main.xml`
과 관례 이름의 `word/document.xml`. 둘은 자기 관계 파일에 **같은 `rId`** 의
링크와 꼬리말을 두고 대상만 달리 둔다 — 어느 본문을 읽었는지와 본문의 `rId`
를 어느 관계 파일로 풀었는지가 글자로 갈린다.

    (자) transitional 관계 → `/word/main.xml`    본문 · 링크 · 꼬리말이 main 쪽
    (차) strict 관계      → `word/main.xml`     본문 · 링크 · 꼬리말이 main 쪽
    (카) 뿌리 관계 없음                           document 쪽 (되돌아가는 길)
    (타) 관계가 묶음에 없는 파트를 가리킨다         document 쪽 (되돌아가는 길)

(차) 는 **관계의 꼴만** 본다 — 본문의 이름공간은 transitional 이다.

사용법:

    PYTHONPATH=03_src python3 04_check/rels.py
"""

from __future__ import annotations

import atexit
import glob
import os
import re
import shutil
import sys
import tempfile
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import ir0, parse                      # noqa: E402
from word2md.__main__ import convert                # noqa: E402
from word2md import rels as product                 # noqa: E402
from word2md.dla import walk                        # noqa: E402


def _scratch() -> str:
    """증인 `.docx` 를 쓸 임시 디렉터리. **부를 때마다 새로** 만들고 실행이
    끝나면 지운다 — 고정 자리(`w2m_*`)에 쓰면 검사 모음 두 벌을 함께 돌릴 때
    서로의 파일을 덮어 거짓 빨간불이 난다 (Q-59a C1)."""
    where = tempfile.mkdtemp(prefix="w2m_rels_")
    atexit.register(shutil.rmtree, where, True)
    return where


_LINK = re.compile(r"\]\((https?://[^)\s]+)\)")

# ── 합성 증인의 기댓값. **글자로 적는다** — 제품 코드에서 유도하지 않는다 ──
#
# `(rId, kind, path, url, external)`
WITNESS = (
    ("rAbs", "footer", "word/footer1.xml", "", False),          # (가)
    ("rRel", "footer", "word/footer1.xml", "", False),          # (나)
    ("rRoot", "customXml", "customXml/item1.xml", "", False),   # (다)
    ("rOut", "hyperlink", "",                                   # (라)
     "https://standards.example.co.kr/GR-HS-0311", True),
)
# 파트 증인 — `(이름, 표시, 꼬리말 관계의 Target)`. 되찾아야 하는 파트와
# 그 안의 글자는 아래 셋이다
PARTS = (("abs", "가 절대", "/word/footer1.xml"),
         ("rel", "나 상대", "footer1.xml"))
PART_NAME = "word/footer1.xml"
PART_KIND = "footer"
PART_TEXT = "꼬리말 글자"

_RT = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/"
_HEAD = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
         '<Relationships xmlns="http://schemas.openxmlformats.org/package/'
         '2006/relationships">')
_WITNESS_RELS = (
    _HEAD
    + '<Relationship Id="rAbs" Type="%sfooter" '
      'Target="/word/footer1.xml"/>' % _RT
    + '<Relationship Id="rRel" Type="%sfooter" '
      'Target="footer1.xml"/>' % _RT
    + '<Relationship Id="rRoot" Type="%scustomXml" '
      'Target="/customXml/item1.xml"/>' % _RT
    + '<Relationship Id="rOut" Type="%shyperlink" TargetMode="External" '
      'Target="https://standards.example.co.kr/GR-HS-0311"/>' % _RT
    + "</Relationships>")

_TYPES = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
          '<Types xmlns="http://schemas.openxmlformats.org/package/2006/'
          'content-types"><Default Extension="xml" ContentType='
          '"application/xml"/><Override PartName="/word/document.xml" '
          'ContentType="application/vnd.openxmlformats-officedocument.'
          'wordprocessingml.document.main+xml"/></Types>')
_PKG_RELS = (_HEAD + '<Relationship Id="rId1" Type="%sofficeDocument" '
             'Target="word/document.xml"/>' % _RT + "</Relationships>")
_W = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/'
      '2006/main"')
_DOC = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document %s><w:body><w:p><w:r><w:t>본문</w:t></w:r></w:p>'
        "</w:body></w:document>" % _W)
_FOOTER = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
           '<w:ftr %s><w:p><w:r><w:t xml:space="preserve">%s</w:t></w:r>'
           "</w:p></w:ftr>" % (_W, PART_TEXT))

# 증인 ④ — 미디어 (F-43 · Q-41). `(Target, 바이트, 기대 이름)`. 기대 이름은
# **글자로 적는다** — 제품의 서명 표에서 끌어오지 않는다. 바이트는 서로
# 다르게 둔다 — 같으면 이름이 뒤바뀌어도 바이트 대조가 못 본다
_JPEG = b"\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01"
_PNG = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"
MEDIA = (
    ("media/one.bin", _JPEG + b"(ma)", "media/img001.jpg"),         # (마)
    ("media/two.png", _PNG + b"(ba)", "media/img002.png"),          # (바)
    ("media/three.bin", b"\x00\x11\x22\x33(sa)", "media/img003.bin"),  # (사)
    ("media/four.jpeg", _JPEG + b"(a)", "media/img004.jpeg"),       # (아)
)
_IMAGE = re.compile(r"!\[[^\]]*\]\(([^)\s]+)\)")
_MEDIA_TYPES = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Types xmlns="http://schemas.openxmlformats.org/package/2006/'
    'content-types"><Default Extension="xml" ContentType='
    '"application/xml"/><Default Extension="bin" ContentType="image/png"/>'
    '<Override PartName="/word/document.xml" ContentType="application/'
    'vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
    "</Types>")
_PIC = ('<w:p><w:r><w:drawing><wp:inline><wp:extent cx="9525" cy="9525"/>'
        '<wp:docPr id="%d" name="그림 %d"/><a:graphic><a:graphicData uri='
        '"http://schemas.openxmlformats.org/drawingml/2006/picture">'
        '<pic:pic><pic:blipFill><a:blip r:embed="rImg%d"/></pic:blipFill>'
        "</pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing>"
        "</w:r></w:p>")
_DRAW_NS = (
    'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/'
    'wordprocessingDrawing" '
    'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
    'xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture" '
    'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/'
    'relationships"')

# 증인 ⑤ — 본문 파트 (F-11 · Q-137). `(표시, 뿌리 관계의 Type, Target,
# 기대 본문 글자, 기대 링크, 기대 꼬리말 파트)`. Type 이 None 이면 뿌리
# 관계 파일을 두지 않는다. 기댓값은 **글자로 적는다** — 제품에서 끌어오지
# 않는다
_STRICT = "http://purl.oclc.org/ooxml/officeDocument/relationships/"
BODIES = (
    ("자 transitional", _RT + "officeDocument", "/word/main.xml",
     "관계로 찾은 본문 링크", "https://example.org/main", "word/footer1.xml"),
    ("차 strict", _STRICT + "officeDocument", "word/main.xml",
     "관계로 찾은 본문 링크", "https://example.org/main", "word/footer1.xml"),
    ("카 관계 없음", None, "",
     "이름으로 찾은 본문 링크", "https://example.org/document",
     "word/footer2.xml"),
    ("타 없는 파트", _RT + "officeDocument", "word/absent.xml",
     "이름으로 찾은 본문 링크", "https://example.org/document",
     "word/footer2.xml"),
)
# 본문 후보 둘 — `(파트 이름, 첫 런의 글자, 링크 대상, 꼬리말 Target)`
_CANDIDATES = (
    ("word/main.xml", "관계로 찾은 본문 ", "https://example.org/main",
     "footer1.xml"),
    ("word/document.xml", "이름으로 찾은 본문 ", "https://example.org/document",
     "footer2.xml"),
)
_BODY_TYPES = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Types xmlns="http://schemas.openxmlformats.org/package/2006/'
    'content-types"><Default Extension="rels" ContentType="application/'
    'vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml"'
    ' ContentType="application/xml"/></Types>')


def _refs(doc: ir0.Document):
    """본문의 `Drawing`·`Hyperlink` 를 경로와 함께 낸다."""
    for site in walk.paragraphs(doc):
        for item in site.para.inlines:
            if isinstance(item, (ir0.Drawing, ir0.Hyperlink)):
                yield site.path, item


def _report(case: str, docx: str, golden: str) -> bool:
    doc = parse.parse(docx)
    with zipfile.ZipFile(docx) as archive:
        names = set(archive.namelist())
    images = links = resolved = norid = 0
    urls = set()
    for _, item in _refs(doc):
        if isinstance(item, ir0.Drawing):
            if not item.rid:
                norid += 1
                continue
            images += 1
            # 경로가 **패키지에 있어야** 풀린 것이다 — 비었는가만 보지 않는다
            resolved += item.target in names
        else:
            links += 1
            resolved += bool(item.url)
            if item.url:
                urls.add(item.url)

    want = set()
    if golden:
        with open(golden, "r", encoding="utf-8") as handle:
            want = set(_LINK.findall(handle.read()))
    missing = sorted(want - urls)

    print("  %-18s 그림 %2d · 링크 %d · 해결 %2d/%2d · rid없음 %d"
          % (case, images, links, resolved, images + links, norid), end="")
    if golden:
        print(" · 정답지 URL %d/%d" % (len(want) - len(missing), len(want)))
    else:
        print(" · 정답지 없음")
    for url in missing:
        print("     **정답지에 있으나 IR0 에 없음**: %s" % url)
    return resolved == images + links and not missing


def _made(name: str, target: str) -> str:
    """최소 `.docx` 를 임시 자리에 쓴다. 저장소에 파일을 넣지 않는다.

    `target` 은 꼬리말 관계의 `Target` 원문이다 — (가)는 `/word/footer1.xml`,
    (나)는 `footer1.xml`.
    """
    where = _scratch()
    path = os.path.join(where, name + ".docx")
    doc_rels = (_HEAD + '<Relationship Id="rId1" Type="%sfooter" '
                'Target="%s"/>' % (_RT, target) + "</Relationships>")
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("[Content_Types].xml", _TYPES)
        zf.writestr("_rels/.rels", _PKG_RELS)
        zf.writestr("word/document.xml", _DOC)
        zf.writestr("word/_rels/document.xml.rels", doc_rels)
        zf.writestr("word/footer1.xml", _FOOTER)
    return path


def _media_docx() -> str:
    """증인 ④ 의 `.docx` — 본문 문단마다 그림 하나, `MEDIA` 의 차례로."""
    path = os.path.join(_scratch(), "media.docx")
    body = "".join(_PIC % (index, index, index)
                   for index in range(1, len(MEDIA) + 1))
    doc = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
           "<w:document %s %s><w:body>%s</w:body></w:document>"
           % (_W, _DRAW_NS, body))
    doc_rels = _HEAD + "".join(
        '<Relationship Id="rImg%d" Type="%simage" Target="%s"/>'
        % (index, _RT, target)
        for index, (target, _, _) in enumerate(MEDIA, 1)) + "</Relationships>"
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("[Content_Types].xml", _MEDIA_TYPES)
        zf.writestr("_rels/.rels", _PKG_RELS)
        zf.writestr("word/document.xml", doc)
        zf.writestr("word/_rels/document.xml.rels", doc_rels)
        for target, blob, _ in MEDIA:
            zf.writestr("word/" + target, blob)
    return path


def _body_docx(kind, target: str) -> str:
    """증인 ⑤ 의 `.docx` — 본문 후보 둘과 그 관계 파일, 꼬리말 둘.

    뿌리 관계는 `kind` 가 None 이 아닐 때만 둔다 (`Type` · `Target` 원문).
    """
    path = os.path.join(_scratch(), "body.docx")
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("[Content_Types].xml", _BODY_TYPES)
        if kind is not None:
            zf.writestr("_rels/.rels", _HEAD + '<Relationship Id="rId1" '
                        'Type="%s" Target="%s"/>' % (kind, target)
                        + "</Relationships>")
        for name, text, url, footer in _CANDIDATES:
            zf.writestr(name, (
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<w:document %s xmlns:r="http://schemas.openxmlformats.org/'
                'officeDocument/2006/relationships"><w:body><w:p><w:r>'
                '<w:t xml:space="preserve">%s</w:t></w:r>'
                '<w:hyperlink r:id="rLink"><w:r><w:t>링크</w:t></w:r>'
                "</w:hyperlink></w:p></w:body></w:document>" % (_W, text)))
            leaf = name.rsplit("/", 1)[-1]
            zf.writestr("word/_rels/%s.rels" % leaf, (
                _HEAD + '<Relationship Id="rLink" Type="%shyperlink" '
                'TargetMode="External" Target="%s"/>' % (_RT, url)
                + '<Relationship Id="rFoot" Type="%sfooter" Target="%s"/>'
                % (_RT, footer) + "</Relationships>"))
            zf.writestr("word/" + footer, _FOOTER)
    return path


def media(bad: list) -> None:
    """증인 ④ — 미디어 이름의 확장자를 바이트 머리로 정하는가 (F-43)."""
    markdown, blobs = convert(_media_docx())
    links = tuple(_IMAGE.findall(markdown))
    want = tuple(name for _, _, name in MEDIA)
    print("  %-18s %s" % ("증인 미디어 %d" % len(MEDIA), " · ".join(
        "%s→%s" % (target.rsplit("/", 1)[-1], link.rsplit("/", 1)[-1])
        for (target, _, _), link in zip(MEDIA, links))))
    if links != want:
        bad.append("증인 미디어 — 링크가 %s 다 (기대 %s)"
                   % (list(links), list(want)))
    if sorted(blobs) != sorted(want):
        bad.append("증인 미디어 — 내보낸 이름이 %s 다 (기대 %s)"
                   % (sorted(blobs), sorted(want)))
    for target, blob, name in MEDIA:
        if name in blobs and blobs[name] != blob:
            bad.append("증인 미디어 — %s 의 바이트가 %s 의 것이 아니다"
                       % (name, target))


def targets(bad: list) -> None:
    """증인 (가)~(라) — `Target` 네 꼴이 어떻게 풀리는가 (F-40)."""
    got = product.Rels(
        {"word/_rels/document.xml.rels": _WITNESS_RELS.encode("utf-8")})
    rows = []
    for rid, kind, path, url, external in WITNESS:
        one = got.target(rid)
        rows.append((rid, one.kind, one.path, one.url, one.external))
        if (one.kind, one.path, one.url, one.external) != (kind, path, url,
                                                           external):
            bad.append("증인 %s — (kind %r · path %r · url %r · 외부 %r) 다"
                       " (기대 %r · %r · %r · %r)"
                       % (rid, one.kind, one.path, one.url, one.external,
                          kind, path, url, external))
    print("  %-18s %s" % ("증인 Target %d꼴" % len(WITNESS),
                          " · ".join("%s→%s" % (r[0], r[2] or r[3])
                                     for r in rows)))


def parts(bad: list) -> None:
    """증인 (가)·(나) — 그 관계로 **파트를 되찾는가** (F-40 의 증상)."""
    for name, label, target in PARTS:
        doc = parse.parse(_made(name, target))
        got = tuple((part.name, part.kind) for part in doc.parts)
        text = ""
        if doc.parts and doc.parts[0].blocks:
            text = getattr(doc.parts[0].blocks[0], "text", "")
        print("  %-18s Target=%-20r 파트 %s" % ("증인 " + label, target,
                                                list(got)))
        if got != ((PART_NAME, PART_KIND),):
            bad.append("증인 (%s) — Target=%r 의 파트가 %s 다 (기대 %s)"
                       % (label, target, list(got),
                          [(PART_NAME, PART_KIND)]))
        elif text != PART_TEXT:
            bad.append("증인 (%s) — 파트의 글자가 %r 다 (기대 %r)"
                       % (label, text, PART_TEXT))


def bodies(bad: list) -> None:
    """증인 ⑤ — 본문 파트를 뿌리 관계로 찾는가 (F-11 · Q-137)."""
    for label, kind, target, text, url, footer in BODIES:
        try:
            doc = parse.parse(_body_docx(kind, target))
        except ValueError as exc:
            print("  %-18s **변환 실패** %s" % ("증인 " + label, exc))
            bad.append("증인 (%s) — 변환 실패 %s" % (label, exc))
            continue
        got = (tuple(getattr(block, "text", "") for block in doc.body),
               tuple(item.url for _, item in _refs(doc)
                     if isinstance(item, ir0.Hyperlink)),
               tuple((part.name, part.kind) for part in doc.parts))
        want = ((text,), (url,), ((footer, "footer"),))
        print("  %-18s 본문 %r · 링크 %s · 파트 %s"
              % ("증인 " + label, list(got[0]), list(got[1]),
                 [name for name, _ in got[2]]))
        if got != want:
            bad.append("증인 (%s) — (본문 · 링크 · 파트) 가 %r 다 (기대 %r)"
                       % (label, got, want))


def main() -> int:
    good = True
    bad: list = []
    targets(bad)
    parts(bad)
    media(bad)
    bodies(bad)
    for golden in sorted(glob.glob(os.path.join(ROOT, "00_test",
                                                "*.golden.md"))):
        case = os.path.basename(golden)[:-len(".golden.md")]
        docx = os.path.join(ROOT, "00_test", case + ".docx")
        if os.path.exists(docx):
            good &= _report(case, docx, golden)
    extra = os.path.join(ROOT, "00_test", "sample", "sample.docx")
    if os.path.exists(extra):
        _report("sample", extra, "")
    print()
    for line in bad:
        print("   %s" % line)
    # 증인의 수는 증인 목록에서 센다 — 글자로 박으면 증인을 더하고 빼도
    # 문구가 그대로 남는다 (Q-39)
    print("증인 — Target %d꼴 · 파트 %d · 미디어 %d · 본문 %d · 어긋남 %d건"
          % (len(WITNESS), len(PARTS), len(MEDIA), len(BODIES), len(bad)))
    print("참조 해결과 정답지 URL: %s" % ("전부 일치" if good else "불일치 있음"))
    return 0 if good and not bad else 1


if __name__ == "__main__":
    raise SystemExit(main())
