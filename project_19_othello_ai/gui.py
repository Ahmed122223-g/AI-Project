import tkinter as tk
from tkinter import messagebox, ttk

from ai import HAND_TUNED_WEIGHTS, choose_move
from comparison import run_strategy_tournament, save_comparison_charts
from game import (
    BLACK,
    BOARD_SIZE,
    WHITE,
    apply_move,
    count_pieces,
    create_initial_board,
    get_valid_moves,
    get_winner,
    is_game_over,
    player_name,
)
from optimizer import run_genetic_algorithm, run_hill_climbing

CELL_SIZE = 60
MARGIN = 20

class OthelloGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Project 19: Othello (Reversi) AI with Evolved Strategy")

        self.board = create_initial_board()
        self.current_player = BLACK
        self.game_running = False
        self.strategies = {
            "Hand-Tuned": dict(HAND_TUNED_WEIGHTS),
        }

        self.mode_var = tk.StringVar(value="Human (Black) vs AI (White)")
        self.algo_var = tk.StringVar(value="alphabeta")
        self.depth_var = tk.IntVar(value=2)
        self.strategy_var = tk.StringVar(value="Hand-Tuned")
        self.status_var = tk.StringVar(value="Your turn: Black (X). Click a highlighted square.")
        self.score_var = tk.StringVar(value="Black (X): 2  |  White (O): 2")
        self.stats_var = tk.StringVar(value="Last AI move: -")

        self._build_ui()
        self.draw_board()

    def _build_ui(self):
        top = tk.Frame(self.root, padx=10, pady=8)
        top.pack(fill=tk.X)

        tk.Label(top, text="Mode:").pack(side=tk.LEFT)
        ttk.Combobox(
            top, textvariable=self.mode_var, width=26, state="readonly",
            values=["Human (Black) vs AI (White)", "AI vs AI"],
        ).pack(side=tk.LEFT, padx=4)

        tk.Label(top, text="Algo:").pack(side=tk.LEFT, padx=(8, 0))
        ttk.Combobox(
            top, textvariable=self.algo_var, width=10, state="readonly",
            values=["alphabeta", "minimax"],
        ).pack(side=tk.LEFT, padx=4)

        tk.Label(top, text="Depth:").pack(side=tk.LEFT, padx=(8, 0))
        tk.Spinbox(top, from_=1, to=4, width=3, textvariable=self.depth_var).pack(side=tk.LEFT, padx=4)

        tk.Label(top, text="Weights:").pack(side=tk.LEFT, padx=(8, 0))
        self.strategy_box = ttk.Combobox(
            top, textvariable=self.strategy_var, width=13, state="readonly",
            values=list(self.strategies.keys()),
        )
        self.strategy_box.pack(side=tk.LEFT, padx=4)

        btns = tk.Frame(self.root, padx=10, pady=4)
        btns.pack(fill=tk.X)
        tk.Button(btns, text="New Game", command=self.reset_game, bg="#2e7d32", fg="white").pack(side=tk.LEFT, padx=3)
        tk.Button(btns, text="AI Step", command=self.ai_move).pack(side=tk.LEFT, padx=3)
        tk.Button(btns, text="Evolve (GA vs HC) & Chart", command=self.run_evolution).pack(side=tk.LEFT, padx=3)

        canvas_size = BOARD_SIZE * CELL_SIZE + MARGIN * 2
        self.canvas = tk.Canvas(self.root, width=canvas_size, height=canvas_size, bg="#1b5e20")
        self.canvas.pack(padx=10, pady=6)
        self.canvas.bind("<Button-1>", self.on_click)

        info = tk.Frame(self.root, padx=10, pady=6)
        info.pack(fill=tk.X)
        tk.Label(info, textvariable=self.score_var, font=("Arial", 11, "bold")).pack(anchor="w")
        tk.Label(info, textvariable=self.status_var, fg="#1565c0").pack(anchor="w")
        tk.Label(info, textvariable=self.stats_var, fg="#555555").pack(anchor="w")

    def draw_board(self):
        self.canvas.delete("all")
        valid = set(get_valid_moves(self.board, self.current_player))

        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                x1 = MARGIN + c * CELL_SIZE
                y1 = MARGIN + r * CELL_SIZE
                x2 = x1 + CELL_SIZE
                y2 = y1 + CELL_SIZE
                self.canvas.create_rectangle(x1, y1, x2, y2, fill="#2e7d32", outline="#143d16", width=1.5)

                cell = self.board[r][c]
                pad = 6
                if cell == BLACK:
                    self.canvas.create_oval(x1 + pad, y1 + pad, x2 - pad, y2 - pad, fill="#111111", outline="#333333")
                elif cell == WHITE:
                    self.canvas.create_oval(x1 + pad, y1 + pad, x2 - pad, y2 - pad, fill="#f5f5f5", outline="#cccccc")
                elif (r, c) in valid:
                    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
                    self.canvas.create_oval(cx - 5, cy - 5, cx + 5, cy + 5, fill="#ffeb3b", outline="")

        b, w = count_pieces(self.board)
        self.score_var.set(f"Black (X): {b}  |  White (O): {w}")

    def reset_game(self):
        self.board = create_initial_board()
        self.current_player = BLACK
        self.stats_var.set("Last AI move: -")
        self.status_var.set("New game started. Black (X) to move.")
        self.draw_board()
        if self.mode_var.get() == "AI vs AI":
            self.root.after(250, self.ai_auto_loop)

    def finish_check(self):
        if is_game_over(self.board):
            winner = get_winner(self.board)
            self.status_var.set(f"Game Over! Winner: {player_name(winner)}")
            self.draw_board()
            return True
        if not get_valid_moves(self.board, self.current_player):
            skipped = player_name(self.current_player)
            self.current_player = -self.current_player
            self.status_var.set(f"{skipped} has no moves (PASS). {player_name(self.current_player)}'s turn.")
            self.draw_board()
        return False

    def on_click(self, event):
        if is_game_over(self.board):
            return
        if self.mode_var.get() == "AI vs AI":
            return
        if self.current_player != BLACK:
            return

        c = (event.x - MARGIN) // CELL_SIZE
        r = (event.y - MARGIN) // CELL_SIZE
        valid = get_valid_moves(self.board, BLACK)
        if (r, c) not in valid:
            return

        self.board = apply_move(self.board, r, c, BLACK)
        self.current_player = WHITE
        self.draw_board()
        if not self.finish_check() and self.current_player == WHITE:
            self.status_var.set("AI (White) is thinking...")
            self.root.after(150, self.ai_move)

    def ai_move(self):
        if self.finish_check():
            return
        algo = self.algo_var.get()
        depth = max(1, min(4, int(self.depth_var.get())))
        weights = self.strategies.get(self.strategy_var.get(), HAND_TUNED_WEIGHTS)
        res = choose_move(self.board, self.current_player, algo, depth, weights)
        if res["move"] is not None:
            self.board = apply_move(self.board, res["move"][0], res["move"][1], self.current_player)
            self.stats_var.set(
                f"Last AI move: {res['move']} | score={res['score']:.1f} | "
                f"nodes={res['nodes']} | cutoffs={res['cutoffs']} | {res['time_ms']:.1f} ms"
            )
            self.current_player = -self.current_player
        self.draw_board()
        if not self.finish_check():
            self.status_var.set(f"Turn: {player_name(self.current_player)}")

    def ai_auto_loop(self):
        if self.mode_var.get() != "AI vs AI" or is_game_over(self.board):
            return
        self.ai_move()
        if not is_game_over(self.board):
            self.root.after(200, self.ai_auto_loop)

    def run_evolution(self):
        self.status_var.set("Running GA & Hill Climbing optimization...")
        self.root.update_idletasks()
        ga_res = run_genetic_algorithm(pop_size=6, generations=5)
        hc_res = run_hill_climbing(steps=10)
        self.strategies["GA Evolved"] = ga_res["best_weights"]
        self.strategies["Hill Climbing"] = hc_res["best_weights"]
        self.strategy_box["values"] = list(self.strategies.keys())
        self.strategy_var.set("GA Evolved")

        stats, _ = run_strategy_tournament(ga_res["best_weights"], hc_res["best_weights"], depth=1)
        path = save_comparison_charts(ga_res, hc_res, stats, show_plot=True)
        self.status_var.set(f"Evolution done! GA fitness={ga_res['best_fitness']}, HC={hc_res['best_fitness']}")
        messagebox.showinfo("Evolution Complete", f"Saved chart to:\n{path}")

def launch_gui():
    root = tk.Tk()
    OthelloGUI(root)
    root.mainloop()
