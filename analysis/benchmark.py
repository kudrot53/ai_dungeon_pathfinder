"""
Benchmark module: runs all algorithms on the same maps and logs metrics.

Can be run standalone from the command line:
    python -m analysis.benchmark

Generates N maps at 2-3 sizes, runs all four algorithms on each map,
and appends results to data/benchmark_results.csv.
"""

from __future__ import annotations

import csv
import os
import time
from typing import Optional

from config import BENCHMARK_MAP_COUNT, BENCHMARK_SIZES
from core.dungeon_generator import generate_dungeon
from core.grid import Grid
from core.pathfinding.astar import AStar
from core.pathfinding.base import PathfinderResult
from core.pathfinding.bfs import BFS
from core.pathfinding.dfs import DFS
from core.pathfinding.dijkstra import Dijkstra

# Output path
RESULTS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
RESULTS_FILE = os.path.join(RESULTS_DIR, "benchmark_results.csv")


def get_algorithm(name: str):
    """Return a pathfinder instance by name."""
    algos = {
        "BFS": BFS(),
        "DFS": DFS(),
        "Dijkstra": Dijkstra(),
        "A*": AStar(),
    }
    return algos.get(name)


def run_benchmark(
    map_count: int = BENCHMARK_MAP_COUNT,
    sizes: Optional[list[list[int]]] = None,
    csv_path: str = RESULTS_FILE,
) -> list[dict]:
    """Run all four algorithms on generated maps and record results.

    Args:
        map_count: Number of maps to generate per size.
        sizes: List of [rows, cols] pairs to test.
        csv_path: Path to save the CSV results.

    Returns:
        List of result dictionaries.
    """
    if sizes is None:
        sizes = BENCHMARK_SIZES

    os.makedirs(RESULTS_DIR, exist_ok=True)

    results: list[dict] = []
    algorithms = ["BFS", "DFS", "Dijkstra", "A*"]
    total_runs = len(sizes) * map_count * len(algorithms)
    run_count = 0

    print(f"Running benchmark: {map_count} maps x {len(sizes)} sizes x {len(algorithms)} algorithms")
    print(f"Total runs: {total_runs}")
    print()

    for size_idx, (rows, cols) in enumerate(sizes):
        print(f"Size: {rows}x{cols}")
        for map_id in range(map_count):
            # Alternate generation modes for variety
            maze_mode = map_id % 2 == 0
            grid = generate_dungeon(maze_mode=maze_mode, rows=rows, cols=cols)

            for algo_name in algorithms:
                algo = get_algorithm(algo_name)
                if algo is None:
                    continue

                # Measure wall-clock time
                start_time = time.perf_counter()
                result: PathfinderResult = algo.find_path(grid, grid.start, grid.goal)
                time_taken = time.perf_counter() - start_time

                success = result.path is not None
                record = {
                    "map_id": f"size{size_idx}_{map_id}",
                    "size": f"{rows}x{cols}",
                    "algorithm": algo_name,
                    "path_length": len(result.path) - 1 if result.path else 0,
                    "cost": result.cost,
                    "nodes_expanded": result.nodes_expanded,
                    "time_taken": time_taken,
                    "max_frontier_size": result.max_frontier_size,
                    "success": success,
                }
                results.append(record)
                run_count += 1

                # Progress indicator
                if run_count % 10 == 0:
                    print(f"  Progress: {run_count}/{total_runs}", end="\r")

        print()

    # Write to CSV
    with open(csv_path, "w", newline="") as f:
        fieldnames = [
            "map_id", "size", "algorithm", "path_length", "cost",
            "nodes_expanded", "time_taken", "max_frontier_size", "success",
        ]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)

    print(f"\nResults written to {csv_path}")
    print()

    # Print summary table
    _print_summary(results)

    return results


def _print_summary(results: list[dict]) -> None:
    """Print a summary table of benchmark results to console."""
    from collections import defaultdict

    grouped: dict[str, list[dict]] = defaultdict(list)
    for r in results:
        grouped[r["algorithm"]].append(r)

    print(f"{'Algorithm':<12} {'Avg Nodes':<12} {'Avg Time (s)':<14} {'Avg Path Len':<14} {'Avg Cost':<12} {'Success Rate':<12}")
    print("-" * 76)
    for algo in ["BFS", "DFS", "Dijkstra", "A*"]:
        items = grouped.get(algo, [])
        if not items:
            continue
        avg_nodes = sum(r["nodes_expanded"] for r in items) / len(items)
        avg_time = sum(r["time_taken"] for r in items) / len(items)
        avg_path = sum(r["path_length"] for r in items) / len(items)
        avg_cost = sum(r["cost"] for r in items) / len(items)
        success_rate = sum(1 for r in items if r["success"]) / len(items) * 100
        print(
            f"{algo:<12} {avg_nodes:<12.1f} {avg_time:<14.6f} {avg_path:<14.2f} {avg_cost:<12.2f} {success_rate:<11.1f}%"
        )


def main() -> None:
    """Entry point for standalone benchmark execution."""
    results = run_benchmark()

    # Generate plots after benchmark
    try:
        from analysis.plots import generate_all_plots

        generate_all_plots(results_csv=RESULTS_FILE)
        print(f"Charts saved to {RESULTS_DIR}/")
    except ImportError as e:
        print(f"Skipping chart generation (import error: {e})")
    except Exception as e:
        print(f"Skipping chart generation (error: {e})")


if __name__ == "__main__":
    main()
