# Open the web lab before loading any desktop dependencies.
if __name__ == "__main__":
    import sys
    if "--cli" not in sys.argv:
        from pathlib import Path
        from runpy import run_path
        run_path(str(Path(__file__).resolve().parents[1] / "web_start.py"))["launch"](19)
        raise SystemExit

import argparse

from ai import HAND_TUNED_WEIGHTS, play_game
from comparison import run_full_benchmark
from game import format_board, get_valid_moves, player_name, BLACK

def run_cli(depth=2, pop_size=8, generations=6):
    print("=== Project 19: Othello (Reversi) AI with Evolved Strategy ===")
    ga_result, hc_result, _ = run_full_benchmark(
        depth=depth, pop_size=pop_size, generations=generations, show_plot=False
    )

    print("\n=== Sample Match: GA Evolved (Black) vs Hand-Tuned (White), depth=1 ===")
    match = play_game(ga_result["best_weights"], HAND_TUNED_WEIGHTS, depth=1)
    print(format_board(match["board"], get_valid_moves(match["board"], BLACK)))
    print(f"Winner: {player_name(match['winner'])} in {match['turns']} turns.")

def main():
    parser = argparse.ArgumentParser(description="Othello (Reversi) AI with Evolved Strategy")
    parser.add_argument("--cli", action="store_true", help="Run console demo and save comparison chart")
    parser.add_argument("--depth", type=int, default=2, help="Search depth for Minimax vs Alpha-Beta")
    parser.add_argument("--pop", type=int, default=8, help="GA population size")
    parser.add_argument("--gens", type=int, default=6, help="GA generations")
    args = parser.parse_args()

    if args.cli:
        run_cli(depth=args.depth, pop_size=args.pop, generations=args.gens)
    else:
        from gui import launch_gui
        launch_gui()

if __name__ == "__main__":
    main()
