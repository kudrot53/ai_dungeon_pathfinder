"""
Procedural dungeon generation in two modes:
1. Randomized DFS maze carving (perfect maze, thin corridors)
2. Room + corridor generation using random-rooms-then-connect approach

After generation, always validates solvability using BFS from start to goal.
"""

from __future__ import annotations

import random
from collections import deque

import numpy as np

from config import (
    FAR_CANDIDATE_COUNT,
    GRID_COLS,
    GRID_ROWS,
    HIGH_COST_PATCH_COUNT,
    HIGH_COST_PATCH_SIZE,
    MAX_ROOM_SIZE,
    MIN_ROOM_SIZE,
    ROOM_ATTEMPT_COUNT,
)
from core.grid import Grid


def _validate_solvable(grid: Grid) -> bool:
    """BFS from start to goal to check solvability."""
    visited: set[tuple[int, int]] = {grid.start}
    queue: deque[tuple[int, int]] = deque([grid.start])
    while queue:
        current = queue.popleft()
        if current == grid.goal:
            return True
        # Use raw neighbor check (ignore temporary blocks, only check walls)
        r, c = current
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nr, nc = r + dr, c + dc
            npos = (nr, nc)
            if grid.in_bounds(npos) and npos not in visited:
                # Only check for walls, not blocked positions
                if grid.data[nr, nc] != 1:
                    visited.add(npos)
                    queue.append(npos)
    return False


def _carve_guaranteed_path(grid: Grid) -> None:
    """Carve a straight-ish guaranteed path from start to goal using BFS carving."""
    visited: set[tuple[int, int]] = {grid.start}
    came_from: dict[tuple[int, int], tuple[int, int]] = {grid.start: grid.start}
    queue: deque[tuple[int, int]] = deque([grid.start])
    found = False
    while queue and not found:
        current = queue.popleft()
        r, c = current
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nr, nc = r + dr, c + dc
            npos = (nr, nc)
            if grid.in_bounds(npos) and npos not in visited:
                visited.add(npos)
                came_from[npos] = current
                queue.append(npos)
                if npos == grid.goal:
                    found = True
                    break
    # Carve the path
    if found:
        current = grid.goal
        while current != grid.start:
            r, c = current
            if grid.data[r, c] == 1:  # wall
                grid.data[r, c] = 0  # carve
            current = came_from[current]


def generate_maze(
    rows: int = GRID_ROWS,
    cols: int = GRID_COLS,
) -> Grid:
    """Generate a perfect maze using randomized DFS (recursive backtracker).

    Algorithm:
        - Start with all walls.
        - Pick a random starting cell, mark it as a passage.
        - Randomly select an unvisited neighbor, carve a passage to it, recurse.
        - Backtrack when no unvisited neighbors remain.
    """
    grid = Grid(rows, cols)
    # Start with all walls
    grid.data.fill(1)

    # Pick a random odd cell to start carving (ensures even spacing)
    start_r = random.randrange(1, rows, 2) if rows > 2 else 1
    start_c = random.randrange(1, cols, 2) if cols > 2 else 1

    stack: list[tuple[int, int]] = [(start_r, start_c)]
    grid.data[start_r, start_c] = 0  # mark as passage

    while stack:
        r, c = stack[-1]
        # Find unvisited neighbors (2 cells away, since walls are between)
        neighbors: list[tuple[int, int, int, int]] = []
        for dr, dc in [(-2, 0), (2, 0), (0, -2), (0, 2)]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid.data[nr, nc] == 1:
                neighbors.append((nr, nc, r + dr // 2, c + dc // 2))

        if neighbors:
            nr, nc, wr, wc = random.choice(neighbors)
            grid.data[wr, wc] = 0  # carve wall between
            grid.data[nr, nc] = 0  # carve neighbor
            stack.append((nr, nc))
        else:
            stack.pop()

    # Place start and goal at opposite ends
    grid.start = (0, 0)
    grid.goal = (rows - 1, cols - 1)
    # Ensure start and goal are open
    grid.data[grid.start] = 0
    grid.data[grid.goal] = 0

    # Verify solvability; carve guaranteed path if needed
    if not _validate_solvable(grid):
        _carve_guaranteed_path(grid)

    _place_cost_patches(grid)
    return grid


def _generate_rooms(
    rows: int,
    cols: int,
) -> list[tuple[int, int, int, int]]:
    """Generate non-overlapping rooms using random placement."""
    rooms: list[tuple[int, int, int, int]] = []  # (r1, c1, r2, c2) inclusive
    for _ in range(ROOM_ATTEMPT_COUNT):
        w = random.randint(MIN_ROOM_SIZE, MAX_ROOM_SIZE)
        h = random.randint(MIN_ROOM_SIZE, MAX_ROOM_SIZE)
        r = random.randint(1, rows - h - 1)
        c = random.randint(1, cols - w - 1)
        # Check overlap (add 1 cell padding between rooms)
        too_close = False
        for rr1, cc1, rr2, cc2 in rooms:
            if not (r + h + 1 < rr1 or r > rr2 + 1 or c + w + 1 < cc1 or c > cc2 + 1):
                too_close = True
                break
        if not too_close:
            rooms.append((r, c, r + h - 1, c + w - 1))
    return rooms


def _connect_rooms(
    grid: Grid,
    rooms: list[tuple[int, int, int, int]],
) -> None:
    """Connect rooms by carving L-shaped corridors between room centers."""
    if len(rooms) < 2:
        return

    # Sort rooms by their connection order (spatial proximity)
    centers: list[tuple[int, int]] = [
        ((r1 + r2) // 2, (c1 + c2) // 2) for r1, c1, r2, c2 in rooms
    ]

    # Connect each room to the next closest one that isn't already connected
    connected = [0]
    while len(connected) < len(rooms):
        best_dist = float("inf")
        best_pair: tuple[int, int] = (0, 0)
        for i in connected:
            for j in range(len(rooms)):
                if j not in connected:
                    dist = abs(centers[i][0] - centers[j][0]) + abs(centers[i][1] - centers[j][1])
                    if dist < best_dist:
                        best_dist = dist
                        best_pair = (i, j)
        i, j = best_pair
        _carve_l_corridor(grid, centers[i], centers[j])
        connected.append(j)


def _carve_l_corridor(grid: Grid, a: tuple[int, int], b: tuple[int, int]) -> None:
    """Carve an L-shaped corridor between two points."""
    r1, c1 = a
    r2, c2 = b

    # Randomly choose horizontal-first or vertical-first
    if random.random() < 0.5:
        # Horizontal then vertical
        for c in range(min(c1, c2), max(c1, c2) + 1):
            if grid.in_bounds((r1, c)):
                grid.data[r1, c] = 0
        for r in range(min(r1, r2), max(r1, r2) + 1):
            if grid.in_bounds((r, c2)):
                grid.data[r, c2] = 0
    else:
        # Vertical then horizontal
        for r in range(min(r1, r2), max(r1, r2) + 1):
            if grid.in_bounds((r, c1)):
                grid.data[r, c1] = 0
        for c in range(min(c1, c2), max(c1, c2) + 1):
            if grid.in_bounds((r2, c)):
                grid.data[r2, c] = 0


def generate_rooms_and_corridors(
    rows: int = GRID_ROWS,
    cols: int = GRID_COLS,
) -> Grid:
    """Generate a dungeon-like map with open rooms linked by corridors.

    Uses random room placement then connects them via L-shaped corridors.
    """
    grid = Grid(rows, cols)
    # Start with all walls
    grid.data.fill(1)

    rooms = _generate_rooms(rows, cols)

    # Carve rooms into the grid
    for r1, c1, r2, c2 in rooms:
        grid.data[r1 : r2 + 1, c1 : c2 + 1] = 0

    # Connect rooms with corridors
    _connect_rooms(grid, rooms)

    # Place start and goal at opposite extremes
    grid.start = (0, 0)
    grid.goal = (rows - 1, cols - 1)
    grid.data[grid.start] = 0
    grid.data[grid.goal] = 0

    # Verify solvability
    if not _validate_solvable(grid):
        _carve_guaranteed_path(grid)

    _place_cost_patches(grid)
    return grid


def _place_cost_patches(grid: Grid) -> None:
    """Place 1-3 patches of higher-cost terrain on walkable cells."""
    open_cells: list[tuple[int, int]] = []
    for r in range(grid.rows):
        for c in range(grid.cols):
            if grid.data[r, c] == 0:
                open_cells.append((r, c))

    if not open_cells:
        return

    patch_count = random.randint(1, 3) if HIGH_COST_PATCH_COUNT > 0 else 0

    for _ in range(min(patch_count, 3)):
        center = random.choice(open_cells)
        cr, cc = center
        terrain_type = random.choice([2, 3, 4])
        # Place a small patch around the center
        for dr in range(-HIGH_COST_PATCH_SIZE // 2, HIGH_COST_PATCH_SIZE // 2 + 1):
            for dc in range(-HIGH_COST_PATCH_SIZE // 2, HIGH_COST_PATCH_SIZE // 2 + 1):
                nr, nc = cr + dr, cc + dc
                if grid.in_bounds((nr, nc)) and grid.data[nr, nc] == 0:
                    grid.data[nr, nc] = terrain_type


def generate_dungeon(
    maze_mode: bool = True,
    rows: int = GRID_ROWS,
    cols: int = GRID_COLS,
) -> Grid:
    """Generate a dungeon using the specified mode.

    Args:
        maze_mode: If True, generate a perfect maze. If False, generate rooms + corridors.
        rows: Number of grid rows.
        cols: Number of grid columns.

    Returns:
        A Grid instance with a solvable dungeon.
    """
    grid: Grid
    if maze_mode:
        grid = generate_maze(rows, cols)
    else:
        grid = generate_rooms_and_corridors(rows, cols)

    # Place start and goal far apart
    _place_far_apart(grid)

    # Final validation
    if not _validate_solvable(grid):
        _carve_guaranteed_path(grid)
        if not _validate_solvable(grid):
            # If still unsolvable, regenerate (rare edge case)
            return generate_dungeon(maze_mode, rows, cols)

    return grid


def _place_far_apart(grid: Grid) -> None:
    """Place start and goal on open cells far from each other."""
    open_cells: list[tuple[int, int]] = [
        (r, c)
        for r in range(grid.rows)
        for c in range(grid.cols)
        if grid.data[r, c] != 1
    ]

    if len(open_cells) < 2:
        grid.start = (0, 0)
        grid.goal = (min(grid.rows - 1, 1), min(grid.cols - 1, 1))
        grid.data[grid.start] = 0
        grid.data[grid.goal] = 0
        return

    # Sample candidates for start
    start_candidates = random.sample(
        open_cells,
        min(FAR_CANDIDATE_COUNT, len(open_cells)),
    )
    grid.start = random.choice(start_candidates)

    # Pick goal that's far from start
    best_goal = grid.start
    best_dist = -1
    goal_candidates = random.sample(
        open_cells,
        min(FAR_CANDIDATE_COUNT, len(open_cells)),
    )
    for pos in goal_candidates:
        if pos == grid.start:
            continue
        dist = abs(pos[0] - grid.start[0]) + abs(pos[1] - grid.start[1])
        if dist > best_dist:
            best_dist = dist
            best_goal = pos

    grid.goal = best_goal
