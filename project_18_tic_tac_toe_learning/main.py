# Open the web lab before loading any desktop dependencies.
if __name__ == "__main__":
    import sys
    if "--cli" not in sys.argv:
        from pathlib import Path
        from runpy import run_path
        run_path(str(Path(__file__).resolve().parents[1] / "web_start.py"))["launch"](18)
        raise SystemExit

import argparse
import random
import tkinter as tk
from tkinter import messagebox, ttk

from ttt_learn import check_winner, minimax_ttt, run_experiments

class TTTLearnGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Tic-Tac-Toe Agent That Learns (Project 18 - Team of 6)")
        self.root.geometry("460x500")
        self.exp_data = run_experiments(show_plot=False)
        self.clf = self.exp_data["clf"]
        self.board = [0] * 9
        self._build_ui()

    def _build_ui(self):
        top = tk.Frame(self.root, padx=10, pady=8)
        top.pack(fill=tk.X)
        tk.Label(top, text="Opponent (X):").pack(side=tk.LEFT)
        self.opp_var = tk.StringVar(value="KNN")
        ttk.Combobox(top, textvariable=self.opp_var, values=["KNN", "Minimax", "Alpha-Beta", "Random"], state="readonly", width=12).pack(side=tk.LEFT, padx=4)
        tk.Button(top, text="New Game", command=self.new_game, bg="#2ECC71", fg="white").pack(side=tk.LEFT, padx=4)
        tk.Button(top, text="Charts", command=lambda: run_experiments(True), bg="#E17055", fg="white").pack(side=tk.LEFT, padx=4)

        self.grid_frame = tk.Frame(self.root)
        self.grid_frame.pack(pady=10)
        self.btns = []
        for i in range(9):
            b = tk.Button(self.grid_frame, text="", width=5, height=2, font=("Arial", 20, "bold"), command=lambda idx=i: self.human_click(idx))
            b.grid(row=i // 3, column=i % 3, padx=3, pady=3)
            self.btns.append(b)

        info = (
            f"Dataset: {self.exp_data['dataset_size']} states | Best K={self.exp_data['best_k']} "
            f"(Test Acc={self.exp_data['best_test_acc']:.1f}%)\n"
            f"KNN vs Random: {self.exp_data['knn_vs_random_50']}/50 wins"
        )
        tk.Label(self.root, text=info, font=("Consolas", 9), pady=6).pack()
        self.new_game()

    def new_game(self):
        self.board = [0] * 9
        self.ai_move()
        self.refresh()

    def refresh(self):
        for i, b in enumerate(self.btns):
            txt = "X" if self.board[i] == 1 else ("O" if self.board[i] == -1 else "")
            b.config(text=txt)

    def ai_move(self):
        if check_winner(self.board) is not None or 0 not in self.board:
            return
        opp = self.opp_var.get()
        if opp == "KNN":
            mv = int(self.clf.predict([self.board])[0])
            if self.board[mv] != 0:
                mv = random.choice([i for i, v in enumerate(self.board) if v == 0])
        elif opp == "Minimax":
            _, mv = minimax_ttt(tuple(self.board), 1, use_ab=False)
        elif opp == "Alpha-Beta":
            _, mv = minimax_ttt(tuple(self.board), 1, use_ab=True)
        else:
            mv = random.choice([i for i, v in enumerate(self.board) if v == 0])
        self.board[mv] = 1

    def human_click(self, idx):
        if self.board[idx] != 0 or check_winner(self.board) is not None:
            return
        self.board[idx] = -1
        self.refresh()
        if self._check_end():
            return
        self.ai_move()
        self.refresh()
        self._check_end()

    def _check_end(self):
        w = check_winner(self.board)
        if w == 1:
            messagebox.showinfo("Game Over", f"{self.opp_var.get()} (X) Wins!")
            return True
        if w == -1:
            messagebox.showinfo("Game Over", "You (O) Win!")
            return True
        if 0 not in self.board:
            messagebox.showinfo("Game Over", "Draw!")
            return True
        return False

def run_cli():
    s_mm, s_ab = {"nodes": 0}, {"nodes": 0}
    minimax_ttt((0,) * 9, 1, use_ab=False, stats=s_mm)
    minimax_ttt((0,) * 9, 1, use_ab=True, stats=s_ab)
    print("=== Project 18: Tic-Tac-Toe Agent That Learns ===")
    print(f"First move nodes -> Minimax: {s_mm['nodes']} | Alpha-Beta: {s_ab['nodes']}")
    res = run_experiments(show_plot=False)
    print(f"Generated dataset size: {res['dataset_size']}")
    print(f"Best K: {res['best_k']} | Test Accuracy: {res['best_test_acc']:.2f}%")
    print(f"KNN vs Random (50 games): {res['knn_vs_random_50']} wins")
    print(f"Minimax vs Random (20 games): {res['mm_vs_random_20']} wins")
    print("Saved chart:", res["chart"])

def main():
    parser = argparse.ArgumentParser(description="Tic-Tac-Toe Learning Agent")
    parser.add_argument("--cli", action="store_true")
    args = parser.parse_args()
    if args.cli:
        run_cli()
    else:
        root = tk.Tk()
        TTTLearnGUI(root)
        root.mainloop()

if __name__ == "__main__":
    main()
