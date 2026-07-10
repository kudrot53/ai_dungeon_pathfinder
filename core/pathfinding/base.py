"""
Abstract base class for all pathfinding algorithms.

Defines the common interface and the PathfinderResult data class.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class PathfinderResult:
    """Result data returned by any pathfinding algorithm.

    Attributes:
        path: List of (row, col) tuples from start to goal, or None if no path found.
        explored_order: Order in which nodes were visited/expanded (for animation).
        cost: Total cost of the path (0 if no path found).
        nodes_expanded: Number of nodes expanded during search.
        time_taken: Wall-clock execution time in seconds.
        max_frontier_size: Maximum size of the frontier during search.
    """

    path: Optional[list[tuple[int, int]]] = None
    explored_order: list[tuple[int, int]] = field(default_factory=list)
    cost: float = 0.0
    nodes_expanded: int = 0
    time_taken: float = 0.0
    max_frontier_size: int = 0


class BasePathfinder(ABC):
    """Abstract base class for pathfinding algorithms.

    Subclasses must implement the _search method.
    """

    def __init__(self) -> None:
        self.name: str = self.__class__.__name__

    def find_path(
        self,
        grid: "Grid",  # type: ignore[name-defined]  # noqa: F821
        start: tuple[int, int],
        goal: tuple[int, int],
    ) -> PathfinderResult:
        """Find a path from start to goal on the given grid.

        Args:
            grid: The Grid instance.
            start: (row, col) start position.
            goal: (row, col) goal position.

        Returns:
            A PathfinderResult with path and statistics.
        """
        import time

        start_time = time.perf_counter()
        result = self._search(grid, start, goal)
        result.time_taken = time.perf_counter() - start_time
        return result

    @abstractmethod
    def _search(
        self,
        grid: "Grid",  # type: ignore[name-defined]  # noqa: F821
        start: tuple[int, int],
        goal: tuple[int, int],
    ) -> PathfinderResult:
        """Internal search implementation. Must be overridden by subclasses."""
        ...
