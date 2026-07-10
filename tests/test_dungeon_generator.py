"""
Unit tests for the Dungeon Generator.

Tests that generated maps are always solvable, start != goal,
and start/goal are always on open cells.
"""

from collections import deque

import pytest

from core.dungeon_generator import generate_dungeon, generate_maze, generate_rooms_and_corridors
from core.grid import Grid


def _is_solvable(grid: Grid) -> bool:
    """BFS check if there's a path from start to goal (ignoring temporary blocks)."""
    visited: set[tuple[int, int]] = {grid.start}
    queue: deque[tuple[int, int]] = deque([grid.start])
    while queue:
        current = queue.popleft()
        if current == grid.goal:
            return True
        r, c = current
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nr, nc = r + dr, c + dc
            npos = (nr, nc)
            if grid.in_bounds(npos) and npos not in visited and grid.data[nr, nc] != 1:
                visited.add(npos)
                queue.append(npos)
    return False


class TestDungeonGenerator:
    """Tests for the dungeon generator."""

    def test_maze_solvable(self) -> None:
        """Maze generation should always produce a solvable map."""
        for _ in range(50):
            grid = generate_maze(rows=20, cols=20)
            assert _is_solvable(grid), "Generated maze was not solvable"

    def test_rooms_solvable(self) -> None:
        """Room+corridor generation should always produce a solvable map."""
        for _ in range(50):
            grid = generate_rooms_and_corridors(rows=20, cols=20)
            assert _is_solvable(grid), "Generated rooms map was not solvable"

    def test_start_not_goal(self) -> None:
        """Start and goal should be different positions."""
        for _ in range(50):
            grid = generate_dungeon(maze_mode=True, rows=20, cols=20)
            assert grid.start != grid.goal, "Start and goal should be different"

    def test_start_on_open_cell(self) -> None:
        """Start position should always be on a walkable cell."""
        grid = generate_dungeon(maze_mode=True, rows=20, cols=20)
        r, c = grid.start
        assert grid.data[r, c] != 1, "Start position should not be a wall"

    def test_goal_on_open_cell(self) -> None:
        """Goal position should always be on a walkable cell."""
        grid = generate_dungeon(maze_mode=True, rows=20, cols=20)
        r, c = grid.goal
        assert grid.data[r, c] != 1, "Goal position should not be a wall"

    def test_both_modes_solvable(self) -> None:
        """Both generation modes should always produce solvable maps."""
        for mode in [True, False]:
            for _ in range(25):
                grid = generate_dungeon(maze_mode=mode, rows=20, cols=20)
                assert _is_solvable(grid), f"Mode {mode} generated unsolvable map"

    def test_small_grid(self) -> None:
        """Grids as small as 5x5 should still generate correctly."""
        grid = generate_dungeon(maze_mode=True, rows=5, cols=5)
        assert _is_solvable(grid)
        assert grid.start != grid.goal

    def test_large_grid(self) -> None:
        """Grids as large as 50x50 should generate quickly and correctly."""
        grid = generate_dungeon(maze_mode=True, rows=50, cols=50)
        assert _is_solvable(grid)
