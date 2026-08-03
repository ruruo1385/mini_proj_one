from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class DifficultyConfig:
    key: str
    name: str
    rows: int
    cols: int

    @property
    def total_tiles(self) -> int:
        return self.rows * self.cols


EASY = DifficultyConfig(
    key="easy",
    name="쉬움",
    rows=4,
    cols=5,
)

NORMAL = DifficultyConfig(
    key="normal",
    name="보통",
    rows=7,
    cols=8,
)

HARD = DifficultyConfig(
    key="hard",
    name="어려움",
    rows=10,
    cols=12,
)

DIFFICULTIES = {
    EASY.key: EASY,
    NORMAL.key: NORMAL,
    HARD.key: HARD,
}
