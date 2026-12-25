# Maze AI Game

An AI Principles team project combining manual maze navigation and classical search algorithms on a randomly generated grid (20x20 by default) with a **Tkinter** GUI[cite: 2].

## Features

- **Solvable maze generation:** `MazeProblem` verifies reachability from `(0, 0)` to `(rows-1, cols-1)` before accepting a grid[cite: 2].
- **Manual play:** Move with the arrow keys (`Up`, `Down`, `Left`, `Right`) with a step counter[cite: 2].
- **Search visualization:** Animates explored cells and highlights the final path[cite: 2].

## Algorithms

| Algorithm | Core Idea | Notes |
| :--- | :--- | :--- |
| **BFS** | Breadth-first search | Shortest path on unweighted grids[cite: 2] |
| **DFS** | Depth-first search | Fast exploration; path is not guaranteed shortest[cite: 2] |
| **A\*** | `g(n) + h(n)` with Manhattan distance | Balances actual cost and heuristic estimate[cite: 2] |
| **Hill Climbing** | Steepest ascent (`max_sideways=30`) | Can hit local optima and return `None`[cite: 2] |
| **Greedy** | Lowest `h(n)` first | Fast, but not guaranteed optimal[cite: 2] |

## Running

Uses Python's standard library and `tkinter` only (no `requirements.txt` needed)[cite: 2]:

```bash
python maze_ai_game.py
```

### Controls
- **Solve:** Run the selected algorithm and animate explored cells + path[cite: 2].
- **New Maze:** Generate a new solvable maze[cite: 2].
- **Reset:** Reset player position and move count[cite: 2].

## Team Ownership

- **Problem (`MazeProblem`, `get_path`):** Shared[cite: 2]
- **BFS:** Member 1[cite: 2]
- **DFS:** Member 2[cite: 2]
- **A\*:** Member 3[cite: 2]
- **Hill Climbing:** Member 4[cite: 2]
- **Greedy:** Member 5[cite: 2]
- **GUI (`run_gui`):** GUI owner[cite: 2]
