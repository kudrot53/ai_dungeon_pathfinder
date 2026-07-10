"""
DFS (Depth-First Search) pathfinding algorithm.

Uses a LIFO stack. NOT optimal — included as a baseline for comparison.
Included to demonstrate that depth-first search can find a path quickly
but does not guarantee the shortest path. O(V + E) time complexity.

Note: DFS is NOT optimal for pathfinding. It may find a long, winding path
even when a shorter path exists. It is included here as a baseline comparison.
"""

from __future__ import annotations

from typing import Optional

from core.pathfinding.base import BasePathfinder, PathfinderResult


class DFS(BasePathfinder):
    """Depth-First Search pathfinding algorithm.

    Uses a stack (LIFO). Explores as deep as possible along each branch
    before backtracking. NOT optimal — does not guarantee shortest path.

    Time: O(V + E), Space: O(V) in worst case.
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

        visited: set[tuple[int, int]] = set()
        came_from: dict[tuple[int, int], Optional[tuple[int, int]]] = {start: None}
        # Stack entries: (position, iterator_index) for iterative DFS
        stack: list[tuple[int, int]] = [start]
        explored_order: list[tuple[int, int]] = []
        max_frontier_size: int = 1

        while stack:
            current = stack.pop()

            if current in visited:
                continue

            visited.add(current)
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

            # Push neighbors in reverse order so first neighbor is explored first
            neighbors = list(grid.neighbors(current))
            for neighbor in reversed(neighbors):
                if neighbor not in visited and neighbor not in stack:
                    came_from[neighbor] = current
                    stack.append(neighbor)
                    max_frontier_size = max(max_frontier_size, len(stack))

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
