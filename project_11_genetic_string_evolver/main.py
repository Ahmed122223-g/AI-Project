# Open the web lab before loading any desktop dependencies.
if __name__ == "__main__":
    import sys
    if "--cli" not in sys.argv:
        from pathlib import Path
        from runpy import run_path
        run_path(str(Path(__file__).resolve().parents[1] / "web_start.py"))["launch"](11)
        raise SystemExit

import argparse
import tkinter as tk
from tkinter import ttk

from evolver import evolve_ga, hill_climbing_string, save_fitness_chart

class StringEvolverGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Genetic String Evolver (Project 11 - Team of 6)")
        self.root.geometry("740x520")
        self._build_ui()

    def _build_ui(self):
        top = tk.Frame(self.root, padx=10, pady=8)
        top.pack(fill=tk.X)
        tk.Label(top, text="Target Phrase:").pack(side=tk.LEFT)
        self.target_var = tk.StringVar(value="HELLO AI!")
        tk.Entry(top, textvariable=self.target_var, width=22, font=("Consolas", 11)).pack(side=tk.LEFT, padx=6)

        tk.Label(top, text="Crossover:").pack(side=tk.LEFT)
        self.cross_var = tk.StringVar(value="single")
        ttk.Combobox(top, textvariable=self.cross_var, values=["single", "multi"], state="readonly", width=8).pack(side=tk.LEFT, padx=4)

        tk.Button(top, text="Evolve (GA)", command=self.run_ga, bg="#2ECC71", fg="white").pack(side=tk.LEFT, padx=4)
        tk.Button(top, text="Compare All", command=self.compare_all, bg="#6C5CE7", fg="white").pack(side=tk.LEFT, padx=4)
        tk.Button(top, text="Fitness Chart", command=lambda: save_fitness_chart(self.target_var.get(), True), bg="#E17055", fg="white").pack(side=tk.LEFT, padx=4)

        self.live_lbl = tk.Label(self.root, text="", font=("Consolas", 20, "bold"), fg="#0984E3", pady=14)
        self.live_lbl.pack()

        self.log = tk.Text(self.root, font=("Consolas", 10), padx=10, pady=8)
        self.log.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))

    def run_ga(self):
        target = self.target_var.get() or "HELLO AI!"
        res = evolve_ga(target, crossover_type=self.cross_var.get())
        self.live_lbl.config(text=res["best"])
        self.log.delete("1.0", tk.END)
        self.log.insert(tk.END, f"{res['name']} | Found={res['found']} | Generations={res['gens']} | Time={res['time_ms']:.2f} ms\n")
        self.log.insert(tk.END, f"Target: {target}\nResult: {res['best']}\n")

    def compare_all(self):
        target = self.target_var.get() or "HELLO AI!"
        self.log.delete("1.0", tk.END)
        self.log.insert(tk.END, f"Target: '{target}' (length={len(target)})\n" + "-" * 62 + "\n")
        runs = [
            evolve_ga(target, crossover_type="single"),
            evolve_ga(target, crossover_type="multi"),
            hill_climbing_string(target, "steepest"),
            hill_climbing_string(target, "stochastic"),
            hill_climbing_string(target, "first_choice"),
            hill_climbing_string(target, "random_restart"),
        ]
        for r in runs:
            self.log.insert(tk.END, f"{r['name']:<20} | Found={str(r['found']):<5} | Steps/Gens={r['gens']:>4} | {r['time_ms']:>7.2f} ms | {r['best']}\n")

def run_cli():
    target = "HELLO AI!"
    print(f"=== Project 11: Genetic String Evolver (target='{target}') ===")
    runs = [
        evolve_ga(target, crossover_type="single"),
        evolve_ga(target, crossover_type="multi"),
        hill_climbing_string(target, "steepest"),
        hill_climbing_string(target, "stochastic"),
        hill_climbing_string(target, "first_choice"),
        hill_climbing_string(target, "random_restart"),
    ]
    for r in runs:
        print(f"{r['name']:<20} | Found={str(r['found']):<5} | Steps/Gens={r['gens']:>4} | {r['time_ms']:>7.2f} ms | {r['best']}")
    print("Saved chart:", save_fitness_chart(target, show_plot=False))

def main():
    parser = argparse.ArgumentParser(description="Genetic String Evolver")
    parser.add_argument("--cli", action="store_true")
    args = parser.parse_args()
    if args.cli:
        run_cli()
    else:
        root = tk.Tk()
        StringEvolverGUI(root)
        root.mainloop()

if __name__ == "__main__":
    main()
