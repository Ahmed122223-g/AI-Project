# Open the web lab before loading any desktop dependencies.
if __name__ == "__main__":
    import sys
    if "--cli" not in sys.argv:
        from pathlib import Path
        from runpy import run_path
        run_path(str(Path(__file__).resolve().parents[1] / "web_start.py"))["launch"](17)
        raise SystemExit

import argparse
import time
import tkinter as tk
from tkinter import messagebox, ttk

from connect_four import (
    AI,
    COLS,
    EMPTY,
    PLAYER,
    ROWS,
    benchmark_c4,
    check_win,
    create_board,
    drop_piece,
    minimax_c4,
    run_tournament,
    valid_cols,
)

class Connect4GUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Connect-Four AI (Project 17 - Team of 6)")
        self.board = create_board()
        self.game_over = False
        self._build_ui()
        self.draw_board()

    def _build_ui(self):
        top = tk.Frame(self.root, padx=10, pady=6)
        top.pack(fill=tk.X)
        tk.Label(top, text="Difficulty:").pack(side=tk.LEFT)
        self.diff_var = tk.StringVar(value="Hard (depth=4)")
        ttk.Combobox(top, textvariable=self.diff_var, values=["Easy (depth=2)", "Medium (depth=3)", "Hard (depth=4)"], state="readonly", width=15).pack(side=tk.LEFT, padx=4)
        tk.Button(top, text="New Game", command=self.new_game, bg="#2ECC71", fg="white").pack(side=tk.LEFT, padx=4)
        tk.Button(top, text="50-Game AI Match", command=self.show_tournament, bg="#6C5CE7", fg="white").pack(side=tk.LEFT, padx=4)
        tk.Button(top, text="Depth Chart", command=lambda: benchmark_c4(True), bg="#E17055", fg="white").pack(side=tk.LEFT, padx=4)

        self.canvas = tk.Canvas(self.root, width=490, height=420, bg="#0984E3")
        self.canvas.pack(padx=10, pady=6)
        self.canvas.bind("<Button-1>", self.on_click)

        self.status = tk.StringVar(value="Your turn (Red). Click any column!")
        tk.Label(self.root, textvariable=self.status, bg="#2D3436", fg="white", anchor="w", padx=10, pady=6).pack(fill=tk.X, side=tk.BOTTOM)

    def new_game(self):
        self.board = create_board()
        self.game_over = False
        self.draw_board()
        self.status.set("Your turn (Red).")

    def draw_board(self):
        self.canvas.delete("all")
        cell = 70
        for r in range(ROWS):
            for c in range(COLS):
                x1, y1 = c * cell + 8, r * cell + 8
                x2, y2 = (c + 1) * cell - 8, (r + 1) * cell - 8
                color = "#FFFFFF" if self.board[r][c] == EMPTY else ("#E74C3C" if self.board[r][c] == PLAYER else "#F1C40F")
                self.canvas.create_oval(x1, y1, x2, y2, fill=color, outline="#2C3E50", width=2)

    def on_click(self, event):
        if self.game_over:
            return
        col = event.x // 70
        if col not in valid_cols(self.board):
            return
        drop_piece(self.board, col, PLAYER)
        self.draw_board()
        if check_win(self.board, PLAYER):
            self.game_over = True
            self.status.set("You Win!")
            messagebox.showinfo("Game Over", "You Win!")
            return
        if not valid_cols(self.board):
            self.game_over = True
            self.status.set("Draw!")
            return

        depth = int(self.diff_var.get().split("=")[1].rstrip(")"))
        stats = {"nodes": 0}
        t0 = time.perf_counter()
        _, ai_col = minimax_c4(self.board, depth, True, use_ab=True, ordered=True, stats=stats)
        ms = (time.perf_counter() - t0) * 1000
        drop_piece(self.board, ai_col, AI)
        self.draw_board()
        if check_win(self.board, AI):
            self.game_over = True
            self.status.set("AI Wins!")
            messagebox.showinfo("Game Over", "AI Wins!")
        else:
            self.status.set(f"AI dropped in col {ai_col+1} (nodes={stats['nodes']}, {ms:.1f} ms). Your turn!")

    def show_tournament(self):
        wa, ws, dr = run_tournament(50)
        messagebox.showinfo("50-Game AI vs AI", f"Advanced Eval Wins: {wa}\nSimple Eval Wins: {ws}\nDraws: {dr}")

def run_cli():
    b = create_board()
    drop_piece(b, 3, PLAYER)
    print("=== Project 17: Connect-Four AI ===")
    for d in (2, 3, 4):
        s_mm, s_ab = {"nodes": 0}, {"nodes": 0}
        minimax_c4(b, d, True, use_ab=False, ordered=False, stats=s_mm)
        minimax_c4(b, d, True, use_ab=True, ordered=True, stats=s_ab)
        print(f"Depth {d}: Minimax={s_mm['nodes']} nodes | Alpha-Beta (center-first)={s_ab['nodes']} nodes")
    wa, ws, dr = run_tournament(50)
    print(f"50-Game Tournament (Advanced vs Simple): Adv={wa}, Simple={ws}, Draws={dr}")
    print("Saved chart:", benchmark_c4(show_plot=False))

def main():
    parser = argparse.ArgumentParser(description="Connect-Four AI")
    parser.add_argument("--cli", action="store_true")
    args = parser.parse_args()
    if args.cli:
        run_cli()
    else:
        root = tk.Tk()
        Connect4GUI(root)
        root.mainloop()

if __name__ == "__main__":
    main()
