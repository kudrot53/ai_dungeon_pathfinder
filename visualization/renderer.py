"""
Renderer: draws the grid, walls, explored nodes, path, agent, and enemies.

Uses Pygame for all rendering operations.
"""

from __future__ import annotations

from typing import Optional

import pygame

from config import (
    CELL_SIZE,
    COLOR_AGENT,
    COLOR_ENEMY,
    COLOR_EXPLORED,
    COLOR_FRONTIER,
    COLOR_GOAL,
    COLOR_GRID_LINE,
    COLOR_HUD_BG,
    COLOR_HUD_TEXT,
    COLOR_PATH,
    COLOR_REPLAN,
    COLOR_START,
    COLOR_WALL,
    GRID_COLS,
    GRID_ROWS,
    INFO_PANEL_WIDTH,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
)
from core.grid import Grid


class Renderer:
    """Pygame-based renderer for the dungeon simulation."""

    def __init__(self, screen: pygame.Surface) -> None:
        self.screen: pygame.Surface = screen
        self.font_small: pygame.font.Font = pygame.font.Font(None, 18)
        self.font_medium: pygame.font.Font = pygame.font.Font(None, 24)
        self.font_large: pygame.font.Font = pygame.font.Font(None, 32)

    def draw_grid(
        self,
        grid: Grid,
        explored: set[tuple[int, int]],
        frontier: set[tuple[int, int]],
        path: Optional[list[tuple[int, int]]],
        agent_pos: tuple[int, int],
        enemy_positions: set[tuple[int, int]],
        is_replanning: bool = False,
    ) -> None:
        """Draw the entire grid: terrain, explored cells, path, agent, enemies."""
        # Draw cells
        for r in range(grid.rows):
            for c in range(grid.cols):
                pos = (r, c)
                rect = pygame.Rect(
                    c * CELL_SIZE,
                    r * CELL_SIZE,
                    CELL_SIZE,
                    CELL_SIZE,
                )

                # Base terrain color
                color = grid.get_cost_color(pos)
                pygame.draw.rect(self.screen, color, rect)

                # Explored overlay
                if pos in explored and pos != grid.start and pos != grid.goal:
                    overlay = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
                    overlay.fill((*COLOR_EXPLORED, 100))
                    self.screen.blit(overlay, rect)

                # Frontier highlight
                if pos in frontier:
                    overlay = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
                    overlay.fill((*COLOR_FRONTIER, 80))
                    self.screen.blit(overlay, rect)

                # Grid lines
                if CELL_SIZE > 4:
                    pygame.draw.rect(
                        self.screen, COLOR_GRID_LINE, rect, 1
                    )

        # Draw start and goal markers
        self._draw_marker(grid.start, COLOR_START, "S")
        self._draw_marker(grid.goal, COLOR_GOAL, "G")

        # Draw path
        if path and len(path) > 1:
            path_color = COLOR_REPLAN if is_replanning else COLOR_PATH
            for i, pos in enumerate(path):
                if pos == grid.start or pos == grid.goal:
                    continue
                pr, pc = pos
                rect = pygame.Rect(
                    pc * CELL_SIZE, pr * CELL_SIZE, CELL_SIZE, CELL_SIZE
                )
                alpha = 180 if i > 0 else 255
                overlay = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
                overlay.fill((*path_color, alpha))
                self.screen.blit(overlay, rect)

        # Draw enemies
        for epos in enemy_positions:
            self._draw_circle(epos, COLOR_ENEMY, CELL_SIZE // 2 - 1)

        # Draw agent
        self._draw_circle(agent_pos, COLOR_AGENT, CELL_SIZE // 2 + 1)

        # Draw info panel background
        panel_rect = pygame.Rect(
            GRID_COLS * CELL_SIZE, 0, INFO_PANEL_WIDTH, WINDOW_HEIGHT
        )
        pygame.draw.rect(self.screen, COLOR_HUD_BG, panel_rect)

    def _draw_marker(
        self, pos: tuple[int, int], color: tuple[int, int, int], label: str
    ) -> None:
        """Draw a colored cell with a text label."""
        r, c = pos
        rect = pygame.Rect(c * CELL_SIZE, r * CELL_SIZE, CELL_SIZE, CELL_SIZE)
        pygame.draw.rect(self.screen, color, rect)
        if CELL_SIZE >= 10:
            text = self.font_small.render(label, True, (255, 255, 255))
            text_rect = text.get_rect(center=rect.center)
            self.screen.blit(text, text_rect)

    def _draw_circle(
        self, pos: tuple[int, int], color: tuple[int, int, int], radius: int
    ) -> None:
        """Draw a filled circle on the given grid cell."""
        r, c = pos
        center = (
            c * CELL_SIZE + CELL_SIZE // 2,
            r * CELL_SIZE + CELL_SIZE // 2,
        )
        pygame.draw.circle(self.screen, color, center, radius)

    def draw_hud(
        self,
        algorithm_name: str,
        nodes_expanded: int,
        path_length: int,
        path_cost: float,
        time_taken: float,
        replan_count: int,
        map_mode: str,
        status: str,
    ) -> None:
        """Draw the HUD panel on the right side of the screen."""
        x_offset = GRID_COLS * CELL_SIZE + 15
        y_offset = 15
        line_height = 28

        # Title
        title = self.font_medium.render("AI Dungeon", True, COLOR_HUD_TEXT)
        self.screen.blit(title, (x_offset, y_offset))
        y_offset += 30

        title2 = self.font_medium.render("Pathfinder", True, COLOR_HUD_TEXT)
        self.screen.blit(title2, (x_offset, y_offset))
        y_offset += 40

        # Status
        status_text = self.font_small.render(
            f"Status: {status}", True, COLOR_HUD_TEXT
        )
        self.screen.blit(status_text, (x_offset, y_offset))
        y_offset += line_height

        # Algorithm
        algo_text = self.font_small.render(
            f"Algorithm: {algorithm_name}", True, COLOR_HUD_TEXT
        )
        self.screen.blit(algo_text, (x_offset, y_offset))
        y_offset += line_height

        # Map mode
        mode_text = self.font_small.render(
            f"Map: {map_mode}", True, COLOR_HUD_TEXT
        )
        self.screen.blit(mode_text, (x_offset, y_offset))
        y_offset += line_height + 10

        # Stats header
        stats_header = self.font_small.render("--- Stats ---", True, COLOR_HUD_TEXT)
        self.screen.blit(stats_header, (x_offset, y_offset))
        y_offset += line_height

        # Nodes expanded
        nodes_text = self.font_small.render(
            f"Nodes Expanded: {nodes_expanded}", True, COLOR_HUD_TEXT
        )
        self.screen.blit(nodes_text, (x_offset, y_offset))
        y_offset += line_height

        # Path length
        length_text = self.font_small.render(
            f"Path Length: {path_length}", True, COLOR_HUD_TEXT
        )
        self.screen.blit(length_text, (x_offset, y_offset))
        y_offset += line_height

        # Path cost
        cost_text = self.font_small.render(
            f"Path Cost: {path_cost:.2f}", True, COLOR_HUD_TEXT
        )
        self.screen.blit(cost_text, (x_offset, y_offset))
        y_offset += line_height

        # Time
        time_text = self.font_small.render(
            f"Time: {time_taken:.4f}s", True, COLOR_HUD_TEXT
        )
        self.screen.blit(time_text, (x_offset, y_offset))
        y_offset += line_height

        # Replan count
        replan_text = self.font_small.render(
            f"Replans: {replan_count}", True, COLOR_HUD_TEXT
        )
        self.screen.blit(replan_text, (x_offset, y_offset))
        y_offset += line_height + 10

        # Controls
        controls_header = self.font_small.render(
            "--- Controls ---", True, COLOR_HUD_TEXT
        )
        self.screen.blit(controls_header, (x_offset, y_offset))
        y_offset += line_height

        controls = [
            "1: BFS",
            "2: DFS",
            "3: Dijkstra",
            "4: A*",
            "R: Regenerate",
            "M: Toggle Map Mode",
            "SPACE: Start/Pause",
            "B: Benchmark",
            "ESC: Quit",
        ]
        for ctrl in controls:
            ctrl_text = self.font_small.render(ctrl, True, COLOR_HUD_TEXT)
            self.screen.blit(ctrl_text, (x_offset + 5, y_offset))
            y_offset += 22

    def draw_benchmark_overlay(
        self,
        results: list[dict],
    ) -> None:
        """Draw benchmark results overlay on the grid area."""
        # Dim the grid
        overlay = pygame.Surface(
            (GRID_COLS * CELL_SIZE, WINDOW_HEIGHT), pygame.SRCALPHA
        )
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))

        # Draw results table
        center_x = GRID_COLS * CELL_SIZE // 2
        y_offset = 30

        title = self.font_large.render(
            "Benchmark Results", True, (255, 255, 255)
        )
        title_rect = title.get_rect(center=(center_x, y_offset))
        self.screen.blit(title, title_rect)
        y_offset += 50

        # Group by algorithm
        from collections import defaultdict

        groups: dict[str, list[dict]] = defaultdict(list)
        for r in results:
            groups[r["algorithm"]].append(r)

        for algo, res_list in groups.items():
            algo_title = self.font_medium.render(
                f"--- {algo} ---", True, (200, 200, 255)
            )
            self.screen.blit(algo_title, (center_x - 120, y_offset))
            y_offset += 28

            avg_nodes = sum(r["nodes_expanded"] for r in res_list) / len(res_list)
            avg_time = sum(r["time_taken"] for r in res_list) / len(res_list)
            avg_path = sum(r["path_length"] for r in res_list) / len(res_list)

            stats = [
                f"Maps solved: {sum(1 for r in res_list if r['success'])}/{len(res_list)}",
                f"Avg nodes expanded: {avg_nodes:.1f}",
                f"Avg time: {avg_time:.4f}s",
                f"Avg path length: {avg_path:.2f}",
            ]
            for stat in stats:
                stat_text = self.font_small.render(stat, True, (220, 220, 240))
                self.screen.blit(stat_text, (center_x - 100, y_offset))
                y_offset += 22

            y_offset += 10

        # Continue hint
        cont_text = self.font_small.render(
            "Press SPACE to close", True, (200, 200, 200)
        )
        cont_rect = cont_text.get_rect(center=(center_x, WINDOW_HEIGHT - 30))
        self.screen.blit(cont_text, cont_rect)

    def flash_message(
        self, message: str, duration_frames: int = 60
    ) -> None:
        """Display a flash message (e.g., 'No path found!')."""
        # This is handled by the game loop storing and displaying the message
        center_x = GRID_COLS * CELL_SIZE // 2
        center_y = WINDOW_HEIGHT // 2
        msg_text = self.font_large.render(message, True, (255, 100, 100))
        msg_rect = msg_text.get_rect(center=(center_x, center_y))

        # Background box
        bg_rect = msg_rect.inflate(20, 10)
        pygame.draw.rect(self.screen, (0, 0, 0, 200), bg_rect)
        self.screen.blit(msg_text, msg_rect)
