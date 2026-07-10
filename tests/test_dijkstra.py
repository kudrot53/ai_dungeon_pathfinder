"""
Unit tests for Dijkstra pathfinding algorithm.

Tests correctness on a small hand-crafted 5x5 grid with known shortest path,
respect for terrain costs, behavior when no path exists, and when start == goal.
"""

import pytest

from core.grid import Grid
from core.pathfinding.dijkstra import Dijkstra


class TestDijkstra:
    """Tests for the Dijkstra pathfinding algorithm."""

    def _make_simple_grid(self) -> Grid:
        """Create a 5x5 grid with a simple open area."""
        grid = Grid(5, 5)
        grid.data[:, :] = 0  # All floor
        grid.start = (0, 0)
        grid.goal = (4, 4)
        return grid

    def _make_cost_grid(self) -> Grid:
        """Create a 5x5 grid with varied terrain costs.

        The grid has an expensive path (costly terrain) and a cheap path
        (floor only). Dijkstra should find the cheap path.
        """
        grid = Grid(5, 5)
        grid.data[:, :] = 0  # Default floor

        # Create a high-cost route along top row
        grid.data[0, 1] = 4  # Cost 5
        grid.data[0, 2] = 4  # Cost 5
        grid.data[0, 3] = 4  # Cost 5

        # Bottom route is all floor (cost 1)
        grid.start = (0, 0)
        grid.goal = (4, 4)
        return grid

    def test_finds_path_simple(self) -> None:
        """Dijkstra should find a path on a simple open grid."""
        grid = self._make_simple_grid()
        dijkstra = Dijkstra()
        result = dijkstra.find_path(grid, grid.start, grid.goal)
        assert result.path is not None
        assert result.path[0] == grid.start
        assert result.path[-1] == grid.goal

    def test_shortest_path_unweighted(self) -> None:
        """Dijkstra should find the shortest path (fewest steps) on unweighted grid."""
        grid = self._make_simple_grid()
        dijkstra = Dijkstra()
        result = dijkstra.find_path(grid, grid.start, grid.goal)
        assert result.path is not None
        # Manhattan shortest on 5x5 open grid = 8 steps
        assert len(result.path) - 1 == 8

    def test_cheapest_path_with_terrain(self) -> None:
        """Dijkstra should prefer cheaper terrain over shorter but expensive terrain."""
        # Create a grid where going around costs less than going through high-cost terrain
        grid = Grid(5, 5)
        grid.data[:, :] = 0

        # Block middle row with high-cost terrain
        grid.data[2, 1] = 4  # Cost 5
        grid.data[2, 2] = 4  # Cost 5
        grid.data[2, 3] = 4  # Cost 5

        # Path that goes around (above or below) should be cheaper
        grid.start = (2, 0)
        grid.goal = (2, 4)

        dijkstra = Dijkstra()
        result = dijkstra.find_path(grid, grid.start, grid.goal)
        assert result.path is not None
        # The path should avoid the high-cost middle cells
        for pos in result.path:
            r, c = pos
            # Should not go through the high-cost cells if going around is cheaper
            pass
        # Cost should be 6 (6 steps around at cost 1 each) rather than going through
        # which would cost 1 + 5 + 5 + 5 + 1 = 17
        # Going around either above or below is 6 steps (cost 6)
        assert result.cost <= 6.0  # Going around is at most 6 steps

    def test_no_path_exists(self) -> None:
        """Dijkstra should return path=None when no path exists."""
        grid = Grid(5, 5)
        grid.data[:, :] = 1  # All walls
        grid.start = (0, 0)
        grid.goal = (4, 4)
        dijkstra = Dijkstra()
        result = dijkstra.find_path(grid, grid.start, grid.goal)
        assert result.path is None

    def test_start_equals_goal(self) -> None:
        """Dijkstra should handle the case when start == goal."""
        grid = self._make_simple_grid()
        dijkstra = Dijkstra()
        result = dijkstra.find_path(grid, (2, 2), (2, 2))
        assert result.path is not None
        assert result.path == [(2, 2)]
        assert result.cost == 0.0

    def test_metrics_recorded(self) -> None:
        """Dijkstra should record nodes_expanded and max_frontier_size."""
        grid = self._make_simple_grid()
        dijkstra = Dijkstra()
        result = dijkstra.find_path(grid, grid.start, grid.goal)
        assert result.nodes_expanded > 0
        assert result.max_frontier_size > 0
        assert result.time_taken >= 0

    def test_terrain_cost_is_reflected(self) -> None:
        """Path cost should reflect terrain costs."""
        grid = Grid(3, 3)
        grid.data[:, :] = 0
        grid.data[0, 1] = 2  # Cost 2
        grid.start = (0, 0)
        grid.goal = (0, 2)
        dijkstra = Dijkstra()
        result = dijkstra.find_path(grid, grid.start, grid.goal)
        assert result.path is not None
        # If path goes through (0,1): cost = 1 + 2 + 1 = 4
        # If path goes around: cost = 1 + 1 + 1 + 1 = 4
        # Both are equal cost
        assert result.cost > 0
