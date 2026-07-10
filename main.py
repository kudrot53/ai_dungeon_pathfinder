"""
Entry point for the AI Dungeon Pathfinder application.

Launches a Pygame window showing an interactive dungeon simulation
where users can select pathfinding algorithms, generate dungeons,
and watch agents navigate with real-time visualization.

Usage:
    python main.py
"""

from __future__ import annotations

import sys
from typing import Optional

import pygame

from config import (
    FPS,
    GRID_COLS,
    GRID_ROWS,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
    ANIMATION_SPEED_EXPLORE,
    ANIMATION_SPEED_STEP,
    AGENT_MOVE_DELAY,
)
from core.agent import Agent
from core.dungeon_generator import generate_dungeon
from core.grid import Grid
from core.obstacles import ObstacleManager
from core.pathfinding.astar import AStar
from core.pathfinding.base import PathfinderResult
from core.pathfinding.bfs import BFS
from core.pathfinding.dfs import DFS
from core.pathfinding.dijkstra import Dijkstra
from visualization.renderer import Renderer
from visualization.ui import UIManager


def _get_pathfinder(algo_num: int):
    """Return a pathfinder instance for the given algorithm number (1-4)."""
    pathfinders = {
        1: BFS(),
        2: DFS(),
        3: Dijkstra(),
        4: AStar(),
    }
    return pathfinders.get(algo_num, AStar())


def _run_benchmark_mode(grid: Grid) -> list[dict]:
    """Run all algorithms on the current map and return results."""

    results: list[dict] = []
    algorithms = [
        ("BFS", BFS()),
        ("DFS", DFS()),
        ("Dijkstra", Dijkstra()),
        ("A*", AStar()),
    ]

    for name, algo in algorithms:
        result = algo.find_path(grid, grid.start, grid.goal)
        success = result.path is not None
        results.append({
            "algorithm": name,
            "path_length": len(result.path) - 1 if result.path else 0,
            "cost": result.cost,
            "nodes_expanded": result.nodes_expanded,
            "time_taken": result.time_taken,
            "max_frontier_size": result.max_frontier_size,
            "success": success,
        })

    return results


def main() -> None:
    """Main game loop."""
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("AI Dungeon Pathfinder")
    clock = pygame.time.Clock()

    # Initialize components
    renderer = Renderer(screen)
    ui = UIManager()

    # Generate initial dungeon
    grid: Grid = generate_dungeon(maze_mode=ui.maze_mode, rows=GRID_ROWS, cols=GRID_COLS)
    pathfinder = _get_pathfinder(ui.selected_algorithm)

    # Create agent and enemies
    agent = Agent(grid.start, grid.goal, pathfinder)
    agent.compute_initial_path(grid)

    obstacles = ObstacleManager()
    obstacles.spawn(grid, agent.position)
    obstacles.sync_blocked(grid)

    # Animation state
    explored: set[tuple[int, int]] = set()
    frontier: set[tuple[int, int]] = set()
    current_path: Optional[list[tuple[int, int]]] = agent.path
    explore_anim_index: int = 0
    path_anim_index: int = 0
    animating_explore: bool = False
    animating_path: bool = False
    agent_move_counter: int = 0
    run_completed: bool = False
    has_replanned: bool = False

    # Benchmark overlay
    benchmark_results: Optional[list[dict]] = None
    bench_algo_index: int = 0
    bench_results_list: list[dict] = []

    # Stats
    last_nodes_expanded: int = 0
    last_time_taken: float = 0.0

    # Status
    status: str = "Ready (press SPACE to start)"

    running = True
    while running:
        dt = clock.tick(FPS)

        # --- Event handling ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                break

            if event.type == pygame.KEYDOWN:
                action = ui.handle_key(event.key)

                if action == "quit":
                    running = False
                    break

                elif action == "regenerate":
                    grid = generate_dungeon(maze_mode=ui.maze_mode, rows=GRID_ROWS, cols=GRID_COLS)
                    pathfinder = _get_pathfinder(ui.selected_algorithm)
                    agent = Agent(grid.start, grid.goal, pathfinder)
                    agent.compute_initial_path(grid)
                    obstacles = ObstacleManager()
                    obstacles.spawn(grid, agent.position)
                    obstacles.sync_blocked(grid)
                    explored.clear()
                    frontier.clear()
                    current_path = agent.path
                    explore_anim_index = 0
                    path_anim_index = 0
                    animating_explore = False
                    animating_path = False
                    run_completed = False
                    has_replanned = False
                    benchmark_results = None
                    ui.show_benchmark_overlay = False
                    last_nodes_expanded = 0
                    last_time_taken = 0.0
                    status = "Regenerated (press SPACE to start)"

                elif action == "toggle_mode":
                    ui.maze_mode = not ui.maze_mode
                    mode_str = "Maze" if ui.maze_mode else "Rooms"
                    grid = generate_dungeon(maze_mode=ui.maze_mode, rows=GRID_ROWS, cols=GRID_COLS)
                    pathfinder = _get_pathfinder(ui.selected_algorithm)
                    agent = Agent(grid.start, grid.goal, pathfinder)
                    agent.compute_initial_path(grid)
                    obstacles = ObstacleManager()
                    obstacles.spawn(grid, agent.position)
                    obstacles.sync_blocked(grid)
                    explored.clear()
                    frontier.clear()
                    current_path = agent.path
                    explore_anim_index = 0
                    path_anim_index = 0
                    animating_explore = False
                    animating_path = False
                    run_completed = False
                    has_replanned = False
                    benchmark_results = None
                    ui.show_benchmark_overlay = False
                    last_nodes_expanded = 0
                    last_time_taken = 0.0
                    status = f"Map: {mode_str} (press SPACE)"

                elif action == "toggle_pause":
                    if ui.show_benchmark_overlay:
                        # Close benchmark overlay
                        ui.show_benchmark_overlay = False
                        benchmark_results = None
                        status = "Benchmark closed"
                    elif run_completed:
                        # Reset for new run
                        agent = Agent(grid.start, grid.goal, pathfinder)
                        agent.compute_initial_path(grid)
                        obstacles.spawn(grid, agent.position)
                        obstacles.sync_blocked(grid)
                        explored.clear()
                        frontier.clear()
                        current_path = agent.path
                        explore_anim_index = 0
                        path_anim_index = 0
                        animating_explore = False
                        animating_path = False
                        run_completed = False
                        has_replanned = False
                        last_nodes_expanded = 0
                        last_time_taken = 0.0
                        status = "Running..."
                    else:
                        ui.paused = not ui.paused
                        if not ui.paused:
                            status = "Running..."

                elif action == "benchmark":
                    if not ui.show_benchmark_overlay:
                        ui.paused = True
                        benchmark_results = _run_benchmark_mode(grid)
                        ui.show_benchmark_overlay = True
                        status = "Benchmark complete"
                    else:
                        ui.show_benchmark_overlay = False
                        benchmark_results = None
                        status = "Ready"

                elif action in ("select_bfs", "select_dfs", "select_dijkstra", "select_astar"):
                    algo_map = {
                        "select_bfs": 1,
                        "select_dfs": 2,
                        "select_dijkstra": 3,
                        "select_astar": 4,
                    }
                    algo_num = algo_map[action]
                    ui.set_algorithm(algo_num)
                    pathfinder = _get_pathfinder(algo_num)
                    agent.set_pathfinder(pathfinder)
                    agent.compute_initial_path(grid)
                    explored.clear()
                    frontier.clear()
                    current_path = agent.path
                    explore_anim_index = 0
                    path_anim_index = 0
                    animating_explore = False
                    animating_path = False
                    run_completed = False
                    has_replanned = False
                    last_nodes_expanded = 0
                    last_time_taken = 0.0
                    status = f"Algorithm: {ui.get_selected_algorithm_name()} (press SPACE)"

        if not running:
            break

        # --- Update ---
        ui.update()
        algo_name = ui.get_selected_algorithm_name()

        if not ui.paused and not ui.show_benchmark_overlay and not run_completed:
            # Step 1: Run algorithm if not yet started
            if not animating_explore and not animating_path and not agent.moving:
                # Run the algorithm
                result = agent.compute_initial_path(grid)
                if result.explored_order:
                    explore_anim_index = 0
                    animating_explore = True
                    last_nodes_expanded = result.nodes_expanded
                    last_time_taken = result.time_taken
                    current_path = result.path
                    if result.path is None:
                        ui.show_message("No path found!")
                        status = "No path found!"
                        run_completed = True

            # Step 2: Animate exploration
            if animating_explore and agent.result is not None:
                end_idx = min(
                    explore_anim_index + ANIMATION_SPEED_EXPLORE,
                    len(agent.result.explored_order),
                )
                for i in range(explore_anim_index, end_idx):
                    explored.add(agent.result.explored_order[i])
                explore_anim_index = end_idx
                if explore_anim_index >= len(agent.result.explored_order):
                    animating_explore = False
                    # Start path animation
                    if agent.result.path:
                        animating_path = True
                        path_anim_index = 0
                    else:
                        run_completed = True

            # Step 3: Animate path highlight
            if animating_path and current_path:
                end_idx = min(
                    path_anim_index + ANIMATION_SPEED_STEP,
                    len(current_path),
                )
                path_anim_index = end_idx
                if path_anim_index >= len(current_path):
                    animating_path = False
                    # Start agent movement
                    agent.moving = True
                    agent_move_counter = 0

            # Step 4: Move agent along path
            if not animating_explore and not animating_path and agent.moving and not run_completed:
                agent_move_counter += 1
                if agent_move_counter >= AGENT_MOVE_DELAY:
                    agent_move_counter = 0
                    old_pos = agent.position
                    new_pos = agent.step(grid)

                    if agent.is_replanning():
                        has_replanned = True
                        current_path = agent.path
                        if current_path is None:
                            ui.show_message("No path after replan!")
                            status = "Stuck! No path found."
                            run_completed = True

                    if new_pos is not None:
                        pass  # Agent moved

                    if not agent.moving:
                        # Agent reached goal or is stuck
                        if agent.position == grid.goal:
                            status = f"Goal reached! ({algo_name})"
                        else:
                            status = "Path blocked"
                        run_completed = True

                    # Update enemies
                    obstacles.update(grid, agent.position)
                    obstacles.sync_blocked(grid)

        # --- Draw ---
        screen.fill((0, 0, 0))

        # Determine what's drawn
        is_replanning = agent.is_replanning() and has_replanned

        renderer.draw_grid(
            grid, explored, frontier, current_path,
            agent.position, obstacles.get_positions(),
            is_replanning=is_replanning,
        )

        path_length = 0
        path_cost = 0.0
        if current_path is not None:
            path_length = len(current_path) - 1
            if agent.result is not None:
                path_cost = agent.result.cost

        renderer.draw_hud(
            algorithm_name=algo_name,
            nodes_expanded=last_nodes_expanded,
            path_length=path_length,
            path_cost=path_cost,
            time_taken=last_time_taken,
            replan_count=agent.replan_count,
            map_mode="Maze" if ui.maze_mode else "Rooms",
            status=status,
        )

        # Show benchmark overlay
        if ui.show_benchmark_overlay and benchmark_results is not None:
            renderer.draw_benchmark_overlay(benchmark_results)

        # Show flash message
        if ui.flash_message:
            renderer.flash_message(ui.flash_message)

        pygame.display.flip()

    pygame.quit()
    sys.exit(0)


if __name__ == "__main__":
    main()
