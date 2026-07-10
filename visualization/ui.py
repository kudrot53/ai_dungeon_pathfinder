"""
UI module: manages keyboard input, buttons, and the HUD overlay.

Provides the control layer between user input and the game state.
"""

from __future__ import annotations

from typing import Optional

import pygame

from config import (
    COLOR_BUTTON_BG,
    COLOR_BUTTON_HOVER,
    COLOR_BUTTON_TEXT,
    GRID_COLS,
    CELL_SIZE,
    INFO_PANEL_WIDTH,
    WINDOW_HEIGHT,
)


class Button:
    """A simple clickable button rendered on the info panel."""

    def __init__(
        self,
        x: int,
        y: int,
        width: int,
        height: int,
        text: str,
        action: str,
    ) -> None:
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.action = action
        self.is_hovered: bool = False

    def draw(self, screen: pygame.Surface, font: pygame.font.Font) -> None:
        """Draw the button on screen."""
        color = COLOR_BUTTON_HOVER if self.is_hovered else COLOR_BUTTON_BG
        pygame.draw.rect(screen, color, self.rect, border_radius=4)
        pygame.draw.rect(
            screen, (100, 100, 130), self.rect, 1, border_radius=4
        )
        text_surface = font.render(self.text, True, COLOR_BUTTON_TEXT)
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)

    def handle_event(self, event: pygame.event.Event) -> Optional[str]:
        """Handle mouse events. Returns the action string if clicked."""
        if event.type == pygame.MOUSEMOTION:
            self.is_hovered = self.rect.collidepoint(event.pos)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                return self.action
        return None


class UIManager:
    """Manages the UI state, keyboard input, and HUD display."""

    def __init__(self) -> None:
        self.selected_algorithm: int = 4  # Default to A*
        self.paused: bool = True
        self.show_benchmark_overlay: bool = False
        self.algorithm_names: dict[int, str] = {
            1: "BFS",
            2: "DFS",
            3: "Dijkstra",
            4: "A*",
        }
        self.flash_message: Optional[str] = None
        self.flash_timer: int = 0
        self.maze_mode: bool = True

    def handle_key(self, key: int) -> Optional[str]:
        """Handle a keyboard event. Returns an action string or None."""
        action_map: dict[int, str] = {
            pygame.K_1: "select_bfs",
            pygame.K_2: "select_dfs",
            pygame.K_3: "select_dijkstra",
            pygame.K_4: "select_astar",
            pygame.K_r: "regenerate",
            pygame.K_m: "toggle_mode",
            pygame.K_SPACE: "toggle_pause",
            pygame.K_b: "benchmark",
            pygame.K_ESCAPE: "quit",
        }
        return action_map.get(key)

    def get_selected_algorithm_name(self) -> str:
        """Get the name of the currently selected algorithm."""
        return self.algorithm_names.get(self.selected_algorithm, "A*")

    def set_algorithm(self, algo_num: int) -> None:
        """Set the selected algorithm (1-4)."""
        if algo_num in self.algorithm_names:
            self.selected_algorithm = algo_num

    def show_message(self, message: str, duration: int = 90) -> None:
        """Show a flash message for a given number of frames."""
        self.flash_message = message
        self.flash_timer = duration

    def update(self) -> None:
        """Update UI timers."""
        if self.flash_timer > 0:
            self.flash_timer -= 1
            if self.flash_timer == 0:
                self.flash_message = None

    def draw_buttons(
        self, screen: pygame.Surface, font: pygame.font.Font
    ) -> None:
        """Draw interactive buttons on the info panel (currently unused, using keyboard shortcuts)."""
        # Currently buttons are handled by keyboard shortcuts shown in the HUD
        pass
