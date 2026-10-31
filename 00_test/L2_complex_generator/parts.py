"""L2 패키지 부품. 스타일 ID는 숫자로만 두어 이름이 답을 누설하지 않게 한다.
함정 유지: Normal(styleId "a")은 참조만 되고 정의가 없다."""

NS = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"')
DECL = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'


def _heading(sid, name, level, size):
    return (f'<w:style w:type="paragraph" w:styleId="{sid}"><w:name w:val="{name}"/>'
            '<w:basedOn w:val="a"/><w:next w:val="a"/><w:qFormat/>'
            f'<w:pPr><w:keepNext/><w:spacing w:before="240" w:after="120"/><w:outlineLvl w:val="{level}"/></w:pPr>'
            f'<w:rPr><w:b/><w:sz w:val="{size}"/></w:rPr></w:style>')


_BORDERS_ON = "".join(f'<w:{s} w:val="single" w:sz="4" w:space="0" w:color="auto"/>'
                      for s in ("top", "left", "bottom", "right", "insideH", "insideV"))
_BORDERS_NIL = "".join(f'<w:{s} w:val="nil"/>' for s in ("top", "left", "bottom", "right", "insideH", "insideV"))

STYLES = DECL + f'''<w:styles {NS}>
<w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="맑은 고딕" w:eastAsia="맑은 고딕" w:hAnsi="맑은 고딕"/><w:sz w:val="20"/><w:lang w:val="en-US" w:eastAsia="ko-KR"/></w:rPr></w:rPrDefault>
<w:pPrDefault><w:pPr><w:spacing w:after="120" w:line="276" w:lineRule="auto"/></w:pPr></w:pPrDefault></w:docDefaults>
{_heading("10", "heading 1", 0, 36)}
{_heading("11", "heading 2", 1, 28)}
{_heading("12", "heading 3", 2, 24)}
{_heading("13", "heading 4", 3, 22)}
<w:style w:type="paragraph" w:styleId="40"><w:name w:val="caption"/><w:basedOn w:val="a"/><w:next w:val="a"/><w:qFormat/><w:pPr><w:jc w:val="center"/></w:pPr><w:rPr><w:sz w:val="18"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="50"><w:name w:val="List Paragraph"/><w:basedOn w:val="a"/><w:pPr><w:ind w:left="800"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="60"><w:name w:val="footnote text"/><w:basedOn w:val="a"/><w:pPr><w:spacing w:after="0"/></w:pPr><w:rPr><w:sz w:val="16"/></w:rPr></w:style>
<w:style w:type="character" w:styleId="61"><w:name w:val="footnote reference"/><w:rPr><w:vertAlign w:val="superscript"/></w:rPr></w:style>
<w:style w:type="character" w:styleId="62"><w:name w:val="Hyperlink"/><w:rPr><w:color w:val="0563C1"/><w:u w:val="single"/></w:rPr></w:style>
<w:style w:type="table" w:default="1" w:styleId="70"><w:name w:val="Normal Table"/><w:tblPr><w:tblCellMar><w:left w:w="108" w:type="dxa"/><w:right w:w="108" w:type="dxa"/></w:tblCellMar></w:tblPr></w:style>
<w:style w:type="table" w:styleId="71"><w:name w:val="Table Grid"/><w:basedOn w:val="70"/><w:tblPr><w:tblBorders>{_BORDERS_ON}</w:tblBorders></w:tblPr></w:style>
<w:style w:type="table" w:customStyle="1" w:styleId="72"><w:name w:val="배치 표"/><w:basedOn w:val="70"/><w:tblPr><w:tblBorders>{_BORDERS_NIL}</w:tblBorders></w:tblPr></w:style>
</w:styles>'''


def _lvl(ilvl, fmt, text, indent):
    return (f'<w:lvl w:ilvl="{ilvl}"><w:start w:val="1"/><w:numFmt w:val="{fmt}"/><w:lvlText w:val="{text}"/>'
            f'<w:lvlJc w:val="left"/><w:pPr><w:ind w:left="{indent}" w:hanging="400"/></w:pPr></w:lvl>')


# abstract 0: 3단 글머리표, abstract 1: 번호 + 하위 글머리표
NUMBERING = DECL + f'''<w:numbering {NS}>
<w:abstractNum w:abstractNumId="0">{_lvl(0, "bullet", "•", 800)}{_lvl(1, "bullet", "–", 1200)}{_lvl(2, "bullet", "▪", 1600)}</w:abstractNum>
<w:abstractNum w:abstractNumId="1">{_lvl(0, "decimal", "%1.", 800)}{_lvl(1, "bullet", "–", 1200)}</w:abstractNum>
<w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num>
<w:num w:numId="2"><w:abstractNumId w:val="1"/></w:num>
<w:num w:numId="3"><w:abstractNumId w:val="0"/></w:num>
<w:num w:numId="4"><w:abstractNumId w:val="0"/></w:num>
</w:numbering>'''

SETTINGS = DECL + f'''<w:settings {NS}><w:defaultTabStop w:val="800"/>
<w:footnotePr><w:footnote w:id="-1"/><w:footnote w:id="0"/></w:footnotePr>
<w:compat><w:compatSetting w:name="compatibilityMode" w:uri="http://schemas.microsoft.com/office/word" w:val="15"/></w:compat></w:settings>'''


def _fn(n, text):
    return (f'<w:footnote w:id="{n}"><w:p><w:pPr><w:pStyle w:val="60"/></w:pPr>'
            '<w:r><w:rPr><w:rStyle w:val="61"/></w:rPr><w:footnoteRef/></w:r>'
            f'<w:r><w:t xml:space="preserve"> {text}</w:t></w:r></w:p></w:footnote>')


FOOTNOTES = DECL + f'''<w:footnotes {NS}>
<w:footnote w:type="separator" w:id="-1"><w:p><w:r><w:separator/></w:r></w:p></w:footnote>
<w:footnote w:type="continuationSeparator" w:id="0"><w:p><w:r><w:continuationSeparator/></w:r></w:p></w:footnote>
{_fn(1, "사내 표준 PS-1102는 공압 기기의 공통 시험 방법을 규정한다.")}
{_fn(2, "상온은 20 ± 5 ℃를 말한다.")}
</w:footnotes>'''

HEADER = DECL + f'<w:hdr {NS}><w:p><w:pPr><w:jc w:val="right"/></w:pPr><w:r><w:t xml:space="preserve">공압 실린더 사양 규격서 | 사내 기밀</w:t></w:r></w:p></w:hdr>'

FOOTER = DECL + f'''<w:ftr {NS}><w:p><w:pPr><w:jc w:val="center"/></w:pPr>
<w:r><w:fldChar w:fldCharType="begin"/></w:r><w:r><w:instrText xml:space="preserve"> PAGE </w:instrText></w:r><w:r><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:t>1</w:t></w:r><w:r><w:fldChar w:fldCharType="end"/></w:r></w:p></w:ftr>'''

_WT = "application/vnd.openxmlformats-officedocument.wordprocessingml"
CONTENT_TYPES = DECL + f'''<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Default Extension="png" ContentType="image/png"/>
<Default Extension="jpg" ContentType="image/jpeg"/>
<Override PartName="/word/document.xml" ContentType="{_WT}.document.main+xml"/>
<Override PartName="/word/styles.xml" ContentType="{_WT}.styles+xml"/>
<Override PartName="/word/numbering.xml" ContentType="{_WT}.numbering+xml"/>
<Override PartName="/word/settings.xml" ContentType="{_WT}.settings+xml"/>
<Override PartName="/word/footnotes.xml" ContentType="{_WT}.footnotes+xml"/>
<Override PartName="/word/header1.xml" ContentType="{_WT}.header+xml"/>
<Override PartName="/word/footer1.xml" ContentType="{_WT}.footer+xml"/>
<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>
</Types>'''

ROOT_RELS = DECL + '''<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>
</Relationships>'''

CORE = DECL + '''<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
<dc:title>공압 실린더 사양 규격서</dc:title><dc:creator>구동기기팀</dc:creator>
<dcterms:created xsi:type="dcterms:W3CDTF">2026-10-20T00:00:00Z</dcterms:created></cp:coreProperties>'''

_RT = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"


def doc_rels(images):
    rows = [f'<Relationship Id="rStyles" Type="{_RT}/styles" Target="styles.xml"/>',
            f'<Relationship Id="rNum" Type="{_RT}/numbering" Target="numbering.xml"/>',
            f'<Relationship Id="rSet" Type="{_RT}/settings" Target="settings.xml"/>',
            f'<Relationship Id="rFn" Type="{_RT}/footnotes" Target="footnotes.xml"/>',
            f'<Relationship Id="rHdr" Type="{_RT}/header" Target="header1.xml"/>',
            f'<Relationship Id="rFtr" Type="{_RT}/footer" Target="footer1.xml"/>',
            f'<Relationship Id="rLink" Type="{_RT}/hyperlink" Target="https://maint.example.co.kr/PN-CY-0207" TargetMode="External"/>']
    rows += [f'<Relationship Id="{rid}" Type="{_RT}/image" Target="media/{name}"/>' for rid, name in images]
    return DECL + '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' + \
        "".join(rows) + "</Relationships>"
