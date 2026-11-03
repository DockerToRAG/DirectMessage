"""word2md 회귀 테스트 하네스.

00_test/ 아래의 픽스처 3종 세트를 규약으로 삼는다.

    00_test/<CASE>.docx          변환 입력
    00_test/<CASE>.golden.md     정답 출력
    00_test/<CASE>.features.md   피처 명세 (사람이 읽는 문서)
    00_test/<CASE>/              docx를 풀어놓은 OOXML (참조용, 선택)

변환기는 `engines.json`에 등록된 어댑터를 통해 호출하며, 하네스는
어떤 변환기의 출력이든 동일한 잣대로 채점한다.
"""

__all__ = ["mdmodel", "similarity", "compare", "probes", "engines", "report"]
