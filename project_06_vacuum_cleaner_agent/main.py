# Open the web lab before loading any desktop dependencies.
if __name__ == "__main__":
    import sys
    if "--cli" not in sys.argv:
        from pathlib import Path
        from runpy import run_path
        run_path(str(Path(__file__).resolve().parents[1] / "web_start.py"))["launch"](6)
        raise SystemExit

import argparse
from gui import launch_gui
from vacuum import benchmark_grid_sizes, create_room, simulate_agent

def run_cli():
    room = create_room(9, 9, seed=42)
    print("=== Project 06: Vacuum Cleaner Robot Agent ===")
    print(f"{'Agent':<15} {'Steps':>7} {'Recharges':>10} {'Expanded':>10} {'Cleaned':>9}")
    print("-" * 55)
    for agent in ["Random", "BFS Nearest", "A* Nearest", "A* Complete"]:
        r = simulate_agent(room, agent_type=agent, max_battery=25)
        print(f"{r['agent']:<15} {r['steps']:>7} {r['recharges']:>10} {r['expanded']:>10} {str(r['cleaned_all']):>9}")

    chart, _, _ = benchmark_grid_sizes(show_plot=False)
    print(f"\nSaved benchmark chart to: {chart}")

def main():
    parser = argparse.ArgumentParser(description="Vacuum Cleaner Robot Agent")
    parser.add_argument("--cli", action="store_true", help="Run CLI comparison & benchmark")
    args = parser.parse_args()
    if args.cli:
        run_cli()
    else:
        launch_gui()

if __name__ == "__main__":
    main()
