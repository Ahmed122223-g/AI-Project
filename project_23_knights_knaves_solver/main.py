# Open the web lab before loading any desktop dependencies.
if __name__ == "__main__":
    import sys
    if "--cli" not in sys.argv:
        from pathlib import Path
        from runpy import run_path
        run_path(str(Path(__file__).resolve().parents[1] / "web_start.py"))["launch"](23)
        raise SystemExit

import argparse
import tkinter as tk
from tkinter import ttk

from puzzles import PUZZLES, benchmark_puzzles, resolution_entails, solve_puzzle_tt

class PuzzleSolverGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Logic Puzzle Solver - Knights & Knaves (Project 23 - Team of 6)")
        self.root.geometry("820x560")
        self._build_ui()
        self.solve_selected()

    def _build_ui(self):
        top = tk.Frame(self.root, padx=10, pady=8)
        top.pack(fill=tk.X)
        tk.Label(top, text="Puzzle:").pack(side=tk.LEFT)
        self.puz_var = tk.StringVar(value=list(PUZZLES.keys())[1])
        cb = ttk.Combobox(top, textvariable=self.puz_var, values=list(PUZZLES.keys()), state="readonly", width=55)
        cb.pack(side=tk.LEFT, padx=5)
        cb.bind("<<ComboboxSelected>>", lambda _e: self.solve_selected())
        tk.Button(top, text="Solve", command=self.solve_selected, bg="#2ECC71", fg="white").pack(side=tk.LEFT, padx=4)
        tk.Button(top, text="Chart", command=lambda: benchmark_puzzles(True), bg="#E17055", fg="white").pack(side=tk.LEFT, padx=4)

        self.output = tk.Text(self.root, font=("Consolas", 10), padx=10, pady=10)
        self.output.pack(fill=tk.BOTH, expand=True, padx=10, pady=8)

    def solve_selected(self):
        name = self.puz_var.get()
        kb = PUZZLES[name]
        models, tt_ms = solve_puzzle_tt(kb)
        self.output.delete("1.0", tk.END)
        self.output.insert(tk.END, f"Puzzle: {name}\nKB Sentences:\n")
        for s in kb:
            self.output.insert(tk.END, f"  - {s}\n")
        self.output.insert(tk.END, f"\nTruth-Table Models ({tt_ms:.3f} ms):\n")
        for m in models:
            lbls = {k: ("Knight/True" if v else "Knave/False") for k, v in m.items()}
            self.output.insert(tk.END, f"  {lbls}\n")

        if models:
            q = sorted(models[0].keys())[0]
            if not models[0][q]:
                q = "~" + q
            ent, steps, r_ms = resolution_entails(kb, q)
            self.output.insert(tk.END, f"\nResolution Proof for '{q}' ({r_ms:.3f} ms) -> {ent}:\n")
            for st in steps[:12]:
                self.output.insert(tk.END, f"  {st}\n")

def run_cli():
    print("=== Project 23: Logic Puzzle Solver (10 Puzzles) ===")
    for name, kb in PUZZLES.items():
        models, ms = solve_puzzle_tt(kb)
        print(f"{name[:42]:<42} | models={len(models)} | {models[0] if models else 'None'} ({ms:.2f}ms)")
    print("Saved chart:", benchmark_puzzles(show_plot=False))

def main():
    parser = argparse.ArgumentParser(description="Knights & Knaves Solver")
    parser.add_argument("--cli", action="store_true")
    args = parser.parse_args()
    if args.cli:
        run_cli()
    else:
        root = tk.Tk()
        PuzzleSolverGUI(root)
        root.mainloop()

if __name__ == "__main__":
    main()
