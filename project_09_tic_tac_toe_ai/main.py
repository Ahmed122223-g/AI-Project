# Open the web lab before loading any desktop dependencies.
if __name__ == "__main__":
    import sys
    if "--cli" not in sys.argv:
        from pathlib import Path
        from runpy import run_path
        run_path(str(Path(__file__).resolve().parents[1] / "web_start.py"))["launch"](9)
        raise SystemExit

import argparse

from algorithms import build_tree_preview, format_tree_preview
from board import PLAYER_O, PLAYER_X, create_board, format_board, make_move
from comparison import (
    benchmark_minimax_vs_alphabeta,
    format_comparison_table,
    run_ai_vs_ai_tournament,
    save_comparison_chart,
)

def run_cli():
    print("=== Project 09: Tic-Tac-Toe AI (3x3 & 4x4, Team of 6) ===")

    board = create_board(3)
    board = make_move(board, 1, 1, PLAYER_X)
    board = make_move(board, 0, 0, PLAYER_O)
    print("\nSample 3x3 board:")
    print(format_board(board))

    tree = build_tree_preview(board, player=PLAYER_X)
    print("\n--- First 2 Levels of Game Tree (Alpha-Beta) ---")
    print(format_tree_preview(tree))

    print("\n--- Minimax vs Alpha-Beta Comparison Table ---")
    rows = benchmark_minimax_vs_alphabeta()
    print(format_comparison_table(rows))
    chart_path = save_comparison_chart(rows, show_plot=False)
    print(f"\nSaved comparison chart to: {chart_path}")

    print("\n--- AI vs AI Tournament (100 games, 3x3: Hard vs Easy) ---")
    stats_hard_easy = run_ai_vs_ai_tournament(num_games=100, size=3, diff_x="hard", diff_o="easy")
    print(
        f"X Wins: {stats_hard_easy['X_wins']} | O Wins: {stats_hard_easy['O_wins']} | "
        f"Draws: {stats_hard_easy['draws']} | Avg moves: {stats_hard_easy['avg_moves']:.2f}"
    )

    print("\n--- AI vs AI Tournament (100 games, 3x3: Hard vs Hard) ---")
    stats_hard_hard = run_ai_vs_ai_tournament(num_games=100, size=3, diff_x="hard", diff_o="hard")
    print(
        f"X Wins: {stats_hard_hard['X_wins']} | O Wins: {stats_hard_hard['O_wins']} | "
        f"Draws: {stats_hard_hard['draws']} | Avg moves: {stats_hard_hard['avg_moves']:.2f}"
    )

def main():
    parser = argparse.ArgumentParser(description="Tic-Tac-Toe AI (Team of 6)")
    parser.add_argument("--cli", action="store_true", help="Run in console mode")
    args = parser.parse_args()

    if args.cli:
        run_cli()
    else:
        from gui import launch_gui
        launch_gui()

if __name__ == "__main__":
    main()
