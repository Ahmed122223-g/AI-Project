# Open the web lab before loading any desktop dependencies.
if __name__ == "__main__":
    import sys
    if "--cli" not in sys.argv:
        from pathlib import Path
        from runpy import run_path
        run_path(str(Path(__file__).resolve().parents[1] / "web_start.py"))["launch"](1)
        raise SystemExit

import argparse
import os

from algorithms import run_algorithm, run_all_algorithms
from graph import check_heuristic, load_graph_from_file
from tracer import export_step_table, format_comparison_table, format_step_table

def run_cli(file_path=None, algo_name="A*", dls_limit=3, export_path=None):
    if file_path:
        graph = load_graph_from_file(file_path)
        print(f"Loaded graph: {file_path}")
    else:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        default_file = os.path.join(base_dir, "graphs", "romania.json")
        graph = load_graph_from_file(default_file)
        print(f"Loaded default Romania graph: {default_file}")

    start = graph["start"]
    goal = graph["goal"]

    result = run_algorithm(algo_name, graph, start, goal, dls_limit=dls_limit)
    print("\n" + format_step_table(result))

    if export_path:
        saved = export_step_table(result, export_path)
        print(f"\nExported step table to: {saved}")

    all_results = run_all_algorithms(graph, start, goal, dls_limit=dls_limit)
    print("\n=== Comparison Table (All Algorithms) ===")
    print(format_comparison_table(all_results))

    print("\n" + check_heuristic(graph)["summary"])

def main():
    parser = argparse.ArgumentParser(description="Search Algorithms Tracer (Team of 6)")
    parser.add_argument("--cli", action="store_true", help="Run in console mode")
    parser.add_argument("--file", type=str, default=None, help="Path to graph JSON file")
    parser.add_argument("--algo", type=str, default="A*", help="Algorithm to trace in CLI mode")
    parser.add_argument("--limit", type=int, default=3, help="Depth limit for DLS")
    parser.add_argument("--export", type=str, default=None, help="Export step table to .csv or .txt")
    args = parser.parse_args()

    if args.cli:
        run_cli(args.file, args.algo, args.limit, args.export)
    else:
        from gui import launch_gui
        launch_gui()

if __name__ == "__main__":
    main()
