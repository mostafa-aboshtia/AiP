import random
import heapq
import time
import tkinter as tk
from collections import deque
from tkinter import ttk, messagebox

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

    def is_goal(self, s):
        return s == self.goal

    def valid(self, s):
        r, c = s
        return 0 <= r < self.rows and 0 <= c < self.cols and s not in self.walls

    def step(self, s, move):
        dr, dc = MOVES[move]
        n = (s[0] + dr, s[1] + dc)
        return n if self.valid(n) else s

    def get_neighbors(self, s):
        out = []
        for m, (dr, dc) in MOVES.items():
            n = (s[0] + dr, s[1] + dc)
            if self.valid(n):
                out.append((n, m))
        return out

    def heuristic(self, s):
        return abs(s[0] - self.goal[0]) + abs(s[1] - self.goal[1])


def get_path(parent, state):
    path = []
    while state is not None:
        path.append(state)
        state = parent[state]
    return path[::-1]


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


def dls(p, limit=60):
    parent = {p.start: None}
    depth = {p.start: 0}
    stack = [(p.start, 0)]
    order = []
    while stack:
        s, d = stack.pop()
        if d > depth[s]:
            continue
        order.append(s)
        if p.is_goal(s):
            return get_path(parent, s), order
        if d == limit:
            continue
        for n, _ in p.get_neighbors(s):
            if n not in depth or d + 1 < depth[n]:
                depth[n] = d + 1
                parent[n] = s
                stack.append((n, d + 1))
    return None, order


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
            return None, order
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


def measure_time(algorithm, problem):
    start = time.perf_counter()
    path, order = algorithm(problem)
    elapsed = (time.perf_counter() - start) * 1000
    return path, order, elapsed


def path_cost(path, step_cost=1):
    if not path:
        return None
    return (len(path) - 1) * step_cost


ALGORITHMS = {
    "BFS": bfs,
    "DFS": dfs,
    "DLS": dls,
    "A*": a_star,
    "Hill Climbing": hill_climbing,
    "Greedy": greedy,
}

CELL = 28


class App:
    def __init__(self, root):
        self.root = root
        root.title("Maze AI Game")
        self.problem = MazeProblem()
        self.player = self.problem.start
        self.moves = 0
        self.anim_id = None

        top = tk.Frame(root)
        top.pack(pady=6)
        self.algo = tk.StringVar(value="BFS")
        ttk.Combobox(top, textvariable=self.algo, values=list(ALGORITHMS),
                     state="readonly", width=14).pack(side="left", padx=4)
        for text, cmd in (("Solve", self.solve), ("New Maze", self.new_maze),
                          ("Reset", self.reset)):
            tk.Button(top, text=text, command=cmd).pack(side="left", padx=4)

        self.stats = tk.Label(root, font=("Arial", 11, "bold"))
        self.stats.pack(pady=4)

        body = tk.Frame(root)
        body.pack(padx=8, pady=6)
        self.canvas = tk.Canvas(body, width=self.problem.cols * CELL,
                                height=self.problem.rows * CELL, bg="white")
        self.canvas.pack(side="left")
        self.log_box = tk.Text(body, width=52, height=34, font=("Courier", 9))
        self.log_box.pack(side="left", fill="y", padx=(8, 0))
        bar = tk.Scrollbar(body, command=self.log_box.yview)
        bar.pack(side="left", fill="y")
        self.log_box.config(yscrollcommand=bar.set)

        for key, m in (("<Up>", "U"), ("<Down>", "D"),
                       ("<Left>", "L"), ("<Right>", "R")):
            root.bind(key, lambda e, m=m: self.move(m))
        self.reset()

    def log(self, text):
        self.log_box.insert("end", text + "\n")
        self.log_box.see("end")

    def describe(self, s):
        nbrs = self.problem.get_neighbors(s)
        self.log(f"Cell {s}  h = {self.problem.heuristic(s)}")
        self.log(f"  get_neighbors -> {len(nbrs)}")
        for n, m in nbrs:
            self.log(f"    {m}: {n}  h = {self.problem.heuristic(n)}")
        return len(nbrs)

    def draw(self, visited=(), path=(), current=None):
        self.canvas.delete("all")
        p = self.problem
        colors = {}
        colors.update({s: "#333" for s in p.walls})
        colors.update({s: "#bfe3ff" for s in visited})
        colors.update({s: "#ffd966" for s in path})
        colors[p.start] = "#7fd37f"
        colors[p.goal] = "#ff7f7f"
        colors[self.player] = "#3a6fe0"
        if current:
            colors[current] = "#ff9f1c"
        for r in range(p.rows):
            for c in range(p.cols):
                self.canvas.create_rectangle(
                    c * CELL, r * CELL, (c + 1) * CELL, (r + 1) * CELL,
                    fill=colors.get((r, c), "white"), outline="#ddd")

    def stop(self):
        if self.anim_id:
            self.root.after_cancel(self.anim_id)
            self.anim_id = None

    def reset(self):
        self.stop()
        self.player = self.problem.start
        self.moves = 0
        self.log_box.delete("1.0", "end")
        self.stats.config(text="Use arrow keys, or choose an algorithm and press Solve")
        self.draw()

    def new_maze(self):
        self.stop()
        self.problem.generate()
        self.reset()

    def move(self, m):
        if self.anim_id:
            return
        n = self.problem.step(self.player, m)
        if n == self.player:
            return
        self.player = n
        self.moves += 1
        self.draw()
        count = self.describe(n)
        self.stats.config(text=f"Moves: {self.moves} | Neighbors here: {count}")
        if self.problem.is_goal(n):
            messagebox.showinfo("You win!", f"Solved in {self.moves} moves")

    def solve(self):
        self.reset()
        name = self.algo.get()
        path, order, elapsed = measure_time(ALGORITHMS[name], self.problem)
        cost = path_cost(path)
        order = list(dict.fromkeys(order))
        total = 0

        def animate(i=0):
            nonlocal total
            if i < len(order):
                s = order[i]
                self.log(f"--- Step {i + 1} ---")
                total += self.describe(s)
                self.draw(visited=order[:i + 1], current=s)
                self.stats.config(
                    text=f"{name} | Visited: {i + 1} | Neighbors checked: {total}\n"
                         f"Time: {elapsed:.3f} ms")
                self.anim_id = self.root.after(60, animate, i + 1)
                return
            self.anim_id = None
            self.draw(visited=order, path=path or ())
            if path:
                length = len(path) - 1
                self.log("\n=== get_path() result ===")
                self.log(" -> ".join(map(str, path)))
                self.log(f"path_cost() -> {cost}")
                self.log(f"measure_time() -> {elapsed:.3f} ms")
            else:
                length = "no solution"
                self.log("\nNo path found")
            self.stats.config(
                text=f"{name} | Visited: {len(order)} | "
                     f"Neighbors checked: {total} | Path length: {length}\n"
                     f"Time: {elapsed:.3f} ms | "
                     f"Cost: {cost if path else 'no solution'}")

        animate()


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()
