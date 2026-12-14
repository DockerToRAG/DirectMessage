# -*- coding: utf-8 -*-
"""HC-0 — 제목 후보 신호를 문단마다 세고 후보 · 등급을 매긴다 (Q-122 · D-155). 측정 전용.

    python3 -B 05_external/tools/hc0_signals.py --src <사본의 03_src> --tree <묶음 해시> \\
        <경로 목록 파일> <출력 .jsonl>

## 제품은 `git archive` 사본으로 읽는다

`--src` 는 `git archive <base> 03_src` 로 꺼낸 사본의 `03_src` 다. `argparse` 보다
먼저 `sys.argv` 에서 꺼내 `sys.path[0]` 에 넣고(뒤에서 넣으면 작업 트리가 앞에
온다), import 된 `word2md` 의 자리가 그 사본이 아니면 멈춘다. 자리는 표준오류로만
찍고, 결과에는 호출자가 준 **묶음 해시**(`--tree` = `git rev-parse <base>:03_src`)
를 적는다. 코퍼스는 저장소 뿌리에서 **상대 경로**로 읽고 결과에도 상대 경로만
적는다 — 절대 경로(사용자 이름)를 결과에 남기지 않는다.

## 무엇을 세는가 — 지시문 2-1 의 신호를 과업 카드 Q-122 의 코드베이스 정의대로

`sites` 는 `walk.paragraphs(doc) + walk.parts(doc)` **전체**다 — E1 을 세야 하므로
`pipeline._outside_box` 가 아니다. `stat` 은 `pipeline.run(doc).stats`(= `D0`)이고
현행 판정 · 캡션 · 목차 · 표 라벨도 같은 `pipeline.run(doc)` 의 것이다.

    A1   `headings.declared_tier(site)` 의 증거가 문단outlineLvl · 스타일outlineLvl (9 는 None)
    A2   `para.style.key` 가 ^heading\\d+$ · ^title$ · ^제목\\d+$
    A3   styles.xml 을 도구가 직접 읽어 pStyle 의 basedOn 사슬에 w:name 이 A2 꼴인 조상 — A2 가 아닌 것만
    A4a  `para.bookmarks` 에 이름이 _Toc 로 시작하는 책갈피(start)
    A4b  목차 필드 결과 문단(`fields` 의 kind TOC · part result)의 글자에서 끝 \\t\\s*\\d+\\s*$ 를 뗀
         것과 같은 글자의 본문 문단 — container body · cell 이고 E2 밖
    A5   목차 필드 밖 · toc N 스타일 아님 · 끝이 \\t\\s*\\d+\\s*$ 인 본문 문단이 **3줄 이상 연속**인
         묶음의 항목 글자(끝을 뗀 것)와 같은 본문 문단 — 묶음 밖 · E2 밖
    A6   `para.numbering` 의 num_id · level 이 가리키는 `NumLevel.style` 의 스타일 w:name 이 A2 꼴
    B1   `stats.para_size(para) > stat.body_size` (둘 다 값이 있을 때)
    B2   `stats.para_bold(para)`
    B3   글자 있는 런(문단 직속 Run)이 **모두** 본문 최빈 글꼴과 다르거나 **모두** 본문 최빈 색과
         다르다. 글꼴 = rFonts 의 (ascii — asciiTheme 우선, eastAsia — eastAsiaTheme 우선) 를
         런 직접 → rStyle 사슬 → pStyle 사슬 → docDefaults 로 **속성마다 따로** 풀어 짝으로.
         테마 속성은 `theme1.xml` 의 `a:fontScheme` 이 주는 실제 글꼴로 푼다. 색 = rPr/color
         (auto · 없음은 같은 것). 본문 최빈은 D0 와 같은 집합(`_outside_box` · 표 밖)에서 런
         글자 수 가중 — 동점이면 글자 표현이 작은 것. 갈래를 `b3` 에 적는다 — f 글꼴 짝이
         다름 · a 그 가운데 ascii 자리만으로도 다름 · c 색이 다름
    B4   글자 있는 런이 모두 rPr/caps 또는 rPr/u(none 제외) — 직접 또는 같은 사슬
    B5   `stat.space_tier(stats.space_before(para)) == 0`
    B6   pPr/jc 의 val 이 center — 직접 또는 pStyle 사슬 → docDefaults
    B7   pPr/keepNext(val 이 0 · false 아님) 또는 `para.style.keep_next`
    B8   `pages._break_before(para)` 또는 직전 최상위 블록에 sectPr(`doc.sections` 의 at ≥ 0 이고
         at == index-1) — 최상위 본문 문단(body[N])에서만 본다
    C1   `headings._DOTTED` 가 맞고 점이 있다 (목차 꼴 제외는 E8 이 따로 센다)
    C3   끝 공백 · 닫는 괄호 · 따옴표를 뗀 마지막 글자가 . ? ! 。 가 아니다
    C4   ^\\s*(제\\s*\\d+\\s*[장절조항편부]|부록|Chapter|Section|Part|Appendix|Annex)\\b (대소문자 무시)
    D1   후보 집합 위 · 본문 흐름(container body 의 문단 + 중첩 아닌 표) 문서 순서 — 후보 c 뒤에
         눈금이 c **이하**인 후보가 오기 전(또는 끝까지) 글자 있는 비후보 문단 또는 표가 하나 이상.
         눈금: 선언이면 `declared_tier`(없으면 이름의 N-1 · Title 은 -1), 아니면 `inferred_tier`
    D2   σ = (para_size 없으면 body_size, para_bold, space_tier) 가 같은 후보가 그 문서에 둘 이상
    D3   `headings._SEGMENT` 번호가 있는 후보끼리 — 같은 깊이의 가장 가까운 앞 · 뒤 후보와 앞 마디가
         같고 마지막 마디가 1 차이, 또는 바로 앞 후보의 번호가 자기 번호의 진접두(`1.` 뒤 `1.1`)
    E1   `site.in_table` 이고 둘러싼 표 가운데 하나라도 **표로 남는다**(`TableLabel.unwrap` 거짓 ·
         D-91 — `kind` 가 아니다) · `para.origin == "textbox"` · container 가 header · footer
    E2   `pipeline._d3` 의 blocked 그대로 — tocs 라벨의 field ≥ 0 또는 style 있음 (갤러리만은 아님)
    E3   `pipeline.run` 의 refined 에서 tag 가 caption 인 경로 — D7a · D7b · D-153 의 이김 전부
    E4   `para.style.key` 가 `headings._OTHER_ROLES` 에 있거나 `tocs.TOC_STYLE` 이 own_key 에 맞음
    E5   pPr/framePr 에 dropCap · 글자 없음 · 글자가 [\\W\\d_]+ 뿐
    E6   인라인(하이퍼링크 · Sdt 안 포함)에 Drawing 또는 Chart
    E7   글자 있는 런 가운데 굵은 것이 있으나 전부는 아님 (`para_bold` 거짓)
    E8   `headings._TOC_TAIL.search(text)`
    X1   `stat.median_len` 초과 (현행 배제)       X2   `headings.blocked_by_outline` (현행 · D-87)
    X3   `para.numbering` 이 있고 A6 아님 (현행 배제)

**같은 원인은 한 번만** — A1~A3 가 있는 문단은 B · C 를 세지 않는다. 그 문단에서 참이었을
B · C 는 `m` 칸에 따로 적어 "선언 문단 — 세지 않음" 수로만 낸다.

후보(2-2): E · X 가 하나도 없고 (A 하나 이상 ∨ B1 ∨ (B2~B8 하나 이상 ∧ C 하나 이상)).
등급(2-3): 후보 ∧ (A1~A3 ∨ D1~D3) → 확정 · 후보 ∧ D 없음 → 약함 · 후보 아님 → 아님.
**E · X 는 선언 문단에도 건다** — 지시문 2-2 의 글자 그대로다. 그래서 선언인데 아님이 되는
문단이 생기고, `hc0_report.py` 가 그 수를 E · X 갈래별로 따로 낸다(두 값).

정의가 갈리는 자리는 판정을 바꾸지 않고 `alt` 칸에 적는다 — `E1p`(각주 · 미주 · 메모 파트의
문단 — E1 을 파트 전부로 넓히면 걸린다) · `E2g`(갤러리만 있는 목차 문단) · `E3c`(`labels.captions`
에는 없고 refined 에서만 캡션인 경로 — D-153 의 이김) · `E3h`(`labels.captions` 에 있는데 refined
가 제목으로 둔 경로) · `B3e`(B3 가 참인데 글꼴 짝이 **eastAsia 자리에서만** 다르고 색은 같다 —
ascii 자리만 견주면 B3 가 아니다).

현행 제목은 `labels.headings` 가운데 refined 의 tag 가 heading · title 인 경로다 — D-153 으로
캡션이 된 라벨은 제목이 아니다(그 수를 문서 행 `d153` 에 적는다).

새 수준(`nl`)은 확정 문단에만, D-134 ② 를 흉내 내어 참고로 낸다 — 선언 확정이 하나라도
있으면 눈금 그대로, 없으면 `headings._by_size` 와 같은 키의 촘촘한 순위. `level = 눈금 - 최소 + 1`.

보고 5 의 `r5` — 본문 흐름 문단이 `para.numbering` 이 있고 (B1 ∨ B2 · 선언 여부와 무관한 원값)이며
뒤에(빈 문단은 건너뛰고) 글자 있는 문단 또는 표가 온다. 둘째 값 `r5n` 은 그 가운데 글머리
기호(`w:numFmt` bullet · `bul`)가 아닌 것, 셋째 값 `r5c` 는 `r5n` 이고 뒤 블록이 표이거나 실효
번호가 없는 문단(또 목록 항목이 아닌 것)이다. `r5x` 는 `r5` 의 조건을 **스타일 사슬만이 거는
번호**(`numbers.effective` 의 style · `numx`)에 적용한 값이다 — 현행 배제(X3)와 A6 은 카드대로
`para.numbering`(문단 직접)만 본다.

출력은 jsonl 이다 — `meta` 행 하나, 그 뒤 문서마다 `doc` 행 뒤에 그 문서의 문단 행(`p`)이
문서 순서로 온다. 변환 실패는 `skip` 행이다. 집계와 표는 `hc0_report.py` 가 낸다.
"""

from __future__ import annotations

import collections
import io
import json
import os
import re
import sys
import traceback
import unicodedata
import xml.etree.ElementTree as ET
import zipfile


def _take(argv):
    """`--src` 와 `--tree` 를 꺼내고 `sys.path[0]` 에 `--src` 를 넣는다."""
    src = tree = None
    rest = [argv[0]]
    i = 1
    while i < len(argv):
        if argv[i] == "--src" and i + 1 < len(argv):
            src = argv[i + 1]
            i += 2
        elif argv[i] == "--tree" and i + 1 < len(argv):
            tree = argv[i + 1]
            i += 2
        else:
            rest.append(argv[i])
            i += 1
    if not src or not os.path.isdir(os.path.join(src, "word2md")):
        raise SystemExit("--src <사본의 03_src> 가 필요하다")
    src = os.path.abspath(src)
    sys.path.insert(0, src)
    return src, tree or "(해시 미지정)", rest


SRC, TREE, ARGV = _take(sys.argv)

import word2md  # noqa: E402

_WHERE = os.path.abspath(list(word2md.__path__)[0])
if not _WHERE.startswith(SRC):
    raise SystemExit("word2md 가 사본이 아닌 곳에서 왔다: %s" % _WHERE)
sys.stderr.write("word2md <- %s\n" % _WHERE)

from word2md import ir0, parse  # noqa: E402
from word2md.dla import (headings, numbers, pages, pipeline, stats,  # noqa: E402
                         tocs, walk)

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
# on/off 의 끔. 글자로 적는다 (AGENTS §6.5)
_OFF = ("0", "false", "off")
# 테마 글꼴 속성 → (글꼴 묶음, 자리). `theme1.xml` 의 `a:fontScheme` 이 실제 글꼴을 준다
_THEME_SLOT = {"majorAscii": ("major", "latin"), "majorHAnsi": ("major", "latin"),
               "minorAscii": ("minor", "latin"), "minorHAnsi": ("minor", "latin"),
               "majorEastAsia": ("major", "ea"), "minorEastAsia": ("minor", "ea")}

A2_RE = re.compile(r"^(heading\d+|title|제목\d+)$")
_HEAD_N = re.compile(r"^(?:heading|제목)(\d+)$")
C4_RE = re.compile(
    r"^\s*(제\s*\d+\s*[장절조항편부]|부록|Chapter|Section|Part|Appendix|Annex)\b",
    re.IGNORECASE)
E5_RE = re.compile(r"[\W\d_]+")
_TAIL_WRAP = ")]}〉》」』】）〕\"'”’"
_END = ".?!。"
_CELL_RE = re.compile(r"\.r\d+c\d+")
_TOP_RE = re.compile(r"^body\[(\d+)\]$")
TEXT_KEEP = 100
NAME_KEEP = 20

_A_NAMES = ("A1", "A2", "A3", "A4a", "A4b", "A5", "A6")
_B_NAMES = ("B1", "B2", "B3", "B4", "B5", "B6", "B7", "B8")
_C_NAMES = ("C1", "C3", "C4")
_E_NAMES = ("E1", "E2", "E3", "E4", "E5", "E6", "E7", "E8", "X1", "X2", "X3")


def _key(name: str) -> str:
    """`StyleRef.key` 와 같은 정규형 — 소문자 · 공백 제거."""
    return "".join(name.lower().split())


def _order(path: str):
    return tuple(int(x) for x in re.findall(r"\d+", path))


def _empty_level():
    return {"rfonts": {}, "color": None, "caps": None, "u": None, "jc": None}


class Sheet:
    """`styles.xml` 과 `theme1.xml` 을 도구가 직접 읽는다 — A3 · B3 · B4 · B6 의 사슬 풀이.

    테마 글꼴 속성(`asciiTheme="minorHAnsi"` 등)은 `a:fontScheme` 의 실제 글꼴 이름으로
    푼다 — 풀지 않으면 `minorHAnsi` 와 그 테마가 가리키는 `Calibri` 가 다른 글꼴로 센다.
    테마 파트가 없으면 속성 이름 그대로 둔다.
    """

    def __init__(self, data, theme=None):
        self.styles = {}
        self.defaults = _empty_level()
        self.theme = self._theme(theme)
        if not data:
            return
        try:
            root = ET.fromstring(data)
        except ET.ParseError:
            return
        found = root.find(W + "docDefaults")
        if found is not None:
            self.defaults = self._read(
                found.find(W + "rPrDefault/" + W + "rPr"),
                found.find(W + "pPrDefault/" + W + "pPr"))
        for node in root.findall(W + "style"):
            ident = node.get(W + "styleId") or ""
            name = node.find(W + "name")
            based = node.find(W + "basedOn")
            got = self._read(node.find(W + "rPr"), node.find(W + "pPr"))
            got["name"] = name.get(W + "val", "") if name is not None else ""
            got["based"] = based.get(W + "val", "") if based is not None else ""
            self.styles[ident] = got

    @staticmethod
    def _theme(data):
        """테마 속성 이름 → 실제 글꼴. `a:ea` 의 typeface 가 비면 선언 없음(`None`)이다."""
        out = {}
        if not data:
            return out
        try:
            root = ET.fromstring(data)
        except ET.ParseError:
            return out
        scheme = root.find(".//" + A + "fontScheme")
        if scheme is None:
            return out
        fonts = {}
        for group in ("major", "minor"):
            node = scheme.find(A + group + "Font")
            if node is None:
                continue
            for slot in ("latin", "ea"):
                item = node.find(A + slot)
                face = item.get("typeface", "") if item is not None else ""
                fonts[(group, slot)] = face or None
        for name, key in _THEME_SLOT.items():
            if key in fonts:
                out[name] = fonts[key]
        return out

    @staticmethod
    def _read(rpr, ppr):
        out = _empty_level()
        if rpr is not None:
            fonts = rpr.find(W + "rFonts")
            if fonts is not None:
                out["rfonts"] = {k.rsplit("}", 1)[-1]: v
                                 for k, v in fonts.attrib.items()}
            color = rpr.find(W + "color")
            if color is not None:
                out["color"] = color.get(W + "val", "") or "auto"
            caps = rpr.find(W + "caps")
            if caps is not None:
                out["caps"] = caps.get(W + "val", "") not in _OFF
            under = rpr.find(W + "u")
            if under is not None:
                out["u"] = (under.get(W + "val", "") or "single") != "none"
        if ppr is not None:
            jc = ppr.find(W + "jc")
            if jc is not None:
                out["jc"] = jc.get(W + "val", "")
        return out

    def chain(self, ident: str):
        """자기부터 조상까지. 끊기거나 돌면 거기서 멈춘다."""
        out, seen = [], set()
        while (ident and ident in self.styles and ident not in seen
               and len(out) < 16):
            seen.add(ident)
            out.append(ident)
            ident = self.styles[ident]["based"]
        return out


def _run_level(props):
    out = _empty_level()
    prop = props.get("rPr/rFonts")
    if prop is not None:
        out["rfonts"] = dict(prop.attrs)
    prop = props.get("rPr/color")
    if prop is not None:
        out["color"] = prop.val or "auto"
    prop = props.get("rPr/caps")
    if prop is not None:
        out["caps"] = prop.val not in _OFF
    prop = props.get("rPr/u")
    if prop is not None:
        out["u"] = (prop.val or "single") != "none"
    return out


def _levels(run, para, sheet):
    """가까운 선언부터 — 런 직접 → rStyle 사슬 → pStyle 사슬 → docDefaults."""
    out = [_run_level(run.props)]
    for ident in sheet.chain(run.style.ident):
        out.append(sheet.styles[ident])
    for ident in sheet.chain(para.style.ident):
        out.append(sheet.styles[ident])
    out.append(sheet.defaults)
    return out


def _font(levels, sheet):
    """(ascii 글꼴, eastAsia 글꼴). 테마 속성은 테마의 실제 글꼴로 푼다."""
    def pick(theme, plain):
        for level in levels:
            fonts = level["rfonts"]
            if theme in fonts:
                return sheet.theme.get(fonts[theme], fonts[theme])
            if plain in fonts:
                return fonts[plain]
        return None
    return (pick("asciiTheme", "ascii"), pick("eastAsiaTheme", "eastAsia"))


def _first(levels, key, default):
    for level in levels:
        if level.get(key) is not None:
            return level[key]
    return default


def _mode(counter):
    if not counter:
        return None
    return sorted(counter.items(), key=lambda kv: (-kv[1], str(kv[0])))[0][0]


def _jc(para, sheet):
    prop = para.props.get("pPr/jc")
    if prop is not None:
        return prop.val
    for ident in sheet.chain(para.style.ident):
        got = sheet.styles[ident]["jc"]
        if got is not None:
            return got
    return sheet.defaults["jc"]


def _ancestor_heading(para, sheet):
    """basedOn 사슬에서(자기 제외) 처음 만나는 A2 꼴 조상의 정규형 이름. 없으면 빈 값."""
    for ident in sheet.chain(para.style.ident)[1:]:
        key = _key(sheet.styles[ident]["name"])
        if A2_RE.match(key):
            return key
    return ""


def _text_runs(para):
    return [r for r in para.inlines if isinstance(r, ir0.Run) and r.text.strip()]


def _run_bold(run, para) -> bool:
    prop = run.props.get("rPr/b")
    if prop is not None:
        return prop.val not in ("0", "false")
    got = run.style.bold
    if got is None:
        got = para.style.bold
    return bool(got)


def _has_picture(inlines) -> bool:
    for item in inlines:
        if isinstance(item, (ir0.Drawing, ir0.Chart)):
            return True
        if isinstance(item, ir0.Hyperlink) and _has_picture(item.children):
            return True
        if isinstance(item, ir0.Sdt):
            for block in item.blocks:
                if isinstance(block, ir0.Paragraph) and _has_picture(block.inlines):
                    return True
    return False


def _c3(text: str) -> bool:
    body = text.rstrip().rstrip(_TAIL_WRAP).rstrip()
    return bool(body) and body[-1] not in _END


def _tables_of(path: str):
    """경로를 둘러싼 표의 경로 — `body[7].r0c1[3].r1c0[0]` → body[7] · body[7].r0c1[3]."""
    return [path[:m.start()] for m in _CELL_RE.finditer(path)]


def _sheet_parts(path: str):
    """`(styles.xml, 첫 theme 파트)` 의 바이트. 없으면 `None`."""
    try:
        with zipfile.ZipFile(path) as handle:
            names = sorted(n for n in handle.namelist()
                           if n.startswith("word/theme/") and n.endswith(".xml"))
            theme = handle.read(names[0]) if names else None
            try:
                styles = handle.read("word/styles.xml")
            except KeyError:
                styles = None
            return styles, theme
    except (OSError, zipfile.BadZipFile):
        return None, None


def _tier(site, a2: bool, a3: bool, sheet) -> int:
    got = headings.declared_tier(site)
    if got is not None:
        return got[0]
    key = site.para.style.key if a2 else (_ancestor_heading(site.para, sheet)
                                          if a3 else "")
    if key:
        found = _HEAD_N.match(key)
        return int(found.group(1)) - 1 if found else headings._TOP
    return headings.inferred_tier(site)[0]


def _hangul_ratio(sites) -> float:
    total = hangul = 0
    for site in sites:
        if site.container not in ("body", "cell"):
            continue
        for ch in site.text:
            if ch.isspace():
                continue
            total += 1
            if 0xAC00 <= ord(ch) <= 0xD7A3:
                hangul += 1
    return hangul / total if total else 0.0


def measure(path: str, index: int):
    doc = parse.parse(path)
    labels = pipeline.run(doc)
    stat = labels.stats
    sites = walk.paragraphs(doc) + walk.parts(doc)
    tsites = walk.tables(doc)
    sheet = Sheet(*_sheet_parts(path))

    refined_tag = {node.path: node.tag for node in labels.refined}
    cur = {}
    dropped = 0
    for item in labels.headings:
        if refined_tag.get(item.path) in ("heading", "title"):
            cur[item.path] = item
        else:
            dropped += 1
    e3 = {node.path for node in labels.refined if node.tag == "caption"}
    cap_labels = {item.path for item in labels.captions}
    e2 = {t.path for t in labels.tocs if t.field >= 0 or t.style is not None}
    e2g = {t.path for t in labels.tocs
           if t.gallery and t.field < 0 and t.style is None}
    toc_field = {t.path for t in labels.tocs if t.field >= 0}
    toc_style = {t.path for t in labels.tocs if t.style is not None}
    unwrap = {t.path: t.unwrap for t in labels.tables}
    sect_before = {s.at + 1 for s in doc.sections if s.at >= 0}
    num_style = {one.num_id: {lvl.ilvl: lvl.style for lvl in one.levels}
                 for one in doc.numbering_defs}

    # 본문 최빈 글꼴 · 색 — D0 와 같은 집합에서 글자 수 가중
    body = [s for s in pipeline._outside_box(sites) if not s.in_table]
    font_weight, color_weight = collections.Counter(), collections.Counter()
    for site in body:
        for run in site.para.inlines:
            if not isinstance(run, ir0.Run) or not run.text:
                continue
            levels = _levels(run, site.para, sheet)
            font_weight[_font(levels, sheet)] += len(run.text)
            color_weight[_first(levels, "color", "auto")] += len(run.text)
    mode_font, mode_color = _mode(font_weight), _mode(color_weight)

    # A4b — 목차 필드 결과 항목의 글자
    a4_item_keys = []
    for site in sites:
        if any(f.kind == "TOC" and f.part == "result" for f in site.para.fields):
            key = headings._TOC_TAIL.sub("", site.text.strip()).strip()
            if key:
                a4_item_keys.append(key)
    a4_keys = set(a4_item_keys)

    # A5 — 손으로 친 목차 묶음 (3줄 이상 연속)
    def toc_line(site) -> bool:
        return (site.container in ("body", "cell")
                and site.path not in toc_field and site.path not in toc_style
                and bool(headings._TOC_TAIL.search(site.text.strip())))

    run_paths, a5_item_keys, a5_runs = set(), [], 0
    i = 0
    while i < len(sites):
        if not toc_line(sites[i]):
            i += 1
            continue
        j = i
        while j < len(sites) and toc_line(sites[j]):
            j += 1
        if j - i >= 3:
            a5_runs += 1
            for site in sites[i:j]:
                run_paths.add(site.path)
                a5_item_keys.append(
                    headings._TOC_TAIL.sub("", site.text.strip()).strip())
        i = j
    a5_keys = {k for k in a5_item_keys if k}

    rows = []
    for site in sites:
        para = site.para
        text = site.text.strip()
        decl = headings.declared_tier(site)
        a1 = decl is not None and decl[1] in ("문단outlineLvl", "스타일outlineLvl")
        a2 = bool(A2_RE.match(para.style.key))
        a3 = (not a2) and bool(_ancestor_heading(para, sheet))
        a4a = any(b.kind == "start" and b.name.startswith("_Toc")
                  for b in para.bookmarks)
        inflow = site.container in ("body", "cell") and site.path not in e2
        a4b = inflow and bool(text) and text in a4_keys
        a5 = (inflow and site.path not in run_paths and bool(text)
              and text in a5_keys)
        a6 = False
        if para.numbering is not None:
            sid = num_style.get(para.numbering.num_id, {}).get(
                para.numbering.level, "")
            if sid:
                a6 = bool(A2_RE.match(
                    _key(sheet.styles.get(sid, {}).get("name", ""))))

        runs = _text_runs(para)
        size = stats.para_size(para)
        b1 = (size is not None and stat.body_size is not None
              and size > stat.body_size)
        b2 = stats.para_bold(para)
        b3 = b4 = False
        b3_why = ""
        if runs:
            levels = [_levels(r, para, sheet) for r in runs]
            fonts = [_font(lv, sheet) for lv in levels]
            colors = [_first(lv, "color", "auto") for lv in levels]
            font_pair = all(f != mode_font for f in fonts)
            font_ascii = (mode_font is None
                          or all(f[0] != mode_font[0] for f in fonts))
            color_diff = all(c != mode_color for c in colors)
            b3 = font_pair or color_diff
            # B3 의 갈래 — f 글꼴 짝 · a ascii 자리만으로도 다름 · c 색
            b3_why = ("f" if font_pair else "") + ("a" if font_pair and font_ascii else "") \
                + ("c" if color_diff else "")
            b4 = all(_first(lv, "caps", False) or _first(lv, "u", False)
                     for lv in levels)
        b5 = stat.space_tier(stats.space_before(para)) == 0
        b6 = _jc(para, sheet) == "center"
        keep = para.props.get("pPr/keepNext")
        b7 = ((keep is not None and keep.val not in ("0", "false"))
              or bool(para.style.keep_next))
        top = _TOP_RE.match(site.path)
        b8 = pages._break_before(para) or (
            top is not None and int(top.group(1)) in sect_before)
        found = headings._DOTTED.match(text)
        c1 = bool(found) and ("." in found.group(1) or found.group(2) == ".")
        c3 = _c3(text)
        c4 = bool(C4_RE.match(text))

        e1 = ((site.in_table
               and any(not unwrap.get(t, False) for t in _tables_of(site.path)))
              or getattr(para, "origin", "") == "textbox"
              or site.container in ("header", "footer"))
        e2_ = site.path in e2
        e3_ = site.path in e3
        e4 = (para.style.key in headings._OTHER_ROLES
              or bool(tocs.TOC_STYLE.match(para.style.own_key)))
        frame = para.props.get("pPr/framePr")
        e5 = ((frame is not None and bool(frame.get("dropCap")))
              or not text or bool(E5_RE.fullmatch(text)))
        e6 = _has_picture(para.inlines)
        bolds = [_run_bold(r, para) for r in runs]
        e7 = any(bolds) and not all(bolds)
        e8 = bool(headings._TOC_TAIL.search(text))
        x1 = bool(stat.median_len) and len(text) > stat.median_len
        x2 = headings.blocked_by_outline(site)
        x3 = para.numbering is not None and not a6

        declared = a1 or a2 or a3
        a_vals = (a1, a2, a3, a4a, a4b, a5, a6)
        b_vals = (b1, b2, b3, b4, b5, b6, b7, b8)
        c_vals = (c1, c3, c4)
        e_vals = (e1, e2_, e3_, e4, e5, e6, e7, e8, x1, x2, x3)
        on = [n for n, v in zip(_A_NAMES, a_vals) if v]
        masked = []
        for name, value in zip(_B_NAMES + _C_NAMES, b_vals + c_vals):
            if value:
                (masked if declared else on).append(name)
        on.extend(n for n, v in zip(_E_NAMES, e_vals) if v)
        alt = []
        if site.container in ("footnotes", "endnotes", "comments"):
            alt.append("E1p")
        if site.path in e2g:
            alt.append("E2g")
        if e3_ and site.path not in cap_labels:
            alt.append("E3c")
        if site.path in cap_labels and not e3_:
            alt.append("E3h")
        if b3 and b3_why == "f":
            alt.append("B3e")        # 글꼴 짝이 eastAsia 자리에서만 다르고 색은 같다

        weak_b = (not declared) and any(b_vals[1:])
        any_c = (not declared) and any(c_vals)
        cand = (not any(e_vals)) and (any(a_vals) or ((not declared) and b1)
                                      or (weak_b and any_c))
        label = cur.get(site.path)
        rows.append({
            "k": "p", "d": index, "p": site.path, "c": site.container,
            "t": text[:TEXT_KEEP],
            "cur": label.source if label is not None else "",
            "ct": 1 if (label is not None and label.title) else 0,
            "cl": label.level if label is not None else None,
            "s": on, "m": masked, "alt": alt,
            "cand": 1 if cand else 0, "decl": 1 if declared else 0,
            "tier": _tier(site, a2, a3, sheet) if cand else None,
            "g": "아님", "nl": None,
            "r5": 0, "r5n": 0, "r5c": 0, "r5x": 0, "a6": 1 if a6 else 0,
            "num": 1 if para.numbering is not None else 0,
            # 글머리 기호 목록 (`w:numFmt` 가 bullet) — 보고 5 의 둘째 값용
            "bul": 1 if (para.numbering is not None
                         and para.numbering.fmt == "bullet") else 0,
            # 스타일 사슬만이 거는 번호 (`numbers.effective` 가 style) — 둘째 값용
            "numx": 1 if (para.numbering is None
                          and numbers.effective(para) is not None) else 0,
            "b3": b3_why,
            "_b1": b1, "_b2": b2,
        })

    # ── D — 후보 집합 위에서 ────────────────────────────────────────────
    cands = [i for i, row in enumerate(rows) if row["cand"]]
    sigma = {}
    for i in cands:
        para = sites[i].para
        size = stats.para_size(para)
        if size is None:
            size = stat.body_size
        sigma[i] = (size, stats.para_bold(para),
                    stat.space_tier(stats.space_before(para)))
    sigma_count = collections.Counter(sigma.values())
    for i in cands:
        if sigma_count[sigma[i]] >= 2:
            rows[i]["s"].append("D2")

    cand_sorted = sorted(cands, key=lambda i: _order(sites[i].path))
    nums = {}
    for i in cand_sorted:
        found = headings._SEGMENT.match(sites[i].text)
        nums[i] = [int(x) for x in found.group(1).split(".")] if found else None

    def near(parts, candidates):
        for j in candidates:
            other = nums[j]
            if other is not None and len(other) == len(parts):
                return other[:-1] == parts[:-1] and abs(other[-1] - parts[-1]) == 1
        return False

    for pos, i in enumerate(cand_sorted):
        parts = nums[i]
        if parts is None:
            continue
        d3 = (near(parts, reversed(cand_sorted[:pos]))
              or near(parts, cand_sorted[pos + 1:]))
        if not d3 and pos > 0:
            prev = nums[cand_sorted[pos - 1]]
            d3 = (prev is not None and len(prev) < len(parts)
                  and parts[:len(prev)] == prev)
        if d3:
            rows[i]["s"].append("D3")

    flow = []
    for i, site in enumerate(sites):
        if site.container == "body":
            flow.append((_order(site.path), "p", i))
    for tsite in tsites:
        if not tsite.nested:
            flow.append((_order(tsite.path), "t", tsite.path))
    flow.sort(key=lambda entry: entry[0])
    for pos, (_, kind, i) in enumerate(flow):
        if kind != "p":
            continue
        row = rows[i]
        if row["cand"]:
            d1 = False
            for _, kind2, j in flow[pos + 1:]:
                if kind2 == "t":
                    d1 = True
                    break
                if rows[j]["cand"]:
                    if rows[j]["tier"] <= row["tier"]:
                        break
                    continue
                if sites[j].text.strip():
                    d1 = True
                    break
            if d1:
                row["s"].append("D1")
        if (row["num"] or row["numx"]) and (row["_b1"] or row["_b2"]):
            for _, kind2, j in flow[pos + 1:]:
                if kind2 == "t" or sites[j].text.strip():
                    row["r5"] = row["num"]
                    row["r5x"] = row["numx"]
                    # 둘째 값 — 글머리 기호가 아닌 번호 · 셋째 값 — 그리고 뒤 블록이
                    # 표이거나 실효 번호가 없는 문단(또 목록 항목이 아니다)
                    row["r5n"] = 1 if (row["num"] and not row["bul"]) else 0
                    row["r5c"] = 1 if (row["r5n"] and (
                        kind2 == "t"
                        or numbers.effective(sites[j].para) is None)) else 0
                    break

    for i in cands:
        row = rows[i]
        has_d = any(n in row["s"] for n in ("D1", "D2", "D3"))
        row["g"] = "확정" if (row["decl"] or has_d) else "약함"

    # ── 새 수준 (참고 · D-134 ② 흉내) ─────────────────────────────────
    confirmed = [i for i in cands if rows[i]["g"] == "확정"]
    if confirmed:
        if any(rows[i]["decl"] for i in confirmed):
            tiers = {i: rows[i]["tier"] for i in confirmed}
        else:
            keys = {}
            for i in confirmed:
                size = stats.para_size(sites[i].para)
                if size is None:
                    size = stat.body_size
                keys[i] = (size is None, -(size or 0), rows[i]["tier"])
            rank = {k: n for n, k in enumerate(sorted(set(keys.values())))}
            tiers = {i: rank[keys[i]] for i in confirmed}
        base = min(tiers.values())
        for i in confirmed:
            rows[i]["nl"] = tiers[i] - base + 1

    for row in rows:
        del row["_b1"]
        del row["_b2"]

    # ── 문서 행 — A4b · A5 의 사전 기대 대조용 수 ───────────────────────
    decl_texts = {item.text for item in cur.values() if item.source == "declared"}
    head_texts = {item.text for item in cur.values()}
    nonhead_texts = {s.text.strip() for s in sites
                     if s.container in ("body", "cell") and s.path not in e2
                     and s.path not in run_paths and s.path not in cur
                     and s.text.strip()}

    def tally(keys):
        return {
            "items": len(keys),
            "decl": sum(1 for k in keys if k in decl_texts),
            "head": sum(1 for k in keys if k in head_texts),
            "nonhead": sum(1 for k in keys if k in nonhead_texts),
            "nonhead_only": sum(1 for k in keys
                                if k in nonhead_texts and k not in head_texts),
        }

    # macOS 작업 트리의 파일 이름은 NFD 가 섞여 있어 그대로 자르면 자모가 깨진다
    name = unicodedata.normalize("NFC", os.path.splitext(os.path.basename(path))[0])
    doc_row = {
        "k": "doc", "d": index, "path": path, "name": name[:NAME_KEEP],
        "paras": len(rows), "hangul": round(_hangul_ratio(sites), 4),
        "cur_decl": sum(1 for v in cur.values() if v.source == "declared"),
        "cur_inf": sum(1 for v in cur.values() if v.source == "inferred"),
        "cur_title": sum(1 for v in cur.values() if v.title),
        "d153": dropped,
        "labels_headings": len(labels.headings),
        "captions": len(cap_labels), "refined_captions": len(e3),
        "a4": tally(a4_item_keys), "a5": tally(a5_item_keys),
        "a5_runs": a5_runs,
        "body_size": stat.body_size, "median_len": stat.median_len,
    }
    return doc_row, rows


def read_paths(listfile: str):
    with io.open(listfile, encoding="utf-8") as handle:
        return [line.rstrip("\n") for line in handle if line.strip()]


def main() -> int:
    if len(ARGV) != 3:
        raise SystemExit("사용법: hc0_signals.py --src <사본의 03_src> --tree <묶음 해시> "
                         "<경로 목록 파일> <출력 .jsonl>")
    paths = read_paths(ARGV[1])
    with io.open(ARGV[2], "w", encoding="utf-8", newline="\n") as out:
        out.write(json.dumps({"k": "meta", "tree": TREE, "paths": len(paths)},
                             ensure_ascii=False) + "\n")
        for index, path in enumerate(paths):
            try:
                doc_row, rows = measure(path, index)
            except Exception as exc:                  # noqa: BLE001
                traceback.print_exc(file=sys.stderr)
                out.write(json.dumps(
                    {"k": "skip", "d": index, "path": path,
                     "why": "%s: %s" % (type(exc).__name__, str(exc)[:80])},
                    ensure_ascii=False) + "\n")
                continue
            out.write(json.dumps(doc_row, ensure_ascii=False) + "\n")
            for row in rows:
                out.write(json.dumps(row, ensure_ascii=False) + "\n")
            if (index + 1) % 50 == 0:
                sys.stderr.write("%d/%d\n" % (index + 1, len(paths)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
