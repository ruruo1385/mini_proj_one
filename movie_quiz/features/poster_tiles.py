from __future__ import annotations

import random


def get_title_risk_tiles(rows: int, cols: int) -> set[int]:
    """
    제목이 자주 배치되는 하단 약 25%와 그 위 중앙 영역을 위험 구역으로 추정한다.
    OCR 방식이 아니라 게임성을 위한 규칙 기반 휴리스틱이다.
    """
    risk_tiles: set[int] = set()

    bottom_rows = max(1, (rows + 3) // 4)
    bottom_start_row = rows - bottom_rows

    for row in range(bottom_start_row, rows):
        for col in range(cols):
            risk_tiles.add(row * cols + col)

    extra_risk_row = bottom_start_row - 1

    if extra_risk_row >= 0:
        center_start_col = cols // 4
        center_end_col = cols - center_start_col

        for col in range(center_start_col, center_end_col):
            risk_tiles.add(extra_risk_row * cols + col)

    return risk_tiles


def choose_hidden_tiles(
    rows: int,
    cols: int,
    revealed_tiles: set[int],
    count: int = 1,
    avoid_title: bool = False,
) -> list[int]:
    """아직 공개되지 않은 조각을 중복 없이 선택한다."""
    total_tiles = rows * cols
    hidden_tiles = [
        index
        for index in range(total_tiles)
        if index not in revealed_tiles
    ]

    if not hidden_tiles or count <= 0:
        return []

    risk_tiles = get_title_risk_tiles(rows, cols) if avoid_title else set()
    safe_tiles = [index for index in hidden_tiles if index not in risk_tiles]

    chosen: list[int] = []
    safe_pick_count = min(count, len(safe_tiles))

    if safe_pick_count:
        chosen.extend(random.sample(safe_tiles, safe_pick_count))

    remaining_count = count - len(chosen)

    if remaining_count > 0:
        remaining_pool = [
            index for index in hidden_tiles if index not in chosen
        ]
        chosen.extend(
            random.sample(
                remaining_pool,
                min(remaining_count, len(remaining_pool)),
            )
        )

    return chosen
