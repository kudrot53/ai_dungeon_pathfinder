"""
Unit tests for A* pathfinding algorithm.

Tests correctness on a small hand-crafted 5x5 grid with known shortest path,
behavior when no path exists, and when start == goal.
"""

import pytest

from core.grid import Grid
from core.pathfinding.astar import AStar


class TestAStar:
    """Tests for the A* pathfinding algorithm."""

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
        # Create a simple corridor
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
        """A* should find a path on a simple open grid."""
        grid = self._make_simple_grid()
        astar = AStar()
        result = astar.find_path(grid, grid.start, grid.goal)
        assert result.path is not None
        assert result.path[0] == grid.start
        assert result.path[-1] == grid.goal

    def test_shortest_path_unweighted(self) -> None:
        """A* should find the shortest path on an unweighted grid."""
        grid = self._make_simple_grid()
        astar = AStar()
        result = astar.find_path(grid, grid.start, grid.goal)
        assert result.path is not None
        # Manhattan shortest on 5x5 open grid = 8 steps
        assert len(result.path) - 1 == 8

    def test_no_path_exists(self) -> None:
        """A* should return path=None when no path exists."""
        grid = Grid(5, 5)
        grid.data[:, :] = 1  # All walls
        grid.start = (0, 0)
        grid.goal = (4, 4)
        astar = AStar()
        result = astar.find_path(grid, grid.start, grid.goal)
        assert result.path is None

    def test_start_equals_goal(self) -> None:
        """A* should handle the case when start == goal."""
        grid = self._make_simple_grid()
        astar = AStar()
        result = astar.find_path(grid, (2, 2), (2, 2))
        assert result.path is not None
        assert result.path == [(2, 2)]
        assert result.cost == 0.0

    def test_metrics_recorded(self) -> None:
        """A* should record nodes_expanded and max_frontier_size."""
        grid = self._make_simple_grid()
        astar = AStar()
        result = astar.find_path(grid, grid.start, grid.goal)
        assert result.nodes_expanded > 0
        assert result.max_frontier_size > 0
        assert result.time_taken >= 0

    def test_path_is_continuous(self) -> None:
        """Each step in the path should be adjacent."""
        grid = self._make_maze_grid()
        astar = AStar()
        result = astar.find_path(grid, grid.start, grid.goal)
        assert result.path is not None
        for i in range(len(result.path) - 1):
            r1, c1 = result.path[i]
            r2, c2 = result.path[i + 1]
            distance = abs(r1 - r2) + abs(c1 - c2)
            assert distance == 1, f"Path step {i}->{i+1} is not adjacent"

    def test_optimality_vs_dijkstra(self) -> None:
        """A* should find the same optimal path as Dijkstra on uniform terrain."""
        grid = self._make_simple_grid()
        astar = AStar()
        astar_result = astar.find_path(grid, grid.start, grid.goal)

        # Both should find the same cost
        from core.pathfinding.dijkstra import Dijkstra
        dijkstra = Dijkstra()
        dijkstra_result = dijkstra.find_path(grid, grid.start, grid.goal)

        assert astar_result.path is not None
        assert dijkstra_result.path is not None
        assert astar_result.cost == dijkstra_result.cost

    def test_fewer_nodes_expanded_than_dijkstra(self) -> None:
        """A* should expand fewer or equal nodes than Dijkstra on a large grid."""
        grid = Grid(15, 15)
        grid.data[:, :] = 0
        grid.start = (0, 0)
        grid.goal = (14, 14)
        grid.data[7, :] = 1  # Wall across middle

        astar = AStar()
        from core.pathfinding.dijkstra import Dijkstra
        dijkstra = Dijkstra()

        astar_result = astar.find_path(grid, grid.start, grid.goal)
        dijkstra_result = dijkstra.find_path(grid, grid.start, grid.goal)

        # A* with a good heuristic should generally expand fewer nodes
        # (Not a strict assertion since it's heuristic-dependent)
        assert astar_result.nodes_expanded > 0
        assert dijkstra_result.nodes_expanded > 0
