# Q-65 · D-76 정정이 바꾼 **6줄**을 캐시에 대본다 — 이 과업의 본체

분모는 **6줄 전부**다. 캐시가 답하지 않는 줄도 빼지 않는다.

**분모가 사다리다** — 여기의 6 은 정정이 바꾼 줄 전부이고, 아래 "성분으로
갈라 보면" 표의 분모 **4** 는 그 가운데 **캐시가 답하는 줄**이다. 남은 2줄은
빼지 않고 **"답하지 않는다" 로 세어 분모에 남겼다.**

| 줄 (정정 전 → 정정 후) | 수준 | 제품 `pre` | 제품 `post` | **Word 캐시** | 판정 |
|---|---:|---|---|---|---|
| `4.1.1` → `4.3.1` Administered borrowings | 2 | `4.1.1` | `4.3.1` | **(캐시에 없다)** | **답하지 않는다** |
| `6.4` → `6.1` Introduction | 1 | `6.4` | `6.1` | `7.1` | **둘 다 틀리다** |
| `6.5` → `6.2` Cash flow information and balances | 1 | `6.5` | `6.2` | `7.2` | **둘 다 틀리다** |
| `6.5.1` → `6.2.1` Reconciliation of net result … | 2 | `6.5.1` | `6.2.1` | **(캐시에 없다)** | **답하지 않는다** |
| `6.6` → `6.3` Trust account balances | 1 | `6.6` | `6.3` | `7.3` | **둘 다 틀리다** |
| `6.7` → `6.4` Commitments for expenditure | 1 | `6.7` | `6.4` | `7.4` | **둘 다 틀리다** |

## 성분으로 갈라 보면

| 성분 | `pre` 가 맞은 수 | `post` 가 맞은 수 | 분모 |
|---|---:|---:|---:|
| 첫 성분 (장) | 0 | 0 | 4 |
| 둘째 성분 | 0 | **4** | 4 |
| 라벨 전체 | 0 | 0 | 4 |

`post` 는 **둘째 성분을 4/4 맞히고** `pre` 는 0/4 다. 첫 성분(장)은 둘 다
0/4 이고 그 자리가 F-51 이다 — 같은 문서의 `_Toc210214016`
(`Financing operations`)에서 캐시가 `7` 인데 두 제품이 모두 `5` 다.

## 캐시가 두 줄에 답하지 않는 이유 — **목차 필드가 그 수준을 고르지 않았다**

낡아서가 아니다. 그 문서의 둘째 `TOC` 필드 지시가 고른 스타일은
`Heading Fin`·`Heading 1 numbered`·`Heading 2 numbered` 셋뿐이고
`Heading 3 numbered` 가 없다. 두 줄은 `ilvl=2`(세 성분) 이고 본문에
`_Toc` 책갈피가 **아예 없다**(0개).

재현:

```bash
python3 -I -c "
import zipfile,xml.etree.ElementTree as ET
W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
z=zipfile.ZipFile('05_external/data/au_gov/dtf_annual_2024-25.docx')
r=ET.fromstring(z.read('word/document.xml'))
print([ (n.text or '')[:120] for n in r.iter(W+'instrText')
        if (n.text or '').strip().upper().startswith('TOC') ])
"
```

## 그 6줄의 diff — `pre` → `post`

```diff
--- pre (bbea3f3^ = 1d9c69a)
+++ post (b9ec7aa)
@@ -2751,7 +2751,7 @@
 
 [Page_100]
 
-#### 4.1.1 Administered borrowings
+#### 4.3.1 Administered borrowings
 
 |  | 2025<br>$'000 | 2024<br>$'000 |
 | --- | --- | --- |
@@ -3114,11 +3114,11 @@
 
 [Page_121]
 
-### 6.4 Introduction
+### 6.1 Introduction
 
 This note provides information on the sources of finance utilised by the Department during its operations and other information related to financing activities of the Department.
 
-### 6.5 Cash flow information and balances
+### 6.2 Cash flow information and balances
 
 For the purposes of the cash flow statement and balance sheet, cash includes cash in banks net of outstanding bank overdrafts, and cash equivalents held in trust. Most of this cash is held in trusts as shown below.
 
@@ -3136,7 +3136,7 @@
 
 Due to the State's investment policy and funding arrangements, government departments generally do not hold a large cash reserve in their bank accounts. Cash received by a department from the generation of income is generally paid into the State's bank account, known as the Public Account. Similarly, cash paid by a department to its suppliers and creditors are made via the Public Account. The Public Account remits to the department the cash as required.
 
-#### 6.5.1 Reconciliation of net result for the year to cash flows from operating activities
+#### 6.2.1 Reconciliation of net result for the year to cash flows from operating activities
 
 |  | 2025<br>$'000 | 2024<br>$'000 |
 | --- | --- | --- |
@@ -3155,7 +3155,7 @@
 
 [Page_123]
 
-### 6.6 Trust account balances
+### 6.3 Trust account balances
 
 #### Trust account balances relating to trust accounts controlled and/or administered by the Department
 
@@ -3231,7 +3231,7 @@
 
 [Page_125]
 
-### 6.7 Commitments for expenditure
+### 6.4 Commitments for expenditure
 
 [Page_126]
 
```
