"""
Grid data structure representing the dungeon as a 2D NumPy array.

Cell values:
    0 = open floor (cost 1)
    1 = wall (impassable)
    2 = high-cost terrain (cost 2)
    3 = high-cost terrain (cost 3)
    4 = high-cost terrain (cost 5)
"""

from __future__ import annotations

from typing import Callable, Optional

import numpy as np

from config import (
    GRID_COLS,
    GRID_ROWS,
    TERRAIN_COST,
    USE_DIAGONAL,
)


class Grid:
    """The dungeon grid data structure backed by a NumPy int32 array.

    Attributes:
        rows: Number of rows.
        cols: Number of columns.
        data: 2D NumPy array of cell values.
        start: (row, col) of the agent start position.
        goal: (row, col) of the goal position.
    """

    def __init__(self, rows: int = GRID_ROWS, cols: int = GRID_COLS) -> None:
        self.rows: int = rows
        self.cols: int = cols
        self.data: np.ndarray = np.zeros((rows, cols), dtype=np.int32)
        self.start: tuple[int, int] = (0, 0)
        self.goal: tuple[int, int] = (rows - 1, cols - 1)
        # Blocked positions (from enemies or temporary obstacles)
        self._blocked: set[tuple[int, int]] = set()

    def reset_blocked(self) -> None:
        """Clear all temporary blocked positions (e.g., enemy positions)."""
        self._blocked.clear()

    def set_blocked(self, pos: tuple[int, int]) -> None:
        """Mark a position as temporarily blocked (e.g., by an enemy)."""
        self._blocked.add(pos)

    def is_walkable(self, pos: tuple[int, int]) -> bool:
        """Return True if the cell is not a wall and not temporarily blocked."""
        r, c = pos
        if not self.in_bounds(pos):
            return False
        if self.data[r, c] == 1:  # wall
            return False
        if pos in self._blocked:
            return False
        return True

    def cost(self, pos: tuple[int, int]) -> float:
        """Return the movement cost of the cell. Walls return infinity."""
        r, c = pos
        return TERRAIN_COST.get(int(self.data[r, c]), 1.0)

    def in_bounds(self, pos: tuple[int, int]) -> bool:
        """Return True if the position is within the grid boundaries."""
        r, c = pos
        return 0 <= r < self.rows and 0 <= c < self.cols

    def neighbors(self, pos: tuple[int, int], diagonal: Optional[bool] = None) -> list[tuple[int, int]]:
        """Return list of walkable neighbor positions.

        Uses 4-directional (up/down/left/right) by default.
        If diagonal=True and config.USE_DIAGONAL allows it, includes diagonals.
        """
        if diagonal is None:
            diagonal = USE_DIAGONAL
        r, c = pos
        candidates: list[tuple[int, int]] = [
            (r - 1, c),
            (r + 1, c),
            (r, c - 1),
            (r, c + 1),
        ]
        if diagonal:
            candidates += [
                (r - 1, c - 1),
                (r - 1, c + 1),
                (r + 1, c - 1),
                (r + 1, c + 1),
            ]
        return [n for n in candidates if self.is_walkable(n)]

    def get_cost_color(self, pos: tuple[int, int]) -> tuple[int, int, int]:
        """Return the display color for a cell based on its terrain type."""
        from config import (
            COLOR_FLOOR,
            COLOR_WALL,
            COLOR_HIGH_COST_1,
            COLOR_HIGH_COST_2,
            COLOR_HIGH_COST_3,
        )

        r, c = pos
        val = int(self.data[r, c])
        color_map: dict[int, tuple[int, int, int]] = {
            0: COLOR_FLOOR,
            1: COLOR_WALL,
            2: COLOR_HIGH_COST_1,
            3: COLOR_HIGH_COST_2,
            4: COLOR_HIGH_COST_3,
        }
        return color_map.get(val, COLOR_FLOOR)

    def reset(self) -> None:
        """Reset the grid to all floor, clearing blocked positions."""
        self.data.fill(0)
        self._blocked.clear()
