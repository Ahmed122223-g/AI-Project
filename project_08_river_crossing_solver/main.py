# Open the web lab before loading any desktop dependencies.
if __name__ == "__main__":
    import sys
    if "--cli" not in sys.argv:
        from pathlib import Path
        from runpy import run_path
        run_path(str(Path(__file__).resolve().parents[1] / "web_start.py"))["launch"](8)
        raise SystemExit

import argparse
import tkinter as tk
from tkinter import messagebox, ttk

from river import benchmark_n_scaling, solve_puzzle

class RiverGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("River Crossing Puzzle Solver (Project 08 - Team of 6)")
        self.root.geometry("760x540")
        self.after_id = None
        self._build_ui()

    def _build_ui(self):
        top = tk.Frame(self.root, padx=10, pady=8)
        top.pack(fill=tk.X)

        tk.Label(top, text="Puzzle:").pack(side=tk.LEFT)
        self.puzzle_var = tk.StringVar(value="MC")
        ttk.Combobox(top, textvariable=self.puzzle_var, values=["FWGC", "MC"], state="readonly", width=7).pack(side=tk.LEFT, padx=4)

        tk.Label(top, text="N:").pack(side=tk.LEFT)
        self.n_var = tk.IntVar(value=3)
        tk.Spinbox(top, from_=2, to=8, textvariable=self.n_var, width=3).pack(side=tk.LEFT, padx=3)

        tk.Label(top, text="Boat:").pack(side=tk.LEFT)
        self.cap_var = tk.IntVar(value=2)
        tk.Spinbox(top, from_=2, to=4, textvariable=self.cap_var, width=3).pack(side=tk.LEFT, padx=3)

        tk.Label(top, text="Algo:").pack(side=tk.LEFT)
        self.algo_var = tk.StringVar(value="BFS")
        ttk.Combobox(top, textvariable=self.algo_var, values=["BFS", "DFS", "IDS", "DLS", "Bidirectional"], state="readonly", width=13).pack(side=tk.LEFT, padx=4)

        tk.Button(top, text="Solve & Animate", command=self.solve, bg="#2ECC71", fg="white").pack(side=tk.LEFT, padx=4)
        tk.Button(top, text="Compare All", command=self.compare_all, bg="#6C5CE7", fg="white").pack(side=tk.LEFT, padx=4)
        tk.Button(top, text="N Scaling Chart", command=lambda: benchmark_n_scaling(True), bg="#E17055", fg="white").pack(side=tk.LEFT, padx=4)

        self.canvas = tk.Canvas(self.root, width=720, height=280, bg="#EAF2F8")
        self.canvas.pack(padx=10, pady=6)

        self.log = tk.Text(self.root, height=9, font=("Consolas", 9))
        self.log.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 8))

    def draw_crossing(self, puzzle, st, action):
        self.canvas.delete("all")

        self.canvas.create_rectangle(0, 0, 220, 280, fill="#D5F5E3", outline="")
        self.canvas.create_rectangle(220, 0, 500, 280, fill="#85C1E9", outline="")
        self.canvas.create_rectangle(500, 0, 720, 280, fill="#D5F5E3", outline="")
        self.canvas.create_text(110, 20, text="LEFT BANK", font=("Arial", 10, "bold"))
        self.canvas.create_text(610, 20, text="RIGHT BANK", font=("Arial", 10, "bold"))

        if puzzle == "FWGC":
            names = ["Farmer", "Wolf", "Goat", "Cabbage"]
            left = [names[i] for i in range(4) if st[i] == "L"]
            right = [names[i] for i in range(4) if st[i] == "R"]
            boat_side = st[0]
        else:
            ml, cl, boat_side = st
            n = self.n_var.get()
            left = [f"Missionaries: {ml}", f"Cannibals: {cl}"]
            right = [f"Missionaries: {n - ml}", f"Cannibals: {n - cl}"]

        for i, item in enumerate(left):
            self.canvas.create_text(110, 70 + i * 32, text=item, font=("Arial", 11, "bold"), fill="#1B4F72")
        for i, item in enumerate(right):
            self.canvas.create_text(610, 70 + i * 32, text=item, font=("Arial", 11, "bold"), fill="#1B4F72")

        bx = 260 if boat_side == "L" else 420
        self.canvas.create_rectangle(bx, 180, bx + 60, 210, fill="#873600", outline="black")
        self.canvas.create_text(bx + 30, 195, text="BOAT", fill="white", font=("Arial", 8, "bold"))
        self.canvas.create_text(360, 255, text=action, font=("Arial", 10, "bold"), fill="#154360")

    def solve(self):
        if self.after_id:
            self.root.after_cancel(self.after_id)
        puz = self.puzzle_var.get()
        res = solve_puzzle(puz, self.algo_var.get(), n=self.n_var.get(), boat_cap=self.cap_var.get())
        self.log.delete("1.0", tk.END)
        if not res["found"]:
            self.log.insert("1.0", "No solution found.")
            return
        for i, (st, act) in enumerate(res["path"]):
            self.log.insert(tk.END, f"Step {i}: {st} | {act}\n")

        def tick(i):
            if i >= len(res["path"]):
                return
            st, act = res["path"][i]
            self.draw_crossing(puz, st, f"Step {i}/{len(res['path'])-1}: {act}")
            self.after_id = self.root.after(600, lambda: tick(i + 1))

        tick(0)

    def compare_all(self):
        puz = self.puzzle_var.get()
        lines = [f"Comparison ({puz}, N={self.n_var.get()}, Boat={self.cap_var.get()})", "-" * 56]
        lines.append(f"{'Algo':<14} {'Found':<6} {'Steps':>6} {'Expanded':>10} {'ms':>8}")
        for a in ["BFS", "DFS", "IDS", "DLS", "Bidirectional"]:
            r = solve_puzzle(puz, a, n=self.n_var.get(), boat_cap=self.cap_var.get())
            lines.append(f"{r['algo']:<14} {str(r['found']):<6} {r['steps']:>6} {r['expanded']:>10} {r['time_ms']:>8.3f}")
        messagebox.showinfo("Comparison", "\n".join(lines))

def run_cli():
    print("=== Project 08: River Crossing Puzzle Solver ===")
    for puz in ("FWGC", "MC"):
        print(f"\n--- Puzzle: {puz} ---")
        print(f"{'Algo':<14} {'Found':<6} {'Steps':>6} {'Expanded':>10} {'ms':>8}")
        for a in ["BFS", "DFS", "IDS", "DLS", "Bidirectional"]:
            r = solve_puzzle(puz, a, n=3, boat_cap=2)
            print(f"{r['algo']:<14} {str(r['found']):<6} {r['steps']:>6} {r['expanded']:>10} {r['time_ms']:>8.3f}")
    chart = benchmark_n_scaling(show_plot=False)
    print("\nSaved chart:", chart)

def main():
    parser = argparse.ArgumentParser(description="River Crossing Puzzle Solver")
    parser.add_argument("--cli", action="store_true")
    args = parser.parse_args()
    if args.cli:
        run_cli()
    else:
        root = tk.Tk()
        RiverGUI(root)
        root.mainloop()

if __name__ == "__main__":
    main()
