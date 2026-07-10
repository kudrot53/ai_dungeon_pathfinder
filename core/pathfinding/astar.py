"""
A* (A-Star) pathfinding algorithm.

Uses a priority queue (heapq) ordered by f = g + h, where:
  - g = cumulative cost from start to current node
  - h = admissible heuristic estimate from current node to goal

Default heuristic: Manhattan distance for 4-directional movement.
With diagonal movement, uses Chebyshev distance.

The heuristic must be admissible (never overestimate true cost) to
guarantee optimality.

Time: O((V + E) log V) with binary heap, but typically much faster
than Dijkstra due to heuristic guidance.
"""

from __future__ import annotations

import heapq
from typing import Callable, Optional

from config import USE_DIAGONAL
from core.pathfinding.base import BasePathfinder, PathfinderResult


def manhattan_distance(a: tuple[int, int], b: tuple[int, int]) -> float:
    """Manhattan distance heuristic. Admissible for 4-directional movement."""
    return float(abs(a[0] - b[0]) + abs(a[1] - b[1]))


def chebyshev_distance(a: tuple[int, int], b: tuple[int, int]) -> float:
    """Chebyshev distance heuristic. Admissible for 8-directional movement."""
    return float(max(abs(a[0] - b[0]), abs(a[1] - b[1])))


def euclidean_distance(a: tuple[int, int], b: tuple[int, int]) -> float:
    """Euclidean distance heuristic. Admissible for any movement type."""
    return float(((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5)


def default_heuristic(a: tuple[int, int], b: tuple[int, int]) -> float:
    """Default heuristic: Manhattan (4-dir) or Chebyshev (8-dir)."""
    if USE_DIAGONAL:
        return chebyshev_distance(a, b)
    return manhattan_distance(a, b)


class AStar(BasePathfinder):
    """A* search algorithm with configurable heuristic.

    Uses f = g + h where the heuristic is Manhattan distance by default.

    Args:
        heuristic: Function that estimates cost between two positions.
    """

    def __init__(
        self,
        heuristic: Callable[
            [tuple[int, int], tuple[int, int]], float
        ] = default_heuristic,
    ) -> None:
        super().__init__()
        self.heuristic = heuristic

    def _search(
        self,
        grid: "Grid",  # type: ignore[name-defined]  # noqa: F821
        start: tuple[int, int],
        goal: tuple[int, int],
    ) -> PathfinderResult:
        if start == goal:
            return PathfinderResult(
                path=[start],
                explored_order=[start],
                cost=0.0,
                nodes_expanded=0,
                max_frontier_size=0,
            )

        # Priority queue entries: (f_score, position)
        # f = g + h, where g is cost from start, h is heuristic to goal
        g_score: dict[tuple[int, int], float] = {start: 0.0}
        f_score: dict[tuple[int, int], float] = {
            start: self.heuristic(start, goal)
        }

        pq: list[tuple[float, tuple[int, int]]] = [
            (f_score[start], start)
        ]
        came_from: dict[tuple[int, int], Optional[tuple[int, int]]] = {start: None}
        explored_order: list[tuple[int, int]] = []
        max_frontier_size: int = 1

        while pq:
            _, current = heapq.heappop(pq)
            explored_order.append(current)

            if current == goal:
                path = self._reconstruct_path(came_from, current)
                return PathfinderResult(
                    path=path,
                    explored_order=explored_order,
                    cost=g_score[current],
                    nodes_expanded=len(explored_order),
                    max_frontier_size=max_frontier_size,
                )

            for neighbor in grid.neighbors(current):
                step_cost = grid.cost(neighbor)
                tentative_g = g_score[current] + step_cost

                if tentative_g < g_score.get(neighbor, float("inf")):
                    came_from[neighbor] = current
                    g_score[neighbor] = tentative_g
                    f = tentative_g + self.heuristic(neighbor, goal)
                    f_score[neighbor] = f
                    heapq.heappush(pq, (f, neighbor))
                    max_frontier_size = max(max_frontier_size, len(pq))

        # No path found
        return PathfinderResult(
            path=None,
            explored_order=explored_order,
            cost=0.0,
            nodes_expanded=len(explored_order),
            max_frontier_size=max_frontier_size,
        )

    @staticmethod
    def _reconstruct_path(
        came_from: dict[tuple[int, int], Optional[tuple[int, int]]],
        current: tuple[int, int],
    ) -> list[tuple[int, int]]:
        """Reconstruct the path from start to current using came_from map."""
        path: list[tuple[int, int]] = []
        while current is not None:
            path.append(current)
            current = came_from[current]
        path.reverse()
        return path
