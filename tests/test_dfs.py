"""
Unit tests for DFS pathfinding algorithm.

Tests correctness on a small hand-crafted 5x5 grid with known path,
behavior when no path exists, and when start == goal.
"""

import pytest

from core.grid import Grid
from core.pathfinding.dfs import DFS


class TestDFS:
    """Tests for the DFS pathfinding algorithm."""

    def _make_simple_grid(self) -> Grid:
        """Create a 5x5 grid with a simple open area."""
        grid = Grid(5, 5)
        grid.data[:, :] = 0  # All floor
        grid.start = (0, 0)
        grid.goal = (4, 4)
        return grid

    def test_finds_path_simple(self) -> None:
        """DFS should find a path on a simple open grid."""
        grid = self._make_simple_grid()
        dfs = DFS()
        result = dfs.find_path(grid, grid.start, grid.goal)
        assert result.path is not None
        assert result.path[0] == grid.start
        assert result.path[-1] == grid.goal

    def test_no_path_exists(self) -> None:
        """DFS should return path=None when no path exists."""
        grid = Grid(5, 5)
        grid.data[:, :] = 1  # All walls
        grid.start = (0, 0)
        grid.goal = (4, 4)
        dfs = DFS()
        result = dfs.find_path(grid, grid.start, grid.goal)
        assert result.path is None

    def test_start_equals_goal(self) -> None:
        """DFS should handle the case when start == goal."""
        grid = self._make_simple_grid()
        dfs = DFS()
        result = dfs.find_path(grid, (2, 2), (2, 2))
        assert result.path is not None
        assert result.path == [(2, 2)]
        assert result.cost == 0.0

    def test_metrics_recorded(self) -> None:
        """DFS should record nodes_expanded and max_frontier_size."""
        grid = self._make_simple_grid()
        dfs = DFS()
        result = dfs.find_path(grid, grid.start, grid.goal)
        assert result.nodes_expanded > 0
        assert result.max_frontier_size > 0
        assert result.time_taken >= 0

    def test_path_contains_no_walls(self) -> None:
        """No wall cell should be in the path."""
        grid = Grid(5, 5)
        grid.data[:, :] = 0
        grid.data[1, 1] = 1
        grid.data[1, 2] = 1
        grid.start = (0, 0)
        grid.goal = (2, 2)
        dfs = DFS()
        result = dfs.find_path(grid, grid.start, grid.goal)
        assert result.path is not None
        for pos in result.path:
            r, c = pos
            assert grid.data[r, c] != 1, f"Path includes a wall at {pos}"

    def test_not_necessarily_optimal(self) -> None:
        """DFS does NOT guarantee the shortest path (not a strict assertion test)."""
        # This is informational — DFS may or may not find the shortest path
        grid = self._make_simple_grid()
        dfs = DFS()
        result = dfs.find_path(grid, grid.start, grid.goal)
        assert result.path is not None
        # On a completely open 5x5 grid, DFS may find a much longer path
        # The point is just that it finds *a* valid path
        assert len(result.path) - 1 >= 8  # At least the minimum
