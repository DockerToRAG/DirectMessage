# -*- coding: utf-8 -*-
"""Q-111 M3 — 문서마다 글자를 어느 글꼴이 덮는가 (글자 수 순). 측정 전용.

    python3 -B q111_fonts.py --src <사본/03_src> --tree <묶음 해시> \\
        <경로 목록> <출력 .jsonl>

## 무엇을

본문 문단(표 칸 · `sdt` · 펼친 글상자 포함)의 **공백 아닌 글자**마다 실효
글꼴 이름을 정하고 센다. 머리말·꼬리말·각주는 세지 않는다.

## 실효 글꼴 (가까운 선언이 이긴다)

    docDefaults/rPrDefault → 문단 스타일 사슬(basedOn, 뿌리부터)
      → 글자 스타일 사슬(rStyle, 뿌리부터) → 런 직접 `w:rFonts`

`pStyle`·`rStyle` 이 없으면 `w:default="1"` 인 그 종류의 스타일을 쓴다.
한 층의 `w:rFonts` 안에서 `*Theme` 속성이 이름 속성을 이긴다. 슬롯은 글자로
고른다 — 한글·한자·가나·전각·CJK 기호 → `eastAsia`, 아랍·히브리·타이·인도계
→ `cs`, ASCII → `ascii`, 그 밖 → `hAnsi`(`w:hint="eastAsia"` 이고 UAX #11 `A`
면 `eastAsia`). 런에 `w:rtl`·`w:cs` 가 켜져 있으면 `cs`.

테마 글꼴(`minorHAnsi` 등)은 테마 파트(`theme1.xml`)의 `a:latin`·`a:ea`·`a:cs`
로 풀고, 비어 있으면 `settings.xml` 의 `w:themeFontLang` 이 고른 문자 체계의
`a:font[@script]` 로 푼다. 아무 선언도 없으면 `(선언 없음)` 이고, 테마를
가리키는데 테마 파트가 없으면 `(테마 참조 · 테마 파트 없음)` 이다 — Word 는 그때
내장 기본 테마를 쓰지만 그 이름은 문서에 없으므로 짓지 않는다.

## 곁 — 줄 수 계산이 보지 않는 글자 (`unseen`)

하이퍼링크·인라인 `sdt` 안 런의 글자. `heights.text_width` 가 맨 위 `Run` 만
세므로 이 글자는 줄 수에 들어가지 않는다. 공백 아닌 글자로 센다.

## 쓰지 않는 것 (덜 센다 — 한 방향)

표 스타일(`tblStyle`)이 거는 글꼴과 번호 글자의 글꼴은 보지 않는다. 그 몫은
문단 스타일 쪽 이름으로 세인다.

`styles.py` 는 `w:rFonts` 를 담지 않으므로 사슬 걷기를 여기서 같은 규칙
(`basedOn` · 가까운 선언이 이긴다 · 순환 방어)으로 다시 한다.
"""

import sys

from q111_common import take_src

SRC, TREE, ARGV = take_src(sys.argv)

import collections  # noqa: E402
import json  # noqa: E402
import os  # noqa: E402
import unicodedata  # noqa: E402
import xml.etree.ElementTree as ET  # noqa: E402
import zipfile  # noqa: E402

import q111_common as C  # noqa: E402

C.check_import(SRC)

from word2md import ir0, parse  # noqa: E402

W = C.W
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
SLOTS = ("ascii", "hAnsi", "eastAsia", "cs")
THEME_ATTR = {"ascii": "asciiTheme", "hAnsi": "hAnsiTheme",
              "eastAsia": "eastAsiaTheme", "cs": "cstheme"}
NONE = "(선언 없음)"
NO_THEME = "(테마 참조 · 테마 파트 없음)"
MAX_CHAIN = 16
# 언어 태그 → 테마의 문자 체계 코드 (`a:font/@script`)
SCRIPT_OF_LANG = {"ko": "Hang", "ja": "Jpan", "zh-cn": "Hans",
                  "zh-sg": "Hans", "zh-tw": "Hant", "zh-hk": "Hant",
                  "zh-mo": "Hant", "zh": "Hans", "ar": "Arab", "he": "Hebr",
                  "th": "Thai"}


def _fonts_of(rpr):
    """`w:rPr` 하나의 `w:rFonts` → `{슬롯: (종류, 값)}` · hint."""
    out = {}
    hint = None
    if rpr is None:
        return out, hint
    node = rpr.find(W + "rFonts")
    if node is None:
        return out, hint
    for slot in SLOTS:
        theme = node.get(W + THEME_ATTR[slot])
        name = node.get(W + slot)
        if theme:
            out[slot] = ("theme", theme)
        elif name:
            out[slot] = ("name", name)
    hint = node.get(W + "hint")
    return out, hint


class Fonts:
    """한 문서의 스타일 · 테마 · 언어."""

    def __init__(self, zf):
        self.styles = {}
        self.default = {"paragraph": None, "character": None}
        self.doc_fonts = {}
        self.doc_hint = None
        self.theme = {"major": {}, "minor": {}}
        self.lang = {"eastAsia": "", "bidi": ""}
        try:
            root = ET.fromstring(zf.read("word/styles.xml"))
        except (KeyError, ET.ParseError):
            root = None
        if root is not None:
            dflt = root.find(W + "docDefaults/" + W + "rPrDefault/"
                             + W + "rPr")
            self.doc_fonts, self.doc_hint = _fonts_of(dflt)
            if dflt is not None:
                lang = dflt.find(W + "lang")
                if lang is not None:
                    self.lang["eastAsia"] = lang.get(W + "eastAsia", "")
                    self.lang["bidi"] = lang.get(W + "bidi", "")
            for node in root.findall(W + "style"):
                ident = node.get(W + "styleId") or ""
                kind = node.get(W + "type") or ""
                based = node.find(W + "basedOn")
                fonts, hint = _fonts_of(node.find(W + "rPr"))
                self.styles[ident] = {
                    "based": based.get(W + "val", "") if based is not None
                    else "", "fonts": fonts, "hint": hint}
                if (node.get(W + "default") in ("1", "true", "on")
                        and kind in self.default
                        and self.default[kind] is None):
                    self.default[kind] = ident
        try:
            sroot = ET.fromstring(zf.read("word/settings.xml"))
            tfl = sroot.find(W + "themeFontLang")
            if tfl is not None:
                self.lang["eastAsia"] = (tfl.get(W + "eastAsia")
                                         or self.lang["eastAsia"])
                self.lang["bidi"] = tfl.get(W + "bidi") or self.lang["bidi"]
        except (KeyError, ET.ParseError):
            pass
        names = zf.namelist()
        theme = sorted(n for n in names
                       if n.startswith("word/theme/") and n.endswith(".xml"))
        if theme:
            try:
                troot = ET.fromstring(zf.read(theme[0]))
            except ET.ParseError:
                troot = None
            if troot is not None:
                for which in ("major", "minor"):
                    node = troot.find(".//" + A + which + "Font")
                    if node is None:
                        continue
                    got = {}
                    for tag in ("latin", "ea", "cs"):
                        item = node.find(A + tag)
                        got[tag] = (item.get("typeface", "")
                                    if item is not None else "")
                    got["script"] = {f.get("script", ""): f.get("typeface",
                                                                "")
                                     for f in node.findall(A + "font")}
                    self.theme[which] = got

    def chain(self, ident):
        """스타일 사슬을 **뿌리부터** 낸다. 끊기거나 돌면 거기서 멈춘다."""
        out = []
        seen = set()
        cur = ident
        for _ in range(MAX_CHAIN):
            if not cur or cur in seen or cur not in self.styles:
                break
            seen.add(cur)
            out.append(self.styles[cur])
            cur = self.styles[cur]["based"]
        return list(reversed(out))

    def resolve(self, pstyle, rstyle, direct, direct_hint):
        fonts = dict(self.doc_fonts)
        hint = self.doc_hint
        for layer in (self.chain(pstyle or self.default["paragraph"])
                      + self.chain(rstyle or self.default["character"])):
            fonts.update(layer["fonts"])
            hint = layer["hint"] or hint
        fonts.update(direct)
        hint = direct_hint or hint
        return fonts, hint

    def theme_name(self, value, slot_char):
        which = "major" if value.startswith("major") else "minor"
        got = self.theme.get(which) or {}
        if not got:
            return NO_THEME
        rest = value[len(which):].lower()
        if rest in ("hansi", "ascii"):
            return got.get("latin") or NONE
        if rest == "eastasia":
            name = got.get("ea", "")
            if name:
                return name
            script = _script(self.lang["eastAsia"], slot_char)
            return (got.get("script") or {}).get(script) or NONE
        if rest == "bidi":
            name = got.get("cs", "")
            if name:
                return name
            script = _script(self.lang["bidi"], slot_char)
            return (got.get("script") or {}).get(script) or NONE
        return NONE


def _script(lang, ch):
    lang = (lang or "").lower()
    if lang in SCRIPT_OF_LANG:
        return SCRIPT_OF_LANG[lang]
    head = lang.split("-")[0]
    if head in SCRIPT_OF_LANG:
        return SCRIPT_OF_LANG[head]
    code = ord(ch)
    if 0xAC00 <= code <= 0xD7AF or 0x1100 <= code <= 0x11FF \
            or 0x3130 <= code <= 0x318F:
        return "Hang"
    if 0x3040 <= code <= 0x30FF:
        return "Jpan"
    if 0x0600 <= code <= 0x06FF:
        return "Arab"
    if 0x0590 <= code <= 0x05FF:
        return "Hebr"
    return "Hans"


_EA = ((0x1100, 0x11FF), (0x2E80, 0x2FFF), (0x3000, 0x303F),
       (0x3040, 0x30FF), (0x3100, 0x318F), (0x3190, 0x31FF),
       (0x3200, 0x4DBF), (0x4E00, 0x9FFF), (0xA960, 0xA97F),
       (0xAC00, 0xD7FF), (0xF900, 0xFAFF), (0xFE30, 0xFE4F),
       (0xFF00, 0xFFEF), (0x20000, 0x3FFFF))
_CS = ((0x0590, 0x08FF), (0x0900, 0x0DFF), (0x0E00, 0x0EFF),
       (0xFB1D, 0xFDFF), (0xFE70, 0xFEFF))


def slot_of(ch, hint, complex_run):
    if complex_run:
        return "cs"
    code = ord(ch)
    if any(lo <= code <= hi for lo, hi in _EA):
        return "eastAsia"
    if any(lo <= code <= hi for lo, hi in _CS):
        return "cs"
    if code < 0x80:
        return "ascii"
    if hint == "eastAsia" and unicodedata.east_asian_width(ch) == "A":
        return "eastAsia"
    return "hAnsi"


def _direct(run):
    """런 직접 `rPr/rFonts` 를 IR₀ 의 `Prop` 에서 꺼낸다."""
    prop = run.props.get("rPr/rFonts")
    out = {}
    hint = None
    if prop is None:
        return out, hint
    attrs = dict(prop.attrs)
    for slot in SLOTS:
        if attrs.get(THEME_ATTR[slot]):
            out[slot] = ("theme", attrs[THEME_ATTR[slot]])
        elif attrs.get(slot):
            out[slot] = ("name", attrs[slot])
    return out, attrs.get("hint")


def _on(run, key):
    prop = run.props.get(key)
    if prop is None:
        return False
    return dict(prop.attrs).get("val", "") not in ("0", "false", "off")


def walk_paras(blocks):
    for block in blocks:
        if isinstance(block, ir0.Paragraph):
            yield block
        elif isinstance(block, ir0.Table):
            for row in block.rows:
                for cell in row.cells:
                    for para in walk_paras(cell.blocks):
                        yield para
        elif isinstance(block, ir0.Sdt):
            for para in walk_paras(block.blocks):
                yield para


def runs_of(inlines, nested=False):
    """`(런, 안쪽인가)`. 안쪽 = 하이퍼링크·인라인 `sdt` 안의 런.

    `heights.text_width` 는 `para.inlines` 의 **맨 위 `Run` 만** 센다 —
    안쪽 런의 글자는 줄 수에 들어가지 않는다. 그 몫을 `unseen` 으로 센다.
    """
    for item in inlines:
        if isinstance(item, ir0.Run):
            yield item, nested
        elif isinstance(item, ir0.Hyperlink):
            for got in runs_of(item.children, True):
                yield got
        elif isinstance(item, ir0.Sdt):
            for para in walk_paras(item.blocks):
                for got in runs_of(para.inlines, True):
                    yield got


def measure(path):
    with zipfile.ZipFile(path) as zf:
        fonts = Fonts(zf)
    doc = parse.parse(path)
    count = collections.Counter()
    by_slot = collections.Counter()
    unseen = 0
    for para in walk_paras(doc.body):
        for run, nested in runs_of(para.inlines):
            direct, hint = _direct(run)
            resolved, hint = fonts.resolve(para.style.ident, run.style.ident,
                                           direct, hint)
            complex_run = _on(run, "rPr/rtl") or _on(run, "rPr/cs")
            for ch in run.text:
                if ch.isspace():
                    continue
                slot = slot_of(ch, hint, complex_run)
                got = resolved.get(slot)
                if got is None:
                    name = NONE
                elif got[0] == "theme":
                    name = fonts.theme_name(got[1], ch)
                else:
                    name = got[1]
                count[name] += 1
                by_slot[slot] += 1
                unseen += nested
    total = sum(count.values())
    top = sorted(count.items(), key=lambda kv: (-kv[1], kv[0]))
    return {"path": path, "name": os.path.basename(path), "chars": total,
            "fonts": top, "slots": dict(sorted(by_slot.items())),
            "unseen": unseen}


def main():
    if len(ARGV) != 3:
        raise SystemExit("쓰는 법: q111_fonts.py --src S --tree T 목록 출력")
    paths = C.read_paths(ARGV[1])
    with open(ARGV[2], "w", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps({"tree": TREE, "list": len(paths)},
                                ensure_ascii=False, sort_keys=True) + "\n")
        for path in paths:
            try:
                rec = measure(path)
            except Exception as exc:          # noqa: BLE001
                rec = {"path": path, "name": os.path.basename(path),
                       "error": "%s: %s" % (type(exc).__name__,
                                            str(exc)[:160])}
            handle.write(json.dumps(rec, ensure_ascii=False,
                                    sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
