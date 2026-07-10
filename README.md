# AI Dungeon Pathfinder

An interactive 2D dungeon simulation that demonstrates and compares classical AI search algorithms — BFS, DFS, Dijkstra, and A*. Built with Python and Pygame.

## Features

- **Four Pathfinding Algorithms**: BFS, DFS, Dijkstra, and A* with real-time animation
- **Procedural Dungeon Generation**: Two modes — perfect maze (DFS carving) and rooms + corridors
- **Dynamic Obstacles**: Moving enemies that force the agent to replan in real time
- **Live HUD**: See nodes expanded, path length, execution time, and replan count
- **Benchmark Mode**: Compare all algorithms on the same map with statistical results
- **Analysis Charts**: Generate comparison bar/line charts from benchmark data

## Screenshots

*(Add screenshots here)*

## Installation

```bash
# Clone or navigate to the project directory
cd ai_dungeon_pathfinder

# Install dependencies
pip install -r requirements.txt
```

## Usage

### Run the Interactive App

```bash
python main.py
```

This opens a Pygame window showing a generated dungeon. Use the keyboard controls to interact.

### Run Benchmarks (Headless)

```bash
python -m analysis.benchmark
```

This generates N maps at 2-3 sizes, runs all algorithms on each map, saves results to `data/benchmark_results.csv`, and generates comparison charts as PNGs in the `data/` directory.

### Run Tests

```bash
pytest tests/ -v
```

## Keyboard Controls

| Key | Action |
|-----|--------|
| `1` | Select BFS |
| `2` | Select DFS |
| `3` | Select Dijkstra |
| `4` | Select A* |
| `R` | Regenerate dungeon |
| `M` | Toggle maze/room generation mode |
| `SPACE` | Start/Pause run |
| `B` | Run benchmark mode |
| `ESC` | Quit |

## Algorithms

### BFS (Breadth-First Search)
- **Strategy**: FIFO queue — explores nodes in order of distance from start
- **Optimal**: Yes (unweighted grids — finds shortest path in steps)
- **Time**: O(V + E)
- **Space**: O(V)

### DFS (Depth-First Search)
- **Strategy**: LIFO stack — explores as deep as possible before backtracking
- **Optimal**: **No** — included as a baseline comparison
- **Time**: O(V + E)
- **Space**: O(V)

### Dijkstra's Algorithm
- **Strategy**: Priority queue ordered by cumulative cost from start
- **Optimal**: Yes (with non-negative edge weights)
- **Time**: O((V + E) log V)
- **Space**: O(V)

### A* (A-Star)
- **Strategy**: Priority queue ordered by `f = g + h` (cumulative cost + heuristic)
- **Heuristic**: Manhattan distance (4-dir) or Chebyshev distance (8-dir)
- **Optimal**: Yes (with admissible heuristic)
- **Time**: O((V + E) log V) — typically fastest due to heuristic guidance

## Project Structure

```
ai_dungeon_pathfinder/
├── main.py                     # Entry point
├── config.py                   # Constants
├── core/
│   ├── grid.py                 # Grid data structure
│   ├── dungeon_generator.py    # Procedural generation
│   ├── pathfinding/
│   │   ├── base.py             # Abstract base class
│   │   ├── bfs.py              # BFS algorithm
│   │   ├── dfs.py              # DFS algorithm
│   │   ├── dijkstra.py         # Dijkstra algorithm
│   │   └── astar.py            # A* algorithm
│   ├── agent.py                # Agent controller
│   └── obstacles.py            # Moving enemies
├── visualization/
│   ├── renderer.py             # Pygame rendering
│   └── ui.py                   # UI controls
├── analysis/
│   ├── benchmark.py            # Benchmark runner
│   └── plots.py                # Chart generation
├── tests/                      # PyTest unit tests
└── data/                       # Output data and charts
```

## Requirements

- Python 3.10+
- Pygame 2.5.2
- NumPy 1.26.2
- Pandas 2.1.4
- Matplotlib 3.8.2
- PyTest 7.4.3
