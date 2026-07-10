"""
Plots module: generates comparison charts from benchmark CSV data.

Produces at least these charts saved as PNGs in data/:
1. Bar chart — average nodes expanded per algorithm.
2. Bar chart — average execution time per algorithm.
3. Line chart — execution time vs. grid size, one line per algorithm.
4. Bar chart — path optimality comparison.
"""

from __future__ import annotations

import os
from typing import Optional

import matplotlib
matplotlib.use("Agg")  # Non-interactive backend
import matplotlib.pyplot as plt
import pandas as pd

RESULTS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
DEFAULT_CSV = os.path.join(RESULTS_DIR, "benchmark_results.csv")


def _load_data(results_csv: str) -> pd.DataFrame:
    """Load benchmark results from CSV into a DataFrame."""
    if not os.path.exists(results_csv):
        raise FileNotFoundError(f"Results file not found: {results_csv}")
    df = pd.read_csv(results_csv)
    df["success"] = df["success"].astype(bool)
    return df


def plot_avg_nodes_expanded(
    df: pd.DataFrame,
    save_path: str,
) -> None:
    """Bar chart of average nodes expanded per algorithm."""
    avg_nodes = df.groupby("algorithm")["nodes_expanded"].mean().reindex(
        ["BFS", "DFS", "Dijkstra", "A*"]
    )

    fig, ax = plt.subplots(figsize=(10, 6))
    colors = ["#4B8BBE", "#FF7F0E", "#2CA02C", "#D62728"]
    bars = ax.bar(avg_nodes.index, avg_nodes.values, color=colors, edgecolor="black")

    ax.set_xlabel("Algorithm", fontsize=12)
    ax.set_ylabel("Average Nodes Expanded", fontsize=12)
    ax.set_title("Average Nodes Expanded by Algorithm", fontsize=14, fontweight="bold")
    ax.grid(axis="y", alpha=0.3)

    for bar, val in zip(bars, avg_nodes.values):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.5,
            f"{val:.1f}",
            ha="center",
            va="bottom",
            fontsize=10,
        )

    plt.tight_layout()
    plt.savefig(save_path, dpi=150)
    plt.close()
    print(f"Saved: {save_path}")


def plot_avg_execution_time(
    df: pd.DataFrame,
    save_path: str,
) -> None:
    """Bar chart of average execution time per algorithm."""
    avg_time = df.groupby("algorithm")["time_taken"].mean().reindex(
        ["BFS", "DFS", "Dijkstra", "A*"]
    )

    fig, ax = plt.subplots(figsize=(10, 6))
    colors = ["#4B8BBE", "#FF7F0E", "#2CA02C", "#D62728"]
    bars = ax.bar(avg_time.index, avg_time.values, color=colors, edgecolor="black")

    ax.set_xlabel("Algorithm", fontsize=12)
    ax.set_ylabel("Average Execution Time (s)", fontsize=12)
    ax.set_title("Average Execution Time by Algorithm", fontsize=14, fontweight="bold")
    ax.grid(axis="y", alpha=0.3)

    for bar, val in zip(bars, avg_time.values):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.0001,
            f"{val:.6f}s",
            ha="center",
            va="bottom",
            fontsize=10,
        )

    plt.tight_layout()
    plt.savefig(save_path, dpi=150)
    plt.close()
    print(f"Saved: {save_path}")


def plot_time_vs_size(
    df: pd.DataFrame,
    save_path: str,
) -> None:
    """Line chart of execution time vs grid size, one line per algorithm."""
    # Parse size into a numeric column for sorting
    df["size_num"] = df["size"].apply(
        lambda s: int(s.split("x")[0]) * int(s.split("x")[1])
    )
    df["size_label"] = df["size"]  # Keep the label

    grouped = df.groupby(["algorithm", "size"])["time_taken"].mean().reset_index()
    # Sort sizes
    size_order = sorted(grouped["size"].unique(), key=lambda s: int(s.split("x")[0]))
    grouped["size"] = pd.Categorical(grouped["size"], categories=size_order, ordered=True)
    grouped = grouped.sort_values("size")

    fig, ax = plt.subplots(figsize=(10, 6))
    colors = {"BFS": "#4B8BBE", "DFS": "#FF7F0E", "Dijkstra": "#2CA02C", "A*": "#D62728"}
    markers = {"BFS": "o", "DFS": "s", "Dijkstra": "^", "A*": "D"}

    for algo in ["BFS", "DFS", "Dijkstra", "A*"]:
        algo_data = grouped[grouped["algorithm"] == algo]
        if algo_data.empty:
            continue
        ax.plot(
            range(len(algo_data)),
            algo_data["time_taken"],
            marker=markers.get(algo, "o"),
            label=algo,
            color=colors.get(algo, "#333"),
            linewidth=2,
            markersize=8,
        )

    ax.set_xticks(range(len(size_order)))
    ax.set_xticklabels(size_order)
    ax.set_xlabel("Grid Size", fontsize=12)
    ax.set_ylabel("Average Execution Time (s)", fontsize=12)
    ax.set_title("Execution Time vs Grid Size", fontsize=14, fontweight="bold")
    ax.legend(fontsize=11)
    ax.grid(alpha=0.3)

    plt.tight_layout()
    plt.savefig(save_path, dpi=150)
    plt.close()
    print(f"Saved: {save_path}")


def plot_path_optimality(
    df: pd.DataFrame,
    save_path: str,
) -> None:
    """Bar chart showing path optimality relative to A* (which is optimal)."""
    # For each map, compute A*'s path length as baseline
    astar_data = df[df["algorithm"] == "A*"][["map_id", "path_length"]].rename(
        columns={"path_length": "optimal_length"}
    )

    # Merge and compute ratio
    merged = df.merge(astar_data, on="map_id", how="left")
    merged["optimality_ratio"] = merged["path_length"] / merged["optimal_length"]

    # Filter out failed runs and A* itself
    optimality = (
        merged[merged["algorithm"] != "A*"]
        .groupby("algorithm")["optimality_ratio"]
        .mean()
        .reindex(["BFS", "DFS", "Dijkstra"])
    )

    fig, ax = plt.subplots(figsize=(10, 6))
    colors = ["#4B8BBE", "#FF7F0E", "#2CA02C"]
    bars = ax.bar(optimality.index, optimality.values, color=colors, edgecolor="black")

    ax.axhline(y=1.0, color="red", linestyle="--", linewidth=1.5, label="Optimal (A*)")
    ax.set_xlabel("Algorithm", fontsize=12)
    ax.set_ylabel("Path Length Ratio (vs A*)", fontsize=12)
    ax.set_title("Path Optimality Comparison (Relative to A*)", fontsize=14, fontweight="bold")
    ax.legend(fontsize=11)
    ax.grid(axis="y", alpha=0.3)

    for bar, val in zip(bars, optimality.values):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.01,
            f"{val:.3f}x",
            ha="center",
            va="bottom",
            fontsize=10,
        )

    plt.tight_layout()
    plt.savefig(save_path, dpi=150)
    plt.close()
    print(f"Saved: {save_path}")


def generate_all_plots(
    results_csv: str = DEFAULT_CSV,
    output_dir: str = RESULTS_DIR,
) -> dict[str, str]:
    """Generate all benchmark comparison charts.

    Args:
        results_csv: Path to the benchmark CSV file.
        output_dir: Directory to save the PNG charts.

    Returns:
        Dictionary mapping chart names to their file paths.
    """
    os.makedirs(output_dir, exist_ok=True)
    df = _load_data(results_csv)

    paths: dict[str, str] = {}

    # Chart 1: Average nodes expanded
    path1 = os.path.join(output_dir, "avg_nodes_expanded.png")
    plot_avg_nodes_expanded(df, path1)
    paths["avg_nodes_expanded"] = path1

    # Chart 2: Average execution time
    path2 = os.path.join(output_dir, "avg_execution_time.png")
    plot_avg_execution_time(df, path2)
    paths["avg_execution_time"] = path2

    # Chart 3: Time vs grid size
    path3 = os.path.join(output_dir, "time_vs_size.png")
    plot_time_vs_size(df, path3)
    paths["time_vs_size"] = path3

    # Chart 4: Path optimality
    path4 = os.path.join(output_dir, "path_optimality.png")
    plot_path_optimality(df, path4)
    paths["path_optimality"] = path4

    print(f"\nAll charts saved to {output_dir}/")
    return paths
