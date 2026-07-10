"""
Unit tests for BFS pathfinding algorithm.

Tests correctness on a small hand-crafted 5x5 grid with known shortest path,
behavior when no path exists, and when start == goal.
"""

import pytest

from core.grid import Grid
from core.pathfinding.bfs import BFS


class TestBFS:
    """Tests for the BFS pathfinding algorithm."""

    def _make_simple_grid(self) -> Grid:
        """Create a 5x5 grid with a simple open area."""
        grid = Grid(5, 5)
        grid.data[:, :] = 0  # All floor
        grid.start = (0, 0)
        grid.goal = (4, 4)
        return grid

    def _make_maze_grid(self) -> Grid:
        """Create a 5x5 grid with walls forming a known path."""
        grid = Grid(5, 5)
        grid.data[:, :] = 0
        # Add walls to create a corridor
        grid.data[0, 1] = 1
        grid.data[0, 3] = 1
        grid.data[1, 1] = 1
        grid.data[2, 1] = 1
        grid.data[2, 2] = 1
        grid.data[2, 3] = 1
        grid.data[4, 1] = 1
        grid.start = (0, 0)
        grid.goal = (4, 4)
        return grid

    def test_finds_path_simple(self) -> None:
        """BFS should find a path on a simple open grid."""
        grid = self._make_simple_grid()
        bfs = BFS()
        result = bfs.find_path(grid, grid.start, grid.goal)
        assert result.path is not None
        assert result.path[0] == grid.start
        assert result.path[-1] == grid.goal

    def test_shortest_path_unweighted(self) -> None:
        """BFS should find the shortest path (fewest steps) on unweighted grid."""
        grid = self._make_simple_grid()
        # Shortest path from (0,0) to (4,4) on a 5x5 open grid = 8 steps
        bfs = BFS()
        result = bfs.find_path(grid, grid.start, grid.goal)
        assert result.path is not None
        # Manhattan distance = 8 steps
        assert len(result.path) - 1 == 8

    def test_no_path_exists(self) -> None:
        """BFS should return path=None when no path exists."""
        grid = Grid(5, 5)
        grid.data[:, :] = 1  # All walls
        grid.start = (0, 0)
        grid.goal = (4, 4)
        bfs = BFS()
        result = bfs.find_path(grid, grid.start, grid.goal)
        assert result.path is None

    def test_start_equals_goal(self) -> None:
        """BFS should handle the case when start == goal."""
        grid = self._make_simple_grid()
        bfs = BFS()
        result = bfs.find_path(grid, (2, 2), (2, 2))
        assert result.path is not None
        assert result.path == [(2, 2)]
        assert result.cost == 0.0

    def test_explored_order_not_empty(self) -> None:
        """BFS explored_order should not be empty."""
        grid = self._make_simple_grid()
        bfs = BFS()
        result = bfs.find_path(grid, grid.start, grid.goal)
        assert len(result.explored_order) > 0

    def test_metrics_recorded(self) -> None:
        """BFS should record nodes_expanded and max_frontier_size."""
        grid = self._make_simple_grid()
        bfs = BFS()
        result = bfs.find_path(grid, grid.start, grid.goal)
        assert result.nodes_expanded > 0
        assert result.max_frontier_size > 0
        assert result.time_taken >= 0

    def test_path_is_continuous(self) -> None:
        """Each step in the path should be adjacent."""
        grid = self._make_maze_grid()
        bfs = BFS()
        result = bfs.find_path(grid, grid.start, grid.goal)
        assert result.path is not None
        for i in range(len(result.path) - 1):
            r1, c1 = result.path[i]
            r2, c2 = result.path[i + 1]
            distance = abs(r1 - r2) + abs(c1 - c2)
            assert distance == 1, f"Path step {i}->{i+1} is not adjacent"

    def test_wall_not_in_path(self) -> None:
        """No wall cell should be in the path."""
        grid = self._make_maze_grid()
        bfs = BFS()
        result = bfs.find_path(grid, grid.start, grid.goal)
        assert result.path is not None
        for pos in result.path:
            r, c = pos
            assert grid.data[r, c] != 1, f"Path includes a wall at {pos}"
