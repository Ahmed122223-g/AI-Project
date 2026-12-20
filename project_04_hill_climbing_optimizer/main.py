# Open the web lab before loading any desktop dependencies.
if __name__ == "__main__":
    import sys
    if "--cli" not in sys.argv:
        from pathlib import Path
        from runpy import run_path
        run_path(str(Path(__file__).resolve().parents[1] / "web_start.py"))["launch"](4)
        raise SystemExit

import argparse
from gui import launch_gui
from optimizer import FUNCTIONS, compare_100_runs, save_convergence_chart

def run_cli():
    print("=== Project 04: Hill Climbing Function Optimizer ===")
    for func_name in FUNCTIONS:
        print(f"\n--- {func_name} (100 runs) ---")
        rows = compare_100_runs(func_name, runs=100)
        print(f"{'Algorithm':<22} {'Global Max %':>13} {'Avg Steps':>12} {'Best Found':>12}")
        for r in rows:
            print(f"{r['name']:<22} {r['success_rate']:>12.1f}% {r['avg_steps']:>12.1f} {r['best_val']:>12.4f}")

    chart = save_convergence_chart(list(FUNCTIONS.keys())[1], show_plot=False)
    print(f"\nSaved convergence chart to: {chart}")

def main():
    parser = argparse.ArgumentParser(description="Hill Climbing Function Optimizer")
    parser.add_argument("--cli", action="store_true", help="Run 100-run comparison in console")
    args = parser.parse_args()
    if args.cli:
        run_cli()
    else:
        launch_gui()

if __name__ == "__main__":
    main()
