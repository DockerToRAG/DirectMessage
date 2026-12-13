# -*- coding: utf-8 -*-
"""IR0 을 **사람이 읽기 위한** 텍스트로 찍는다.

IR0 은 메모리 안의 데이터클래스 트리라서 직렬화 형태가 없다. `repr` 은
한 줄에 다 나와서 읽을 수 없다. 이 스크립트는 **읽기 전용 도구**이고
채점하지 않는다 — `04_check` 의 다른 파일과 목적이 다르다.

왼쪽에 경로를 찍으므로 `grep` 으로 찾고 라벨 출력(`pipeline.dump`)과 맞춰 볼
수 있다. 경로 규칙은 `dla/walk.py` 와 같다.

사용법:

    PYTHONPATH=03_src python3 04_check/dump_ir0.py 00_test/sample/sample.docx
    … --props          서식 속성까지 (기본은 요약만)
    … --runs           런을 쪼개서 (기본은 문단 글자를 합쳐서)
    … --width 200      글자 자르는 길이 (기본 96, 0 이면 자르지 않음)
    … --parts          머리말·꼬리말·각주도
"""

from __future__ import annotations

import argparse
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import ir0, parse                      # noqa: E402

PAD = "  "
COL = 26          # 경로를 찍는 왼쪽 고정 열. grep 하기 쉽게 흐르지 않는다


def _row(out, path: str, depth: int, text: str) -> None:
    """왼쪽은 경로 고정 열, 오른쪽은 깊이만큼 들여쓴 내용."""
    out.append("%-*s%s%s" % (COL, path, PAD * depth, text))


def _cut(text: str, width: int) -> str:
    text = text.replace("\n", "⏎").replace("\t", "⇥")
    if width and len(text) > width:
        return text[:width] + "…(%d자)" % len(text)
    return text


def _prop(prop: ir0.Prop) -> str:
    """속성 하나를 한 줄로. 자식은 중괄호로 중첩한다."""
    head = " ".join("%s=%s" % kv for kv in prop.attrs)
    if prop.children:
        inner = " ".join("%s{%s}" % (name, _prop(child)) if child.children
                         else "%s:%s" % (name, _prop(child) or "·")
                         for name, child in prop.children)
        return ("%s %s" % (head, inner)).strip()
    return head


def _props(props, label: str, out, depth: int, level: int) -> None:
    """`level` 0 숨김 · 1 키만 · 2 값까지."""
    if not props or not level:
        return
    keys = sorted(props)
    if level == 1:
        _row(out, "", depth, "· %s: %s" % (label, " ".join(keys)))
        return
    for key in keys:
        _row(out, "", depth, "· %-24s %s" % (key, _prop(props[key])))


def _style(ref: ir0.StyleRef) -> str:
    bits = []
    if ref.ident:
        bits.append("id=%s" % ref.ident)
    if ref.name:
        bits.append("name=%r" % ref.name)
    if ref.outline is not None:
        bits.append("outline=%d" % ref.outline)
    if ref.keep_next:
        bits.append("keepNext")
    if ref.broken:
        bits.append("체인끊김")
    return " ".join(bits)


def _inline(item, out, depth: int, opt) -> None:
    if isinstance(item, ir0.Run):
        _row(out, "", depth, "Run  %r" % _cut(item.text, opt.width))
        _props(item.props, "rPr", out, depth, opt.props)
    elif isinstance(item, ir0.Drawing):
        _row(out, "", depth, "Drawing  rid=%s %s %dx%d emu%s"
             % (item.rid or "-", item.name or "", item.width.value,
                item.height.value, " anchored" if item.anchored else ""))
    elif isinstance(item, ir0.Chart):
        axes = " ".join("%s/%s=%r" % (a.pos, a.kind, a.title) for a in item.axes)
        _row(out, "", depth, "Chart  %s  rid=%s %s %r  %dx%d emu%s"
             % (",".join(item.kinds) or "-", item.rid or "-",
                item.part.replace("word/charts/", "") or "-", item.title,
                item.width.value, item.height.value,
                " anchored" if item.anchored else ""))
        if axes:
            _row(out, "", depth + 1, "축  %s" % axes)
        for n, ser in enumerate(item.series):
            _row(out, "", depth + 1, "계열 %d %r" % (n, ser.name))
            for label, cache in (("cat", ser.cat), ("val", ser.val),
                                 ("x", ser.x), ("y", ser.y),
                                 ("size", ser.size)):
                if not cache.levels:
                    continue
                for lv, level in enumerate(cache.levels):
                    tail = "" if len(cache.levels) == 1 else "[lvl%d]" % lv
                    shown = " ".join("%d:%s" % (pt.idx, pt.value)
                                     for pt in level)
                    _row(out, "", depth + 2,
                         "%-4s%s count=%d%s  %s"
                         % (label, tail, cache.count,
                            " fmt=%s" % cache.format if cache.format else "",
                            _cut(shown, opt.width)))
    elif isinstance(item, ir0.Math):
        _row(out, "", depth, "Math  %s  %s"
             % ("display" if item.display else "inline", _cut(item.xml, 64)))
    elif isinstance(item, ir0.Hyperlink):
        _row(out, "", depth, "Hyperlink  rid=%s anchor=%s"
             % (item.rid or "-", item.anchor or "-"))
        for child in item.children:
            _inline(child, out, depth + 1, opt)
    elif isinstance(item, ir0.FootnoteRef):
        _row(out, "", depth, "FootnoteRef  %s id=%s" % (item.kind, item.ident))
    elif isinstance(item, ir0.Break):
        _row(out, "", depth, "Break  %s" % item.kind)
    else:
        _row(out, "", depth, type(item).__name__)


def _block(block, path: str, out, depth: int, opt) -> None:
    if isinstance(block, ir0.Paragraph):
        bits = []
        if block.outline is not None:
            bits.append("outline=%d" % block.outline)
        if block.numbering is not None:
            num = block.numbering
            bits.append("num(id=%s lvl=%d%s)"
                        % (num.num_id, num.level,
                           " %s %r" % (num.fmt, num.lvl_text)
                           if getattr(num, "fmt", "") else ""))
        style = _style(block.style)
        if style:
            bits.append(style)
        if block.page_marks:
            # `w:lastRenderedPageBreak` 의 `text` 기준 글자 offset.
            # **속성이라 인라인 줄에 안 나온다** — 여기 싣지 않으면 덤프에
            # 보이지 않는다
            bits.append("page_marks=%s" % list(block.page_marks))
        _row(out, path, depth, "%s%s" % (_cut(block.text, opt.width),
             "   « " + " ".join(bits) if bits else ""))
        _props(block.props, "pPr", out, depth, opt.props)
        if opt.runs:
            for item in block.inlines:
                _inline(item, out, depth + 1, opt)
        else:
            for item in block.inlines:
                if not isinstance(item, ir0.Run):
                    _inline(item, out, depth + 1, opt)

    elif isinstance(block, ir0.Table):
        shape = ",".join(str(len(r.cells)) for r in block.rows)
        _row(out, path, depth, "Table  %d행 모양=[%s] grid=%s %s"
             % (len(block.rows), shape, [g.value for g in block.grid],
                _style(block.style)))
        _props(block.props, "tblPr", out, depth, opt.props)
        for r, row in enumerate(block.rows):
            tags = []
            if row.binding:
                tags.append("binding=%s" % (row.binding,))
            _row(out, "", depth + 1, "row %d %s" % (r, " ".join(tags)))
            _props(row.props, "trPr", out, depth + 1, opt.props)
            for c, cell in enumerate(row.cells):
                tags = []
                if cell.grid_span != 1:
                    tags.append("gridSpan=%d" % cell.grid_span)
                if cell.v_merge:
                    tags.append("vMerge=%s" % cell.v_merge)
                if cell.binding:
                    tags.append("binding=%s" % (cell.binding,))
                _row(out, "", depth + 2, "cell %d %s" % (c, " ".join(tags)))
                _props(cell.props, "tcPr", out, depth + 2, opt.props)
                for n, inner in enumerate(cell.blocks):
                    _block(inner, "%s.r%dc%d[%d]" % (path, r, c, n),
                           out, depth + 3, opt)

    elif isinstance(block, ir0.Sdt):
        _row(out, path, depth, "Sdt  alias=%r xpath=%r"
             % (block.alias, block.xpath))
        for n, inner in enumerate(block.blocks):
            _block(inner, "%ssdt[%d]" % (path, n), out, depth + 1, opt)


def render(doc: ir0.Document, opt) -> str:
    out = ["# %s" % doc.source, ""]
    if doc.props:
        out.append("## docProps")
        _props(doc.props, "docProps", out, 0, 2)
        out.append("")
    out.append("## body — 블록 %d개" % len(doc.body))
    for n, block in enumerate(doc.body):
        _block(block, "body[%d]" % n, out, 0, opt)
    out.append("")
    out.append("## sections — %d개" % len(doc.sections))
    for n, section in enumerate(doc.sections):
        _row(out, "", 0, "[%d] page=%s×%s header=%s footer=%s"
             % (n, section.page[0].value, section.page[1].value,
                section.header_refs, section.footer_refs))
        _props(section.margins, "margin", out, 1, opt.props)
    out.append("")
    out.append("## parts — %d개" % len(doc.parts))
    for part in doc.parts:
        _row(out, "", 0, "%s — 블록 %d개" % (part.name, len(part.blocks)))
        if opt.parts:
            for n, block in enumerate(part.blocks):
                _block(block, "%s[%d]" % (part.name, n), out, 1, opt)
    return "\n".join(out) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="IR0 을 읽을 수 있게 찍는다")
    ap.add_argument("src", help=".docx 또는 풀어놓은 디렉터리")
    ap.add_argument("-p", "--props", action="count", default=0,
                    help="-p 속성 키만 · -pp 값까지 (기본 숨김)")
    ap.add_argument("--runs", action="store_true", help="런을 쪼개서")
    ap.add_argument("--parts", action="store_true", help="머리말·꼬리말·각주도")
    ap.add_argument("--width", type=int, default=96,
                    help="글자 자르는 길이 (0 이면 자르지 않음)")
    ap.add_argument("-o", "--out", help="파일로 쓴다 (기본 표준출력)")
    opt = ap.parse_args(argv)

    text = render(parse.parse(opt.src), opt)
    if opt.out:
        with open(opt.out, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
        print("%s — %d줄" % (opt.out, text.count("\n")))
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
