# Open the web lab before loading any desktop dependencies.
if __name__ == "__main__":
    import sys
    if "--cli" not in sys.argv:
        from pathlib import Path
        from runpy import run_path
        run_path(str(Path(__file__).resolve().parents[1] / "web_start.py"))["launch"](32)
        raise SystemExit

import argparse
import tkinter as tk
from tkinter import ttk

from trip_planner import (
    benchmark_trip,
    exhaustive_dfs,
    generate_activities,
    knn_recommend_activities,
    schedule_by_nearest_travel,
    solve_ga,
    solve_hc,
)

class TripGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Smart Trip Budget Planner (Project 32 - Team of 6)")
        self.root.geometry("760x540")
        self.acts, self.conflicts = generate_activities(50)
        self._build_ui()

    def _build_ui(self):
        top = tk.Frame(self.root, padx=10, pady=8)
        top.pack(fill=tk.X)

        tk.Label(top, text="Budget (EGP):").pack(side=tk.LEFT)
        self.budget_var = tk.IntVar(value=3500)
        tk.Entry(top, textvariable=self.budget_var, width=7).pack(side=tk.LEFT, padx=4)

        tk.Label(top, text="Max Hours:").pack(side=tk.LEFT)
        self.hours_var = tk.IntVar(value=24)
        tk.Entry(top, textvariable=self.hours_var, width=5).pack(side=tk.LEFT, padx=4)

        self.algo_var = tk.StringVar(value="Genetic Algorithm")
        ttk.Combobox(top, textvariable=self.algo_var, values=["Genetic Algorithm", "Random-Restart", "Steepest", "Stochastic", "First-Choice"], state="readonly", width=18).pack(side=tk.LEFT, padx=5)

        tk.Button(top, text="Plan Trip", command=self.plan, bg="#2ECC71", fg="white").pack(side=tk.LEFT, padx=4)
        tk.Button(top, text="Chart", command=lambda: benchmark_trip(True), bg="#E17055", fg="white").pack(side=tk.LEFT, padx=4)

        self.log = tk.Text(self.root, font=("Consolas", 10), padx=10, pady=8)
        self.log.pack(fill=tk.BOTH, expand=True, padx=10, pady=8)
        self.plan()

    def plan(self):
        b, h = self.budget_var.get(), self.hours_var.get()
        a = self.algo_var.get()
        mp = {"Random-Restart": "random_restart", "Steepest": "steepest", "Stochastic": "stochastic", "First-Choice": "first_choice"}
        res = solve_ga(self.acts, b, h, self.conflicts) if a == "Genetic Algorithm" else solve_hc(self.acts, b, h, self.conflicts, mp[a])
        selected = [self.acts[i] for i, flag in enumerate(res["sel"]) if flag]
        days = schedule_by_nearest_travel(selected, days=3)
        recs = knn_recommend_activities(self.acts, [4] * 50)

        self.log.delete("1.0", tk.END)
        self.log.insert(tk.END, f"{res['name']} | Score={res['fitness']:.1f} | Selected={len(selected)} activities | {res['ms']:.2f} ms\n")
        self.log.insert(tk.END, f"Total Price={sum(x['price'] for x in selected)} EGP | Hours={sum(x['hours'] for x in selected)}h\n")
        self.log.insert(tk.END, f"KNN Recommendations: {recs}\n\n")
        for d_idx, day_acts in enumerate(days, 1):
            self.log.insert(tk.END, f"Day {d_idx}: " + ", ".join(x["name"] for x in day_acts) + "\n")

def run_cli():
    acts, conflicts = generate_activities(50)
    print("=== Project 32: Smart Trip Budget Planner ===")
    _, opt_f = exhaustive_dfs(acts[:12], 1400, 10, conflicts)
    print(f"Exact DFS on first 12 activities: optimal score={opt_f:.1f}")
    chart, runs = benchmark_trip(show_plot=False)
    for r in runs:
        print(f"{r['name']:<20} | score={r['fitness']:>5.1f} | {r['ms']:.2f} ms")
    print("KNN Recommended:", knn_recommend_activities(acts, [4] * 50))
    print("Saved chart:", chart)

def main():
    parser = argparse.ArgumentParser(description="Smart Trip Budget Planner")
    parser.add_argument("--cli", action="store_true")
    args = parser.parse_args()
    if args.cli:
        run_cli()
    else:
        root = tk.Tk()
        TripGUI(root)
        root.mainloop()

if __name__ == "__main__":
    main()
