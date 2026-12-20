# Open the web lab before loading any desktop dependencies.
if __name__ == "__main__":
    import sys
    if "--cli" not in sys.argv:
        from pathlib import Path
        from runpy import run_path
        run_path(str(Path(__file__).resolve().parents[1] / "web_start.py"))["launch"](24)
        raise SystemExit

import argparse
import tkinter as tk
from tkinter import messagebox

from medical import (
    HORN_RULES,
    SYMPTOMS,
    backward_chaining,
    detect_contradictions,
    evaluate_systems,
    forward_chaining,
)

class MedicalGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Medical Diagnosis Expert System (Educational - Project 24)")
        self.root.geometry("720x560")
        self.eval_data = evaluate_systems(show_plot=False)
        self._build_ui()

    def _build_ui(self):
        tk.Label(self.root, text="Educational Demo Only - Not a Real Medical Tool", fg="#D63031", font=("Arial", 10, "bold"), pady=4).pack()

        sym_frame = tk.LabelFrame(self.root, text="Select Symptoms", padx=10, pady=8)
        sym_frame.pack(fill=tk.X, padx=10)
        self.vars = {}
        for idx, s in enumerate(SYMPTOMS):
            v = tk.IntVar(value=0)
            self.vars[s] = v
            tk.Checkbutton(sym_frame, text=s.replace("_", " ").title(), variable=v).grid(row=idx // 3, column=idx % 3, sticky="w", padx=8)

        btns = tk.Frame(self.root, pady=6)
        btns.pack()
        tk.Button(btns, text="Diagnose (Hybrid)", command=self.diagnose, bg="#2ECC71", fg="white").pack(side=tk.LEFT, padx=4)
        tk.Button(btns, text="Check Contradictions", command=self.check_contra, bg="#0984E3", fg="white").pack(side=tk.LEFT, padx=4)
        tk.Button(btns, text="Comparison Chart", command=lambda: evaluate_systems(True), bg="#E17055", fg="white").pack(side=tk.LEFT, padx=4)

        self.output = tk.Text(self.root, font=("Consolas", 10), padx=10, pady=8)
        self.output.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))

    def diagnose(self):
        active = [s for s, v in self.vars.items() if v.get() == 1]
        vec = [self.vars[s].get() for s in SYMPTOMS]
        kb_diag, chain = forward_chaining(active)
        knn_diag = self.eval_data["knn"].predict([vec])[0]
        _, nbr_idx = self.eval_data["knn"].kneighbors([vec], n_neighbors=5)
        nbr_labels = [self.eval_data["y_tr"][i] for i in nbr_idx[0]]

        self.output.delete("1.0", tk.END)
        self.output.insert(tk.END, f"Active Symptoms: {active}\n")
        self.output.insert(tk.END, f"1. Forward Chaining (KB): {kb_diag or 'No exact rule match'}\n")
        if chain:
            self.output.insert(tk.END, f"   Rule Fired: {chain[0]}\n")
        self.output.insert(tk.END, f"2. KNN (K=5): {knn_diag} (nearest cases: {nbr_labels})\n")
        self.output.insert(tk.END, f"3. Hybrid Decision: {kb_diag if kb_diag else knn_diag}\n")
        ok, msg = backward_chaining("Flu", active)
        self.output.insert(tk.END, f"\nBackward Chaining Check ('Flu?'): {msg}\n")

    def check_contra(self):
        c = detect_contradictions()
        messagebox.showinfo("KB Contradiction Check", f"Total Rules: {len(HORN_RULES)}\nContradictions found: {len(c)}")

def run_cli():
    print("=== Project 24: Medical Diagnosis Expert System (Educational) ===")
    print(f"Total Horn rules: {len(HORN_RULES)} | Contradictions: {len(detect_contradictions())}")
    res = evaluate_systems(show_plot=False)
    print(f"KB Accuracy:     {res['acc_kb']:.2f}%")
    print(f"KNN Accuracy:    {res['acc_knn']:.2f}%")
    print(f"Hybrid Accuracy: {res['acc_hyb']:.2f}%")
    print("Saved chart:", res["chart"])

def main():
    parser = argparse.ArgumentParser(description="Medical Diagnosis Expert System")
    parser.add_argument("--cli", action="store_true")
    args = parser.parse_args()
    if args.cli:
        run_cli()
    else:
        root = tk.Tk()
        MedicalGUI(root)
        root.mainloop()

if __name__ == "__main__":
    main()
