"""
BFS (Breadth-First Search) pathfinding algorithm.

Uses a FIFO queue. Finds the shortest path in terms of number of steps
(unweighted). Optimal for unweighted grids. O(V + E) time complexity.
"""

from __future__ import annotations

from collections import deque
from typing import Optional

from core.pathfinding.base import BasePathfinder, PathfinderResult


class BFS(BasePathfinder):
    """Breadth-First Search pathfinding algorithm.

    Explores nodes in order of their distance from the start.
    Guarantees the shortest path (fewest steps) in unweighted grids.
    Time: O(V + E), Space: O(V).
    """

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

        visited: set[tuple[int, int]] = {start}
        came_from: dict[tuple[int, int], Optional[tuple[int, int]]] = {start: None}
        frontier: deque[tuple[int, int]] = deque([start])
        explored_order: list[tuple[int, int]] = []
        max_frontier_size: int = 1

        while frontier:
            current = frontier.popleft()
            explored_order.append(current)

            if current == goal:
                path = self._reconstruct_path(came_from, current)
                cost = float(len(path) - 1)
                return PathfinderResult(
                    path=path,
                    explored_order=explored_order,
                    cost=cost,
                    nodes_expanded=len(explored_order),
                    max_frontier_size=max_frontier_size,
                )

            for neighbor in grid.neighbors(current):
                if neighbor not in visited:
                    visited.add(neighbor)
                    came_from[neighbor] = current
                    frontier.append(neighbor)
                    max_frontier_size = max(max_frontier_size, len(frontier))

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
