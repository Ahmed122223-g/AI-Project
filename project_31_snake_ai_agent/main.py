# Open the web lab before loading any desktop dependencies.
if __name__ == "__main__":
    import sys
    if "--cli" not in sys.argv:
        from pathlib import Path
        from runpy import run_path
        run_path(str(Path(__file__).resolve().parents[1] / "web_start.py"))["launch"](31)
        raise SystemExit

import argparse
import random
import tkinter as tk
from tkinter import ttk

from snake_ai import benchmark_snake, choose_move

class SnakeGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Snake AI Agent (Project 31 - Team of 6)")
        self.root.geometry("500x520")
        self.size = 12
        self.after_id = None
        self._build_ui()
        self.reset()

    def _build_ui(self):
        top = tk.Frame(self.root, padx=10, pady=8)
        top.pack(fill=tk.X)
        self.mode_var = tk.StringVar(value="Safe A*")
        ttk.Combobox(top, textvariable=self.mode_var, values=["Safe A*", "BFS", "A*", "Greedy", "Weighted"], state="readonly", width=11).pack(side=tk.LEFT, padx=4)
        tk.Button(top, text="Start", command=self.start, bg="#2ECC71", fg="white").pack(side=tk.LEFT, padx=4)
        tk.Button(top, text="Reset", command=self.reset).pack(side=tk.LEFT, padx=4)
        tk.Button(top, text="Chart", command=lambda: benchmark_snake(True), bg="#E17055", fg="white").pack(side=tk.LEFT, padx=4)

        self.canvas = tk.Canvas(self.root, width=420, height=420, bg="#1E272E")
        self.canvas.pack(padx=10, pady=6)
        self.status = tk.StringVar(value="Ready.")
        tk.Label(self.root, textvariable=self.status, bg="#2D3436", fg="white", anchor="w", padx=10, pady=6).pack(fill=tk.X, side=tk.BOTTOM)

    def reset(self):
        if self.after_id:
            self.root.after_cancel(self.after_id)
            self.after_id = None
        self.snake = [(6, 6), (6, 5)]
        self.food = (3, 9)
        self.score = 0
        self.draw([])

    def draw(self, path):
        self.canvas.delete("all")
        cell = 420 // self.size
        for pr, pc in path[1:]:
            self.canvas.create_rectangle(pc * cell + 12, pr * cell + 12, (pc + 1) * cell - 12, (pr + 1) * cell - 12, fill="#00CEC9", outline="")
        fr, fc = self.food
        self.canvas.create_oval(fc * cell + 5, fr * cell + 5, (fc + 1) * cell - 5, (fr + 1) * cell - 5, fill="#E74C3C", outline="")
        for i, (r, c) in enumerate(self.snake):
            col = "#2ECC71" if i == 0 else "#27AE60"
            self.canvas.create_rectangle(c * cell + 2, r * cell + 2, (c + 1) * cell - 2, (r + 1) * cell - 2, fill=col, outline="")

    def start(self):
        self.reset()
        self._tick()

    def _tick(self):
        nxt, path = choose_move(self.size, self.snake, self.food, self.mode_var.get())
        if nxt is None or nxt in self.snake[:-1]:
            self.status.set(f"Game Over! Score={self.score}")
            return
        self.snake.insert(0, nxt)
        if nxt == self.food:
            self.score += 1
            free = [(r, c) for r in range(self.size) for c in range(self.size) if (r, c) not in self.snake]
            if not free:
                self.status.set(f"Board Cleared! Score={self.score}")
                return
            self.food = random.choice(free)
        else:
            self.snake.pop()
        self.draw(path)
        self.status.set(f"Mode={self.mode_var.get()} | Score={self.score}")
        self.after_id = self.root.after(80, self._tick)

def run_cli():
    print("=== Project 31: Snake AI Agent ===")
    chart, scores, best_w = benchmark_snake(show_plot=False)
    print("GA Evolved Weights:", [round(x, 2) for x in best_w])
    for m, sc in scores.items():
        print(f"  {m:<10} -> Avg Score: {sc:.2f}")
    print("Saved chart:", chart)

def main():
    parser = argparse.ArgumentParser(description="Snake AI Agent")
    parser.add_argument("--cli", action="store_true")
    args = parser.parse_args()
    if args.cli:
        run_cli()
    else:
        root = tk.Tk()
        SnakeGUI(root)
        root.mainloop()

if __name__ == "__main__":
    main()
