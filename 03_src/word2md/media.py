"""이미지 바이트 추출과 파일명 부여.

패스가 아니다. 패스는 IR 만 보는데(AGENTS.md 4) 여기서는 묶음 바이트가 필요하다.
`read → IR → pass 0..10 → media → meta → write` 에서 패스 **뒤**에 돈다.

  - 패스 3 뒤여야 한다 — 평탄화가 본문 등장 순서를 바꾼다 (RQ-MD-03)
  - 패스 7 뒤여야 한다 — 장식 아이콘을 뗀 뒤에 돌아야 파일로 떨구지 않는다
    (RQ-MD-05). 여기서 크기를 다시 보지 않는 것이 요점이다. 장식 판정은 패스
    하나의 책임이고, 임계값을 두 곳에 두면 한쪽만 고치는 사고가 난다.

이름 부여(`assign`)와 바이트 쓰기(`extract`)를 나눈다. 앞은 순수 함수여서 디스크
없이 검증되고, 뒤만 부작용을 가진다.
"""

from __future__ import annotations

import dataclasses
import io
import os
import posixpath
from typing import Dict, List, Tuple

from . import model, package

# 마크다운이 참조하는 상대 디렉터리. 절대 경로를 내보내지 않는다 (RQ-MD-04).
MEDIA_DIR = "media"

# 3자리 순번 (RQ-MD-03, 결정 D-04). 원본 파일명은 쓰지 않는다 — 워드가 넣는
# sha1 이름은 사람도 임베딩도 읽을 수 없다.
NAME_FORMAT = "img%03d%s"

# `(파일명, 묶음 내 파트 경로)` 의 순서 있는 목록.
Plan = Tuple[Tuple[str, str], ...]


def _images(blocks: Tuple[model.Block, ...]) -> List[model.Image]:
    """본문 등장 순서대로 이미지를 모은다. 표 셀 안쪽까지 들어간다."""
    out: List[model.Image] = []
    for block in blocks:
        if isinstance(block, model.Table):
            for row in block.rows:
                for cell in row:
                    out.extend(_images(cell.blocks))
            continue
        out.extend(item for item in block.inlines
                   if isinstance(item, model.Image))
    return out


def _retarget(blocks: Tuple[model.Block, ...],
              sources: Dict[str, str]) -> Tuple[model.Block, ...]:
    """`rid -> src` 매핑을 IR 에 적용한다."""
    out = []
    for block in blocks:
        if isinstance(block, model.Table):
            rows = tuple(
                tuple(dataclasses.replace(
                    cell, blocks=_retarget(cell.blocks, sources))
                      for cell in row)
                for row in block.rows)
            out.append(dataclasses.replace(block, rows=rows))
            continue
        out.append(dataclasses.replace(block, inlines=tuple(
            dataclasses.replace(item, src=sources.get(item.rid, ""))
            if isinstance(item, model.Image) else item
            for item in block.inlines)))
    return tuple(out)


def assign(doc: model.Document, rels: Dict[str, str]) -> Tuple[model.Document,
                                                               Plan]:
    """순번 파일명을 붙이고 `Image.src` 를 채운다. 디스크를 건드리지 않는다.

    같은 관계 식별자를 두 번 쓰면 파일은 하나다 — 같은 바이트를 두 번 떨구면
    추출 결과가 원본 개수와 어긋난다.

    관계가 없는 그림은 건너뛰고 번호도 소모하지 않는다. 끊어진 관계는 실제
    문서에서 나오고, 그때 전체 변환을 포기할 이유는 없다 (RQ-PKG-02).
    """
    plan: List[Tuple[str, str]] = []
    sources: Dict[str, str] = {}
    for image in _images(doc.blocks):
        if image.rid in sources or image.rid not in rels:
            continue
        target = rels[image.rid]
        name = NAME_FORMAT % (len(plan) + 1, posixpath.splitext(target)[1])
        plan.append((name, target))
        sources[image.rid] = posixpath.join(MEDIA_DIR, name)
    return (dataclasses.replace(doc, blocks=_retarget(doc.blocks, sources)),
            tuple(plan))


def extract(pkg: package.Package, plan: Plan, outdir: str) -> None:
    """계획에 있는 파트를 바이트 그대로 떨군다 (RQ-MD-01).

    재인코딩하지 않는다 — 하네스가 SHA-256 으로 원본과 대조한다. 파트가 없으면
    건너뛴다.

    `os.makedirs` 가 루프 **안**에 있으므로 떨굴 것이 없으면 디렉터리도 만들지
    않는다. 계획이 비었는지 따로 가드하지 않는 이유다.
    """
    for name, target in plan:
        data = pkg.read(target)
        if data is None:
            continue
        if not os.path.isdir(outdir):
            os.makedirs(outdir, exist_ok=True)
        with io.open(os.path.join(outdir, name), "wb") as handle:
            handle.write(data)
