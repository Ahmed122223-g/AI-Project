# Open the web lab before loading any desktop dependencies.
if __name__ == "__main__":
    import sys
    if "--cli" not in sys.argv:
        from pathlib import Path
        from runpy import run_path
        run_path(str(Path(__file__).resolve().parents[1] / "web_start.py"))["launch"](21)
        raise SystemExit

import argparse
import tkinter as tk
from tkinter import ttk

from delivery import (
    build_distance_matrix,
    create_city,
    ga_tsp,
    hill_climbing_tsp,
    multi_courier_ga,
    save_ga_chart,
)

class DeliveryGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Delivery Route Optimizer (Project 21 - Team of 6)")
        self.root.geometry("680x600")
        self.grid, self.points = create_city(18, 20, seed=42)
        self.dist, self.astar_exp, self.ucs_exp = build_distance_matrix(self.grid, self.points)
        self.last_hist = []
        self._build_ui()
        self.draw_city()

    def _build_ui(self):
        top = tk.Frame(self.root, padx=10, pady=8)
        top.pack(fill=tk.X)
        tk.Label(top, text="Couriers:").pack(side=tk.LEFT)
        self.couriers_var = tk.IntVar(value=1)
        ttk.Combobox(top, textvariable=self.couriers_var, values=[1, 2, 3], state="readonly", width=4).pack(side=tk.LEFT, padx=4)
        tk.Button(top, text="Optimize (GA)", command=self.run_ga, bg="#2ECC71", fg="white").pack(side=tk.LEFT, padx=4)
        tk.Button(top, text="Hill Climbing", command=self.run_hc, bg="#0984E3", fg="white").pack(side=tk.LEFT, padx=4)
        tk.Button(top, text="New City", command=self.new_city).pack(side=tk.LEFT, padx=4)
        tk.Button(top, text="GA Chart", command=lambda: save_ga_chart(self.last_hist, True) if self.last_hist else None, bg="#E17055", fg="white").pack(side=tk.LEFT, padx=4)

        self.canvas = tk.Canvas(self.root, width=540, height=500, bg="white")
        self.canvas.pack(padx=10, pady=6)

        self.status = tk.StringVar(value=f"Distance Matrix: A* exp={self.astar_exp} vs UCS exp={self.ucs_exp}")
        tk.Label(self.root, textvariable=self.status, bg="#2D3436", fg="white", anchor="w", padx=10, pady=6).pack(fill=tk.X, side=tk.BOTTOM)

    def new_city(self):
        self.grid, self.points = create_city(18, 20)
        self.dist, self.astar_exp, self.ucs_exp = build_distance_matrix(self.grid, self.points)
        self.draw_city()

    def draw_city(self, routes=None):
        self.canvas.delete("all")
        cell = 500 // len(self.grid)
        for r in range(len(self.grid)):
            for c in range(len(self.grid[0])):
                color = "#2C3E50" if self.grid[r][c] == "#" else "#FFFFFF"
                self.canvas.create_rectangle(c * cell, r * cell, (c + 1) * cell, (r + 1) * cell, fill=color, outline="#ECF0F1")

        palette = ["#6C5CE7", "#E17055", "#00B894"]
        if routes:
            for ci, rt in enumerate(routes):
                seq = [0] + rt + [0]
                for i in range(len(seq) - 1):
                    p1, p2 = self.points[seq[i]], self.points[seq[i + 1]]
                    self.canvas.create_line(
                        p1[1] * cell + cell // 2, p1[0] * cell + cell // 2,
                        p2[1] * cell + cell // 2, p2[0] * cell + cell // 2,
                        fill=palette[ci % len(palette)], width=2.5
                    )

        for idx, (r, c) in enumerate(self.points):
            col = "#2ECC71" if idx == 0 else "#E74C3C"
            self.canvas.create_oval(c * cell + 4, r * cell + 4, (c + 1) * cell - 4, (r + 1) * cell - 4, fill=col, outline="")

    def run_ga(self):
        k = self.couriers_var.get()
        indices = list(range(1, len(self.points)))
        if k == 1:
            ord_r, d, hist = ga_tsp(indices, self.dist)
            self.last_hist = hist
            self.draw_city([ord_r])
            self.status.set(f"GA (1 Courier): Total Distance={d} | A* Matrix Exp={self.astar_exp} vs UCS={self.ucs_exp}")
        else:
            routes, d = multi_courier_ga(indices, self.dist, couriers=k)
            self.draw_city(routes)
            self.status.set(f"GA ({k} Couriers): Total Distance={d}")

    def run_hc(self):
        indices = list(range(1, len(self.points)))
        ord_r, d = hill_climbing_tsp(indices, self.dist, restarts=5)
        self.draw_city([ord_r])
        self.status.set(f"Random-Restart HC: Total Distance={d}")

def run_cli():
    grid, points = create_city(18, 20, seed=42)
    dist, a_exp, u_exp = build_distance_matrix(grid, points)
    indices = list(range(1, len(points)))
    print("=== Project 21: Delivery Route Optimizer (20 points) ===")
    print(f"Stage 1 Distance Matrix -> A* expanded={a_exp} vs UCS expanded={u_exp}")
    _, d_hc = hill_climbing_tsp(indices, dist, restarts=1)
    _, d_rr = hill_climbing_tsp(indices, dist, restarts=5)
    _, d_ga, hist = ga_tsp(indices, dist)
    _, d_multi = multi_courier_ga(indices, dist, couriers=2)
    print(f"HC (1 run): {d_hc} | Random-Restart HC: {d_rr} | GA: {d_ga} | 2-Courier GA: {d_multi}")
    print("Saved chart:", save_ga_chart(hist, show_plot=False))

def main():
    parser = argparse.ArgumentParser(description="Delivery Route Optimizer")
    parser.add_argument("--cli", action="store_true")
    args = parser.parse_args()
    if args.cli:
        run_cli()
    else:
        root = tk.Tk()
        DeliveryGUI(root)
        root.mainloop()

if __name__ == "__main__":
    main()
