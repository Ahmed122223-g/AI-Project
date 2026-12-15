import os
import tkinter as tk
from tkinter import messagebox

from logic_engine import (
    WUMPUS_KB,
    WUMPUS_QUERY,
    build_truth_table,
    check_entailment_resolution,
    check_entailment_tt,
    check_equivalence,
    parse_sentence,
    to_cnf_steps,
)

def run_scaling_chart(show_plot=True):

    import matplotlib.pyplot as plt

    var_counts = list(range(2, 15))
    tt_times = []
    res_times = []

    for n in var_counts:

        kb = ["V0"] + [f"V{i} => V{i+1}" for i in range(n - 1)]
        query = f"V{n-1}"
        res_r = check_entailment_resolution(kb, query)
        res_times.append(res_r["time_ms"])
        if n <= 13:
            tt_r = check_entailment_tt(kb, query)
            tt_times.append(tt_r["time_ms"])
        else:
            tt_times.append(None)

    fig, ax = plt.subplots(figsize=(8, 4.5))
    valid_n = [n for n, t in zip(var_counts, tt_times) if t is not None]
    valid_tt = [t for t in tt_times if t is not None]
    ax.plot(valid_n, valid_tt, marker="o", label="Truth Table (O(2^n))")
    ax.plot(var_counts, res_times, marker="s", label="Resolution")
    ax.set_title("Truth Table vs Resolution Running Time")
    ax.set_xlabel("Number of Variables (n)")
    ax.set_ylabel("Time (ms)")
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend()
    plt.tight_layout()

    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "scaling_chart.png")
    plt.savefig(out_path, dpi=140)
    if show_plot:
        plt.show()
    else:
        plt.close(fig)
    return out_path

class TruthTableGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Truth Table & Entailment Calculator (Project 03 - Team of 6)")
        self.root.geometry("920x640")
        self.root.configure(bg="#F5F6FA")

        self._build_ui()
        self.load_wumpus_example()

    def _build_ui(self):
        top = tk.Frame(self.root, bg="#F5F6FA", padx=10, pady=8)
        top.pack(fill=tk.X)

        tk.Label(top, text="Knowledge Base (one sentence per line):", bg="#F5F6FA", font=("Arial", 10, "bold")).pack(anchor="w")
        self.kb_text = tk.Text(top, height=5, font=("Consolas", 10))
        self.kb_text.pack(fill=tk.X, pady=(2, 6))

        row = tk.Frame(top, bg="#F5F6FA")
        row.pack(fill=tk.X, pady=3)
        tk.Label(row, text="Query / Sentence 1:", bg="#F5F6FA", font=("Arial", 10, "bold")).pack(side=tk.LEFT)
        self.query_entry = tk.Entry(row, font=("Consolas", 10), width=35)
        self.query_entry.pack(side=tk.LEFT, padx=6)

        tk.Label(row, text="Sentence 2 (Equiv):", bg="#F5F6FA", font=("Arial", 10)).pack(side=tk.LEFT, padx=(10, 4))
        self.eq_entry = tk.Entry(row, font=("Consolas", 10), width=25)
        self.eq_entry.pack(side=tk.LEFT)
        self.eq_entry.insert(0, "NOT (A AND B)")

        btns = tk.Frame(top, bg="#F5F6FA", pady=5)
        btns.pack(fill=tk.X)
        tk.Button(btns, text="Truth Table (Query)", command=self.show_truth_table, bg="#0984E3", fg="white").pack(side=tk.LEFT, padx=3)
        tk.Button(btns, text="Check KB |= Query (TT & Res)", command=self.check_entailment, bg="#2ECC71", fg="white").pack(side=tk.LEFT, padx=3)
        tk.Button(btns, text="Step-by-Step CNF", command=self.show_cnf).pack(side=tk.LEFT, padx=3)
        tk.Button(btns, text="Check Equivalence", command=self.check_equiv).pack(side=tk.LEFT, padx=3)
        tk.Button(btns, text="Load Wumpus Example", command=self.load_wumpus_example, bg="#6C5CE7", fg="white").pack(side=tk.LEFT, padx=3)
        tk.Button(btns, text="Scaling Chart", command=lambda: run_scaling_chart(True), bg="#E17055", fg="white").pack(side=tk.LEFT, padx=3)

        self.output = tk.Text(self.root, font=("Consolas", 10), padx=10, pady=10)
        self.output.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        self.output.tag_configure("kb_true", background="#D4EFDF")

    def _set_output(self, text):
        self.output.delete("1.0", tk.END)
        self.output.insert("1.0", text)

    def load_wumpus_example(self):
        self.kb_text.delete("1.0", tk.END)
        self.kb_text.insert("1.0", "\n".join(WUMPUS_KB))
        self.query_entry.delete(0, tk.END)
        self.query_entry.insert(0, WUMPUS_QUERY)
        self.check_entailment()

    def show_truth_table(self):
        try:
            q = self.query_entry.get().strip()
            expr = parse_sentence(q)
            vars_list, rows, status = build_truth_table(expr)
            lines = [f"Sentence: {q}", f"Classification: {status}", ""]
            lines.append(" | ".join(f"{v:^5}" for v in vars_list) + " | Result")
            lines.append("-" * (8 * len(vars_list) + 10))
            for model, val in rows:
                row_str = " | ".join(f"{'T' if model[v] else 'F':^5}" for v in vars_list)
                lines.append(f"{row_str} |   {'T' if val else 'F'}")
            self._set_output("\n".join(lines))
        except Exception as err:
            messagebox.showerror("Parse Error", str(err))

    def check_entailment(self):
        try:
            kb_lines = [line.strip() for line in self.kb_text.get("1.0", tk.END).splitlines() if line.strip()]
            q = self.query_entry.get().strip()
            tt = check_entailment_tt(kb_lines, q)
            res = check_entailment_resolution(kb_lines, q)

            self.output.delete("1.0", tk.END)
            header = (
                f"Query: {q}\n"
                f"Truth-Table Entailment: {'ENTAILS (True)' if tt['entails'] else 'DOES NOT ENTAIL (False)'} "
                f"({tt['time_ms']:.3f} ms, KB true in {tt['kb_true_rows']} rows)\n"
                f"Resolution Entailment:  {'ENTAILS (True)' if res['entails'] else 'DOES NOT ENTAIL (False)'} "
                f"({res['time_ms']:.3f} ms)\n\n"
                "--- Resolution Steps ---\n"
                + ("\n".join(res["steps"][:20]) if res["steps"] else "(No resolution steps)")
                + "\n\n--- Truth Table (green rows = KB is True) ---\n"
            )
            self.output.insert(tk.END, header)

            vars_list = tt["vars"]
            self.output.insert(tk.END, " | ".join(f"{v:^5}" for v in vars_list) + " |  KB   | Query\n")
            for model, kb_val, q_val in tt["rows"]:
                line = " | ".join(f"{'T' if model[v] else 'F':^5}" for v in vars_list) + f" |   {'T' if kb_val else 'F'}   |   {'T' if q_val else 'F'}\n"
                tag = ("kb_true",) if kb_val else ()
                self.output.insert(tk.END, line, tag)
        except Exception as err:
            messagebox.showerror("Error", str(err))

    def show_cnf(self):
        try:
            q = self.query_entry.get().strip()
            _, steps = to_cnf_steps(q)
            self._set_output("\n".join(f"{label}:\n  {val}" for label, val in steps))
        except Exception as err:
            messagebox.showerror("CNF Error", str(err))

    def check_equiv(self):
        try:
            s1 = self.query_entry.get().strip()
            s2 = self.eq_entry.get().strip()
            eq, counter = check_equivalence(s1, s2)
            if eq:
                self._set_output(f"EQUIVALENT: '{s1}' and '{s2}' have identical truth tables.")
            else:
                self._set_output(f"NOT EQUIVALENT.\nCounterexample: {counter}")
        except Exception as err:
            messagebox.showerror("Equivalence Error", str(err))

def launch_gui():
    root = tk.Tk()
    TruthTableGUI(root)
    root.mainloop()
