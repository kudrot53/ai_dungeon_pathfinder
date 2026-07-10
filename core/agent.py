"""
Agent controller: moves along a computed path, detects blocks, and replans.

The agent holds a current position, a path to follow, and a reference
to the chosen pathfinding algorithm. Each call to step() moves the agent
one cell along the path. Before each move, it checks whether the next cell
is still walkable (not occupied by an enemy). If blocked, it triggers
an immediate replan from the agent's current position to the goal.
"""

from __future__ import annotations

from typing import Optional

from core.grid import Grid
from core.pathfinding.base import BasePathfinder, PathfinderResult


class Agent:
    """Agent that navigates the dungeon using a pathfinding algorithm.

    Attributes:
        position: Current (row, col) position of the agent.
        path: List of (row, col) from current position to goal, or None.
        pathfinder: The current pathfinding algorithm instance.
        goal: The target (row, col) position.
        replan_count: Number of times the agent has replanned.
        result: The latest PathfinderResult from the last path computation.
        moving: Whether the agent is actively moving along the path.
        busy_replanning: Whether a replan is currently in progress.
    """

    def __init__(
        self,
        start: tuple[int, int],
        goal: tuple[int, int],
        pathfinder: BasePathfinder,
    ) -> None:
        self.position: tuple[int, int] = start
        self.goal: tuple[int, int] = goal
        self.pathfinder: BasePathfinder = pathfinder
        self.path: Optional[list[tuple[int, int]]] = None
        self.replan_count: int = 0
        self.result: Optional[PathfinderResult] = None
        self.moving: bool = False
        self.busy_replanning: bool = False
        self.path_progress: int = 0  # Index into path for next step

    def set_pathfinder(self, pathfinder: BasePathfinder) -> None:
        """Change the pathfinding algorithm and recompute the path."""
        self.pathfinder = pathfinder
        self.replan_count = 0

    def compute_initial_path(self, grid: Grid) -> PathfinderResult:
        """Compute the initial path from current position to goal."""
        return self._compute_path(grid)

    def _compute_path(self, grid: Grid) -> PathfinderResult:
        """Compute a new path from current position to goal."""
        result = self.pathfinder.find_path(grid, self.position, self.goal)
        self.result = result
        self.path = result.path
        self.path_progress = 0
        if self.path is not None and len(self.path) > 0:
            self.moving = True
            self.path_progress = 0
        else:
            self.moving = False
        return result

    def step(self, grid: Grid) -> Optional[tuple[int, int]]:
        """Move the agent one cell along its path per call.

        Before moving, checks if the next cell is still walkable.
        If blocked, triggers a replan.

        Returns:
            The new position after stepping, or None if no move was made.
        """
        if not self.moving or self.path is None:
            return None

        if self.path_progress >= len(self.path) - 1:
            # Agent has reached the goal
            self.moving = False
            return self.position

        next_pos = self.path[self.path_progress + 1]

        # Check if next cell is still walkable (not blocked by enemy)
        if not grid.is_walkable(next_pos):
            # Replan from current position
            self.busy_replanning = True
            self.replan_count += 1
            self._compute_path(grid)
            self.busy_replanning = False
            if self.path is None or len(self.path) < 2:
                self.moving = False
                return self.position
            next_pos = self.path[1]  # New first step after replan
            self.path_progress = 0

        # Move to next cell
        self.path_progress += 1
        self.position = self.path[self.path_progress]

        # Check if we've reached the goal after moving
        if self.path_progress >= len(self.path) - 1:
            self.moving = False

        return self.position

    def is_replanning(self) -> bool:
        """Return True if the agent is currently replanning."""
        return self.busy_replanning
