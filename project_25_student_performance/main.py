# Open the web lab before loading any desktop dependencies.
if __name__ == "__main__":
    import sys
    if "--cli" not in sys.argv:
        from pathlib import Path
        from runpy import run_path
        run_path(str(Path(__file__).resolve().parents[1] / "web_start.py"))["launch"](25)
        raise SystemExit

import argparse
import tkinter as tk
from tkinter import messagebox

from student_ml import FEATURES, run_experiments, scratch_knn_predict

class StudentGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Student Performance Predictor (Project 25 - Team of 6)")
        self.root.geometry("680x500")
        self.res = run_experiments(show_plot=False)
        self._build_ui()

    def _build_ui(self):
        form = tk.LabelFrame(self.root, text="Enter Student Data", padx=10, pady=8)
        form.pack(fill=tk.X, padx=10, pady=8)
        defaults = [6.5, 88.0, 75.0, 7.0, 82.0]
        self.entries = {}
        for i, (f, d) in enumerate(zip(FEATURES, defaults)):
            tk.Label(form, text=f.replace("_", " ").title() + ":").grid(row=i // 2, column=(i % 2) * 2, sticky="e", padx=4, pady=3)
            e = tk.Entry(form, width=10)
            e.insert(0, str(d))
            e.grid(row=i // 2, column=(i % 2) * 2 + 1, padx=4, pady=3)
            self.entries[f] = e

        btns = tk.Frame(self.root, pady=4)
        btns.pack()
        tk.Button(btns, text="Predict Pass/Fail & Grade", command=self.predict, bg="#2ECC71", fg="white").pack(side=tk.LEFT, padx=4)
        tk.Button(btns, text="Accuracy vs K Chart", command=lambda: run_experiments(True), bg="#E17055", fg="white").pack(side=tk.LEFT, padx=4)

        self.log = tk.Text(self.root, font=("Consolas", 10), padx=10, pady=8)
        self.log.pack(fill=tk.BOTH, expand=True, padx=10, pady=8)
        self.log.insert(
            tk.END,
            f"Scratch Acc={self.res['scr_acc']:.1f}% | sklearn Acc={self.res['sk_acc']:.1f}%\n"
            f"Scratch MAE={self.res['scr_mae']:.2f} | sklearn MAE={self.res['sk_mae']:.2f}\n"
            f"Feature Importance (Acc drop): {self.res['feat_imp']}\n"
            f"K-Means Student Clusters: {self.res['clusters']}\n",
        )

    def predict(self):
        try:
            vals = [float(self.entries[f].get()) for f in FEATURES]
            xn = self.res["scaler"].transform([vals]).tolist()
            cls_p = scratch_knn_predict(self.res["X_tr_n"].tolist(), self.res["yc_tr"].tolist(), xn, k=5, regression=False)[0]
            reg_p = scratch_knn_predict(self.res["X_tr_n"].tolist(), self.res["yr_tr"].tolist(), xn, k=5, regression=True)[0]
            messagebox.showinfo("Prediction", f"Status: {'PASS' if cls_p == 1 else 'FAIL'}\nPredicted Final Grade: {reg_p:.1f} / 100")
        except Exception as err:
            messagebox.showerror("Error", str(err))

def run_cli():
    res = run_experiments(show_plot=False)
    print("=== Project 25: Student Performance Predictor ===")
    print(f"Classification Accuracy -> Scratch: {res['scr_acc']:.2f}% | sklearn: {res['sk_acc']:.2f}%")
    print(f"Regression MAE          -> Scratch: {res['scr_mae']:.2f}  | sklearn: {res['sk_mae']:.2f}")
    print("Feature Importance (accuracy drop when removed):", {k: round(v, 2) for k, v in res["feat_imp"].items()})
    print("K-Means 3 Clusters:", res["clusters"])
    print("Saved chart:", res["chart"])

def main():
    parser = argparse.ArgumentParser(description="Student Performance Predictor")
    parser.add_argument("--cli", action="store_true")
    args = parser.parse_args()
    if args.cli:
        run_cli()
    else:
        root = tk.Tk()
        StudentGUI(root)
        root.mainloop()

if __name__ == "__main__":
    main()
