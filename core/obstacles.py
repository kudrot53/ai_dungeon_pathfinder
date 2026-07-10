"""
Moving enemy/obstacle manager.

Spawns 1-3 enemies that patrol using a simple back-and-forth walk
on open cells. Enemies never walk on walls or on the agent's current cell.
Exposes positions so the pathfinder can treat enemy cells as blocked.
"""

from __future__ import annotations

import random
from typing import Optional

from config import ENEMY_COUNT, ENEMY_MOVE_INTERVAL
from core.grid import Grid


class Enemy:
    """A single enemy that patrols the dungeon.

    Each enemy follows a simple back-and-forth random walk:
    picks a random walkable neighbor (not the agent's cell) and moves there.
    """

    def __init__(self, start_pos: tuple[int, int]) -> None:
        self.position: tuple[int, int] = start_pos
        self._last_pos: Optional[tuple[int, int]] = None

    def update(self, grid: Grid, agent_pos: tuple[int, int]) -> None:
        """Move the enemy one step along its patrol path.

        The enemy picks a random walkable neighbor that isn't the agent's
        current cell and isn't the cell it just came from (to avoid
        immediate backtracking).
        """
        neighbors = list(grid.neighbors(self.position))
        # Filter out the agent's position and the previous position
        valid_moves = [
            n
            for n in neighbors
            if n != agent_pos and n != self._last_pos
        ]
        if not valid_moves:
            valid_moves = [n for n in neighbors if n != agent_pos]
        if not valid_moves:
            return  # Stuck, stay put

        self._last_pos = self.position
        self.position = random.choice(valid_moves)


class ObstacleManager:
    """Manages a collection of moving enemy obstacles.

    Spawns enemies at random open cells on the grid and updates them
    each game tick. Provides the set of enemy positions so the grid
    can mark them as temporarily blocked.
    """

    def __init__(self, count: int = ENEMY_COUNT) -> None:
        self.count: int = count
        self.enemies: list[Enemy] = []
        self._frame_counter: int = 0

    def spawn(self, grid: Grid, agent_pos: tuple[int, int]) -> None:
        """Spawn enemies at random open cells not occupied by the agent."""
        self.enemies.clear()
        open_cells: list[tuple[int, int]] = [
            (r, c)
            for r in range(grid.rows)
            for c in range(grid.cols)
            if grid.data[r, c] != 1 and (r, c) != agent_pos and (r, c) != grid.goal
        ]

        if not open_cells:
            return

        spawn_positions = random.sample(
            open_cells,
            min(self.count, len(open_cells)),
        )

        for pos in spawn_positions:
            self.enemies.append(Enemy(pos))

    def update(self, grid: Grid, agent_pos: tuple[int, int]) -> None:
        """Update all enemy positions (called periodically)."""
        self._frame_counter += 1
        if self._frame_counter % ENEMY_MOVE_INTERVAL != 0:
            return
        for enemy in self.enemies:
            enemy.update(grid, agent_pos)

    def get_positions(self) -> set[tuple[int, int]]:
        """Return the set of all current enemy positions."""
        return {e.position for e in self.enemies}

    def sync_blocked(self, grid: Grid) -> None:
        """Sync the grid's blocked positions with current enemy positions."""
        grid.reset_blocked()
        for pos in self.get_positions():
            grid.set_blocked(pos)
