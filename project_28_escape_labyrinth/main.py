# Open the web lab before loading any desktop dependencies.
if __name__ == "__main__":
    import sys
    if "--cli" not in sys.argv:
        from pathlib import Path
        from runpy import run_path
        run_path(str(Path(__file__).resolve().parents[1] / "web_start.py"))["launch"](28)
        raise SystemExit

import argparse
import tkinter as tk
from tkinter import ttk

from labyrinth import (
    benchmark_labyrinth,
    create_labyrinth,
    minimax_player,
    next_step_search,
    optimize_weights_ga,
)

class LabyrinthGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Escape the Labyrinth (Project 28 - Team of 6)")
        self.root.geometry("560x560")
        self.after_id = None
        self.new_game()

    def _build_ui(self):
        top = tk.Frame(self.root, padx=10, pady=8)
        top.pack(fill=tk.X)
        self.mode_var = tk.StringVar(value="Alpha-Beta")
        ttk.Combobox(top, textvariable=self.mode_var, values=["Alpha-Beta", "Minimax", "Baseline A*"], state="readonly", width=12).pack(side=tk.LEFT, padx=4)
        tk.Button(top, text="Play Auto", command=self.play_auto, bg="#2ECC71", fg="white").pack(side=tk.LEFT, padx=4)
        tk.Button(top, text="New Maze", command=self.reset_maze).pack(side=tk.LEFT, padx=4)
        tk.Button(top, text="Chart", command=lambda: benchmark_labyrinth(True), bg="#E17055", fg="white").pack(side=tk.LEFT, padx=4)

        self.canvas = tk.Canvas(self.root, width=450, height=450, bg="white")
        self.canvas.pack(padx=10, pady=6)
        self.status = tk.StringVar(value="Blue=Player, Red=Guards (predicted paths shown), Gold=Keys, Green=Exit")
        tk.Label(self.root, textvariable=self.status, bg="#2D3436", fg="white", anchor="w", padx=10, pady=6).pack(fill=tk.X, side=tk.BOTTOM)

    def new_game(self):
        self._build_ui()
        self.reset_maze()

    def reset_maze(self):
        if self.after_id:
            self.root.after_cancel(self.after_id)
        self.lab = create_labyrinth(10, 2)
        self.draw()

    def draw(self):
        self.canvas.delete("all")
        sz = self.lab["size"]
        cell = 450 // sz
        for r in range(sz):
            for c in range(sz):
                col = "#2C3E50" if self.lab["grid"][r][c] == "#" else "#FFFFFF"
                self.canvas.create_rectangle(c * cell, r * cell, (c + 1) * cell, (r + 1) * cell, fill=col, outline="#ECF0F1")

        for idx, g in enumerate(self.lab["guards"]):
            pth = next_step_search(self.lab["grid"], g, self.lab["player"], "A*" if idx == 0 else "Greedy")
            for pr, pc in pth[1:-1]:
                self.canvas.create_rectangle(pc * cell + 14, pr * cell + 14, (pc + 1) * cell - 14, (pr + 1) * cell - 14, fill="#FADBD8", outline="")

        er, ec = self.lab["exit"]
        self.canvas.create_rectangle(ec * cell + 5, er * cell + 5, (ec + 1) * cell - 5, (er + 1) * cell - 5, fill="#2ECC71", outline="")
        for kr, kc in self.lab["keys"]:
            self.canvas.create_oval(kc * cell + 10, kr * cell + 10, (kc + 1) * cell - 10, (kr + 1) * cell - 10, fill="#F1C40F", outline="")
        pr, pc = self.lab["player"]
        self.canvas.create_oval(pc * cell + 6, pr * cell + 6, (pc + 1) * cell - 6, (pr + 1) * cell - 6, fill="#0984E3", outline="")
        for gr, gc in self.lab["guards"]:
            self.canvas.create_oval(gc * cell + 6, gr * cell + 6, (gc + 1) * cell - 6, (gr + 1) * cell - 6, fill="#E74C3C", outline="")

    def play_auto(self):
        mode = self.mode_var.get()

        def step(turn=0):
            if turn > 60:
                self.status.set("Time out.")
                return
            p = self.lab["player"]
            if mode == "Baseline A*":
                target = min(self.lab["keys"], key=lambda k: abs(p[0] - k[0]) + abs(p[1] - k[1])) if self.lab["keys"] else self.lab["exit"]
                pth = next_step_search(self.lab["grid"], p, target, "A*")
                self.lab["player"] = pth[1] if len(pth) > 1 else p
            else:
                _, nxt = minimax_player(self.lab["grid"], p, tuple(self.lab["guards"]), frozenset(self.lab["keys"]), self.lab["exit"], 3, True, use_ab=(mode == "Alpha-Beta"))
                self.lab["player"] = nxt
            self.lab["keys"].discard(self.lab["player"])
            if self.lab["player"] == self.lab["exit"] and not self.lab["keys"]:
                self.draw()
                self.status.set("Player Escaped!")
                return
            for idx, g in enumerate(self.lab["guards"]):
                pth = next_step_search(self.lab["grid"], g, self.lab["player"], "A*" if idx == 0 else "Greedy")
                self.lab["guards"][idx] = pth[1] if len(pth) > 1 else g
            self.draw()
            if self.lab["player"] in self.lab["guards"]:
                self.status.set("Caught by Guards!")
                return
            self.after_id = self.root.after(200, lambda: step(turn + 1))

        step()

def run_cli():
    print("=== Project 28: Escape the Labyrinth (Player vs Guards) ===")
    best_w, best_fit = optimize_weights_ga()
    print(f"GA Evolved Weights: {[round(x, 2) for x in best_w]} (wins={best_fit}/6)")
    chart, rates = benchmark_labyrinth(show_plot=False)
    print("Survival rates over 20 mazes:", rates)
    print("Saved chart:", chart)

def main():
    parser = argparse.ArgumentParser(description="Escape the Labyrinth")
    parser.add_argument("--cli", action="store_true")
    args = parser.parse_args()
    if args.cli:
        run_cli()
    else:
        root = tk.Tk()
        LabyrinthGUI(root)
        root.mainloop()

if __name__ == "__main__":
    main()
