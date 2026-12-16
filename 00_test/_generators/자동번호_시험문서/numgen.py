# -*- coding: utf-8 -*-
"""Word 자동 번호 시험 문서. 문단마다 'Nxxy:' 꼬리표를 달아 번호를 대조할 수 있게 한다."""
import html
import sys
import zipfile


def xe(s):
    return html.escape(s, quote=False)


AUTH = 'w:author="시험" w:date="2026-12-15T00:00:00Z"'
_id = [100]


def nid():
    _id[0] += 1
    return _id[0]


# ── 런·문단 ──────────────────────────────────────────────────────────
def run(t, b=False, hidden=False, dele=False):
    rpr = ''
    if b or hidden:
        rpr = '<w:rPr>%s%s</w:rPr>' % ('<w:b/>' if b else '', '<w:vanish/>' if hidden else '')
    x = ''
    for k, part in enumerate(t.split('\t')):
        if k:
            x += '<w:tab/>'
        if part:
            tag = 'w:delText' if dele else 'w:t'
            x += '<%s xml:space="preserve">%s</%s>' % (tag, xe(part), tag)
    return '<w:r>%s%s</w:r>' % (rpr, x)


def fld(instr, result):
    return ('<w:r><w:fldChar w:fldCharType="begin"/></w:r>'
            '<w:r><w:instrText xml:space="preserve"> %s </w:instrText></w:r>'
            '<w:r><w:fldChar w:fldCharType="separate"/></w:r>%s'
            '<w:r><w:fldChar w:fldCharType="end"/></w:r>' % (xe(instr), run(result)))


def P(content='', style=None, num=None, hidden=False, ins=False, dele=False,
      jc=None, sect=None, raw=False, book=None):
    ppr = ''
    if style:
        ppr += '<w:pStyle w:val="%s"/>' % style
    if num is not None:
        nm, lv = num
        ppr += '<w:numPr>%s<w:numId w:val="%d"/></w:numPr>' % (
            '' if lv is None else '<w:ilvl w:val="%d"/>' % lv, nm)
    if jc:
        ppr += '<w:jc w:val="%s"/>' % jc
    mark = ''
    if hidden:
        mark = '<w:vanish/>'
    if ins:
        mark = '<w:ins w:id="%d" %s/>' % (nid(), AUTH)
    if dele:
        mark = '<w:del w:id="%d" %s/>' % (nid(), AUTH)
    if mark:
        ppr += '<w:rPr>%s</w:rPr>' % mark
    if sect:
        ppr += sect
    ppr = '<w:pPr>%s</w:pPr>' % ppr if ppr else ''
    if raw:
        body = content
    elif dele:
        body = '<w:del w:id="%d" %s>%s</w:del>' % (nid(), AUTH, run(content, dele=True))
    elif ins:
        body = '<w:ins w:id="%d" %s>%s</w:ins>' % (nid(), AUTH, run(content))
    else:
        body = run(content, hidden=hidden)
    if book:
        i = nid()
        body = '<w:bookmarkStart w:id="%d" w:name="%s"/>%s<w:bookmarkEnd w:id="%d"/>' % (i, book, body, i)
    return '<w:p>%s%s</w:p>' % (ppr, body)


SECT_MID = ('<w:sectPr><w:type w:val="continuous"/><w:pgSz w:w="11906" w:h="16838"/>'
            '<w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" w:header="708"'
            ' w:footer="708" w:gutter="0"/></w:sectPr>')
SECT_NEXT = SECT_MID.replace('continuous', 'nextPage')

# ── 번호 정의 ────────────────────────────────────────────────────────
def lvl(i, fmt, text, start=1, restart=None, pstyle=None, islgl=False, suff=None,
        font=None, left=None):
    x = '<w:lvl w:ilvl="%d"><w:start w:val="%d"/><w:numFmt w:val="%s"/>' % (i, start, fmt)
    if restart is not None:
        x += '<w:lvlRestart w:val="%d"/>' % restart
    if pstyle:
        x += '<w:pStyle w:val="%s"/>' % pstyle
    if islgl:
        x += '<w:isLgl/>'
    if suff:
        x += '<w:suff w:val="%s"/>' % suff
    x += '<w:lvlText w:val="%s"/><w:lvlJc w:val="left"/>' % xe(text)
    x += '<w:pPr><w:ind w:left="%d" w:hanging="567"/></w:pPr>' % (left or (567 * (i + 1)))
    if font:
        x += '<w:rPr><w:rFonts w:ascii="%s" w:hAnsi="%s" w:hint="default"/></w:rPr>' % (font, font)
    return x + '</w:lvl>'


def dec_chain(n, sep='.', tail='.'):
    return [lvl(i, 'decimal', sep.join('%%%d' % (k + 1) for k in range(i + 1)) + tail)
            for i in range(n)]


ABS = {}
ABS[0] = [lvl(0, 'decimal', '%1.', pstyle='Heading1'), lvl(1, 'decimal', '%1.%2', pstyle='Heading2'),
          lvl(2, 'decimal', '%1.%2.%3', pstyle='Heading3'), lvl(3, 'decimal', '%1.%2.%3.%4', pstyle='Heading4')]
ABS[1] = dec_chain(9)
ABS[2] = dec_chain(3)
ABS[3] = [lvl(0, 'decimal', '%1.'), lvl(1, 'decimal', '%1.%2.'),
          lvl(2, 'decimal', '%1.%2.%3.', restart=0)]
ABS[4] = [lvl(0, 'upperRoman', '%1.'), lvl(1, 'decimal', '%1.%2.', islgl=True),
          lvl(2, 'decimal', '%1.%2.%3.', islgl=True)]
ABS[5] = [lvl(0, 'upperRoman', '%1.'), lvl(1, 'decimal', '%1.%2.'), lvl(2, 'decimal', '%1.%2.%3.')]
ABS[6] = [lvl(0, 'upperRoman', '%1.'), lvl(1, 'upperLetter', '%1.%2'), lvl(2, 'lowerRoman', '(%3)')]
ABS[7] = [lvl(0, 'decimal', '%1.', start=5), lvl(1, 'decimal', '%1.%2.'), lvl(2, 'decimal', '%1.%2.%3.', start=3)]
ABS[8] = [lvl(0, 'decimal', '제%1장', pstyle='ChapterKo'), lvl(1, 'decimal', '제%2절', pstyle='SectionKo'),
          lvl(2, 'decimal', '제%3조', pstyle='ArticleKo')]
ABS[9] = [lvl(0, 'decimalZero', '%1.'), lvl(1, 'ganada', '%2.'), lvl(2, 'chosung', '%3)'),
          lvl(3, 'decimalEnclosedCircle', '%4'), lvl(4, 'lowerLetter', '(%5)'),
          lvl(5, 'lowerRoman', '%6)'), lvl(6, 'koreanDigital', '%7.'), lvl(7, 'decimal', '%1-%8'),
          lvl(8, 'upperLetter', '[%9]')]
ABS[10] = [lvl(0, 'none', ''), lvl(1, 'decimal', '%1.%2.'), lvl(2, 'decimal', '%2.%3')]
ABS[11] = None   # numStyleLink 쪽 (아래에서 따로 쓴다)
ABS[12] = [lvl(0, 'decimal', '%1)', pstyle=None), lvl(1, 'decimal', '%1-%2)')]   # styleLink 쪽
ABS[13] = [lvl(0, 'decimal', '%1.', suff='space'), lvl(1, 'decimal', '%1.%2.', suff='nothing'),
           lvl(2, 'decimal', '%1.%2.%3.', suff='tab')]
ABS[14] = dec_chain(3)   # 건너뛴 수준
ABS[15] = dec_chain(3)   # 표 안팎
ABS[16] = dec_chain(3)   # 본문 세부 번호 — 0·1 수준을 쓰지 않는다
ABS[17] = [lvl(0, 'bullet', '', font='Wingdings'), lvl(1, 'bullet', '', font='Symbol'),
           lvl(2, 'bullet', '–', font='Arial'), lvl(3, 'bullet', '※', font='맑은 고딕')]
ABS[18] = [lvl(0, 'decimal', '%1.'), lvl(1, 'decimal', '%1.%2.'),
           lvl(2, 'decimal', '%1.%2.%3.', pstyle='Num3B')]
ABS[19] = dec_chain(2)   # basedOn 상속
ABS[20] = dec_chain(3)   # 글상자
ABS[21] = dec_chain(3)   # 숨김·변경 추적·빈 문단
ABS[22] = [lvl(0, 'decimal', '%1.'), lvl(1, 'lowerLetter', '%2)'), lvl(2, 'decimal', '(%3)')]

# numId → (abstractId, lvlOverride xml)
NUMS = {
    1: (0, ''),                    # 제목 번호 (스타일)
    2: (1, ''),                    # N01 기본
    3: (2, ''),                    # N04 같은 정의 첫 numId
    4: (2, ''),                    # N04 같은 정의 둘째 numId (덮어쓰기 없음)
    5: (2, '<w:lvlOverride w:ilvl="0"><w:startOverride w:val="1"/></w:lvlOverride>'),  # N05 다시 시작
    6: (3, ''),                    # N06 lvlRestart=0
    7: (4, ''),                    # N07 isLgl
    8: (5, ''),                    # N07 비교: isLgl 없음
    9: (6, ''),                    # N08 섞인 형식
    10: (7, ''),                   # N16 시작 번호 5
    11: (8, ''),                   # N27 제N장
    12: (9, ''),                   # N17 형식들
    13: (10, ''),                  # N34 수준 0 없음
    14: (11, ''),                  # N26 numStyleLink 를 가리키는 쪽
    15: (12, ''),                  # N26 목록 스타일 자신
    16: (13, ''),                  # N33 suff
    17: (14, ''),                  # N09 건너뛴 수준
    18: (15, ''),                  # N12 표 안팎
    19: (0, ''),                   # N28a 제목 정의를 본문 numId 로 공유
    20: (0, '<w:lvlOverride w:ilvl="2"><w:startOverride w:val="1"/></w:lvlOverride>'),  # N28b
    21: (16, ''),                  # N28c 따로인 정의, 수준 2만 사용
    22: (17, ''),                  # N32 기호 글머리표
    23: (18, ''),                  # N03 스타일 번호 수준 없음
    24: (19, ''),                  # N25 basedOn
    25: (20, ''),                  # N13 글상자
    26: (21, ''),                  # N14·N15·N22·N24
    27: (1, ''),                   # N21 끼워 넣기 A
    28: (22, ''),                  # N21 끼워 넣기 B
    29: (1, ''),                   # N20 구역을 넘어 잇기
    30: (2, '<w:lvlOverride w:ilvl="0"><w:startOverride w:val="3"/></w:lvlOverride>'),  # N05b
}


def numbering_xml():
    out = ''
    for aid in sorted(ABS):
        if aid == 11:
            out += ('<w:abstractNum w:abstractNumId="11"><w:multiLevelType w:val="multilevel"/>'
                    '<w:numStyleLink w:val="ListStyle1"/></w:abstractNum>')
        elif aid == 12:
            out += ('<w:abstractNum w:abstractNumId="12"><w:multiLevelType w:val="multilevel"/>'
                    '<w:styleLink w:val="ListStyle1"/>%s</w:abstractNum>' % ''.join(ABS[12]))
        else:
            out += ('<w:abstractNum w:abstractNumId="%d"><w:multiLevelType w:val="multilevel"/>%s'
                    '</w:abstractNum>' % (aid, ''.join(ABS[aid])))
    for n in sorted(NUMS):
        a, ov = NUMS[n]
        out += '<w:num w:numId="%d"><w:abstractNumId w:val="%d"/>%s</w:num>' % (n, a, ov)
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<w:numbering xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
            '%s</w:numbering>' % out)


# ── 본문 ─────────────────────────────────────────────────────────────
B = []


def H(level, text, numoff=False, book=None):
    B.append(P(text, style='Heading%d' % level, num=(0, 0) if numoff else None, book=book))


def T(text):
    B.append(P(text))


def L(numid, ilvl, text, **kw):
    B.append(P(text, style='ListParagraph', num=(numid, ilvl), **kw))


def CASE(cid, title, why):
    B.append(P(run('케이스 %s — %s' % (cid, title), b=True), raw=True))
    B.append(P(why))


# 표지
B.append(P('품질관리 규격서 (자동 번호 시험본)', style='Title'))
T('이 문서는 Word 자동 번호의 여러 꼴을 한데 모은 시험 문서다. 번호가 붙는 문단은 모두 '
  '"N00a:" 꼴의 꼬리표로 시작하므로, Word 화면의 번호와 변환 결과의 번호를 꼬리표로 대조한다. '
  '목차와 상호 참조의 글자는 Word 가 저장해 둔 값(캐시)이다.')

# 목차 (필드 캐시)
TOC = [(1, '1. 적용 범위'), (1, '2. 용어와 정의'), (1, '3. 책임과 권한'), (1, '4. 검사 절차'),
       (2, '4.1 수입 검사'), (2, '4.2 공정 검사'), (1, '5. 부적합 관리'), (1, '6. 측정 장비 관리'),
       (2, '6.1 교정 계획'), (3, '6.1.1 교정 주기'), (3, '6.1.2 교정 기관'), (2, '6.2 장비 이력'),
       (3, '6.2.1 이력 카드'), (1, '7. 기록 관리'), (1, '8. 부록')]
B.append(P('목차', style='TOCHeading'))
for k, (lv, t) in enumerate(TOC):
    body = ''
    if k == 0:
        body += ('<w:r><w:fldChar w:fldCharType="begin"/></w:r><w:r><w:instrText xml:space="preserve">'
                 ' TOC \\o "1-3" \\h \\z \\u </w:instrText></w:r><w:r><w:fldChar w:fldCharType="separate"/></w:r>')
    body += run('%s\t%d' % (t, k // 2 + 1))
    if k == len(TOC) - 1:
        body += '<w:r><w:fldChar w:fldCharType="end"/></w:r>'
    B.append(P(body, style='TOC%d' % lv, raw=True))

# 1장
H(1, '적용 범위')
T('이 장은 가장 기본적인 다수준 번호를 담는다. 같은 목록 안에서 수준이 오르내린다.')
CASE('N01', '기본 다수준 번호 (numId 2)', '수준 0·1·2 를 오르내린다. 하위 수준은 상위 번호가 바뀔 때 다시 1 부터다.')
for cid, lv, t in [('a', 0, '원자재 입고'), ('b', 1, '입고 서류 확인'), ('c', 2, '거래명세서 대조'),
                   ('d', 2, '성적서 확인'), ('e', 1, '외관 검사'), ('f', 0, '공정 투입'),
                   ('g', 1, '작업 지시 확인'), ('h', 2, '도면 개정 번호 확인'), ('i', 2, '공정 조건 확인'),
                   ('j', 2, '초품 검사'), ('k', 0, '완제품 출하'), ('l', 2, '수준 1 없이 바로 수준 2'),
                   ('m', 1, '그 뒤 수준 1')]:
    L(2, lv, 'N01%s: %s' % (cid, t))
CASE('N16', '시작 번호 5 (numId 10)', '수준 0 은 5 부터, 수준 2 는 3 부터 시작하도록 정의했다.')
for cid, lv, t in [('a', 0, '시작이 5 인 항목'), ('b', 1, '그 아래'), ('c', 2, '시작이 3 인 수준 2'),
                   ('d', 2, '다음'), ('e', 0, '수준 0 둘째'), ('f', 2, '수준 1 없이 수준 2')]:
    L(10, lv, 'N16%s: %s' % (cid, t))

# 2장
H(1, '용어와 정의')
T('이 장은 번호 형식의 종류를 모은다. 한국어 형식, 동그라미 숫자, 로마 숫자, 영문자, 0 이 붙은 숫자가 섞인다.')
CASE('N17', '번호 형식 아홉 가지 (numId 12)', '수준마다 형식이 다르다. 수준 7 은 수준 0 번호를 함께 쓴다(%1-%8).')
seq = [(0, '용어 정의 일반'), (1, '가 형식'), (1, '나 형식'), (2, '초성 형식'), (3, '동그라미 숫자'),
       (3, '동그라미 둘째'), (4, '소문자'), (5, '소문자 로마'), (6, '한자식 한국어 숫자'),
       (7, '상위 번호와 이은 꼴'), (8, '대문자 괄호'), (0, '둘째 수준 0'), (7, '수준 7 바로'),
       (1, '다시 가 형식'), (3, '동그라미 다시')]
for k, (lv, t) in enumerate(seq):
    L(12, lv, 'N17%s: %s' % ('abcdefghijklmno'[k], t))
CASE('N33', '번호 뒤 간격 suff (numId 16)', '번호 뒤에 공백·없음·탭이 온다. 번호 글자 자체는 같아야 한다.')
for cid, lv in [('a', 0), ('b', 1), ('c', 2), ('d', 0), ('e', 1)]:
    L(16, lv, 'N33%s: 간격 시험 (수준 %d)' % (cid, lv))
CASE('N35', '아홉 수준 (numId 2 를 다시 씀)', '수준 0 부터 8 까지 한 단계씩 내려간다. N01 과 같은 목록이므로 번호가 이어진다.')
for i in range(9):
    L(2, i, 'N35%s: 깊이 %d' % ('abcdefghi'[i], i + 1))

# 3장
H(1, '책임과 권한')
T('이 장은 같은 번호 정의(abstractNum)를 서로 다른 numId 가 함께 쓰는 경우를 모은다.')
CASE('N04', '같은 정의, 다른 numId, 덮어쓰기 없음 (numId 3 → 4)',
     'numId 3 으로 두 항목, 사이에 본문 문단, 이어서 numId 4 로 두 항목. Word 가 번호를 잇는지 본다.')
L(3, 0, 'N04a: 품질 책임자 지정')
L(3, 0, 'N04b: 공정 책임자 지정')
T('사이에 끼운 본문 문단이다.')
L(4, 0, 'N04c: 검사 책임자 지정 (numId 4)')
L(4, 1, 'N04d: 검사 보조자 (numId 4 수준 1)')
L(4, 0, 'N04e: 출하 책임자 (numId 4)')
CASE('N05', '같은 정의, 시작 번호 덮어쓰기 (numId 5·30)',
     'numId 5 는 수준 0 을 1 부터 다시, numId 30 은 3 부터 다시 시작하도록 덮어썼다.')
L(5, 0, 'N05a: 다시 시작한 목록 첫 항목')
L(5, 1, 'N05b: 그 아래')
L(5, 0, 'N05c: 둘째 항목')
L(30, 0, 'N05d: 3 부터 다시 시작')
L(30, 1, 'N05e: 그 아래')
L(3, 0, 'N05f: 처음 numId 3 으로 돌아옴')
CASE('N21', '서로 다른 목록 끼워 넣기 (numId 27 · 28)', '목록 A(numId 27)는 N01·N35 와 같은 정의(abstractNum 1)를 쓰고, 목록 B(numId 28)는 따로인 정의다. 둘이 번갈아 나온다.')
for cid, n, lv, t in [('a', 27, 0, 'A 첫째'), ('b', 28, 0, 'B 첫째'), ('c', 28, 1, 'B 아래'),
                      ('d', 27, 0, 'A 둘째'), ('e', 27, 1, 'A 아래'), ('f', 28, 0, 'B 둘째'),
                      ('g', 28, 2, 'B 수준 2'), ('h', 27, 2, 'A 수준 2'), ('i', 27, 0, 'A 셋째')]:
    L(n, lv, 'N21%s: %s' % (cid, t))

# 4장
H(1, '검사 절차')
H(2, '수입 검사')
CASE('N06', 'lvlRestart=0 (numId 6)', '수준 2 는 상위 수준이 바뀌어도 다시 시작하지 않는다.')
for cid, lv, t in [('a', 0, '하나'), ('b', 1, '하나의 하나'), ('c', 2, '세부 1'), ('d', 2, '세부 2'),
                   ('e', 1, '하나의 둘'), ('f', 2, '세부 — 다시 시작하지 않음'), ('g', 0, '둘'),
                   ('h', 1, '둘의 하나'), ('i', 2, '세부 — 계속')]:
    L(6, lv, 'N06%s: %s' % (cid, t))
CASE('N07', 'isLgl 법률식 번호 (numId 7) 와 비교용 (numId 8)',
     '수준 0 은 로마 숫자다. isLgl 이 있으면 하위 수준에서 상위 번호를 아라비아 숫자로 쓴다.')
for cid, lv, t in [('a', 0, '로마 숫자 수준'), ('b', 1, 'isLgl 수준 1'), ('c', 2, 'isLgl 수준 2'),
                   ('d', 0, '둘째 로마'), ('e', 1, 'isLgl 수준 1')]:
    L(7, lv, 'N07%s: %s' % (cid, t))
for cid, lv, t in [('f', 0, '비교 — 로마'), ('g', 1, '비교 — isLgl 없음'), ('h', 2, '비교 — isLgl 없음 수준 2')]:
    L(8, lv, 'N07%s: %s' % (cid, t))
H(2, '공정 검사')
CASE('N08', '섞인 형식 (numId 9)', '로마 숫자 + 대문자 + 괄호 소문자 로마.')
for cid, lv, t in [('a', 0, '로마'), ('b', 1, '대문자 붙은 꼴'), ('c', 2, '괄호 로마'), ('d', 2, '괄호 로마 둘'),
                   ('e', 1, '대문자 둘째'), ('f', 0, '로마 둘째'), ('g', 1, '대문자 다시')]:
    L(9, lv, 'N08%s: %s' % (cid, t))
CASE('N09', '상위 수준 없이 시작 (numId 17)', '목록의 첫 항목이 수준 2 다. 쓰인 적 없는 상위 번호를 Word 가 무엇으로 찍는지 본다.')
for cid, lv, t in [('a', 2, '처음부터 수준 2'), ('b', 2, '수준 2 둘째'), ('c', 1, '그 뒤 수준 1'),
                   ('d', 2, '다시 수준 2'), ('e', 0, '이제야 수준 0'), ('f', 2, '수준 1 없이 수준 2')]:
    L(17, lv, 'N09%s: %s' % (cid, t))

# 5장
H(1, '부적합 관리')
CASE('N10', '번호를 뗀 제목 (numId 0)', '아래 제목 하나는 numId 0 으로 번호를 뗐다. 다음 장 번호가 밀리지 않아야 한다.')
H(2, '번호 없는 절 (numId 0)', numoff=True)
T('이 절 제목에는 번호가 없어야 한다.')
CASE('N12', '표 안과 밖에 걸친 목록 (numId 18)', '수준 0 항목은 표 칸 안에, 하위 항목은 표 밖에 있다. 같은 목록이므로 번호가 이어진다.')
L(18, 0, 'N12a: 표 앞 항목')
cell1 = P('N12b: 표 칸 안의 수준 0', style='ListParagraph', num=(18, 0))
cell2 = P('N12c: 표 칸 안의 수준 1', style='ListParagraph', num=(18, 1))
B.append('<w:tbl><w:tblPr><w:tblStyle w:val="TableGrid"/><w:tblW w:w="9026" w:type="dxa"/></w:tblPr>'
         '<w:tblGrid><w:gridCol w:w="2600"/><w:gridCol w:w="6426"/></w:tblGrid>'
         '<w:tr><w:tc><w:tcPr><w:tcW w:w="2600" w:type="dxa"/></w:tcPr>%s</w:tc>'
         '<w:tc><w:tcPr><w:tcW w:w="6426" w:type="dxa"/></w:tcPr>%s%s</w:tc></w:tr>'
         '<w:tr><w:tc><w:tcPr><w:tcW w:w="2600" w:type="dxa"/></w:tcPr>%s</w:tc>'
         '<w:tc><w:tcPr><w:tcW w:w="6426" w:type="dxa"/></w:tcPr>%s</w:tc></w:tr></w:tbl>'
         % (P('구분'), cell1, cell2, P('비고'),
            P('N12d: 표 칸 안의 수준 2', style='ListParagraph', num=(18, 2))))
L(18, 1, 'N12e: 표 뒤 수준 1')
L(18, 0, 'N12f: 표 뒤 수준 0')
CASE('N13', '글상자 안의 번호 (numId 25)', '수준 0 항목이 글상자 안에 있고, 하위 항목은 본문에 있다.')
L(25, 0, 'N13a: 본문 수준 0')
box = ('<w:r><w:pict><v:shape id="tb1" type="#_x0000_t202" style="width:360pt;height:70pt">'
       '<v:textbox><w:txbxContent>%s%s</w:txbxContent></v:textbox></v:shape></w:pict></w:r>'
       % (P('N13b: 글상자 안 수준 0', style='ListParagraph', num=(25, 0)),
          P('N13c: 글상자 안 수준 1', style='ListParagraph', num=(25, 1))))
B.append(P(run('글상자 닻 문단 ') + box, raw=True))
L(25, 1, 'N13d: 본문으로 돌아온 수준 1')
L(25, 0, 'N13e: 본문 수준 0')
CASE('N14', '숨긴 번호 문단과 변경 추적 (numId 26)',
     '숨김 문단, 삭제로 표시된 문단, 삽입으로 표시된 문단, 빈 번호 문단, 탭만 든 번호 문단이 섞인다.')
L(26, 0, 'N14a: 보이는 첫 항목')
L(26, 0, 'N14b: 숨긴 항목', hidden=True)
L(26, 0, 'N14c: 숨긴 항목 다음')
L(26, 0, 'N14d: 삭제로 표시된 항목', dele=True)
L(26, 0, 'N14e: 삭제 항목 다음')
L(26, 0, 'N14f: 삽입으로 표시된 항목', ins=True)
L(26, 0, 'N14g: 삽입 항목 다음')
L(26, 0, '')
L(26, 0, 'N14h: 빈 번호 문단 다음')
L(26, 0, '\t')
L(26, 0, 'N14i: 탭만 든 번호 문단 다음')
L(26, 1, 'N14j: 수준 1')

# 6장 — 6.x.x 집중
H(1, '측정 장비 관리')
T('이 장은 "6.x.x" 꼴 번호가 나오는 여러 경로를 모은다. 장·절 제목은 제목 스타일에 걸린 번호다.')
H(2, '교정 계획', book='_RefH61')
H(3, '교정 주기', book='_RefH611')
T('교정 주기는 장비 등급에 따라 다르다. 아래 케이스들은 이 절(6.1.1) 안에 있다.')
CASE('N28a', '제목 번호 정의를 본문 numId 가 공유 (numId 19 → abstractNum 0, 덮어쓰기 없음)',
     '본문 문단이 제목과 같은 번호 정의의 수준 2·3 을 다른 numId 로 쓴다. Word 가 제목 번호(6.1.x)에 잇는지 본다.')
L(19, 2, 'N28a: 같은 정의 수준 2 (제목 6.1.1 다음)')
L(19, 3, 'N28b: 같은 정의 수준 3')
L(19, 3, 'N28c: 같은 정의 수준 3 둘째')
L(19, 2, 'N28d: 같은 정의 수준 2 둘째')
CASE('N28e', '같은 정의, 수준 2 시작 번호 덮어쓰기 (numId 20)', '수준 2 를 1 부터 다시 시작하게 덮어썼다.')
L(20, 2, 'N28e: 덮어쓴 수준 2')
L(20, 3, 'N28f: 그 아래 수준 3')
L(20, 2, 'N28g: 덮어쓴 수준 2 둘째')
CASE('N28h', '따로인 정의의 수준 2 만 사용 (numId 21)',
     '정의는 %1.%2.%3. 꼴이지만 수준 0·1 항목이 한 번도 없다. Word 는 상위 자리를 무엇으로 찍는가.')
L(21, 2, 'N28h: 수준 2 만')
L(21, 2, 'N28i: 수준 2 만 둘째')
L(21, 2, 'N28j: 수준 2 만 셋째')
H(3, '교정 기관')
T('교정 기관은 국가 인정 기관으로 한다.')
CASE('N03', '스타일 번호에 수준 없음 (스타일 Num3B, numId 23)',
     '스타일의 numPr 에 ilvl 이 없다. 번호 정의의 수준 2 가 pStyle=Num3B 로 이 스타일에 걸려 있다.')
L(23, 0, 'N03a: 같은 목록 수준 0 (직접)')
L(23, 1, 'N03b: 같은 목록 수준 1 (직접)')
B.append(P('N03c: 스타일로만 번호가 걸린 문단', style='Num3B'))
B.append(P('N03d: 스타일로만 번호가 걸린 문단 둘째', style='Num3B'))
H(2, '장비 이력')
H(3, '이력 카드')
CASE('N25', 'basedOn 으로 물려받은 번호 (스타일 NumBody2 ← NumBody1, numId 24)',
     'NumBody1 에 번호가 걸려 있고 NumBody2 는 그것을 물려받는다.')
B.append(P('N25a: NumBody1 문단', style='NumBody1'))
B.append(P('N25b: NumBody2 문단 (물려받음)', style='NumBody2'))
B.append(P('N25c: NumBody1 문단', style='NumBody1'))
CASE('N26', '목록 스타일 연결 numStyleLink (numId 14 → ListStyle1)', '번호 정의가 목록 스타일을 거쳐 다른 정의를 가리킨다.')
L(14, 0, 'N26a: 목록 스타일 수준 0')
L(14, 1, 'N26b: 목록 스타일 수준 1')
L(14, 0, 'N26c: 목록 스타일 수준 0 둘째')
CASE('N29', '필드 번호 — 장 번호가 붙은 캡션과 상호 참조', '캡션 번호는 STYLEREF·SEQ 필드의 저장 값이다.')
B.append(P(run('표 ') + fld('STYLEREF 1 \\s', '6') + run('-') + fld('SEQ 표 \\* ARABIC \\s 1', '1')
           + run(' N29a: 장비 목록'), style='Caption', raw=True))
B.append(P(run('그림 ') + fld('STYLEREF 1 \\s', '6') + run('-') + fld('SEQ 그림 \\* ARABIC \\s 1', '2')
           + run(' N29b: 교정 흐름'), style='Caption', raw=True))
B.append(P(run('N29c: 교정 주기는 ') + fld('REF _RefH611 \\r \\h', '6.1.1') + run('항을 따르고, 계획은 ')
           + fld('REF _RefH61 \\r \\h', '6.1') + run('절을 본다.'), raw=True))
B.append(P(run('N29d: ') + fld('LISTNUM NumberDefault \\l 1', '1)') + run(' 첫째 LISTNUM, ')
           + fld('LISTNUM NumberDefault \\l 1', '2)') + run(' 둘째 LISTNUM'), raw=True))
CASE('N30', '손으로 친 번호', '아래 번호는 자동 번호가 아니라 글자다. 그대로 나가야 한다.')
T('6.2.1.1 N30a: 손으로 친 네 마디 번호')
T('6.2.1.2 N30b: 손으로 친 번호 둘째')
T('(6) N30c: 괄호 숫자 손번호')

# 구역 나눔 (연속)
B.append(P('구역이 여기서 나뉜다 (연속 구역).', sect=SECT_MID))

# 7장
H(1, '기록 관리')
CASE('N27', '한국어 장·절·조 스타일 번호 (numId 11)', '스타일 ChapterKo·SectionKo·ArticleKo 에 제%1장·제%2절·제%3조 가 걸려 있다.')
for cid, st, t in [('a', 'ChapterKo', '총칙'), ('b', 'SectionKo', '목적'), ('c', 'ArticleKo', '적용'),
                   ('d', 'ArticleKo', '정의'), ('e', 'SectionKo', '범위'), ('f', 'ArticleKo', '대상'),
                   ('g', 'ChapterKo', '기록'), ('h', 'ArticleKo', '절 없이 조'), ('i', 'SectionKo', '보존')]:
    B.append(P('N27%s: %s' % (cid, t), style=st))
CASE('N32', '기호 글머리표 (numId 22)', 'Wingdings·Symbol 개인 영역 글자, 대시, 참고표.')
for cid, lv in [('a', 0), ('b', 1), ('c', 2), ('d', 3), ('e', 0)]:
    L(22, lv, 'N32%s: 글머리표 수준 %d' % (cid, lv))

# 8장
H(1, '부록')
CASE('N34', '수준 0 이 "번호 없음" (numId 13)', '수준 0 형식이 none 이고, 수준 1 은 %1.%2., 수준 2 는 %2.%3 이다.')
for cid, lv, t in [('a', 0, '번호 없는 수준 0'), ('b', 1, '수준 1'), ('c', 2, '수준 2'), ('d', 1, '수준 1 둘째'),
                   ('e', 0, '번호 없는 수준 0 둘째'), ('f', 1, '다시 수준 1')]:
    L(13, lv, 'N34%s: %s' % (cid, t))
CASE('N20', '구역을 넘어 잇는 목록 (numId 29 → abstractNum 1)', '다음 쪽 구역 나눔 앞뒤에 같은 목록 항목이 있다. N01·N35 와도 같은 정의다.')
L(29, 0, 'N20a: 구역 나눔 앞')
L(29, 1, 'N20b: 구역 나눔 앞 수준 1')
B.append(P('다음 쪽에서 새 구역이 시작된다.', sect=SECT_NEXT))
L(29, 1, 'N20c: 구역 나눔 뒤 수준 1')
L(29, 0, 'N20d: 구역 나눔 뒤 수준 0')
CASE('N36', '제목 바로 뒤와 표 뒤에서 잇기 (numId 2)', 'N01 목록이 문서 끝에서 다시 나온다.')
L(2, 0, 'N36a: 문서 끝의 N01 목록')
L(2, 1, 'N36b: 그 아래')
H(2, '끝 절')
L(2, 2, 'N36c: 절 제목 뒤 수준 2')
T('문서 끝.')

SECT_END = ('<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1440" w:right="1440"'
            ' w:bottom="1440" w:left="1440" w:header="708" w:footer="708" w:gutter="0"/></w:sectPr>')
DOC = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
       '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
       ' xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'
       ' xmlns:v="urn:schemas-microsoft-com:vml" xmlns:o="urn:schemas-microsoft-com:office:office">'
       '<w:body>%s%s</w:body></w:document>' % (''.join(B), SECT_END))


# ── 스타일 ───────────────────────────────────────────────────────────
def pstyle(sid, name, based='Normal', ppr='', rpr='', extra=''):
    return ('<w:style w:type="paragraph" w:styleId="%s"><w:name w:val="%s"/><w:basedOn w:val="%s"/>'
            '%s<w:qFormat/><w:pPr>%s</w:pPr><w:rPr>%s</w:rPr></w:style>' % (sid, name, based, extra, ppr, rpr))


def numpr(n, i=None):
    return '<w:numPr>%s<w:numId w:val="%d"/></w:numPr>' % ('' if i is None else '<w:ilvl w:val="%d"/>' % i, n)


FONTS = '<w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:eastAsia="맑은 고딕" w:cs="Calibri"/>'
ST = ('<w:docDefaults><w:rPrDefault><w:rPr>%s<w:sz w:val="21"/><w:szCs w:val="21"/>'
      '<w:lang w:val="en-US" w:eastAsia="ko-KR"/></w:rPr></w:rPrDefault><w:pPrDefault><w:pPr>'
      '<w:spacing w:after="100" w:line="264" w:lineRule="auto"/></w:pPr></w:pPrDefault></w:docDefaults>' % FONTS)
ST += '<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/></w:style>'
ST += pstyle('Title', 'Title', ppr='<w:spacing w:after="240"/>', rpr='<w:b/><w:sz w:val="40"/>')
sizes = {1: 30, 2: 26, 3: 23, 4: 21}
for k in range(1, 5):
    ST += pstyle('Heading%d' % k, 'heading %d' % k,
                 ppr='<w:keepNext/>%s<w:spacing w:before="%d" w:after="100"/><w:outlineLvl w:val="%d"/>'
                     % (numpr(1, k - 1), 360 - 60 * k, k - 1),
                 rpr='<w:b/><w:sz w:val="%d"/>' % sizes[k])
ST += pstyle('TOCHeading', 'TOC Heading', ppr='<w:spacing w:before="240"/>', rpr='<w:b/><w:sz w:val="26"/>')
for k in range(1, 4):
    ST += pstyle('TOC%d' % k, 'toc %d' % k,
                 ppr='<w:tabs><w:tab w:val="right" w:leader="dot" w:pos="9016"/></w:tabs>'
                     '<w:spacing w:after="40"/><w:ind w:left="%d"/>' % (220 * (k - 1)))
ST += pstyle('Caption', 'caption', ppr='<w:spacing w:before="120" w:after="80"/>', rpr='<w:b/><w:sz w:val="19"/>')
ST += pstyle('ListParagraph', 'List Paragraph', ppr='<w:ind w:left="720"/><w:contextualSpacing/>')
ST += pstyle('ChapterKo', '장 제목', ppr=numpr(11, 0) + '<w:spacing w:before="240"/>', rpr='<w:b/><w:sz w:val="26"/>')
ST += pstyle('SectionKo', '절 제목', ppr=numpr(11, 1), rpr='<w:b/><w:sz w:val="23"/>')
ST += pstyle('ArticleKo', '조 제목', ppr=numpr(11, 2), rpr='<w:b/>')
ST += pstyle('Num3B', '번호 3B', ppr=numpr(23) + '<w:ind w:left="1701" w:hanging="567"/>')
ST += pstyle('NumBody1', '번호 본문 1', ppr=numpr(24, 0) + '<w:ind w:left="567" w:hanging="567"/>')
ST += pstyle('NumBody2', '번호 본문 2', based='NumBody1')
ST += ('<w:style w:type="numbering" w:styleId="ListStyle1"><w:name w:val="목록 스타일 1"/>'
       '<w:pPr>%s</w:pPr></w:style>' % numpr(15))
ST += ('<w:style w:type="table" w:default="1" w:styleId="TableNormal"><w:name w:val="Normal Table"/>'
       '<w:tblPr><w:tblInd w:w="0" w:type="dxa"/><w:tblCellMar><w:top w:w="0" w:type="dxa"/>'
       '<w:left w:w="108" w:type="dxa"/><w:bottom w:w="0" w:type="dxa"/><w:right w:w="108" w:type="dxa"/>'
       '</w:tblCellMar></w:tblPr></w:style>'
       '<w:style w:type="table" w:styleId="TableGrid"><w:name w:val="Table Grid"/><w:basedOn w:val="TableNormal"/>'
       '<w:pPr><w:spacing w:after="0"/></w:pPr><w:tblPr><w:tblBorders>'
       + ''.join('<w:%s w:val="single" w:sz="4" w:space="0" w:color="auto"/>' % e
                 for e in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'))
       + '</w:tblBorders></w:tblPr></w:style>')
STYLES = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
          '<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">%s</w:styles>' % ST)

SETTINGS = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<w:settings xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
            '<w:defaultTabStop w:val="800"/><w:compat><w:compatSetting w:name="compatibilityMode"'
            ' w:uri="http://schemas.microsoft.com/office/word" w:val="15"/></w:compat></w:settings>')
CT = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
      '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
      '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
      '<Default Extension="xml" ContentType="application/xml"/>'
      '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
      '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>'
      '<Override PartName="/word/numbering.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.numbering+xml"/>'
      '<Override PartName="/word/settings.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.settings+xml"/>'
      '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
      '<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>'
      '</Types>')
RELS = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
        '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>'
        '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>'
        '</Relationships>')
DOC_RELS = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
            '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/numbering" Target="numbering.xml"/>'
            '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/settings" Target="settings.xml"/>'
            '</Relationships>')
CORE = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties"'
        ' xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/"'
        ' xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"><dc:title>자동 번호 시험 문서</dc:title>'
        '<dc:creator>word2md test</dc:creator><dcterms:created xsi:type="dcterms:W3CDTF">2026-12-15T00:00:00Z'
        '</dcterms:created></cp:coreProperties>')
APP = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
       '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties">'
       '<Application>word2md test generator</Application></Properties>')

with zipfile.ZipFile(sys.argv[1], 'w', zipfile.ZIP_DEFLATED) as z:
    for name, data in [('[Content_Types].xml', CT), ('_rels/.rels', RELS), ('word/document.xml', DOC),
                       ('word/_rels/document.xml.rels', DOC_RELS), ('word/styles.xml', STYLES),
                       ('word/numbering.xml', numbering_xml()), ('word/settings.xml', SETTINGS),
                       ('docProps/core.xml', CORE), ('docProps/app.xml', APP)]:
        z.writestr(name, data)
print('ok paragraphs', DOC.count('<w:p>') + DOC.count('<w:p '))
