"""L2 기준 문서 조립: python3 build.py media OUT.docx"""
import os
import sys
import zipfile

import parts
from ox import (C, Pics, footnote_ref, frac, link, math_block, math_inline, mr, nsum, p, r, sect_pr,
                sqrt, sub, sup, tbl)

media_dir, out_path = sys.argv[1], sys.argv[2]
pics = Pics()
IMAGES = [("rImg1", "fig1.png"), ("rImg2", "fig2.png"), ("rImg3", "fig3.jpg"), ("rImg4", "fig4.png")]

H1, H2, H3, H4 = "10", "11", "12", "13"
CAP, LIST, GRID, LAYOUT = "40", "50", "71", "72"
body = []
add = body.append


def cap(text):
    return p(r(text), style=CAP)


def items(texts, num_id):
    for text, level in texts:
        add(p(text, style=LIST, numbering=(num_id, level)))


# ---- 표지 ----------------------------------------------------------------
add(p("공압 실린더 사양 규격서", style=H1))
add(tbl([["문서번호", "PN-CY-0207"], ["개정", "Rev. 1.0"], ["작성일", "2026-10-20"],
         ["작성", "구동기기팀"], ["승인", "품질관리팀"]], [2400, 6600], own_borders=True))
add(p("본 규격서는 자동화 설비에 사용하는 복동형 공압 실린더의 사양, 재질, 성능 계산 방법, 시험 조건 및 "
      "정비 기준을 정한다."))

# ---- 1. 적용 범위 --------------------------------------------------------
add(p("1. 적용 범위", style=H2))
add(p(r("본 규격서는 보어 32 mm부터 50 mm까지의 복동형 공압 실린더에 적용하며, 시험 방법은 사내 표준 PS-1102"),
      footnote_ref(1), r("를 따른다.")))
add(p("단동형 실린더, 로드리스 실린더 및 특수 사양 실린더는 별도 규격을 따른다."))

# ---- 2. 제품 개요 --------------------------------------------------------
add(p("2. 제품 개요", style=H2))
add(p("2.1 구조", style=H3))
add(p("실린더는 다음 주요 부품으로 구성된다."))
items([("실린더 튜브", 0), ("헤드 커버 및 로드 커버", 0), ("피스톤 및 피스톤 로드", 0), ("패킹 및 쿠션 씰", 0)], 1)
add(p(pics.inline("rImg1", 12.0, 360 / 800, "구조 단면도"), align="center"))
add(cap("그림 1. 실린더 구조 단면도"))

add(p("2.2 형식 및 사양", style=H3))
add(p("보어별 기본 사양은 다음과 같다."))
add(tbl([[C("항목", vm="restart"), C("보어 (mm)", span=3)],
         [C(vm="continue"), "32", "40", "50"],
         ["사용 압력 범위", C("0.1~1.0 MPa", span=3)],
         ["최대 사용 속도 (mm/s)", "500", "500", "400"],
         ["쿠션 길이 (mm)", "15", "17", "20"],
         ["포트 크기", "Rc 1/8", C("Rc 1/4", span=2)]],
        [3000, 2000, 2000, 2000], style=GRID, header_rows=2))
add(cap("표 1. 보어별 기본 사양"))

add(p("2.3 모델별 특성", style=H3))
add(p("모델별 출력과 질량은 다음 표에 정리하였다. 출력은 공급 압력 0.5 MPa 기준의 이론값이다."))
NO_HEADER_LOOK = ('<w:tblLook w:val="0080" w:firstRow="0" w:lastRow="0" w:firstColumn="1" '
                  'w:lastColumn="0" w:noHBand="1" w:noVBand="1"/>')
add(tbl([[C("형식", bold=True), "PCA-32", "PCA-40", "PCA-50"],
         [C("피스톤 면적 (cm²)", bold=True), "8.04", "12.57", "19.63"],
         [C("이론 출력 (N)", bold=True), "402", "628", "982"],
         [C("질량 (kg)", bold=True), "0.42", "0.61", "0.95"]],
        [3000, 2000, 2000, 2000], style=GRID, look=NO_HEADER_LOOK))
add(cap("표 2. 모델별 출력 및 질량"))

# ---- 3. 재질 -------------------------------------------------------------
add(p("3. 재질", style=H2))
add(p("부품별 재질과 표면처리는 다음과 같이 지정한다."))
add(tbl([["부품군", "부품", "재질", "표면처리"],
         [C("본체 부품", vm="restart"), "실린더 튜브", "알루미늄 합금", "경질 아노다이징"],
         [C(vm="continue"), "헤드 커버", "알루미늄 다이캐스트", "도장"],
         [C(vm="continue"), "로드 커버", "알루미늄 다이캐스트", "도장"],
         [C("구동 부품", vm="restart"), "피스톤 로드", "S45C", "경질 크롬 도금"],
         [C(vm="continue"), "피스톤", "알루미늄 합금", "-"],
         ["씰 부품", "로드 패킹", "NBR", "-"]],
        [1800, 2400, 2600, 2200], style=GRID, header_rows=1))
add(cap("표 3. 부품별 재질 및 표면처리"))

# ---- 4. 성능 계산 --------------------------------------------------------
add(p("4. 성능 계산", style=H2))
add(p("4.1 출력", style=H3))
add(p(r("피스톤 면적은 "), math_inline(mr("A"), mr("="), frac(mr("π") + sup(mr("D"), mr("2")), mr("4"))),
      r("로 계산하며, 여기서 D는 보어 직경이다.")))
add(p("실린더 출력은 다음 식으로 구한다."))
add(math_block(mr("F"), mr("="), mr("P"), mr("·"), mr("A"), mr("·"), mr("η")))
add(p("부하율 η는 수평 운동에서 0.7, 수직 운동에서 0.5를 적용한다."))

add(p("4.2 공기 소비량", style=H3))
add(p("1회 왕복당 공기 소비량은 다음과 같다."))
add(math_block(mr("Q"), mr("="), mr("A"), mr("L"), mr("n"),
               frac(mr("P") + mr("+") + mr("0.1013"), mr("0.1013"))))
add(p("여러 실린더를 동시에 구동하는 경우의 총 소비량은 다음 합으로 구한다."))
add(math_block(sub(mr("Q"), mr("t")), mr("="), nsum(mr("i") + mr("=") + mr("1"), mr("n"), sub(mr("Q"), mr("i")))))

add(p("4.3 좌굴 검토", style=H3))
add(p("행정이 긴 실린더는 피스톤 로드의 좌굴 하중을 검토한다."))
add(math_block(sub(mr("F"), mr("k")), mr("="),
               frac(sup(mr("π"), mr("2")) + mr("E") + mr("I"), sup(sub(mr("L"), mr("k")), mr("2")))))
add(p("4.3.1 허용 하중", style=H4))
add(p(r("최대 사용 하중 "), math_inline(sub(mr("F"), mr("max", upright=True))),
      r("은 좌굴 하중의 1/3 이하로 하며, 피스톤 로드 직경은 다음 조건을 만족하여야 한다.")))
add(math_block(mr("d"), mr("≥"), sqrt(frac(mr("4") + mr("F"), mr("π") + sub(mr("σ"), mr("a"))))))
add(p("압력별 출력 특성과 공기 소비량 특성은 다음 그림과 같다."))
add(tbl([[[p(pics.inline("rImg2", 6.5, 360 / 560, "출력 특성"), align="center"), cap("그림 2. 압력별 출력 특성")],
          [p(pics.inline("rImg3", 6.5, 360 / 560, "소비량 특성"), align="center"), cap("그림 3. 공기 소비량 특성")]]],
        [4500, 4500], style=LAYOUT))

# ---- 5. 시험 -------------------------------------------------------------
add(p("5. 시험", style=H2))
add(p("5.1 시험 조건", style=H3))
add(p(r("별도 지정이 없으면 시험은 상온"), footnote_ref(2), r("에서 실시하며, 시험 조건과 판정 기준은 다음과 같다.")))
add(tbl([["시험 항목", "압력", "온도", "판정 기준"],
         ["내압 시험", "1.5 MPa", "상온", "누설 및 변형 없음"],
         ["누설 시험", "0.1 MPa, 1.0 MPa", "상온", "외부 누설 없음"],
         ["내구 시험 (표준)", C("0.5 MPa, 상온 및 60 ℃", span=2, vm="restart"), "출력 저하 10 % 이내"],
         ["내구 시험 (고속)", C(span=2, vm="continue"), "쿠션 손상 없음"]],
        [2400, 2200, 1800, 2600], style=GRID, header_rows=1))
add(cap("표 4. 성능 시험 조건 및 판정 기준"))

add(p("5.2 시험 절차", style=H3))
items([("시험 전 점검을 실시한다.", 0), ("배관 접속부의 체결 상태", 1), ("공급 압력 조정기의 설정값", 1),
       ("무부하 상태에서 10회 왕복 작동시킨다.", 0),
       ("규정 압력으로 시험하고 결과를 기록한다.", 0), ("측정값은 3회 평균으로 한다", 1)], 2)

add(p("5.3 측정 장비", style=H3))
add(p("시험에 사용하는 측정 장비는 다음과 같다."))
add(tbl([["장비", "측정 범위", "정확도"],
         ["압력계", "0~1.6 MPa", "± 0.5 %"],
         ["변위계", "0~300 mm", "± 0.02 mm"],
         ["유량계", "0~500 L/min", "± 2 %"]],
        [3000, 3000, 3000], header_rows=1))
add(cap("표 5. 측정 장비 목록"))

# ---- 6. 설치 및 정비 ------------------------------------------------------
add(p("6. 설치 및 정비", style=H2))
add(p("6.1 장착", style=H3))
add(p(pics.anchor_right("rImg4", 5.0, 300 / 360, "장착 형식"),
      r("실린더는 풋형 브래킷으로 장착하는 것을 표준으로 한다. 장착면은 평면도 0.05 mm 이내로 가공하며, "
        "부하의 운동 방향과 피스톤 로드의 축선이 일치하도록 설치한다.")))
add(cap("그림 4. 풋형 장착 형식"))
add(p("장착 시 다음 사항을 준수한다."))
items([("축선 정렬", 0), ("로드 선단 너트는 규정 토크로 체결한다", 1), ("편심 하중이 걸리지 않도록 한다", 1),
       ("가이드 사용 시 평행도 0.1 mm 이내", 2), ("배관", 0), ("배관 전에 내부 이물을 제거한다", 1)], 3)

add(p("6.2 정기 점검", style=H3))
add(p(r("점검 주기와 내용은 다음과 같으며, 점검 기록은 "), link("rLink", "사내 정비 포털"), r("에 등록한다.")))
nested = tbl([["나사", "토크"], ["M5", "3.0 N·m"], ["M6", "5.2 N·m"], ["M8", "12.5 N·m"]],
             [1600, 1800], style=GRID, header_rows=1)
add(tbl([["점검 구분", "내용"],
         ["일상 점검", "작동 소음, 외부 누설, 작동 속도 이상 유무를 확인한다."],
         ["정기 점검", [p("6개월마다 체결부 토크를 다음 기준으로 확인한다."), nested, "<w:p/>"]]],
        [2400, 6600], style=GRID, header_rows=1))
add(cap("표 6. 점검 구분 및 내용"))
add(tbl([["주의: 분해 전에 공급 압력을 차단하고 실린더 내부의 잔압을 배기한다."]], [9000], style=GRID))
add(p(r("6.2.1 분해 순서", bold=True), outline=3))
items([("로드 커버 고정 볼트를 푼다", 0), ("피스톤 로드 조립체를 빼낸다", 0), ("패킹의 마모 상태를 확인한다", 0)], 4)

# ---- 7. 용어 (2단 구역) ---------------------------------------------------
add(p(r("부록의 용어는 다음과 같이 정의한다."), sect=sect_pr(cols=1, headers=True)))
add(p("7. 용어", style=H2))
TERMS = [("보어", "실린더 튜브의 안지름"), ("행정", "피스톤이 이동하는 거리"),
         ("쿠션", "행정 끝에서 피스톤의 충격을 완화하는 기구"), ("부하율", "이론 출력에 대한 실제 부하의 비"),
         ("잔압", "공급을 차단한 후 실린더 내부에 남은 압력"), ("편심 하중", "축선에서 벗어난 위치에 작용하는 하중")]
for k, (term, desc) in enumerate(TERMS):
    last = k == len(TERMS) - 1
    add(p(r(term, bold=True), r(f": {desc}"), sect=sect_pr(cols=2, continuous=True) if last else None))

FINAL_SECT = sect_pr(cols=1, continuous=True)
DOCUMENT = (parts.DECL +
            '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
            'xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" '
            'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
            'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
            'xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">'
            "<w:body>" + "".join(body) + FINAL_SECT + "</w:body></w:document>")

FIXED = (2026, 10, 20, 0, 0, 0)


def put(z, name, data):
    info = zipfile.ZipInfo(name, FIXED)
    info.compress_type = zipfile.ZIP_DEFLATED
    z.writestr(info, data.encode("utf-8") if isinstance(data, str) else data)


with zipfile.ZipFile(out_path, "w") as z:
    put(z, "[Content_Types].xml", parts.CONTENT_TYPES)
    put(z, "_rels/.rels", parts.ROOT_RELS)
    put(z, "docProps/core.xml", parts.CORE)
    put(z, "word/document.xml", DOCUMENT)
    put(z, "word/_rels/document.xml.rels", parts.doc_rels(IMAGES))
    put(z, "word/styles.xml", parts.STYLES)
    put(z, "word/numbering.xml", parts.NUMBERING)
    put(z, "word/settings.xml", parts.SETTINGS)
    put(z, "word/footnotes.xml", parts.FOOTNOTES)
    put(z, "word/header1.xml", parts.HEADER)
    put(z, "word/footer1.xml", parts.FOOTER)
    for _, name in IMAGES:
        with open(os.path.join(media_dir, name), "rb") as f:
            put(z, f"word/media/{name}", f.read())

print("blocks", len(body), "pictures", pics.n, "->", out_path)
