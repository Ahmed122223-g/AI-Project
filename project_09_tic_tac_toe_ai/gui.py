import tkinter as tk
from tkinter import messagebox, scrolledtext, ttk

from algorithms import build_tree_preview, choose_ai_move, format_tree_preview
from board import EMPTY, PLAYER_O, PLAYER_X, check_winner, create_board, make_move
from comparison import (
    benchmark_minimax_vs_alphabeta,
    format_comparison_table,
    run_ai_vs_ai_tournament,
    save_comparison_chart,
)

class TicTacToeGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Tic-Tac-Toe AI (Minimax & Alpha-Beta) - Team of 6")
        self.root.geometry("760x600")

        self.size_var = tk.IntVar(value=3)
        self.algo_var = tk.StringVar(value="alpha_beta")
        self.diff_var = tk.StringVar(value="hard")
        self.board = create_board(3)
        self.game_over = False
        self.buttons = []

        self._build_ui()
        self._render_board()

    def _build_ui(self):

        top = tk.Frame(self.root, padx=10, pady=8)
        top.pack(fill=tk.X)

        tk.Label(top, text="Board:").pack(side=tk.LEFT)
        size_box = ttk.Combobox(top, textvariable=self.size_var, values=[3, 4], width=4, state="readonly")
        size_box.pack(side=tk.LEFT, padx=(4, 12))
        size_box.bind("<<ComboboxSelected>>", lambda _e: self.reset_game())

        tk.Label(top, text="Algorithm:").pack(side=tk.LEFT)
        algo_box = ttk.Combobox(
            top, textvariable=self.algo_var, values=["alpha_beta", "minimax"], width=12, state="readonly"
        )
        algo_box.pack(side=tk.LEFT, padx=(4, 12))

        tk.Label(top, text="Difficulty:").pack(side=tk.LEFT)
        diff_box = ttk.Combobox(
            top, textvariable=self.diff_var, values=["easy", "medium", "hard"], width=8, state="readonly"
        )
        diff_box.pack(side=tk.LEFT, padx=(4, 12))

        tk.Button(top, text="New Game", command=self.reset_game, bg="#3498db", fg="white").pack(side=tk.LEFT, padx=4)

        actions = tk.Frame(self.root, padx=10, pady=4)
        actions.pack(fill=tk.X)
        tk.Button(actions, text="Show 2-Level Tree", command=self.show_tree).pack(side=tk.LEFT, padx=4)
        tk.Button(actions, text="AI vs AI (100 Games)", command=self.run_tournament).pack(side=tk.LEFT, padx=4)
        tk.Button(actions, text="Save Comparison Chart", command=self.run_benchmark).pack(side=tk.LEFT, padx=4)

        self.status_var = tk.StringVar(value="Your turn (X). Click a cell to play.")
        tk.Label(self.root, textvariable=self.status_var, font=("Arial", 12, "bold"), pady=6).pack()

        self.board_frame = tk.Frame(self.root, pady=10)
        self.board_frame.pack()

        self.info_var = tk.StringVar(value="AI stats will appear here after each move.")
        tk.Label(self.root, textvariable=self.info_var, fg="#2c3e50", font=("Consolas", 10)).pack(pady=4)

        self.log_box = scrolledtext.ScrolledText(self.root, height=11, font=("Consolas", 9))
        self.log_box.pack(fill=tk.BOTH, expand=True, padx=12, pady=(4, 10))

    def _render_board(self):
        for widget in self.board_frame.winfo_children():
            widget.destroy()
        self.buttons = []
        size = len(self.board)
        btn_size = 5 if size == 3 else 4
        font_size = 24 if size == 3 else 18

        for r in range(size):
            row_btns = []
            for c in range(size):
                val = self.board[r][c]
                fg = "#2980b9" if val == PLAYER_X else "#c0392b"
                btn = tk.Button(
                    self.board_frame,
                    text=val,
                    width=btn_size,
                    height=2,
                    font=("Arial", font_size, "bold"),
                    fg=fg,
                    command=lambda rr=r, cc=c: self.on_cell_click(rr, cc),
                )
                btn.grid(row=r, column=c, padx=3, pady=3)
                row_btns.append(btn)
            self.buttons.append(row_btns)

    def reset_game(self):
        size = int(self.size_var.get())
        self.board = create_board(size)
        self.game_over = False
        self.status_var.set(f"New {size}x{size} game. Your turn (X).")
        self.info_var.set("AI stats will appear here after each move.")
        self._render_board()

    def _log(self, text):
        self.log_box.delete("1.0", tk.END)
        self.log_box.insert(tk.END, text)

    def on_cell_click(self, row, col):
        if self.game_over or self.board[row][col] != EMPTY:
            return

        self.board = make_move(self.board, row, col, PLAYER_X)
        self._render_board()

        winner = check_winner(self.board)
        if winner is not None:
            self._finish_game(winner)
            return

        res = choose_ai_move(
            self.board,
            player=PLAYER_O,
            algorithm=self.algo_var.get(),
            difficulty=self.diff_var.get(),
        )
        if res["move"] is not None:
            r, c = res["move"]
            self.board = make_move(self.board, r, c, PLAYER_O)
            self._render_board()
            self.info_var.set(
                f"AI ({res['algorithm']}, {self.diff_var.get()}): move=({r},{c}) | "
                f"score={res['score']} | nodes={res['nodes']} | pruned={res['pruned']} | "
                f"time={res['time_ms']:.2f} ms"
            )

        winner = check_winner(self.board)
        if winner is not None:
            self._finish_game(winner)
        else:
            self.status_var.set("Your turn (X).")

    def _finish_game(self, winner):
        self.game_over = True
        if winner == "Draw":
            self.status_var.set("It's a Draw!")
        elif winner == PLAYER_X:
            self.status_var.set("You win (X)!")
        else:
            self.status_var.set("AI wins (O)!")

    def show_tree(self):
        tree = build_tree_preview(self.board, player=PLAYER_O)
        self._log("=== First 2 Levels of Game Tree (Alpha-Beta, O to move) ===\n" + format_tree_preview(tree))

    def run_tournament(self):
        size = int(self.size_var.get())
        diff_o = "easy" if size == 3 else "easy"
        stats = run_ai_vs_ai_tournament(num_games=100, size=size, diff_x="hard", diff_o=diff_o)
        text = (
            f"=== AI vs AI Tournament ({stats['games']} games, {size}x{size}) ===\n"
            f"AI-X (hard) vs AI-O ({diff_o}):\n"
            f"  X Wins : {stats['X_wins']}\n"
            f"  O Wins : {stats['O_wins']}\n"
            f"  Draws  : {stats['draws']}\n"
            f"  Avg moves/game: {stats['avg_moves']:.2f}\n"
        )
        self._log(text)

    def run_benchmark(self):
        rows = benchmark_minimax_vs_alphabeta()
        path = save_comparison_chart(rows, show_plot=False)
        self._log("=== Minimax vs Alpha-Beta Benchmark ===\n" + format_comparison_table(rows) + f"\n\nSaved chart: {path}")
        messagebox.showinfo("Benchmark Saved", f"Chart saved to:\n{path}")

def launch_gui():
    root = tk.Tk()
    TicTacToeGUI(root)
    root.mainloop()
