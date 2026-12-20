# Open the web lab before loading any desktop dependencies.
if __name__ == "__main__":
    import sys
    if "--cli" not in sys.argv:
        from pathlib import Path
        from runpy import run_path
        run_path(str(Path(__file__).resolve().parents[1] / "web_start.py"))["launch"](15)
        raise SystemExit

import argparse
import tkinter as tk
from tkinter import messagebox, ttk

from puzzle import (
    benchmark_20_configs,
    goal_state,
    random_solvable_state,
    solve_puzzle,
)

class PuzzleGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("8-Puzzle & 15-Puzzle Solver (Project 15 - Team of 6)")
        self.root.geometry("560x580")
        self.size = 3
        self.state = random_solvable_state(self.size, 18, seed=10)
        self.after_id = None
        self._build_ui()
        self.draw_board()

    def _build_ui(self):
        top = tk.Frame(self.root, padx=10, pady=8)
        top.pack(fill=tk.X)

        tk.Label(top, text="Board:").pack(side=tk.LEFT)
        self.size_var = tk.StringVar(value="3x3 (8-Puzzle)")
        cb = ttk.Combobox(top, textvariable=self.size_var, values=["3x3 (8-Puzzle)", "4x4 (15-Puzzle)"], state="readonly", width=15)
        cb.pack(side=tk.LEFT, padx=4)
        cb.bind("<<ComboboxSelected>>", lambda _e: self.new_puzzle())

        tk.Label(top, text="Algo:").pack(side=tk.LEFT)
        self.algo_var = tk.StringVar(value="A* (Manhattan)")
        ttk.Combobox(
            top,
            textvariable=self.algo_var,
            values=["BFS", "IDS", "Greedy (Manhattan)", "A* (Misplaced)", "A* (Manhattan)"],
            state="readonly",
            width=17,
        ).pack(side=tk.LEFT, padx=4)

        r2 = tk.Frame(self.root, padx=10, pady=4)
        r2.pack(fill=tk.X)
        tk.Button(r2, text="New Shuffle", command=self.new_puzzle).pack(side=tk.LEFT, padx=3)
        tk.Button(r2, text="Solve & Animate", command=self.solve_animate, bg="#2ECC71", fg="white").pack(side=tk.LEFT, padx=3)
        tk.Button(r2, text="Hint (A*)", command=self.hint_move, bg="#0984E3", fg="white").pack(side=tk.LEFT, padx=3)
        tk.Button(r2, text="Compare All", command=self.compare_all, bg="#6C5CE7", fg="white").pack(side=tk.LEFT, padx=3)
        tk.Button(r2, text="20-Config Chart", command=lambda: benchmark_20_configs(True), bg="#E17055", fg="white").pack(side=tk.LEFT, padx=3)

        self.board_frame = tk.Frame(self.root, bg="#2C3E50", padx=6, pady=6)
        self.board_frame.pack(pady=12)

        self.status = tk.StringVar(value="Click a tile next to the blank to play manually, or Solve!")
        tk.Label(self.root, textvariable=self.status, bg="#2D3436", fg="white", anchor="w", padx=10, pady=6).pack(fill=tk.X, side=tk.BOTTOM)

    def new_puzzle(self):
        if self.after_id:
            self.root.after_cancel(self.after_id)
        self.size = 3 if "3x3" in self.size_var.get() else 4
        self.state = random_solvable_state(self.size, 18 if self.size == 3 else 14)
        self.draw_board()
        self.status.set("New solvable puzzle ready.")

    def draw_board(self):
        for w in self.board_frame.winfo_children():
            w.destroy()
        for idx, val in enumerate(self.state):
            r, c = divmod(idx, self.size)
            text = "" if val == 0 else str(val)
            bg = "#34495E" if val == 0 else "#ECF0F1"
            btn = tk.Button(
                self.board_frame,
                text=text,
                width=5,
                height=2,
                font=("Arial", 16, "bold"),
                bg=bg,
                command=lambda i=idx: self.click_tile(i),
            )
            btn.grid(row=r, column=c, padx=3, pady=3)

    def click_tile(self, idx):
        z = self.state.index(0)
        r1, c1 = divmod(idx, self.size)
        r2, c2 = divmod(z, self.size)
        if abs(r1 - r2) + abs(c1 - c2) == 1:
            lst = list(self.state)
            lst[z], lst[idx] = lst[idx], lst[z]
            self.state = tuple(lst)
            self.draw_board()
            if self.state == goal_state(self.size):
                messagebox.showinfo("Solved!", "You solved the puzzle!")

    def hint_move(self):
        res = solve_puzzle(self.state, "A* (Manhattan)", self.size)
        if res["found"] and len(res["path"]) > 1:
            self.state = res["path"][1]
            self.draw_board()
            self.status.set(f"Hint applied: {res['moves'][0]}")

    def solve_animate(self):
        if self.after_id:
            self.root.after_cancel(self.after_id)
        res = solve_puzzle(self.state, self.algo_var.get(), self.size)
        if not res["found"]:
            messagebox.showwarning("Limit Reached", "Could not solve within expansion limit.")
            return

        def tick(i):
            if i >= len(res["path"]):
                self.status.set(f"{res['name']} Solved! Len={res['length']}, Expanded={res['expanded']}, Time={res['time_ms']:.2f}ms")
                return
            self.state = res["path"][i]
            self.draw_board()
            self.after_id = self.root.after(220, lambda: tick(i + 1))

        tick(0)

    def compare_all(self):
        lines = [f"{'Algorithm':<20} {'Found':<6} {'Len':>5} {'Expanded':>10} {'MaxFront':>9} {'ms':>8}", "-" * 64]
        for a in ["BFS", "IDS", "Greedy (Manhattan)", "A* (Misplaced)", "A* (Manhattan)"]:
            r = solve_puzzle(self.state, a, self.size)
            lines.append(f"{r['name']:<20} {str(r['found']):<6} {r['length']:>5} {r['expanded']:>10} {r['max_frontier']:>9} {r['time_ms']:>8.2f}")
        messagebox.showinfo("Comparison", "\n".join(lines))

def run_cli():
    st = random_solvable_state(3, 18, seed=42)
    print("=== Project 15: 8-Puzzle Solver ===")
    print("Start state:", st)
    print(f"{'Algorithm':<20} {'Found':<6} {'Len':>5} {'Expanded':>10} {'MaxFront':>9} {'ms':>8}")
    for a in ["BFS", "IDS", "Greedy (Manhattan)", "A* (Misplaced)", "A* (Manhattan)"]:
        r = solve_puzzle(st, a, 3)
        print(f"{r['name']:<20} {str(r['found']):<6} {r['length']:>5} {r['expanded']:>10} {r['max_frontier']:>9} {r['time_ms']:>8.2f}")
    st15 = random_solvable_state(4, 14, seed=7)
    r15 = solve_puzzle(st15, "A* (Manhattan)", 4)
    print(f"\n15-Puzzle A* (Manhattan): found={r15['found']}, len={r15['length']}, expanded={r15['expanded']}")
    print("Saved chart:", benchmark_20_configs(show_plot=False))

def main():
    parser = argparse.ArgumentParser(description="8-Puzzle Solver")
    parser.add_argument("--cli", action="store_true")
    args = parser.parse_args()
    if args.cli:
        run_cli()
    else:
        root = tk.Tk()
        PuzzleGUI(root)
        root.mainloop()

if __name__ == "__main__":
    main()
