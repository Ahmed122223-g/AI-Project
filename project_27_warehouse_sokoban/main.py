# Open the web lab before loading any desktop dependencies.
if __name__ == "__main__":
    import sys
    if "--cli" not in sys.argv:
        from pathlib import Path
        from runpy import run_path
        run_path(str(Path(__file__).resolve().parents[1] / "web_start.py"))["launch"](27)
        raise SystemExit

import argparse
import tkinter as tk
from tkinter import messagebox, ttk

from sokoban import LEVELS, benchmark_sokoban, parse_level, solve_sokoban

class SokobanGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Warehouse Box-Pushing Solver (Project 27 - Team of 6)")
        self.root.geometry("620x520")
        self.level_idx = 0
        self.after_id = None
        self._build_ui()
        self.load_level()

    def _build_ui(self):
        top = tk.Frame(self.root, padx=10, pady=8)
        top.pack(fill=tk.X)

        tk.Label(top, text="Level (1-12):").pack(side=tk.LEFT)
        self.lvl_var = tk.IntVar(value=1)
        sp = tk.Spinbox(top, from_=1, to=12, textvariable=self.lvl_var, width=4, command=self.load_level)
        sp.pack(side=tk.LEFT, padx=4)

        tk.Label(top, text="Algo:").pack(side=tk.LEFT)
        self.algo_var = tk.StringVar(value="A*")
        ttk.Combobox(top, textvariable=self.algo_var, values=["BFS", "DFS", "UCS", "Greedy", "IDS", "A*"], state="readonly", width=8).pack(side=tk.LEFT, padx=4)

        tk.Button(top, text="Solve & Animate", command=self.solve, bg="#2ECC71", fg="white").pack(side=tk.LEFT, padx=4)
        tk.Button(top, text="Reset", command=self.load_level).pack(side=tk.LEFT, padx=4)
        tk.Button(top, text="Chart", command=lambda: benchmark_sokoban(True), bg="#E17055", fg="white").pack(side=tk.LEFT, padx=4)

        self.canvas = tk.Canvas(self.root, width=540, height=380, bg="white")
        self.canvas.pack(padx=10, pady=8)

        self.root.bind("<Up>", lambda _e: self.manual_move(-1, 0))
        self.root.bind("<Down>", lambda _e: self.manual_move(1, 0))
        self.root.bind("<Left>", lambda _e: self.manual_move(0, -1))
        self.root.bind("<Right>", lambda _e: self.manual_move(0, 1))

        self.status = tk.StringVar(value="Use Arrow keys to play manually or click Solve & Animate.")
        tk.Label(self.root, textvariable=self.status, bg="#2D3436", fg="white", anchor="w", padx=10, pady=6).pack(fill=tk.X, side=tk.BOTTOM)

    def load_level(self):
        if self.after_id:
            self.root.after_cancel(self.after_id)
        self.level_idx = self.lvl_var.get() - 1
        self.walls, self.targets, self.player, self.boxes, self.rows, self.cols = parse_level(LEVELS[self.level_idx])
        self.draw()

    def draw(self):
        self.canvas.delete("all")
        cell = min(520 // self.cols, 360 // self.rows)
        for r in range(self.rows):
            for c in range(self.cols):
                x1, y1, x2, y2 = c * cell + 10, r * cell + 10, (c + 1) * cell + 10, (r + 1) * cell + 10
                if (r, c) in self.walls:
                    self.canvas.create_rectangle(x1, y1, x2, y2, fill="#2C3E50", outline="")
                else:
                    bg = "#D5F5E3" if (r, c) in self.targets else "#FFFFFF"
                    self.canvas.create_rectangle(x1, y1, x2, y2, fill=bg, outline="#DFE6E9")
                if (r, c) in self.boxes:
                    col = "#27AE60" if (r, c) in self.targets else "#D35400"
                    self.canvas.create_rectangle(x1 + 6, y1 + 6, x2 - 6, y2 - 6, fill=col, outline="black")
                if (r, c) == self.player:
                    self.canvas.create_oval(x1 + 8, y1 + 8, x2 - 8, y2 - 8, fill="#0984E3", outline="")

    def manual_move(self, dr, dc):
        nr, nc = self.player[0] + dr, self.player[1] + dc
        if (nr, nc) in self.walls:
            return
        if (nr, nc) in self.boxes:
            br, bc = nr + dr, nc + dc
            if (br, bc) in self.walls or (br, bc) in self.boxes:
                return
            self.boxes = (self.boxes - {(nr, nc)}) | {(br, bc)}
        self.player = (nr, nc)
        self.draw()
        if self.boxes == self.targets:
            messagebox.showinfo("Solved!", "Level completed!")

    def solve(self):
        if self.after_id:
            self.root.after_cancel(self.after_id)
        self.load_level()
        res = solve_sokoban(self.level_idx, self.algo_var.get())
        if not res["found"]:
            self.status.set("Could not solve within node limit.")
            return
        path = res["path"]

        def tick(i):
            if i >= len(path):
                self.status.set(f"{res['algo']} Solved! Steps={res['len']} | Expanded={res['exp']} | {res['ms']:.2f}ms")
                return
            self.player, self.boxes = path[i]
            self.draw()
            self.after_id = self.root.after(180, lambda: tick(i + 1))

        tick(0)

def run_cli():
    print("=== Project 27: Warehouse Box-Pushing (12 Levels) ===")
    r_no_dl = solve_sokoban(4, "A*", use_deadlock=False, heuristic_mode="simple")
    r_dl = solve_sokoban(4, "A*", use_deadlock=True, heuristic_mode="matching")
    print(f"Level 5 A* Simple (no deadlock): exp={r_no_dl['exp']} | Matching + Deadlock: exp={r_dl['exp']}")
    for a in ["BFS", "DFS", "UCS", "Greedy", "IDS", "A*"]:
        r = solve_sokoban(2, a)
        print(f"Level 3 {a:<6} -> found={r['found']} len={r['len']} exp={r['exp']} ({r['ms']:.2f}ms)")
    print("Saved chart:", benchmark_sokoban(show_plot=False))

def main():
    parser = argparse.ArgumentParser(description="Warehouse Box-Pushing Solver")
    parser.add_argument("--cli", action="store_true")
    args = parser.parse_args()
    if args.cli:
        run_cli()
    else:
        root = tk.Tk()
        SokobanGUI(root)
        root.mainloop()

if __name__ == "__main__":
    main()
