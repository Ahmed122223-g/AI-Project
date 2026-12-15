import os
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk

from comparison import run_runtime_benchmark
from contradiction import detect_contradictions
from facts_kb import FamilyKB, format_fact, parse_fact_line
from rules import (
    QUERYABLE_RELATIONS,
    backward_chaining,
    explain_proof_chain,
    forward_chaining,
)

class FamilyReasonerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Family Relations Reasoner (Project #13 - Team of 6)")
        self.root.geometry("1180x740")
        self.root.minsize(980, 620)

        self.kb = FamilyKB()
        default_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "sample_family.txt")
        if os.path.isfile(default_file):
            self.kb.load_from_file(default_file)

        self.fc_result = None
        self._build_ui()
        self.run_live_inference()

    def _build_ui(self):

        top = tk.Frame(self.root, bg="#1e293b", padx=10, pady=8)
        top.pack(fill=tk.X)

        tk.Label(
            top,
            text="Family Relations Reasoner — Horn Rules, FC/BC & Resolution",
            fg="white",
            bg="#1e293b",
            font=("Segoe UI", 12, "bold"),
        ).pack(side=tk.LEFT)

        tk.Button(top, text="Load Facts", command=self.on_load_file, bg="#3b82f6", fg="white", relief=tk.FLAT, padx=10).pack(side=tk.RIGHT, padx=4)
        tk.Button(top, text="Check Contradictions", command=self.on_check_contradictions, bg="#dc2626", fg="white", relief=tk.FLAT, padx=10).pack(side=tk.RIGHT, padx=4)
        tk.Button(top, text="Benchmark Chart", command=self.on_benchmark, bg="#16a34a", fg="white", relief=tk.FLAT, padx=10).pack(side=tk.RIGHT, padx=4)

        self.status_var = tk.StringVar(value="Ready")
        tk.Label(self.root, textvariable=self.status_var, anchor=tk.W, bg="#e2e8f0", padx=10, pady=4, font=("Segoe UI", 9)).pack(fill=tk.X)

        main = tk.PanedWindow(self.root, orient=tk.HORIZONTAL, sashwidth=6, bg="#cbd5e1")
        main.pack(fill=tk.BOTH, expand=True, padx=6, pady=6)

        left = tk.Frame(main, bg="white", bd=1, relief=tk.SUNKEN)
        main.add(left, minsize=560)
        tk.Label(left, text="Family Tree View (Color: Blue = Male, Pink = Female)", bg="#f1f5f9", anchor=tk.W, padx=8, pady=4, font=("Segoe UI", 9, "bold")).pack(fill=tk.X)
        self.canvas = tk.Canvas(left, bg="#f8fafc", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)

        right = tk.Frame(main, bg="#f8fafc")
        main.add(right, minsize=380)

        q_frame = tk.LabelFrame(right, text="Query (Forward vs Backward Chaining)", padx=8, pady=6, bg="#f8fafc")
        q_frame.pack(fill=tk.X, padx=6, pady=4)

        row1 = tk.Frame(q_frame, bg="#f8fafc")
        row1.pack(fill=tk.X, pady=2)
        tk.Label(row1, text="Relation:", bg="#f8fafc").pack(side=tk.LEFT)
        self.rel_var = tk.StringVar(value="paternal_uncle")
        self.rel_combo = ttk.Combobox(row1, textvariable=self.rel_var, values=QUERYABLE_RELATIONS, width=18, state="readonly")
        self.rel_combo.pack(side=tk.LEFT, padx=4)

        row2 = tk.Frame(q_frame, bg="#f8fafc")
        row2.pack(fill=tk.X, pady=2)
        tk.Label(row2, text="Person 1:", bg="#f8fafc").pack(side=tk.LEFT)
        self.p1_combo = ttk.Combobox(row2, width=12)
        self.p1_combo.pack(side=tk.LEFT, padx=4)
        tk.Label(row2, text="Person 2:", bg="#f8fafc").pack(side=tk.LEFT)
        self.p2_combo = ttk.Combobox(row2, width=12)
        self.p2_combo.pack(side=tk.LEFT, padx=4)

        row3 = tk.Frame(q_frame, bg="#f8fafc")
        row3.pack(fill=tk.X, pady=4)
        tk.Button(row3, text="Run Query (FC + BC)", command=self.on_run_query, bg="#2563eb", fg="white", relief=tk.FLAT, padx=10).pack(side=tk.LEFT, padx=2)
        tk.Button(row3, text="Show All Inferred", command=self.on_show_inferred, bg="#475569", fg="white", relief=tk.FLAT, padx=10).pack(side=tk.LEFT, padx=4)

        f_frame = tk.LabelFrame(right, text="Add / Remove Fact (live re-inference)", padx=8, pady=6, bg="#f8fafc")
        f_frame.pack(fill=tk.X, padx=6, pady=4)

        self.fact_entry = tk.Entry(f_frame)
        self.fact_entry.insert(0, "father(ali, omar)")
        self.fact_entry.pack(fill=tk.X, pady=2)

        btn_row = tk.Frame(f_frame, bg="#f8fafc")
        btn_row.pack(fill=tk.X)
        tk.Button(btn_row, text="Add Fact", command=self.on_add_fact, bg="#0d9488", fg="white", relief=tk.FLAT, padx=10).pack(side=tk.LEFT, padx=2)
        tk.Button(btn_row, text="Remove Fact", command=self.on_remove_fact, bg="#b91c1c", fg="white", relief=tk.FLAT, padx=10).pack(side=tk.LEFT, padx=4)
        tk.Label(btn_row, text="e.g. male(sam) or father(a, b)", fg="#64748b", bg="#f8fafc", font=("Segoe UI", 8)).pack(side=tk.LEFT, padx=4)

        out_frame = tk.LabelFrame(right, text="Inference Chain & Resolution Output", padx=6, pady=6, bg="#f8fafc")
        out_frame.pack(fill=tk.BOTH, expand=True, padx=6, pady=4)
        self.output = scrolledtext.ScrolledText(out_frame, font=("Consolas", 9), wrap=tk.WORD, bg="#0f172a", fg="#e2e8f0")
        self.output.pack(fill=tk.BOTH, expand=True)

    def _refresh_people_dropdowns(self):
        people = self.kb.get_people()
        self.p1_combo["values"] = people
        self.p2_combo["values"] = people
        if people and not self.p1_combo.get():
            self.p1_combo.set("omar" if "omar" in people else people[0])
        if people and not self.p2_combo.get():
            self.p2_combo.set("ali" if "ali" in people else people[-1])

    def run_live_inference(self):
        self.fc_result = forward_chaining(self.kb.facts)
        contra = detect_contradictions(self.kb.facts, self.fc_result["facts"])
        status = (
            f"Base Facts: {len(self.kb.facts)} | "
            f"Inferred: {self.fc_result['inferred_count']} | "
            f"Total Facts: {len(self.fc_result['facts'])} | "
            f"FC Time: {self.fc_result['time_ms']:.2f} ms | "
            f"Consistency: {'OK ✓' if contra['consistent'] else 'CONTRADICTION FOUND ✗'}"
        )
        self.status_var.set(status)
        self._refresh_people_dropdowns()
        self.draw_family_tree()

    def draw_family_tree(self):
        self.canvas.delete("all")
        people = self.kb.get_people()
        if not people:
            self.canvas.create_text(280, 200, text="No facts loaded.", font=("Segoe UI", 12), fill="#64748b")
            return

        parents_of = {p: set() for p in people}
        males = {f[1] for f in self.kb.facts if f[0] == "male"}
        females = {f[1] for f in self.kb.facts if f[0] == "female"}
        edges = []
        spouses = set()

        for f in self.kb.facts:
            if f[0] in ("father", "mother"):
                parents_of[f[2]].add(f[1])
                edges.append((f[1], f[2], f[0]))
            elif f[0] == "spouse":
                pair = tuple(sorted((f[1], f[2])))
                spouses.add(pair)

        gen = {p: 0 for p in people}
        for _ in range(len(people) + 1):
            changed = False
            for p in people:
                for par in parents_of[p]:
                    if gen[par] + 1 > gen[p] and gen[par] < 6:
                        gen[p] = gen[par] + 1
                        changed = True
            if not changed:
                break

        levels = {}
        for p in people:
            levels.setdefault(gen[p], []).append(p)
        for lvl in levels:
            levels[lvl].sort()

        width = max(self.canvas.winfo_width(), 640)
        height = max(self.canvas.winfo_height(), 520)
        num_levels = max(len(levels), 1)
        y_step = max(90, (height - 100) // max(num_levels, 1))

        coords = {}
        sorted_lvls = sorted(levels.keys())
        for idx, lvl in enumerate(sorted_lvls):
            row = levels[lvl]
            y = 55 + idx * y_step
            x_step = (width - 80) / max(len(row), 1)
            for j, person in enumerate(row):
                x = 40 + (j + 0.5) * x_step
                coords[person] = (x, y)

        for par, child, kind in edges:
            if par in coords and child in coords:
                x1, y1 = coords[par]
                x2, y2 = coords[child]
                color = "#64748b" if kind == "father" else "#94a3b8"
                self.canvas.create_line(x1, y1 + 16, x2, y2 - 16, fill=color, width=1.4, arrow=tk.LAST)

        for a, b in spouses:
            if a in coords and b in coords:
                x1, y1 = coords[a]
                x2, y2 = coords[b]
                self.canvas.create_line(x1, y1, x2, y2, fill="#e11d48", dash=(4, 3), width=1.5)

        for p, (x, y) in coords.items():
            if p in males:
                fill, border = "#dbeafe", "#2563eb"
            elif p in females:
                fill, border = "#fce7f3", "#db2777"
            else:
                fill, border = "#f1f5f9", "#475569"
            self.canvas.create_oval(x - 34, y - 16, x + 34, y + 16, fill=fill, outline=border, width=2)
            self.canvas.create_text(x, y, text=p.capitalize(), font=("Segoe UI", 8, "bold"), fill="#0f172a")

    def _set_output(self, text):
        self.output.delete("1.0", tk.END)
        self.output.insert(tk.END, text)

    def on_run_query(self):
        rel = self.rel_var.get().strip().lower()
        p1 = self.p1_combo.get().strip().lower()
        p2 = self.p2_combo.get().strip().lower()
        if not rel or not p1 or not p2:
            messagebox.showwarning("Input Needed", "Please select a relation and two people.")
            return

        goal = (rel, p1, p2)
        fc_found = goal in self.fc_result["facts"]
        bc_res = backward_chaining(self.kb.facts, goal)

        lines = [
            f"QUERY: {format_fact(goal)}",
            "=" * 54,
            f"[Forward Chaining] Result: {'TRUE ✓' if fc_found else 'FALSE ✗'}  ({self.fc_result['time_ms']:.3f} ms)",
        ]
        if fc_found:
            lines.extend(explain_proof_chain(goal, self.fc_result["proofs"]))

        lines.append("")
        lines.append(
            f"[Backward Chaining] Result: {'TRUE ✓' if bc_res['proven'] else 'FALSE ✗'}  "
            f"(visited={bc_res['visited_goals']}, {bc_res['time_ms']:.3f} ms)"
        )
        lines.extend(bc_res["chain"])
        self._set_output("\n".join(lines))

    def on_show_inferred(self):
        inferred = sorted(self.fc_result["facts"] - self.kb.facts)
        lines = [f"All Inferred Facts ({len(inferred)} total):", "=" * 50]
        for f in inferred[:250]:
            rule_name, _ = self.fc_result["proofs"][f]
            lines.append(f"  {format_fact(f):<38} [{rule_name}]")
        if len(inferred) > 250:
            lines.append(f"  ... ({len(inferred) - 250} more)")
        self._set_output("\n".join(lines))

    def on_add_fact(self):
        raw = self.fact_entry.get().strip()
        try:
            fact = parse_fact_line(raw)
            if fact is None:
                return
            added = self.kb.add_fact(fact)
            self.run_live_inference()
            if added:
                self._set_output(f"Added fact: {format_fact(fact)}\nLive re-inference complete.")
            else:
                self._set_output(f"Fact already exists: {format_fact(fact)}")
        except Exception as exc:
            messagebox.showerror("Invalid Fact", str(exc))

    def on_remove_fact(self):
        raw = self.fact_entry.get().strip()
        try:
            fact = parse_fact_line(raw)
            if fact is None:
                return
            removed = self.kb.remove_fact(fact)
            self.run_live_inference()
            if removed:
                self._set_output(f"Removed fact: {format_fact(fact)}\nLive re-inference complete.")
            else:
                self._set_output(f"Fact not found: {format_fact(fact)}")
        except Exception as exc:
            messagebox.showerror("Invalid Fact", str(exc))

    def on_check_contradictions(self):
        res = detect_contradictions(self.kb.facts, self.fc_result["facts"])
        lines = [
            "Resolution Contradiction Check",
            "=" * 50,
            f"Clauses Checked: {res['checked_clauses']}",
            f"Status: {'CONSISTENT ✓ (No contradictions found)' if res['consistent'] else 'CONTRADICTION DETECTED ✗'}",
        ]
        if res["contradictions"]:
            lines.append("\nDetected Contradictions:")
            for c in res["contradictions"]:
                lines.append("  ! " + c)
            lines.append("\nResolution Trace:")
            for step in res["trace"][:40]:
                lines.append("  " + step)
        self._set_output("\n".join(lines))

    def on_load_file(self):
        path = filedialog.askopenfilename(title="Open Family Facts File", filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")])
        if not path:
            return
        try:
            new_kb = FamilyKB()
            count = new_kb.load_from_file(path)
            self.kb = new_kb
            self.run_live_inference()
            self._set_output(f"Loaded {count} facts from:\n{path}")
        except Exception as exc:
            messagebox.showerror("Load Error", str(exc))

    def on_benchmark(self):
        try:
            path = run_runtime_benchmark(show_plot=True)
            self._set_output(f"Benchmark chart saved to:\n{path}")
        except Exception as exc:
            messagebox.showerror("Chart Error", str(exc))

def launch_gui():
    root = tk.Tk()
    FamilyReasonerGUI(root)
    root.mainloop()
