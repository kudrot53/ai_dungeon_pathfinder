"""
Configuration constants for AI Dungeon Pathfinder.

All game-wide constants live here. No global mutable state outside this module.
"""

# Grid dimensions
GRID_ROWS: int = 50
GRID_COLS: int = 50

# Rendering
CELL_SIZE: int = 14
INFO_PANEL_WIDTH: int = 300
WINDOW_WIDTH: int = GRID_COLS * CELL_SIZE + INFO_PANEL_WIDTH
WINDOW_HEIGHT: int = GRID_ROWS * CELL_SIZE
FPS: int = 60

# Terrain types (grid cell values)
FLOOR: int = 0
WALL: int = 1
HIGH_COST_1: int = 2   # cost 2
HIGH_COST_2: int = 3   # cost 3
HIGH_COST_3: int = 4   # cost 5

# Terrain cost mapping
TERRAIN_COST: dict[int, float] = {
    FLOOR: 1.0,
    WALL: float("inf"),
    HIGH_COST_1: 2.0,
    HIGH_COST_2: 3.0,
    HIGH_COST_3: 5.0,
}

# Colors (R, G, B)
COLOR_FLOOR: tuple[int, int, int] = (240, 240, 220)
COLOR_WALL: tuple[int, int, int] = (40, 40, 50)
COLOR_HIGH_COST_1: tuple[int, int, int] = (180, 200, 160)
COLOR_HIGH_COST_2: tuple[int, int, int] = (160, 180, 130)
COLOR_HIGH_COST_3: tuple[int, int, int] = (130, 160, 100)
COLOR_START: tuple[int, int, int] = (50, 200, 50)
COLOR_GOAL: tuple[int, int, int] = (220, 50, 50)
COLOR_AGENT: tuple[int, int, int] = (50, 120, 220)
COLOR_ENEMY: tuple[int, int, int] = (220, 80, 80)
COLOR_EXPLORED: tuple[int, int, int] = (200, 220, 255)
COLOR_FRONTIER: tuple[int, int, int] = (255, 255, 150)
COLOR_PATH: tuple[int, int, int] = (50, 180, 255)
COLOR_REPLAN: tuple[int, int, int] = (255, 200, 50)
COLOR_BUTTON_BG: tuple[int, int, int] = (60, 60, 80)
COLOR_BUTTON_HOVER: tuple[int, int, int] = (90, 90, 120)
COLOR_BUTTON_TEXT: tuple[int, int, int] = (240, 240, 240)
COLOR_HUD_BG: tuple[int, int, int] = (30, 30, 45)
COLOR_HUD_TEXT: tuple[int, int, int] = (220, 220, 240)
COLOR_GRID_LINE: tuple[int, int, int] = (200, 200, 180)

# Dungeon generation
MAZE_MODE: bool = True  # True = maze, False = room+corridor
ROOM_ATTEMPT_COUNT: int = 50
MIN_ROOM_SIZE: int = 4
MAX_ROOM_SIZE: int = 10
HIGH_COST_PATCH_COUNT: int = 2
HIGH_COST_PATCH_SIZE: int = 3
FAR_CANDIDATE_COUNT: int = 20

# Pathfinding
USE_DIAGONAL: bool = False  # 4-directional by default
ANIMATION_SPEED_EXPLORE: int = 20    # cells revealed per frame during explore
ANIMATION_SPEED_STEP: int = 10       # cells revealed per frame during path highlight

# Agent movement
AGENT_MOVE_DELAY: int = 6  # frames between agent steps

# Enemies
ENEMY_COUNT: int = 2
ENEMY_MOVE_INTERVAL: int = 8  # frames between enemy moves

# Benchmark
BENCHMARK_MAP_COUNT: int = 20
BENCHMARK_SIZES: list[list[int]] = [[20, 20], [50, 50], [100, 100]]
