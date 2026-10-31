# -*- coding: utf-8 -*-
"""변이 묶음 데이터.

각 항목은 `(이름, 파일, 찾을 문자열, 바꿀 문자열)` 이다. 찾을 문자열이 파일에
**정확히 한 번** 나와야 적용된다 — 여러 번이면 어디를 망가뜨렸는지 알 수 없으므로
건너뛴다.

세션 스크래치패드에만 있던 묶음들을 모은 것이다. 결과는 보고서에 숫자로 남았지만
재현 수단이 없었다.

빠진 묶음이 하나 있다. 6단계 패스(멱등성·캡션 복제·균일 강조)의 변이 14종은
`normalize.py` 가 한 파일이던 시절에 작성되어 앵커가 낡았다. 그 정책들은
`order`·`levels_borders`·`nested`·`merges` 묶음과 패스별 단위 테스트가 다시 덮는다.
"""

# 번호 디렉터리는 `sys.path` 항목이고 그 안이 패키지다 (AGENTS.md 3).
CAP = "03_src/word2md/normalize/captions.py"
HD = "03_src/word2md/normalize/headings.py"
INIT = "03_src/word2md/normalize/__init__.py"
IN = INIT
I = INIT
M = "03_src/word2md/normalize/merges.py"
MD = "03_src/word2md/media.py"
MT = "03_src/word2md/meta.py"
PK = "03_src/word2md/package.py"
RD = "03_src/word2md/reader.py"
R = RD
ST = "03_src/word2md/styles.py"
W = "03_src/word2md/writer.py"

SETS = {
    # 패스 순서와 연속 캡션 구간 판정 (RQ-NM-10a·10b)
    "order": [

    ("A1 10a 순서 되돌림", INIT,
     "    flatten_layout_tables,      # 3\n    remove_decorative_images,   # 7",
     "    flatten_layout_tables,      # 3\n    normalize_table_captions,   # 4\n    format_table_captions,      # 5\n    remove_decorative_images,   # 7"),
    ("A2 10a 중복 제거(원래 자리만)", INIT,
     "    normalize_table_captions,   # 4 — 인접성이 확정된 뒤에 본다 (RQ-NM-10a)\n    format_table_captions,      # 5\n",
     ""),
    ("B1 10b 구간을 캡션 하나로", CAP,
     "        while index + 1 < len(blocks) and _is_table_caption(blocks[index + 1]):\n            index += 1\n",
     ""),
    ("B2 10b 위쪽 구간 표시 생략", CAP,
     "        if after_is_table:\n            mark.update(range(start, end + 1))",
     "        if after_is_table:\n            pass"),
    ("B3 10b 옮기면서 표시 생략", CAP,
     "            out.extend(marked(blocks[position])",
     "            out.extend((blocks[position])"),
    ("B4 10b 아래 판정을 end 기준으로", CAP,
     "        before_is_table = start > 0 and _is_table(blocks[start - 1])",
     "        before_is_table = end > 0 and _is_table(blocks[end - 1])"),
    ("B5 10b 위 판정을 start 기준으로", CAP,
     "        after_is_table = end + 1 < len(blocks) and _is_table(blocks[end + 1])",
     "        after_is_table = start + 1 < len(blocks) and _is_table(blocks[start + 1])"),
    ("B6 10b 우선순위 뒤집기", CAP,
     "        if after_is_table:\n            mark.update(range(start, end + 1))\n        elif before_is_table:",
     "        if before_is_table and False:\n            pass\n        elif before_is_table:"),
    ("B7 10b 표 묶음 역추적 제거", CAP,
     "            group = start - 1\n            while group > 0 and _is_table(blocks[group - 1]):\n                group -= 1",
     "            group = start - 1"),
    ("B8 10b 구간 일부만 옮김", CAP,
     "            out.extend(marked(blocks[position])\n                       for position in range(first, last + 1))",
     "            out.append(marked(blocks[first]))"),
    ],
    # 이미지 추출(RQ-MD-01~05)과 frontmatter 추출(RQ-MT-01~06)
    "media_meta": [

    ("D1 순번 자리수 제거", MD, 'NAME_FORMAT = "img%03d%s"', 'NAME_FORMAT = "img%d%s"'),
    ("D2 중복 rid 재사용 안 함", MD,
     "        if image.rid in sources or image.rid not in rels:",
     "        if image.rid not in rels:"),
    ("D3 끊어진 rid 가 번호 소모", MD,
     "        if image.rid in sources or image.rid not in rels:\n            continue\n        target = rels[image.rid]",
     "        if image.rid in sources:\n            continue\n        target = rels.get(image.rid, '')"),
    ("D4 표 셀 미순회", MD,
     "        if isinstance(block, model.Table):\n            for row in block.rows:\n                for cell in row:\n                    out.extend(_images(cell.blocks))\n            continue",
     "        if isinstance(block, model.Table):\n            continue"),
    ("D5 상대 디렉터리 제거", MD, 'MEDIA_DIR = "media"', 'MEDIA_DIR = ""'),
    ("D6 확장자 고정", MD,
     'name = NAME_FORMAT % (len(plan) + 1, posixpath.splitext(target)[1])',
     'name = NAME_FORMAT % (len(plan) + 1, ".png")'),
    ("D7 첫 항목 미추출", MD,
     "    for name, target in plan:", "    for name, target in plan[1:]:"),
    ("D8 없는 파트도 기록", MD,
     "        if data is None:\n            continue",
     "        if data is None:\n            data = b''"),
    ("T1 제목을 level 로 판정", MT,
     '        for name in (block.style_name, block.style):\n            if "".join(name.lower().split()) == "title":\n                return block.text.strip()',
     "        if block.level == 1:\n            return block.text.strip()"),
    ("T2 Rev. 접두어 유지", MT,
     '                if field == "revision":\n                    value = _REVISION_PREFIX.sub("", value).strip()',
     "                if False:\n                    pass"),
    ("T3 머리말 첫 조각 사용", MT, "        return _PARENTHETICAL.sub(\"\", chunks[-1]).strip()",
     "        return _PARENTHETICAL.sub(\"\", chunks[0]).strip()"),
    ("T4 괄호 유지", MT, '        return _PARENTHETICAL.sub("", chunks[-1]).strip()',
     "        return chunks[-1].strip()"),
    ("T5 디렉터리 입력에 .docx 미부여", MT,
     '    if os.path.isdir(src):\n        return name + ".docx"',
     "    if False:\n        return name"),
    ("T6 본문 메타 문단 제거", MT,
     "    fields = _body_fields(doc)\n    return dataclasses.replace(doc, meta=model.Meta(",
     "    fields = _body_fields(doc)\n    doc = dataclasses.replace(doc, blocks=())\n    return dataclasses.replace(doc, meta=model.Meta("),
    ("T7 라벨 하나 누락", MT, '    ("작성일", "issued"),\n', ""),
    ("T8 값 비어도 채움", MT, "                if value:\n                    found[field] = value",
     "                found[field] = value"),
    ],
    # 머리말 선택(D-12)·깨진 XML 방어·라벨 충돌
    "header": [

    ("H1 sectPr 선언 무시", MT,
     "    if declared:\n        return [target for _, _, target in sorted(declared)]",
     "    if False:\n        return []"),
    ("H2 우선순위 뒤집기", MT,
     '_HEADER_PRIORITY = ("default", "first", "even")',
     '_HEADER_PRIORITY = ("first", "default", "even")'),
    ("H3 선언 정렬 제거", MT,
     "        return [target for _, _, target in sorted(declared)]",
     "        return [target for _, _, target in declared]"),
    ("H4 대체 경로 정렬 제거", MT,
     "    return sorted(target for target in rels.values()\n                  if _HEADER_PART.match(target))",
     "    return [target for target in rels.values()\n            if _HEADER_PART.match(target)]"),
    ("H5 ParseError 재발생", MT,
     "    try:\n        return ET.fromstring(data)\n    except ET.ParseError:\n        return None",
     "    return ET.fromstring(data)"),
    ("H6 깨진 파트 빈값 처리 제거", MT,
     "    root = _parse(data)\n    if root is None:\n        return \"\"\n    return",
     "    root = _parse(data)\n    if False:\n        return \"\"\n    return"),
    ("H7 빈 머리말 건너뛰기 제거", MT,
     "        if not chunks:\n            continue", "        if not chunks:\n            return \"\""),
    ("L1 먼저가 이기는 정책 제거", MT,
     "                if label != known or field in found:", "                if label != known:"),
    ("L2 본문 구분자 변경", MT, '_FIELD_SPLIT = "|"', '_FIELD_SPLIT = ","'),
    ],
    # 입력 형식 검증 (RQ-PKG-06)
    "validate": [

    ("V1 검증 무력화", PK,
     '    if not os.path.exists(src):\n        raise ValueError("입력을 찾을 수 없습니다: %s" % src)',
     "    return\n    if not os.path.exists(src):\n        raise ValueError('x')"),
    ("V2 모양 검사 생략", PK,
     "    if _has_main_part(src):\n        return",
     "    if True:\n        return"),
    ("V3 확장자 화이트리스트화", PK,
     "    suffix = os.path.splitext(src)[1].lower()\n    if suffix in UNSUPPORTED_SUFFIXES:",
     "    suffix = os.path.splitext(src)[1]\n    if suffix not in ('.docx',):"),
    ("V4 확장자 소문자화 제거", PK,
     "    suffix = os.path.splitext(src)[1].lower()",
     "    suffix = os.path.splitext(src)[1]"),
    ("V5 없는 경로 구별 제거", PK,
     '        raise ValueError("입력을 찾을 수 없습니다: %s" % src)',
     '        raise ValueError("zip 묶음이 아닙니다: %s" % src)'),
    ("V6 OLE2 서명 검사 제거", PK,
     "    if _magic(src) == _OLE2_MAGIC:", "    if False:"),
    ("V7 디렉터리 모양 검사 제거", PK,
     '    if os.path.isdir(src):\n        return os.path.isfile(os.path.join(src, *MAIN_PART.split("/")))',
     "    if os.path.isdir(src):\n        return True"),
    ("V8 zip 목록 대신 존재만", PK,
     "            return MAIN_PART in bundle.namelist()",
     "            return bool(bundle.namelist())"),
    ("V9 확장자 거부가 모양을 앞지름", PK,
     "    if _has_main_part(src):\n        return\n    if os.path.isdir(src):",
     "    if _has_main_part(src) and os.path.splitext(src)[1].lower() not in UNSUPPORTED_SUFFIXES:\n        return\n    if os.path.isdir(src):"),
    ],
    # 헤딩 수준 정규화(RQ-NM-12)와 표 테두리 근거(RQ-RD-06)
    "levels_borders": [

    ("N1 정규화 무력화", HD,
     "    offset = min(levels) - 1 if levels else 0\n    if offset <= 0:",
     "    offset = 0\n    if offset <= 0:"),
    ("N2 간격 메우기(조밀 재번호)", HD,
     "        return dataclasses.replace(para, level=max(para.level - offset, 1))",
     "        return dataclasses.replace(para, level=1 if para.level else 0)"),
    ("N3 기준을 셀까지 포함", HD,
     "    levels = [block.level for block in doc.blocks\n              if isinstance(block, model.Paragraph) and block.level]",
     "    levels = [p.level for p in _all_paragraphs(doc.blocks) if p.level]"),
    ("N4 1 하한 제거", HD,
     "level=max(para.level - offset, 1))", "level=para.level - offset)"),
    ("N5 본문까지 당김", HD,
     "        if not para.level:\n            return para",
     "        if False:\n            return para"),
    ("N6 PASSES 에서 제거", IN,
     "    normalize_heading_levels,   # 11 — 평탄화로 올라온 헤딩까지 보고 기준을 잡는다\n", ""),
    ("N7 평탄화보다 앞으로", IN,
     "    flatten_layout_tables,      # 3\n    normalize_heading_levels,   # 11 — 평탄화로 올라온 헤딩까지 보고 기준을 잡는다",
     "    normalize_heading_levels,   # 11\n    flatten_layout_tables,      # 3"),
    ("B1 스타일 상속 무시", RD,
     '            style = node.find(W + "tblPr/" + W + "tblStyle")\n            if style is not None:',
     '            style = None\n            if style is not None:'),
    ("B2 셀 덮어쓰기 무시", RD,
     '                cell_none = _all_none(\n                    cell.find(W + "tcPr/" + W + "tcBorders"))',
     "                cell_none = table_none"),
    ("B3 셀 하나만 봐도 통과", RD,
     "                if cell_none is not True:\n                    return False",
     "                if cell_none is True:\n                    return True"),
    ("B4 선언 없음도 배치용", RD,
     "        return saw_declaration", "        return True"),
    ("B5 nil 을 테두리로 취급", RD,
     'NO_BORDER = frozenset({"none", "nil"})', 'NO_BORDER = frozenset({"none"})'),
    ("B6 직접 선언이 스타일에 짐", RD,
     "        table_none = _all_none(node.find(W + \"tblPr/\" + W + \"tblBorders\"))\n        if table_none is None:",
     "        table_none = None\n        if table_none is None:"),
    ("B7 스타일 체인에서 먼 것 사용", ST,
     "            borders = self._tbl_borders.get(ancestor)\n            if borders is not None:\n                found = borders",
     "            borders = self._tbl_borders.get(ancestor)\n            if borders is not None and found is None:\n                found = borders"),
    ("B8 빈 선언을 '없음'으로", RD,
     "    if not values:\n        return None", "    if not values:\n        return True"),
    ],
    # 셀 안의 표 평탄화 (RQ-WR-12)
    "nested": [

    ("W1 중첩 표 다시 버림", W,
     "        if isinstance(block, model.Table):\n            parts.append(_flatten_nested(block))\n        elif isinstance(block, model.Paragraph):",
     "        if False:\n            parts.append(_flatten_nested(block))\n        elif isinstance(block, model.Paragraph):"),
    ("W2 칸 구분자를 파이프로", W, 'NESTED_CELL_JOIN = " / "', 'NESTED_CELL_JOIN = " | "'),
    ("W3 행 구분자 제거", W, 'NESTED_ROW_JOIN = " ; "', 'NESTED_ROW_JOIN = " "'),
    ("W4 안쪽에서도 이스케이프", W,
     "    return \" \".join(part for part in parts if part)\n\n\ndef _cell_text",
     "    return \" \".join(part for part in parts if part).replace(\"|\", r\"\\|\")\n\n\ndef _cell_text"),
    ("W5 재귀 제거(한 겹만)", W,
     "        cells = [text for text in (_cell_inner(cell) for cell in row) if text]",
     "        cells = [text for cell in row for text in\n                 [\" \".join(_body(b).strip() for b in cell.blocks\n                            if isinstance(b, model.Paragraph))] if text]"),
    ("W6 평탄화 결과 버림", W,
     "            parts.append(_flatten_nested(block))", "            parts.append(\"\")"),
    ],
    # 병합 셀 증거(RQ-RD-11)와 복제(RQ-NM-13)
    "merges": [

    ("E1 복제 안 함", M, "        out.extend([plain] * max(cell.colspan, 1))",
     "        out.append(plain)"),
    ("E2 세로 병합 무시", M, "        if cell.merged and len(out) < len(above):",
     "        if False:"),
    ("E3 colspan 초기화 안 함", M,
     "        plain = dataclasses.replace(source, colspan=1, merged=False)",
     "        plain = dataclasses.replace(source, merged=False)"),
    ("E4 merged 초기화 안 함", M,
     "        plain = dataclasses.replace(source, colspan=1, merged=False)",
     "        plain = dataclasses.replace(source, colspan=1)"),
    ("E5 전파를 원본 행에서", M, "        previous = expanded",
     "        previous = list(row)"),
    ("E6 격자 패딩 제거", M,
     "    padded = tuple(row + (model.Cell(),) * (width - len(row)) for row in rows)",
     "    padded = tuple(rows)"),
    ("E7 셀 안 표 미순회", M,
     "            tuple(dataclasses.replace(cell, blocks=_walk(cell.blocks))\n                  for cell in row)",
     "            tuple(cell for cell in row)"),
    ("E8 첫 행 방어 제거", M, "        if cell.merged and len(out) < len(above):",
     "        if cell.merged:"),
    ("R1 gridSpan 무시", R,
     '        span = _int(_val(node.find(W + "tcPr"), W + "gridSpan"))',
     "        span = None"),
    ("R2 값 없는 vMerge 놓침", R,
     '                  and (vmerge.get(W + "val") or "continue") == "continue")',
     '                  and vmerge.get(W + "val") == "continue")'),
    ("R3 restart 도 병합으로", R,
     '                  and (vmerge.get(W + "val") or "continue") == "continue")',
     "                  )"),
    ("R4 잘못된 span 방어 제거", R,
     "                          colspan=span if span and span > 0 else 1,",
     "                          colspan=span or 1,"),
    ("P1 PASSES 에서 제거", I,
     "    expand_merged_cells,        # 12 — 뒤 패스와 작성기가 직사각형 격자를 전제한다\n", ""),
    ],
}
