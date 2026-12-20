# Open the web lab before loading any desktop dependencies.
if __name__ == "__main__":
    import sys
    if "--cli" not in sys.argv:
        from pathlib import Path
        from runpy import run_path
        run_path(str(Path(__file__).resolve().parents[1] / "web_start.py"))["launch"](20)
        raise SystemExit

import argparse
import tkinter as tk
from tkinter import ttk

from n_queens import save_conflicts_chart, solve_ga, solve_hc

class NQueensGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("N-Queens Local Search Lab (Project 20 - Team of 6)")
        self.root.geometry("620x600")
        self._build_ui()

    def _build_ui(self):
        top = tk.Frame(self.root, padx=10, pady=8)
        top.pack(fill=tk.X)

        tk.Label(top, text="N:").pack(side=tk.LEFT)
        self.n_var = tk.IntVar(value=8)
        tk.Spinbox(top, from_=4, to=20, textvariable=self.n_var, width=4).pack(side=tk.LEFT, padx=4)

        tk.Label(top, text="Algo:").pack(side=tk.LEFT)
        self.algo_var = tk.StringVar(value="Random-Restart")
        ttk.Combobox(top, textvariable=self.algo_var, values=["Steepest", "Stochastic", "First-Choice", "Random-Restart", "Genetic Algorithm"], state="readonly", width=16).pack(side=tk.LEFT, padx=4)

        tk.Button(top, text="Solve", command=self.solve, bg="#2ECC71", fg="white").pack(side=tk.LEFT, padx=4)
        tk.Button(top, text="Conflicts Chart", command=lambda: save_conflicts_chart(self.n_var.get(), True), bg="#E17055", fg="white").pack(side=tk.LEFT, padx=4)

        self.canvas = tk.Canvas(self.root, width=480, height=480, bg="white")
        self.canvas.pack(padx=10, pady=8)

        self.status = tk.StringVar(value="Ready.")
        tk.Label(self.root, textvariable=self.status, bg="#2D3436", fg="white", anchor="w", padx=10, pady=6).pack(fill=tk.X, side=tk.BOTTOM)

    def draw_board(self, state):
        self.canvas.delete("all")
        n = len(state)
        cell = 480 // n
        for r in range(n):
            for c in range(n):
                color = "#F0D9B5" if (r + c) % 2 == 0 else "#B58863"
                self.canvas.create_rectangle(c * cell, r * cell, (c + 1) * cell, (r + 1) * cell, fill=color, outline="")
        for c, r in enumerate(state):
            cx = c * cell + cell // 2
            cy = r * cell + cell // 2
            self.canvas.create_text(cx, cy, text="Q", font=("Arial", max(10, cell // 2), "bold"), fill="#1B1B1B")

    def solve(self):
        n = self.n_var.get()
        algo = self.algo_var.get()
        mapping = {"Steepest": "steepest", "Stochastic": "stochastic", "First-Choice": "first_choice", "Random-Restart": "random_restart"}
        res = solve_ga(n) if algo == "Genetic Algorithm" else solve_hc(n, mapping[algo])
        self.draw_board(res["state"])
        self.status.set(f"{res['name']} | N={n} | Conflicts={res['conflicts']} | Steps={res['steps']} | {res['ms']:.2f} ms")

def run_cli():
    print("=== Project 20: N-Queens Local Search Lab ===")
    for n in (8, 16, 32, 64, 100):
        r_rr = solve_hc(n, "random_restart", max_steps=500)
        r_ga = solve_ga(n, pop_size=30, max_gens=200) if n <= 32 else None
        ga_txt = f"GA(conf={r_ga['conflicts']}, {r_ga['ms']:.1f}ms)" if r_ga else "GA(skipped for speed)"
        print(f"N={n:<3} | Random-Restart: solved={r_rr['solved']} conf={r_rr['conflicts']} steps={r_rr['steps']} ({r_rr['ms']:.1f}ms) | {ga_txt}")
    print("Saved chart:", save_conflicts_chart(16, show_plot=False))

def main():
    parser = argparse.ArgumentParser(description="N-Queens Local Search Lab")
    parser.add_argument("--cli", action="store_true")
    args = parser.parse_args()
    if args.cli:
        run_cli()
    else:
        root = tk.Tk()
        NQueensGUI(root)
        root.mainloop()

if __name__ == "__main__":
    main()
