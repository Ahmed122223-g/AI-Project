# Open the web lab before loading any desktop dependencies.
if __name__ == "__main__":
    import sys
    if "--cli" not in sys.argv:
        from pathlib import Path
        from runpy import run_path
        run_path(str(Path(__file__).resolve().parents[1] / "web_start.py"))["launch"](13)
        raise SystemExit

import argparse
import os

from comparison import print_inference_comparison, run_runtime_benchmark
from contradiction import detect_contradictions
from facts_kb import FamilyKB, format_fact
from rules import backward_chaining, explain_proof_chain, forward_chaining

def run_cli(file_path=None):
    base_dir = os.path.dirname(os.path.abspath(__file__))
    if file_path is None:
        file_path = os.path.join(base_dir, "data", "sample_family.txt")

    kb = FamilyKB()
    loaded = kb.load_from_file(file_path)
    print(f"Loaded {loaded} family facts from: {file_path}")
    print(f"Total unique people: {len(kb.get_people())}")

    fc = forward_chaining(kb.facts)
    print(
        f"Forward Chaining derived {fc['inferred_count']} new facts "
        f"(total={len(fc['facts'])}, iterations={fc['iterations']}, time={fc['time_ms']:.3f} ms)"
    )

    sample_queries = [
        ("grandfather", "ibrahim", "ali"),
        ("great_grandfather", "ibrahim", "ali"),
        ("paternal_uncle", "omar", "ali"),
        ("maternal_uncle", "khaled", "ali"),
        ("cousin", "ali", "zaid"),
        ("in_law", "tarek", "ahmed"),
    ]

    print("\n=== Sample Inference Queries ===")
    for q in sample_queries:
        print(f"\nQuery: {format_fact(q)}")
        print(f"  FC Proven: {q in fc['facts']}")
        if q in fc["facts"]:
            for line in explain_proof_chain(q, fc["proofs"])[:6]:
                print("  " + line)

    focus_goal = ("paternal_uncle", "omar", "ali")
    bc = backward_chaining(kb.facts, focus_goal)
    print("\n=== Backward Chaining Proof Trace ===")
    for line in bc["chain"]:
        print("  " + line)

    print_inference_comparison(fc, bc, focus_goal)

    clean_check = detect_contradictions(kb.facts, fc["facts"])
    print(f"\n=== Contradiction Check (Clean KB) ===")
    print(f"Consistent: {clean_check['consistent']} (checked {clean_check['checked_clauses']} clauses)")

    bad_kb = FamilyKB(kb.facts)
    bad_kb.add_fact(("father", "ali", "ali"))
    bad_fc = forward_chaining(bad_kb.facts)
    bad_check = detect_contradictions(bad_kb.facts, bad_fc["facts"])
    print("\n=== Contradiction Check (After adding father(ali, ali)) ===")
    print(f"Consistent: {bad_check['consistent']}")
    for c in bad_check["contradictions"]:
        print("  ! " + c)
    for step in bad_check["trace"][:4]:
        print("  " + step)

    run_runtime_benchmark(show_plot=False)

def main():
    parser = argparse.ArgumentParser(description="Family Relations Reasoner (Project #13 - Team of 6)")
    parser.add_argument("--cli", action="store_true", help="Run console demo and comparison table")
    parser.add_argument("--benchmark", action="store_true", help="Generate runtime vs family size chart")
    parser.add_argument("--file", type=str, default=None, help="Path to custom family facts file")
    args = parser.parse_args()

    if args.benchmark:
        run_runtime_benchmark(show_plot=False)
    elif args.cli:
        run_cli(args.file)
    else:
        from gui import launch_gui
        launch_gui()

if __name__ == "__main__":
    main()
