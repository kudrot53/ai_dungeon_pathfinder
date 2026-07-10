"""
Unit tests for the Grid data structure.

Tests neighbor generation respects walls and bounds, and cost lookup.
"""

import numpy as np
import pytest

from core.grid import Grid


class TestGrid:
    """Tests for the Grid class."""

    def test_initialization(self) -> None:
        """Grid should initialize with correct dimensions."""
        grid = Grid(10, 10)
        assert grid.rows == 10
        assert grid.cols == 10
        assert grid.data.shape == (10, 10)
        assert grid.data.dtype == np.int32

    def test_in_bounds(self) -> None:
        """in_bounds should return correct values for edges and corners."""
        grid = Grid(5, 5)
        assert grid.in_bounds((0, 0)) is True
        assert grid.in_bounds((4, 4)) is True
        assert grid.in_bounds((2, 3)) is True
        assert grid.in_bounds((-1, 0)) is False
        assert grid.in_bounds((0, -1)) is False
        assert grid.in_bounds((5, 0)) is False
        assert grid.in_bounds((0, 5)) is False

    def test_walkable_on_floor(self) -> None:
        """A floor cell should be walkable."""
        grid = Grid(5, 5)
        grid.data[0, 0] = 0
        assert grid.is_walkable((0, 0)) is True

    def test_walkable_on_wall(self) -> None:
        """A wall cell should not be walkable."""
        grid = Grid(5, 5)
        grid.data[2, 2] = 1
        assert grid.is_walkable((2, 2)) is False

    def test_walkable_out_of_bounds(self) -> None:
        """An out-of-bounds position should not be walkable."""
        grid = Grid(5, 5)
        assert grid.is_walkable((-1, 0)) is False

    def test_walkable_blocked(self) -> None:
        """A blocked position should not be walkable even if it's a floor."""
        grid = Grid(5, 5)
        grid.data[3, 3] = 0
        grid.set_blocked((3, 3))
        assert grid.is_walkable((3, 3)) is False

    def test_neighbors_center(self) -> None:
        """A center cell should have 4 neighbors (no diagonals)."""
        grid = Grid(5, 5)
        grid.data[:, :] = 0  # All floor
        neighbors = grid.neighbors((2, 2))
        expected = [(1, 2), (3, 2), (2, 1), (2, 3)]
        assert sorted(neighbors) == sorted(expected)
        assert len(neighbors) == 4

    def test_neighbors_wall_blocked(self) -> None:
        """Neighbors should exclude walls."""
        grid = Grid(5, 5)
        grid.data[:, :] = 0
        grid.data[1, 2] = 1  # Wall above center
        neighbors = grid.neighbors((2, 2))
        expected = [(3, 2), (2, 1), (2, 3)]
        assert sorted(neighbors) == sorted(expected)

    def test_neighbors_corner(self) -> None:
        """A corner cell should have only 2 neighbors."""
        grid = Grid(5, 5)
        grid.data[:, :] = 0
        neighbors = grid.neighbors((0, 0))
        expected = [(1, 0), (0, 1)]
        assert sorted(neighbors) == sorted(expected)
        assert len(neighbors) == 2

    def test_neighbors_edge(self) -> None:
        """An edge cell should have 3 neighbors."""
        grid = Grid(5, 5)
        grid.data[:, :] = 0
        neighbors = grid.neighbors((0, 2))
        expected = [(1, 2), (0, 1), (0, 3)]
        assert sorted(neighbors) == sorted(expected)
        assert len(neighbors) == 3

    def test_cost_floor(self) -> None:
        """Floor cells should have cost 1."""
        grid = Grid(5, 5)
        grid.data[0, 0] = 0
        assert grid.cost((0, 0)) == 1.0

    def test_cost_wall(self) -> None:
        """Wall cells should have infinite cost."""
        grid = Grid(5, 5)
        grid.data[2, 2] = 1
        assert grid.cost((2, 2)) == float("inf")

    def test_cost_varied_terrain(self) -> None:
        """Higher-cost terrain should have correct costs."""
        grid = Grid(5, 5)
        grid.data[0, 1] = 2  # cost 2
        grid.data[0, 2] = 3  # cost 3
        grid.data[0, 3] = 4  # cost 5
        assert grid.cost((0, 1)) == 2.0
        assert grid.cost((0, 2)) == 3.0
        assert grid.cost((0, 3)) == 5.0

    def test_reset_blocked(self) -> None:
        """Reset blocked should clear all temporary blocks."""
        grid = Grid(5, 5)
        grid.set_blocked((1, 1))
        grid.set_blocked((2, 2))
        grid.reset_blocked()
        assert (1, 1) not in grid._blocked
        assert (2, 2) not in grid._blocked

    def test_reset(self) -> None:
        """Reset should clear the grid and blocked positions."""
        grid = Grid(5, 5)
        grid.data[0, 0] = 1
        grid.data[1, 1] = 2
        grid.set_blocked((2, 2))
        grid.reset()
        assert grid.data[0, 0] == 0
        assert grid.data[1, 1] == 0
        assert len(grid._blocked) == 0
