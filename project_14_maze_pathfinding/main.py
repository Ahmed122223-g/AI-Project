# Open the web lab before loading any desktop dependencies.
if __name__ == "__main__":
    import sys
    if "--cli" not in sys.argv:
        from pathlib import Path
        from runpy import run_path
        run_path(str(Path(__file__).resolve().parents[1] / "web_start.py"))["launch"](14)
        raise SystemExit

import argparse
import os

from algorithms import run_all_algorithms
from comparison import (
    format_heuristic_analysis,
    print_comparison_table,
    run_benchmark_10_mazes,
)
from maze import (
    find_start_and_goal,
    generate_random_maze,
    load_maze_from_file,
    print_maze_with_path,
)

def run_cli(file_path=None):
    if file_path:
        grid = load_maze_from_file(file_path)
        print(f"Loaded maze from: {file_path}")
    else:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        default_file = os.path.join(base_dir, "mazes", "sample_weights.txt")
        if os.path.isfile(default_file):
            grid = load_maze_from_file(default_file)
            print(f"Loaded default sample maze: {default_file}")
        else:
            grid = generate_random_maze(rows=11, cols=11, seed=7)
            print("Generated random 11x11 maze:")

    start, goal = find_start_and_goal(grid)
    results = run_all_algorithms(grid, start, goal, include_ids=True)

    print("\n=== Final Paths on Grid ('*' = path) ===")
    for r in results:
        print(f"\n--- {r['name']} (length={r['path_length']}, cost={r['path_cost']}, expanded={r['expanded_nodes']}) ---")
        if r["found"]:
            print_maze_with_path(grid, r["path"])
        else:
            print("No path found.")

    print_comparison_table(results)
    print("\n" + format_heuristic_analysis(results))

def main():
    parser = argparse.ArgumentParser(description="Maze Pathfinding Visualizer (Team of 6)")
    parser.add_argument("--cli", action="store_true", help="Run in console mode")
    parser.add_argument("--benchmark", action="store_true", help="Run 10-maze benchmark and draw chart")
    parser.add_argument("--file", type=str, default=None, help="Path to a maze .txt file (used with --cli)")
    args = parser.parse_args()

    if args.benchmark:
        run_benchmark_10_mazes(show_plot=True)
    elif args.cli:
        run_cli(args.file)
    else:
        from gui import launch_gui
        launch_gui()

if __name__ == "__main__":
    main()
