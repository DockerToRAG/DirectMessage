# 09. 증거 전수 목록 — OOXML 원소 인벤토리

다섯 문서(`L1_naive_spec` · `L1_spec02` · `L2_complex_spec` · `L2_math_spec` ·
`sample`)의 주요 파트를 전수 조사한 결과다. 리더를 다시 쓸 때 **"무엇을 읽어야
하는가"의 체크리스트**로 쓴다.

조사 파트: `document.xml` · `styles.xml` · `numbering.xml` · `header1~3.xml` ·
`footer1.xml` · `footnotes.xml` · `docProps/{core,app,custom}.xml`

## 요약

| | |
|---|---|
| 등장 원소 | **236종** |
| 옛 리더 계열이 읽던 것 | 94종 |
| **읽지 않던 것** | **142종** |

`읽나` 열은 옛 구현(`reader.py`·`styles.py`·`numbering.py`·`omml.py`·`meta.py`·
`media.py`)의 문자열 리터럴에 그 이름이 등장하는지로 판정했다. **느슨한 추정이다**
— 이름이 있어도 실제로는 일부 경로에서만 쓰는 경우가 있으므로, `O` 를 "완전히
읽는다"로 믿지 말 것.

## 층별 손실 (`document.xml` 기준 실측)

| 층 | 등장 | 버린 비율 | 대표 |
|---|---:|---:|---|
| 기하 Geometric | 1,549회 | **89%** | `tcW` 386 · `sz` 295 · `spacing` 196 · `vAlign` 107 · `gridCol` 90 |
| 서식 Visual | 50회 | **100%** | `shd` 27 · `color` 21 |
| 구조 Structural | 30회 | **100%** | `sectPr` · `headerReference` · `sdt` · `footnoteReference` |

## 전수 목록

```
원소 236종, 리더 계열이 아는 이름 기준 미읽기 142종

원소                              등장  읽나     등장 파트
----------------------------------------------------------------------------
w:rPr                         1157  O      document.xml footer1.xml footn
w:rFonts                      1007  O      document.xml footer1.xml heade
w:r                            860  O      document.xml footer1.xml footn
w:pPr                          820  O      document.xml footer1.xml footn
w:t                            808  O      document.xml footer1.xml footn
w:p                            745  O      document.xml footer1.xml footn
m:r                            467  O      document.xml
m:t                            467  O      document.xml
w:tc                           386  O      document.xml
w:tcPr                         386  O      document.xml
w:tcW                          386  -      document.xml
w:lsdException                 376  -      styles.xml
w:ind                          370  O      document.xml numbering.xml sty
w:sz                           358  -      document.xml footer1.xml heade
w:lvl                          347  O      numbering.xml
w:start                        347  -      numbering.xml
w:numFmt                       347  O      numbering.xml
w:lvlText                      347  -      numbering.xml
w:lvlJc                        347  -      numbering.xml
w:spacing                      232  -      document.xml footer1.xml footn
w:szCs                         180  -      document.xml footer1.xml heade
m:e                            169  O      document.xml
w:jc                           166  O      document.xml footer1.xml heade
w:b                            151  O      document.xml numbering.xml sty
w:pStyle                       147  O      document.xml footer1.xml footn
w:right                        145  -      document.xml styles.xml
w:left                         143  O      document.xml styles.xml
w:bottom                       140  -      document.xml header1.xml style
w:top                          139  O      document.xml styles.xml
w:tr                           127  O      document.xml
w:vAlign                       107  -      document.xml
w:gridCol                       90  -      document.xml
w:tcMar                         88  -      document.xml
w:proofErr                      86  -      document.xml
w:style                         83  O      styles.xml
w:name                          83  O      styles.xml
w:basedOn                       70  O      styles.xml
m:sub                           63  O      document.xml
w:numPr                         57  O      document.xml styles.xml
w:ilvl                          55  O      document.xml styles.xml
w:numId                         55  O      document.xml styles.xml
m:oMath                         50  O      document.xml
w:num                           49  O      numbering.xml
w:abstractNumId                 49  O      numbering.xml
w:abstractNum                   47  O      numbering.xml
m:sup                           47  O      document.xml
w:color                         45  -      document.xml footer1.xml heade
m:sSub                          44  O      document.xml
m:rPr                           43  O      document.xml
w:tblPr                         42  -      document.xml styles.xml
w:multiLevelType                41  -      numbering.xml
w:hideMark                      40  -      document.xml
w:uiPriority                    36  -      styles.xml
m:oMathPara                     36  O      document.xml
w:nsid                          36  -      numbering.xml
w:tmpl                          36  -      numbering.xml
w:bCs                           34  -      document.xml styles.xml
w:tcBorders                     33  O      document.xml
w:next                          33  -      styles.xml
w:qFormat                       32  -      styles.xml
w:tbl                           31  O      document.xml
w:tblW                          31  -      document.xml
w:tblGrid                       31  -      document.xml
m:sty                           31  O      document.xml
w:rsid                          29  -      styles.xml
m:f                             28  O      document.xml
m:num                           28  O      document.xml
m:sSup                          28  O      document.xml
m:den                           28  O      document.xml
w:shd                           27  -      document.xml
w:trPr                          26  -      document.xml
w:widowControl                  25  -      document.xml styles.xml
w:wordWrap                      25  -      document.xml styles.xml
w:autoSpaceDE                   25  -      document.xml styles.xml
w:autoSpaceDN                   25  -      document.xml styles.xml
w:i                             24  O      document.xml header1.xml style
a:ext                           24  -      document.xml
w:unhideWhenUsed                24  -      styles.xml
w:kern                          24  -      document.xml styles.xml
w:drawing                       22  O      document.xml
wp:extent                       22  O      document.xml
wp:docPr                        22  -      document.xml
a:graphic                       22  -      document.xml
a:graphicData                   22  -      document.xml
a:xfrm                          22  -      document.xml
a:off                           22  O      document.xml
a:prstGeom                      22  -      document.xml
a:avLst                         22  -      document.xml
m:d                             22  O      document.xml
a:blip                          21  O      document.xml
a:stretch                       21  -      document.xml
a:fillRect                      21  -      document.xml
w:iCs                           20  -      document.xml styles.xml
wp:inline                       20  O      document.xml
w:tblStyle                      20  O      document.xml
w:tblBorders                    19  O      document.xml styles.xml
w:insideH                       19  -      document.xml styles.xml
w:insideV                       19  -      document.xml styles.xml
w:tblLayout                     19  -      document.xml
w:link                          18  -      styles.xml
w:outlineLvl                    18  O      document.xml styles.xml
m:chr                           16  O      document.xml
w:semiHidden                    15  -      styles.xml
w:tblLook                       15  -      document.xml
w:vMerge                        15  O      document.xml
w:tblHeader                     14  -      document.xml
w:fldChar                       12  -      footer1.xml
w:keepNext                      12  -      styles.xml
m:nor                           12  O      document.xml
w:tab                           12  O      document.xml styles.xml
w:trHeight                      12  -      document.xml
wp:effectExtent                 11  -      document.xml
wp:cNvGraphicFramePr            11  -      document.xml
m:func                          11  O      document.xml
m:fName                         11  O      document.xml
m:mr                            11  O      document.xml
m:ctrlPr                        11  O      document.xml
a:graphicFrameLocks             10  -      document.xml
w:gridSpan                      10  O      document.xml
m:nary                          10  O      document.xml
m:naryPr                        10  O      document.xml
a:picLocks                       9  -      document.xml
w:rStyle                         9  O      document.xml footnotes.xml
m:dPr                            9  O      document.xml
a:srcRect                        8  -      document.xml
w:footnote                       8  -      footnotes.xml
m:rad                            8  O      document.xml
m:deg                            8  O      document.xml
w:isLgl                          8  -      numbering.xml
w:sectPr                         7  -      document.xml
w:pgSz                           7  -      document.xml
w:pgMar                          7  -      document.xml
m:radPr                          7  O      document.xml
m:degHide                        7  O      document.xml
m:begChr                         7  O      document.xml
m:endChr                         7  O      document.xml
w:noWrap                         7  -      document.xml
w:headerReference                6  O      document.xml
w:footerReference                6  -      document.xml
w:vertAlign                      6  -      document.xml styles.xml
w:hdr                            6  -      header1.xml header2.xml header
w:document                       5  -      document.xml
w:body                           5  O      document.xml
w:br                             5  O      document.xml
w:styles                         5  -      styles.xml
w:docDefaults                    5  O      styles.xml
w:rPrDefault                     5  -      styles.xml
w:pPrDefault                     5  -      styles.xml
w:u                              5  -      styles.xml
w:lvlOverride                    5  -      numbering.xml
w:startOverride                  5  -      numbering.xml
w:tblCellMar                     5  -      document.xml styles.xml
m:sPre                           5  O      document.xml
m:m                              5  O      document.xml
m:mPr                            5  -      document.xml
m:mcs                            5  -      document.xml
m:mc                             5  -      document.xml
m:mcPr                           5  -      document.xml
m:count                          5  -      document.xml
m:mcJc                           5  -      document.xml
a:schemeClr                      5  -      document.xml
w:numbering                      4  -      numbering.xml
w:ftr                            4  -      footer1.xml
w:instrText                      4  -      footer1.xml
w:footnoteRef                    4  -      footnotes.xml
w:lang                           4  -      styles.xml
w:cols                           4  -      document.xml
m:sSubSup                        4  O      document.xml
m:limLoc                         4  -      document.xml
m:acc                            4  O      document.xml
m:accPr                          4  O      document.xml
w:tabs                           4  -      document.xml styles.xml
m:sSupPr                         4  -      document.xml
w:hyperlink                      3  O      document.xml
w:footnotes                      3  -      footnotes.xml
w:separator                      3  -      footnotes.xml
w:continuationSeparator          3  -      footnotes.xml
wp:posOffset                     3  -      document.xml
m:supHide                        3  -      document.xml
m:limLow                         3  O      document.xml
m:lim                            3  O      document.xml
m:pos                            3  O      document.xml
w:sdt                            3  -      document.xml
w:sdtPr                          3  -      document.xml
w:alias                          3  -      document.xml
w:tag                            3  -      document.xml
w:id                             3  O      document.xml
w:placeholder                    3  -      document.xml
w:docPart                        3  -      document.xml
w:dataBinding                    3  -      document.xml
w:text                           3  -      document.xml
w:sdtContent                     3  -      document.xml
w:noProof                        3  -      document.xml
w:autoRedefine                   3  -      styles.xml
w:docGrid                        2  -      document.xml
w:footnoteReference              2  -      document.xml
wp:anchor                        2  O      document.xml
wp:simplePos                     2  -      document.xml
wp:positionH                     2  -      document.xml
wp:positionV                     2  -      document.xml
w:type                           2  O      document.xml
m:eqArr                          2  O      document.xml
m:groupChr                       2  O      document.xml
m:groupChrPr                     2  O      document.xml
m:vertJc                         2  -      document.xml
a:ln                             2  O      document.xml
w:lastRenderedPageBreak          2  -      document.xml
a:noFill                         2  -      document.xml
a:extLst                         2  -      document.xml
w:snapToGrid                     2  -      styles.xml
w:pgNumType                      1  -      document.xml
w:pBdr                           1  -      header1.xml
w:titlePg                        1  -      document.xml
wp:align                         1  -      document.xml
wp:wrapSquare                    1  -      document.xml
m:borderBox                      1  O      document.xml
m:bar                            1  O      document.xml
m:barPr                          1  O      document.xml
wp:wrapNone                      1  -      document.xml
a:cxnSpLocks                     1  -      document.xml
a:solidFill                      1  -      document.xml
a:lnRef                          1  -      document.xml
a:fillRef                        1  -      document.xml
a:effectRef                      1  -      document.xml
a:fontRef                        1  -      document.xml
w:pict                           1  -      document.xml
a:miter                          1  -      document.xml
a:headEnd                        1  -      document.xml
a:tailEnd                        1  -      document.xml
a:effectLst                      1  -      document.xml
m:funcPr                         1  -      document.xml
m:fPr                            1  -      document.xml
w:latentStyles                   1  -      styles.xml
w:tblInd                         1  -      styles.xml
w:keepLines                      1  -      styles.xml
w:numIdMacAtCleanup              1  -      numbering.xml
```

## 재작성 때 특히 조심할 자리

측정으로 확인한 것만 적는다.

| 자리 | 사실 |
|---|---|
| `Normal` 스타일 | 참조만 되고 **정의가 없다.** 기존 엔진 3종이 구조 0점을 받은 원인이다. 상속 체인에서 정의 없음을 반드시 방어할 것 |
| `w:sdt` | `dataBinding/@w:xpath` 가 `docProps` 필드를 직접 가리킨다. `sample` 에서 제목·주제·회사 3건이 여기 있고, 옛 리더는 통째로 버렸다 |
| `docProps` 신뢰도 | 실문서에서 **결속(`w:sdt`) 있는 필드 3개는 전부 정확하고, 없는 6개는 전부 틀렸다.** `dcterms:created` 가 2020년, `cp:lastPrinted` 가 2017년, `TitlesOfParts` 가 원본 템플릿 제목이다 |
| `gridSpan` 과 격자 | 원시 셀 수가 들쭉해 보여도 점유를 계산하면 균일한 경우가 있다 (`L2_complex` 표2 는 `[2,4,2,4,4,3]` → 전 행 4) |
| 전폭 `gridSpan` | 형제 열이 없으므로 복제의 근거가 없다. 부분 스팬 복제는 정답지 세 개가 그대로 요구한다 |
| 수식 안의 한글 | `m:nor` 표시가 없는 문서가 있다. LaTeX 수식 모드는 한글 글리프가 없으므로 `\text{}` 가 **문법상** 필요하다 |
| 캡션 스타일 | `sample` 의 그림 캡션에 `heading 3` 이 붙어 있다. 스타일을 그대로 믿으면 캡션이 문서의 `#` 가 된다 |
| 정답지의 `:---:` | `L1_naive_spec.golden.md` 가 열 정렬 표기 8개를 **요구한다.** 빼면 블록 점수가 내린다 |
| 하네스 측정 | 케이스가 `00_test/_out/<엔진>/media` 를 공유한다. 케이스마다 비우고 단독 실행해야 이미지 점수가 맞다 |

## 측정 스크립트

재현이 필요하면 스크래치패드에 남아 있다 (세션이 끝나면 사라진다).

```
scratchpad/measure_lengths.py      길이 분포·상대 기준 스윕
scratchpad/measure_candidates.py   음성 조건 적용 후 스윕, 거짓 양성 열거
scratchpad/measure_gap_variants.py 간격 4변형 상관
scratchpad/measure_coverage.py     증거 교차표
scratchpad/measure_bold.py         굵게 신호 비교
```
