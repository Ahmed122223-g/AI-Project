# Open the web lab before loading any desktop dependencies.
if __name__ == "__main__":
    import sys
    if "--cli" not in sys.argv:
        from pathlib import Path
        from runpy import run_path
        run_path(str(Path(__file__).resolve().parents[1] / "web_start.py"))["launch"](3)
        raise SystemExit

import argparse
from gui import launch_gui, run_scaling_chart
from logic_engine import (
    WUMPUS_KB,
    WUMPUS_QUERY,
    check_entailment_resolution,
    check_entailment_tt,
    check_equivalence,
    to_cnf_steps,
)

def run_cli():
    print("=== Project 03: Truth Table & Entailment Calculator ===")
    print("Wumpus KB:", WUMPUS_KB)
    print("Query:", WUMPUS_QUERY)

    tt = check_entailment_tt(WUMPUS_KB, WUMPUS_QUERY)
    res = check_entailment_resolution(WUMPUS_KB, WUMPUS_QUERY)
    print(f"Truth-Table Entailment: {tt['entails']} ({tt['time_ms']:.3f} ms)")
    print(f"Resolution Entailment:  {res['entails']} ({res['time_ms']:.3f} ms)")

    print("\n--- Step-by-Step CNF for B1_1 <=> (P1_2 OR P2_1) ---")
    _, steps = to_cnf_steps("B1_1 <=> (P1_2 OR P2_1)")
    for label, text in steps:
        print(f"  {label}: {text}")

    eq, _ = check_equivalence("NOT (A AND B)", "(NOT A) OR (NOT B)")
    print(f"\nDe Morgan Equivalence Check: {eq}")

    chart_path = run_scaling_chart(show_plot=False)
    print(f"Saved scaling chart to: {chart_path}")

def main():
    parser = argparse.ArgumentParser(description="Truth Table & Entailment Calculator")
    parser.add_argument("--cli", action="store_true", help="Run console demo and benchmark")
    args = parser.parse_args()
    if args.cli:
        run_cli()
    else:
        launch_gui()

if __name__ == "__main__":
    main()
