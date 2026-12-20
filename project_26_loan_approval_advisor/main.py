# Open the web lab before loading any desktop dependencies.
if __name__ == "__main__":
    import sys
    if "--cli" not in sys.argv:
        from pathlib import Path
        from runpy import run_path
        run_path(str(Path(__file__).resolve().parents[1] / "web_start.py"))["launch"](26)
        raise SystemExit

import argparse
import tkinter as tk

from loan_advisor import (
    FEATURES,
    evaluate_policy_rules,
    run_experiments,
    what_if_hill_climbing,
)

class LoanGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Loan Approval Advisor (Project 26 - Team of 6)")
        self.root.geometry("700x520")
        self.res = run_experiments(show_plot=False)
        self._build_ui()

    def _build_ui(self):
        form = tk.LabelFrame(self.root, text="Customer Data", padx=10, pady=8)
        form.pack(fill=tk.X, padx=10, pady=8)
        defaults = [3000, 1800, 25, 590, 2000]
        self.entries = {}
        for i, (f, d) in enumerate(zip(FEATURES, defaults)):
            tk.Label(form, text=f.replace("_", " ").title() + ":").grid(row=i // 2, column=(i % 2) * 2, sticky="e", padx=4, pady=3)
            e = tk.Entry(form, width=12)
            e.insert(0, str(d))
            e.grid(row=i // 2, column=(i % 2) * 2 + 1, padx=4, pady=3)
            self.entries[f] = e

        btns = tk.Frame(self.root, pady=4)
        btns.pack()
        tk.Button(btns, text="Evaluate + What-If", command=self.evaluate, bg="#2ECC71", fg="white").pack(side=tk.LEFT, padx=4)
        tk.Button(btns, text="Overfitting Chart", command=lambda: run_experiments(True), bg="#E17055", fg="white").pack(side=tk.LEFT, padx=4)

        self.log = tk.Text(self.root, font=("Consolas", 10), padx=10, pady=8)
        self.log.pack(fill=tk.BOTH, expand=True, padx=10, pady=8)
        self.evaluate()

    def evaluate(self):
        cust = {f: float(self.entries[f].get()) for f in FEATURES}
        ok, reasons, unmet = evaluate_policy_rules(cust)
        vec_n = self.res["scaler"].transform([[cust[f] for f in FEATURES]])
        knn_p = int(self.res["knn"].predict(vec_n)[0])
        _, nbrs = self.res["knn"].kneighbors(vec_n, n_neighbors=5)
        nbr_outcomes = [int(self.res["y_tr"][i]) for i in nbrs[0]]

        self.log.delete("1.0", tk.END)
        self.log.insert(tk.END, f"Bank Policy Rules: {'APPROVED' if ok else 'REJECTED'}\n")
        if ok:
            self.log.insert(tk.END, f"  Rules Fired: {reasons[0]}\n")
        else:
            self.log.insert(tk.END, f"  Backward Chaining (Why Rejected?): Unmet -> {unmet}\n")
            _, changes = what_if_hill_climbing(cust)
            self.log.insert(tk.END, f"  What-If (Hill Climbing smallest changes): {changes}\n")
        self.log.insert(tk.END, f"\nKNN (K=5): {'APPROVED' if knn_p == 1 else 'REJECTED'} (5 similar customers: {nbr_outcomes})\n")
        self.log.insert(tk.END, f"Benchmark Acc -> Rules: {self.res['rule_acc']:.1f}% | KNN: {self.res['knn_acc']:.1f}%\n")

def run_cli():
    res = run_experiments(show_plot=False)
    print("=== Project 26: Loan Approval Advisor ===")
    print(f"Rules Accuracy: {res['rule_acc']:.2f}% | KNN Accuracy: {res['knn_acc']:.2f}%")
    sample = {"income": 3000, "debt": 1800, "age": 25, "credit_score": 590, "collateral": 2000}
    ok, _, unmet = evaluate_policy_rules(sample)
    _, changes = what_if_hill_climbing(sample)
    print(f"Sample decision={ok}, unmet={unmet}")
    print(f"What-if Hill Climbing changes for approval: {changes}")
    print("Saved chart:", res["chart"])

def main():
    parser = argparse.ArgumentParser(description="Loan Approval Advisor")
    parser.add_argument("--cli", action="store_true")
    args = parser.parse_args()
    if args.cli:
        run_cli()
    else:
        root = tk.Tk()
        LoanGUI(root)
        root.mainloop()

if __name__ == "__main__":
    main()
