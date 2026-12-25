# Maze AI Game

An interactive Python and Tkinter maze game and search-algorithm visualizer. Play manually with the arrow keys or animate classic AI search algorithms while tracking live metrics and step-by-step logs.

## Overview

`maze_ai_game.py` builds a `MazeProblem` environment on a 20×20 grid by default, generates solvable random mazes using BFS reachability verification, and renders both manual movement and algorithm animations inside a Tkinter GUI.

## Algorithms Included

- **BFS** (`bfs`): Breadth-First Search
- **DFS** (`dfs`): Depth-First Search
- **DLS** (`dls`, default `limit=60`): Depth-Limited Search tracking node depths and stopping expansion at the depth limit
- **A\*** (`a_star`): Informed search using Manhattan distance (`heuristic`)
- **Hill Climbing** (`hill_climbing`, `max_sideways=30`): Local search with sideways-move tolerance
- **Greedy** (`greedy`): Greedy Best-First Search guided by Manhattan distance

## Features

- Solvable random maze generation with configurable `rows`, `cols`, `wall_prob`, and optional `seed`
- Manual navigation from `(0, 0)` to `(rows - 1, cols - 1)` using `Up`, `Down`, `Left`, and `Right`
- Real-time canvas coloring for walls, visited cells, current frontier/node, final path, start, goal, and player
- Side log panel printing cell coordinates, heuristic values, neighbor counts, final `get_path()`, `path_cost()`, and `measure_time()`
- Controls for **Solve**, **New Maze**, and **Reset**

## Project Structure

- `maze_ai_game.py`: Problem definition, search algorithms, timing/cost helpers, and Tkinter `App`
- `requirements.txt`: Standard-library note (no external PyPI dependencies)
- `.gitignore`: Ignores virtual environments and Python cache artifacts

## Installation & Running

1. Ensure Python 3.x is installed along with Tkinter (on Arch Linux, install `tk` if missing: `sudo pacman -S tk`).
2. Run the app:

```bash
python maze_ai_game.py
