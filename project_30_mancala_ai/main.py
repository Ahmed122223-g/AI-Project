# Open the web lab before loading any desktop dependencies.
if __name__ == "__main__":
    import sys
    if "--cli" not in sys.argv:
        from pathlib import Path
        from runpy import run_path
        run_path(str(Path(__file__).resolve().parents[1] / "web_start.py"))["launch"](30)
        raise SystemExit

import argparse
import tkinter as tk
from tkinter import messagebox

from mancala import (
    apply_move,
    benchmark_mancala,
    evolve_weights_ga,
    initial_board,
    is_terminal,
    iterative_deepening_kalah,
    minimax_kalah,
)

class MancalaGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Mancala (Kalah) AI (Project 30 - Team of 6)")
        self.root.geometry("700x360")
        self.board = initial_board()
        self._build_ui()
        self.refresh()

    def _build_ui(self):
        top = tk.Frame(self.root, padx=10, pady=8)
        top.pack(fill=tk.X)
        tk.Button(top, text="New Game", command=self.new_game, bg="#2ECC71", fg="white").pack(side=tk.LEFT, padx=4)
        tk.Button(top, text="Depth Chart", command=lambda: benchmark_mancala(True), bg="#E17055", fg="white").pack(side=tk.LEFT, padx=4)

        self.frame = tk.Frame(self.root, bg="#873600", padx=12, pady=12)
        self.frame.pack(pady=10)

        self.store1 = tk.Label(self.frame, text="AI\n0", width=6, height=5, bg="#F5CBA7", font=("Arial", 12, "bold"))
        self.store1.grid(row=0, column=0, rowspan=2, padx=6)

        self.ai_btns = []
        for i in range(6):
            lbl = tk.Label(self.frame, text="4", width=5, height=2, bg="#FDEBD0", font=("Arial", 11, "bold"))
            lbl.grid(row=0, column=6 - i, padx=4, pady=4)
            self.ai_btns.append(lbl)

        self.hu_btns = []
        for i in range(6):
            b = tk.Button(self.frame, text="4", width=5, height=2, bg="#D5F5E3", font=("Arial", 11, "bold"), command=lambda p=i: self.human_move(p))
            b.grid(row=1, column=i + 1, padx=4, pady=4)
            self.hu_btns.append(b)

        self.store0 = tk.Label(self.frame, text="You\n0", width=6, height=5, bg="#ABEBC6", font=("Arial", 12, "bold"))
        self.store0.grid(row=0, column=7, rowspan=2, padx=6)

        self.status = tk.StringVar(value="Your turn! Click any bottom pit.")
        tk.Label(self.root, textvariable=self.status, bg="#2D3436", fg="white", anchor="w", padx=10, pady=6).pack(fill=tk.X, side=tk.BOTTOM)

    def new_game(self):
        self.board = initial_board()
        self.refresh()
        self.status.set("Your turn! Click any bottom pit.")

    def refresh(self):
        self.store0.config(text=f"You\n{self.board[6]}")
        self.store1.config(text=f"AI\n{self.board[13]}")
        for i in range(6):
            self.hu_btns[i].config(text=str(self.board[i]))
            self.ai_btns[i].config(text=str(self.board[7 + i]))

    def human_move(self, pit):
        if self.board[pit] == 0 or is_terminal(self.board):
            return
        self.board, extra = apply_move(self.board, pit, 0)
        self.refresh()
        if is_terminal(self.board):
            self._finish()
            return
        if extra:
            self.status.set("Extra turn! Play again.")
            return
        self.root.after(300, self.ai_turn)

    def ai_turn(self):
        while not is_terminal(self.board):
            mv, d = iterative_deepening_kalah(self.board, 1, time_budget_s=0.1)
            self.board, extra = apply_move(self.board, mv, 1)
            self.refresh()
            self.status.set(f"AI played pit {mv - 6} (ID depth={d}).")
            if not extra:
                break
        if is_terminal(self.board):
            self._finish()

    def _finish(self):
        msg = f"Final Score -> You: {self.board[6]} | AI: {self.board[13]}"
        self.status.set(msg)
        messagebox.showinfo("Game Over", msg)

def run_cli():
    b = initial_board()
    print("=== Project 30: Mancala (Kalah) AI ===")
    for d in (2, 3, 4):
        s1, s2 = {"nodes": 0}, {"nodes": 0}
        minimax_kalah(b, d, 0, use_ab=False, ordered=False, stats=s1)
        minimax_kalah(b, d, 0, use_ab=True, ordered=True, stats=s2)
        print(f"Depth {d}: Minimax={s1['nodes']} nodes | Alpha-Beta (ordered)={s2['nodes']} nodes")
    best_w = evolve_weights_ga()
    print(f"GA Evolved Eval Weights: {[round(x, 3) for x in best_w]}")
    print("Saved chart:", benchmark_mancala(show_plot=False))

def main():
    parser = argparse.ArgumentParser(description="Mancala AI")
    parser.add_argument("--cli", action="store_true")
    args = parser.parse_args()
    if args.cli:
        run_cli()
    else:
        root = tk.Tk()
        MancalaGUI(root)
        root.mainloop()

if __name__ == "__main__":
    main()
