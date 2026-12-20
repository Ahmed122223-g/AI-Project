# Open the web lab before loading any desktop dependencies.
if __name__ == "__main__":
    import sys
    if "--cli" not in sys.argv:
        from pathlib import Path
        from runpy import run_path
        run_path(str(Path(__file__).resolve().parents[1] / "web_start.py"))["launch"](33)
        raise SystemExit

import argparse
import tkinter as tk

from spam_filter import extract_features, rule_kb_predict, run_experiments

class SpamGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Spam Filter: Rules vs. Learning (Project 33 - Team of 6)")
        self.root.geometry("700x500")
        self.res = run_experiments(show_plot=False)
        self._build_ui()

    def _build_ui(self):
        top = tk.Frame(self.root, padx=10, pady=8)
        top.pack(fill=tk.X)
        tk.Label(top, text="Enter Message:").pack(anchor="w")
        self.msg_entry = tk.Entry(top, font=("Arial", 11))
        self.msg_entry.insert(0, "FREE cash prize! Click http://win.example.com now!")
        self.msg_entry.pack(fill=tk.X, pady=4)

        btns = tk.Frame(top)
        btns.pack(fill=tk.X)
        tk.Button(btns, text="Classify Message", command=self.classify, bg="#2ECC71", fg="white").pack(side=tk.LEFT, padx=4)
        tk.Button(btns, text="Overfitting Chart", command=lambda: run_experiments(True), bg="#E17055", fg="white").pack(side=tk.LEFT, padx=4)

        self.log = tk.Text(self.root, font=("Consolas", 10), padx=10, pady=8)
        self.log.pack(fill=tk.BOTH, expand=True, padx=10, pady=8)
        self.classify()

    def classify(self):
        text = self.msg_entry.get().strip()
        r_lbl, reason = rule_kb_predict(text)
        vec = extract_features(text)
        knn_lbl = "spam" if self.res["knn"].predict([vec])[0] == 1 else "ham"
        hyb_lbl = knn_lbl if r_lbl == "uncertain" else r_lbl

        self.log.delete("1.0", tk.END)
        self.log.insert(tk.END, f"Message: {text}\n\n")
        self.log.insert(tk.END, f"1. Rule KB: {r_lbl.upper()} ({reason})\n")
        self.log.insert(tk.END, f"2. KNN (K=5): {knn_lbl.upper()}\n")
        self.log.insert(tk.END, f"3. Hybrid Decision: {hyb_lbl.upper()}\n\n")
        self.log.insert(
            tk.END,
            f"Benchmark Accuracy -> Rules={self.res['rule_acc']:.1f}% | KNN={self.res['knn_acc']:.1f}% | Hybrid={self.res['hybrid_acc']:.1f}%\n"
            f"Hill Climbing Selected Words ({self.res['hc_acc']:.1f}%): {self.res['hc_words']}\n",
        )

def run_cli():
    res = run_experiments(show_plot=False)
    print("=== Project 33: Spam Filter (Rules vs. Learning) ===")
    print(f"Rules Acc: {res['rule_acc']:.2f}% | KNN Acc: {res['knn_acc']:.2f}% | Hybrid Acc: {res['hybrid_acc']:.2f}%")
    print("Confusion Matrix (Hybrid):\n", res["cm_hybrid"])
    print(f"Hill Climbing Feature Selection: {res['hc_words']} -> {res['hc_acc']:.2f}%")
    print("Saved chart:", res["chart"])

def main():
    parser = argparse.ArgumentParser(description="Spam Filter: Rules vs. Learning")
    parser.add_argument("--cli", action="store_true")
    args = parser.parse_args()
    if args.cli:
        run_cli()
    else:
        root = tk.Tk()
        SpamGUI(root)
        root.mainloop()

if __name__ == "__main__":
    main()
