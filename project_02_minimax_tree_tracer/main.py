# Open the web lab before loading any desktop dependencies.
if __name__ == "__main__":
    import sys
    if "--cli" not in sys.argv:
        from pathlib import Path
        from runpy import run_path
        run_path(str(Path(__file__).resolve().parents[1] / "web_start.py"))["launch"](2)
        raise SystemExit

import argparse
import os

from algorithms import alphabeta_trace, run_all_orderings
from comparison import print_comparison_table, run_benchmark
from tree_model import load_tree_from_file

def run_cli(file_path=None):
    if file_path:
        tree_data = load_tree_from_file(file_path)
        print(f"Loaded tree from: {file_path}")
    else:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        default_file = os.path.join(base_dir, "trees", "sample_lecture_classic.json")
        tree_data = load_tree_from_file(default_file)
        print(f"Loaded default sample tree: {default_file}")

    print(f"Tree Name: {tree_data.get('name', 'Game Tree')}")
    ab = alphabeta_trace(tree_data["root"])

    print("\n=== Alpha-Beta Trace (Original Ordering) ===")
    for i, s in enumerate(ab["steps"], start=1):
        print(f"  {i:>2}. {s['message']}")

    print(f"\nBest path (PV): {' -> '.join(ab['best_path'])}")
    print(f"Pruned edges: {ab['pruned_edges']}")

    results = run_all_orderings(tree_data)
    print_comparison_table(results)

def main():
    parser = argparse.ArgumentParser(description="Minimax & Alpha-Beta Tree Tracer (Team of 6)")
    parser.add_argument("--cli", action="store_true", help="Run in console mode")
    parser.add_argument("--benchmark", action="store_true", help="Run depth benchmark and draw chart")
    parser.add_argument("--no-show", action="store_true", help="Save chart without opening window")
    parser.add_argument("--file", type=str, default=None, help="Path to a tree JSON file")
    args = parser.parse_args()

    if args.benchmark:
        run_benchmark(depths=(2, 3, 4, 5, 6), branching=2, show_plot=not args.no_show)
    elif args.cli:
        run_cli(args.file)
    else:
        from gui import launch_gui
        launch_gui()

if __name__ == "__main__":
    main()
