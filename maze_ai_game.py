"""
AI Principles Project - Maze Game
=================================
Algorithms: BFS, DFS, A*, Hill Climbing, Greedy
GUI: Tkinter (bonus)

File layout (each team member can own one section):
  1) Problem      -> shared: get_neighbors(), heuristic(), get_path()
  2) BFS          -> member 1
  3) DFS          -> member 2
  4) A*           -> member 3
  5) Hill Climbing-> member 4
  6) Greedy       -> member 5
  7) GUI          -> one member
Run:  python maze_ai_game.py
"""
import random
import heapq
from collections import deque

# =====================================================================
# 1) PROBLEM (shared by all algorithms)
# =====================================================================
MOVES = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}


class MazeProblem:
    def __init__(self, rows=20, cols=20, wall_prob=0.25, seed=None):
        self.rows, self.cols = rows, cols
        self.start = (0, 0)
        self.goal = (rows - 1, cols - 1)
        self.generate(wall_prob, seed)

    def generate(self, wall_prob=0.25, seed=None):
        rnd = random.Random(seed)
        while True:
            self.walls = {
                (r, c)
                for r in range(self.rows)
                for c in range(self.cols)
                if rnd.random() < wall_prob and (r, c) not in (self.start, self.goal)
            }
            if self._solvable():
                return

    def _solvable(self):
        seen, q = {self.start}, deque([self.start])
        while q:
            s = q.popleft()
            if s == self.goal:
                return True
            for n, _ in self.get_neighbors(s):
                if n not in seen:
                    seen.add(n)
                    q.append(n)
        return False

    # ---- functions every algorithm uses ----
    def is_goal(self, s):
        return s == self.goal

    def valid(self, s):
        r, c = s
        return 0 <= r < self.rows and 0 <= c < self.cols and s not in self.walls

    def step(self, s, move):
        """Apply a move; stay in place if blocked."""
        dr, dc = MOVES[move]
        n = (s[0] + dr, s[1] + dc)
        return n if self.valid(n) else s

    def get_neighbors(self, s):
        """Children of a state: list of (state, move)."""
        out = []
        for m, (dr, dc) in MOVES.items():
            n = (s[0] + dr, s[1] + dc)
            if self.valid(n):
                out.append((n, m))
        return out

    def heuristic(self, s):
        """Manhattan distance to goal."""
        return abs(s[0] - self.goal[0]) + abs(s[1] - self.goal[1])


def get_path(parent, state):
    """Rebuild path from start to `state` using a parent dict."""
    path = []
    while state is not None:
        path.append(state)
        state = parent[state]
    return path[::-1]


# Each algorithm returns: (path or None, visited_order list)

# =====================================================================
# 2) BFS
# =====================================================================
def bfs(p):
    parent = {p.start: None}
    q = deque([p.start])
    order = []
    while q:
        s = q.popleft()
        order.append(s)
        if p.is_goal(s):
            return get_path(parent, s), order
        for n, _ in p.get_neighbors(s):
            if n not in parent:
                parent[n] = s
                q.append(n)
    return None, order


# =====================================================================
# 3) DFS
# =====================================================================
def dfs(p):
    parent = {p.start: None}
    stack = [p.start]
    visited, order = set(), []
    while stack:
        s = stack.pop()
        if s in visited:
            continue
        visited.add(s)
        order.append(s)
        if p.is_goal(s):
            return get_path(parent, s), order
        for n, _ in p.get_neighbors(s):
            if n not in visited:
                parent[n] = s
                stack.append(n)
    return None, order


# =====================================================================
# 4) A*
# =====================================================================
def a_star(p):
    parent = {p.start: None}
    g = {p.start: 0}
    pq = [(p.heuristic(p.start), 0, p.start)]
    closed, order = set(), []
    while pq:
        _, cost, s = heapq.heappop(pq)
        if s in closed:
            continue
        closed.add(s)
        order.append(s)
        if p.is_goal(s):
            return get_path(parent, s), order
        for n, _ in p.get_neighbors(s):
            ng = cost + 1
            if n not in g or ng < g[n]:
                g[n] = ng
                parent[n] = s
                heapq.heappush(pq, (ng + p.heuristic(n), ng, n))
    return None, order


# =====================================================================
# 5) Hill Climbing (steepest ascent + sideways moves limit)
#    Can get stuck in local optimum -> returns None (that's expected)
# =====================================================================
def hill_climbing(p, max_sideways=30):
    cur = p.start
    path, order = [cur], [cur]
    visited = {cur}
    sideways = 0
    while not p.is_goal(cur):
        cands = [n for n, _ in p.get_neighbors(cur) if n not in visited]
        if not cands:
            return None, order
        best = min(cands, key=p.heuristic)
        if p.heuristic(best) > p.heuristic(cur):
            return None, order            # local optimum
        if p.heuristic(best) == p.heuristic(cur):
            sideways += 1
            if sideways > max_sideways:
                return None, order
        else:
            sideways = 0
        cur = best
        visited.add(cur)
        path.append(cur)
        order.append(cur)
    return path, order


# =====================================================================
# 6) Greedy Best-First Search
#    Always expands the cell closest to the goal (lowest heuristic).
#    Fast, but the path is not guaranteed to be the shortest.
# =====================================================================
def greedy(p):
    parent = {p.start: None}
    pq = [(p.heuristic(p.start), p.start)]
    order = []
    while pq:
        _, s = heapq.heappop(pq)
        order.append(s)
        if p.is_goal(s):
            return get_path(parent, s), order
        for n, _ in p.get_neighbors(s):
            if n not in parent:
                parent[n] = s
                heapq.heappush(pq, (p.heuristic(n), n))
    return None, order


ALGORITHMS = {
    "BFS": bfs,
    "DFS": dfs,
    "A*": a_star,
    "Hill Climbing": hill_climbing,
    "Greedy": greedy,
}

# =====================================================================
# 7) GUI (Tkinter)
# =====================================================================
def run_gui():
    import tkinter as tk
    from tkinter import ttk, messagebox

    CELL = 28

    class App:
        def __init__(self, root):
            self.root = root
            root.title("Maze AI Game")
            self.problem = MazeProblem()
            self.player = self.problem.start
            self.moves_count = 0
            self.anim_id = None

            top = tk.Frame(root)
            top.pack(pady=6)
            self.algo_var = tk.StringVar(value="BFS")
            ttk.Combobox(top, textvariable=self.algo_var, values=list(ALGORITHMS),
                         state="readonly", width=14).pack(side="left", padx=4)
            tk.Button(top, text="Solve", command=self.solve).pack(side="left", padx=4)
            tk.Button(top, text="New Maze", command=self.new_maze).pack(side="left", padx=4)
            tk.Button(top, text="Reset", command=self.reset).pack(side="left", padx=4)

            self.canvas = tk.Canvas(root, width=self.problem.cols * CELL,
                                    height=self.problem.rows * CELL, bg="white")
            self.canvas.pack(padx=8)
            self.info = tk.Label(root, text="Use arrow keys to play, or pick an algorithm",
                                 anchor="w")
            self.info.pack(fill="x", padx=8, pady=6)

            root.bind("<Up>", lambda e: self.move("U"))
            root.bind("<Down>", lambda e: self.move("D"))
            root.bind("<Left>", lambda e: self.move("L"))
            root.bind("<Right>", lambda e: self.move("R"))
            self.draw()

        # ---- drawing ----
        def cell(self, s, color):
            r, c = s
            self.canvas.create_rectangle(c * CELL, r * CELL, (c + 1) * CELL,
                                         (r + 1) * CELL, fill=color, outline="#ddd")

        def draw(self, visited=(), path=()):
            self.canvas.delete("all")
            p = self.problem
            for r in range(p.rows):
                for c in range(p.cols):
                    self.cell((r, c), "#333" if (r, c) in p.walls else "white")
            for s in visited:
                self.cell(s, "#bfe3ff")
            for s in path:
                self.cell(s, "#ffd966")
            self.cell(p.start, "#7fd37f")
            self.cell(p.goal, "#ff7f7f")
            self.cell(self.player, "#3a6fe0")

        # ---- manual play ----
        def move(self, m):
            if self.anim_id:
                return
            n = self.problem.step(self.player, m)
            if n != self.player:
                self.player = n
                self.moves_count += 1
                self.draw()
                self.info.config(text=f"Moves: {self.moves_count}")
                if self.problem.is_goal(n):
                    messagebox.showinfo("You win!", f"Solved in {self.moves_count} moves")

        def reset(self):
            self.stop_anim()
            self.player = self.problem.start
            self.moves_count = 0
            self.draw()
            self.info.config(text="Reset")

        def new_maze(self):
            self.stop_anim()
            self.problem.generate()
            self.reset()

        def stop_anim(self):
            if self.anim_id:
                self.root.after_cancel(self.anim_id)
                self.anim_id = None

        # ---- run algorithm ----
        def solve(self):
            self.reset()
            name = self.algo_var.get()
            path, order = ALGORITHMS[name](self.problem)
            order = list(dict.fromkeys(order))        # unique, keep order
            step = max(1, len(order) // 150)
            idx = [0]

            def animate():
                i = idx[0]
                self.draw(visited=order[:i])
                if i < len(order):
                    idx[0] += step
                    self.anim_id = self.root.after(15, animate)
                else:
                    self.anim_id = None
                    self.draw(visited=order, path=path or ())
                    if path:
                        self.info.config(text=f"{name}: path length {len(path)-1}, "
                                              f"explored {len(order)} cells")
                    else:
                        self.info.config(text=f"{name}: no solution found "
                                              f"(explored {len(order)} cells)")
            animate()

    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    run_gui()
