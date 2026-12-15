import os
import random

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from algorithms import choose_ai_move
from board import PLAYER_O, PLAYER_X, check_winner, create_board, make_move, other_player

def play_ai_game(size=3, algo_x="alpha_beta", diff_x="hard", algo_o="minimax", diff_o="easy", rng=None):

    board = create_board(size)
    current = PLAYER_X
    metrics = {"X_nodes": 0, "O_nodes": 0, "X_time_ms": 0.0, "O_time_ms": 0.0, "moves": 0}

    while True:
        winner = check_winner(board)
        if winner is not None:
            return winner, metrics

        if current == PLAYER_X:
            res = choose_ai_move(board, PLAYER_X, algorithm=algo_x, difficulty=diff_x, rng=rng)
            metrics["X_nodes"] += res["nodes"]
            metrics["X_time_ms"] += res["time_ms"]
        else:
            res = choose_ai_move(board, PLAYER_O, algorithm=algo_o, difficulty=diff_o, rng=rng)
            metrics["O_nodes"] += res["nodes"]
            metrics["O_time_ms"] += res["time_ms"]

        r, c = res["move"]
        board = make_move(board, r, c, current)
        metrics["moves"] += 1
        current = other_player(current)

def run_ai_vs_ai_tournament(num_games=100, size=3, diff_x="hard", diff_o="easy", seed=42):

    rng = random.Random(seed)
    stats = {"X_wins": 0, "O_wins": 0, "draws": 0, "games": num_games, "avg_moves": 0.0}
    total_moves = 0

    for _ in range(num_games):
        winner, metrics = play_ai_game(
            size=size,
            algo_x="alpha_beta",
            diff_x=diff_x,
            algo_o="alpha_beta",
            diff_o=diff_o,
            rng=rng,
        )
        if winner == PLAYER_X:
            stats["X_wins"] += 1
        elif winner == PLAYER_O:
            stats["O_wins"] += 1
        else:
            stats["draws"] += 1
        total_moves += metrics["moves"]

    stats["avg_moves"] = total_moves / max(1, num_games)
    return stats

def benchmark_minimax_vs_alphabeta():

    b_open = create_board(3)

    b_early = create_board(3)
    b_early = make_move(b_early, 1, 1, PLAYER_X)
    b_early = make_move(b_early, 0, 0, PLAYER_O)

    b_mid = create_board(3)
    b_mid = make_move(b_mid, 1, 1, PLAYER_X)
    b_mid = make_move(b_mid, 0, 0, PLAYER_O)
    b_mid = make_move(b_mid, 0, 2, PLAYER_X)
    b_mid = make_move(b_mid, 2, 0, PLAYER_O)

    b_4x4 = create_board(4)
    b_4x4 = make_move(b_4x4, 1, 1, PLAYER_X)
    b_4x4 = make_move(b_4x4, 2, 2, PLAYER_O)
    b_4x4 = make_move(b_4x4, 0, 0, PLAYER_X)

    cases = [
        ("3x3 Empty", b_open, 4),
        ("3x3 2-ply", b_early, None),
        ("3x3 4-ply", b_mid, None),
        ("4x4 (d=3)", b_4x4, 3),
    ]

    rows = []
    for label, board, depth_limit in cases:
        mm = choose_ai_move(board, PLAYER_X, algorithm="minimax", difficulty="hard", max_depth=depth_limit)
        ab = choose_ai_move(board, PLAYER_X, algorithm="alpha_beta", difficulty="hard", max_depth=depth_limit)
        reduction = (1 - ab["nodes"] / max(1, mm["nodes"])) * 100
        rows.append({
            "case": label,
            "mm_move": mm["move"],
            "mm_nodes": mm["nodes"],
            "mm_time_ms": mm["time_ms"],
            "ab_move": ab["move"],
            "ab_nodes": ab["nodes"],
            "ab_pruned": ab["pruned"],
            "ab_time_ms": ab["time_ms"],
            "reduction_pct": reduction,
        })
    return rows

def format_comparison_table(rows):

    header = (
        f"{'Position':<12} | {'MM Nodes':>9} | {'AB Nodes':>9} | {'Pruned':>8} | "
        f"{'Reduction':>9} | {'MM ms':>8} | {'AB ms':>8}"
    )
    sep = "-" * len(header)
    lines = [header, sep]
    for r in rows:
        lines.append(
            f"{r['case']:<12} | {r['mm_nodes']:>9} | {r['ab_nodes']:>9} | {r['ab_pruned']:>8} | "
            f"{r['reduction_pct']:>8.1f}% | {r['mm_time_ms']:>8.2f} | {r['ab_time_ms']:>8.2f}"
        )
    return "\n".join(lines)

def save_comparison_chart(rows, output_path=None, show_plot=False):

    if output_path is None:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        output_path = os.path.join(base_dir, "benchmark_comparison.png")

    labels = [r["case"] for r in rows]
    mm_nodes = [r["mm_nodes"] for r in rows]
    ab_nodes = [r["ab_nodes"] for r in rows]
    mm_times = [r["mm_time_ms"] for r in rows]
    ab_times = [r["ab_time_ms"] for r in rows]

    x = list(range(len(labels)))
    width = 0.36

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.5))
    ax1.bar([i - width / 2 for i in x], mm_nodes, width, label="Minimax", color="#e74c3c")
    ax1.bar([i + width / 2 for i in x], ab_nodes, width, label="Alpha-Beta", color="#2ecc71")
    ax1.set_title("Nodes Explored per Move")
    ax1.set_xticks(x)
    ax1.set_xticklabels(labels)
    ax1.set_ylabel("Nodes")
    ax1.legend()
    ax1.grid(axis="y", linestyle="--", alpha=0.4)

    ax2.bar([i - width / 2 for i in x], mm_times, width, label="Minimax", color="#e74c3c")
    ax2.bar([i + width / 2 for i in x], ab_times, width, label="Alpha-Beta", color="#2ecc71")
    ax2.set_title("Time per Move (ms)")
    ax2.set_xticks(x)
    ax2.set_xticklabels(labels)
    ax2.set_ylabel("Milliseconds")
    ax2.legend()
    ax2.grid(axis="y", linestyle="--", alpha=0.4)

    fig.suptitle("Tic-Tac-Toe AI: Minimax vs Alpha-Beta Pruning", fontsize=13)
    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    if show_plot:
        plt.show()
    plt.close(fig)
    return output_path
