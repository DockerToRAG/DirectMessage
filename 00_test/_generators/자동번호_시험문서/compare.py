# -*- coding: utf-8 -*-
"""꼬리표(N00a:)로 LibreOffice 번호와 변환기 번호를 맞대어 대조표를 만든다."""
import re, sys
lo_path, md_path, out_path = sys.argv[1:4]
TAG = re.compile(r'(N\d\d[a-z]?):')
TITLE = {
 'N01': '기본 다수준', 'N16': '시작 번호 5', 'N17': '형식 아홉 가지', 'N33': '번호 뒤 간격',
 'N35': '아홉 수준', 'N04': '같은 정의·다른 numId', 'N05': '시작 번호 덮어쓰기', 'N21': '목록 끼워 넣기',
 'N06': 'lvlRestart=0', 'N07': 'isLgl', 'N08': '섞인 형식', 'N09': '상위 수준 없이 시작',
 'N12': '표 안팎', 'N13': '글상자', 'N14': '숨김·변경 추적·빈 문단', 'N28': '제목 정의 공유(6.x.x)',
 'N03': '스타일 번호 수준 없음', 'N25': 'basedOn 상속', 'N26': 'numStyleLink', 'N29': '필드 번호',
 'N30': '손번호', 'N27': '제N장·절·조', 'N32': '기호 글머리표', 'N34': '수준 0 번호 없음',
 'N20': '구역 넘어 잇기', 'N36': '문서 끝 잇기'}

def grab(text, md):
    got = {}
    for line in text.splitlines():
        parts = re.split(r'<br>|\|', line) if md else [line]
        for part in parts:
            m = TAG.search(part)
            if not m:
                continue
            pre = part[:m.start()]
            if md:
                pre = re.sub(r'^\s*(#+|[-*]|\d+\.(?=\s))?\s*', lambda k: k.group(0) if re.match(r'^\s*\d+\.\s', k.group(0)) else '', pre)
                pre = re.sub(r'^\s*[-*#]+\s+', '', pre)
                pre = pre.strip().strip('*').strip()
            if not md:
                pre = re.split(r'\s{2,}', pre.strip())[-1]
            got.setdefault(m.group(1), pre.strip() or '(없음)')
    return got

lo = grab(open(lo_path, encoding='utf-8').read(), False)
md = grab(open(md_path, encoding='utf-8').read(), True)
order = []
for line in open(md_path, encoding='utf-8').read().splitlines() + open(lo_path, encoding='utf-8').read().splitlines():
    for m in TAG.finditer(line):
        if m.group(1) not in order:
            order.append(m.group(1))
rows, diff = [], 0
for k in order:
    a, b = lo.get(k, '(빠짐)'), md.get(k, '(빠짐)')
    same = '같음' if a == b else '**다름**'
    diff += a != b
    rows.append('| %s | %s | `%s` | `%s` | %s | |' % (k, TITLE.get(k[:3], ''), a, b, same))
head = ['# 자동 번호 대조표', '',
        'LibreOffice 는 참고일 뿐 정답이 아니다. 정답은 Word 화면이다 — 마지막 칸에 Word 에 보이는 번호를 적는다.',
        'LibreOffice 는 필드(STYLEREF 등)를 다시 계산하므로 N29 의 LibreOffice 값은 무시한다.', '',
        '꼬리표 %d 개 · LibreOffice 와 변환기가 다른 것 %d 개' % (len(order), diff), '',
        '| 꼬리표 | 케이스 | LibreOffice | 변환기 | 비교 | Word |', '|---|---|---|---|---|---|']
open(out_path, 'w', encoding='utf-8').write('\n'.join(head + rows) + '\n')
print(len(order), 'tags', diff, 'differ')
