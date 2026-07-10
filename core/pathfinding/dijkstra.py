"""
Dijkstra's algorithm for pathfinding.

Uses a priority queue (heapq) ordered by cumulative cost from the start.
Respects terrain costs from the grid, so it finds the cheapest path
when cells have varying movement costs.

Time: O((V + E) log V) with binary heap.
"""

from __future__ import annotations

import heapq
from typing import Optional

from core.pathfinding.base import BasePathfinder, PathfinderResult


class Dijkstra(BasePathfinder):
    """Dijkstra's algorithm for weighted pathfinding.

    Uses a min-heap priority queue, ordered by the cumulative path cost `g`.
    Guarantees the shortest path in terms of actual movement cost when
    edge costs are non-negative. Respects terrain cost variations.

    Time: O((V + E) log V), Space: O(V).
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

        # Priority queue entries: (cumulative_cost, position)
        pq: list[tuple[float, tuple[int, int]]] = [(0.0, start)]
        came_from: dict[tuple[int, int], Optional[tuple[int, int]]] = {start: None}
        cost_so_far: dict[tuple[int, int], float] = {start: 0.0}
        explored_order: list[tuple[int, int]] = []
        max_frontier_size: int = 1

        while pq:
            current_cost, current = heapq.heappop(pq)
            explored_order.append(current)

            if current == goal:
                path = self._reconstruct_path(came_from, current)
                return PathfinderResult(
                    path=path,
                    explored_order=explored_order,
                    cost=current_cost,
                    nodes_expanded=len(explored_order),
                    max_frontier_size=max_frontier_size,
                )

            # Skip if we've found a better path to this node already
            if current_cost > cost_so_far.get(current, float("inf")):
                continue

            for neighbor in grid.neighbors(current):
                step_cost = grid.cost(neighbor)
                new_cost = current_cost + step_cost

                if new_cost < cost_so_far.get(neighbor, float("inf")):
                    cost_so_far[neighbor] = new_cost
                    came_from[neighbor] = current
                    heapq.heappush(pq, (new_cost, neighbor))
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
