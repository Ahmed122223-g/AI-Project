# Open the web lab before loading any desktop dependencies.
if __name__ == "__main__":
    import sys
    if "--cli" not in sys.argv:
        from pathlib import Path
        from runpy import run_path
        run_path(str(Path(__file__).resolve().parents[1] / "web_start.py"))["launch"](29)
        raise SystemExit

import argparse
import tkinter as tk
from tkinter import messagebox, ttk

from timetable import (
    COURSES,
    ROOMS,
    SLOTS,
    evaluate_timetable,
    export_timetable_csv,
    save_cost_chart,
    solve_ga,
    solve_hc,
)

class TimetableGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("University Timetable Generator (Project 29 - Team of 6)")
        self.root.geometry("760x500")
        self.res = solve_ga()
        self.tt = self.res["tt"]
        self._build_ui()
        self.refresh_table()

    def _build_ui(self):
        top = tk.Frame(self.root, padx=10, pady=8)
        top.pack(fill=tk.X)
        self.algo_var = tk.StringVar(value="Genetic Algorithm")
        ttk.Combobox(top, textvariable=self.algo_var, values=["Genetic Algorithm", "Random-Restart", "Steepest", "Stochastic", "First-Choice"], state="readonly", width=18).pack(side=tk.LEFT, padx=4)
        tk.Button(top, text="Generate", command=self.generate, bg="#2ECC71", fg="white").pack(side=tk.LEFT, padx=4)
        tk.Button(top, text="Export CSV", command=self.export_csv, bg="#0984E3", fg="white").pack(side=tk.LEFT, padx=4)
        tk.Button(top, text="Cost Chart", command=lambda: save_cost_chart(True), bg="#E17055", fg="white").pack(side=tk.LEFT, padx=4)

        cols = ("course", "inst", "size", "room", "cap", "slot", "pref")
        self.tree = ttk.Treeview(self.root, columns=cols, show="headings", height=10)
        for c, h in zip(cols, ["Course", "Instructor", "Size", "Room", "Cap", "Slot", "Preferred"]):
            self.tree.heading(c, text=h)
            self.tree.column(c, width=95)
        self.tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=6)

        edit_bar = tk.Frame(self.root, padx=10, pady=4)
        edit_bar.pack(fill=tk.X)
        tk.Label(edit_bar, text="Manual Edit Selected -> Room:").pack(side=tk.LEFT)
        self.room_var = tk.StringVar(value="HallA")
        ttk.Combobox(edit_bar, textvariable=self.room_var, values=list(ROOMS.keys()), state="readonly", width=8).pack(side=tk.LEFT, padx=4)
        tk.Label(edit_bar, text="Slot:").pack(side=tk.LEFT)
        self.slot_var = tk.StringVar(value="Mon-9")
        ttk.Combobox(edit_bar, textvariable=self.slot_var, values=SLOTS, state="readonly", width=9).pack(side=tk.LEFT, padx=4)
        tk.Button(edit_bar, text="Update Row", command=self.update_selected).pack(side=tk.LEFT, padx=6)

        self.status = tk.StringVar(value="")
        tk.Label(self.root, textvariable=self.status, bg="#2D3436", fg="white", anchor="w", padx=10, pady=6).pack(fill=tk.X, side=tk.BOTTOM)

    def refresh_table(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for i, (room, slot) in enumerate(self.tt):
            c = COURSES[i]
            self.tree.insert("", tk.END, iid=str(i), values=(c["id"], c["inst"], c["size"], room, ROOMS[room], slot, c["pref"]))
        tot, h, s = evaluate_timetable(self.tt)
        self.status.set(f"Total Cost={tot} | Hard Violations={h} | Soft Violations={s}")

    def generate(self):
        a = self.algo_var.get()
        mp = {"Random-Restart": "random_restart", "Steepest": "steepest", "Stochastic": "stochastic", "First-Choice": "first_choice"}
        res = solve_ga() if a == "Genetic Algorithm" else solve_hc(mp[a])
        self.tt = res["tt"]
        self.refresh_table()

    def update_selected(self):
        sel = self.tree.selection()
        if not sel:
            return
        idx = int(sel[0])
        self.tt[idx] = (self.room_var.get(), self.slot_var.get())
        self.refresh_table()

    def export_csv(self):
        p = export_timetable_csv(self.tt)
        messagebox.showinfo("Exported", f"Saved timetable to:\n{p}")

def run_cli():
    print("=== Project 29: University Timetable Generator ===")
    runs = [solve_hc("steepest"), solve_hc("stochastic"), solve_hc("first_choice"), solve_hc("random_restart"), solve_ga()]
    for r in runs:
        print(f"{r['name']:<20} | cost={r['cost']:>2} | hard={r['hard']} | soft={r['soft']} | {r['ms']:.2f} ms")
    print("Exported CSV:", export_timetable_csv(runs[-1]["tt"]))
    print("Saved chart:", save_cost_chart(show_plot=False))

def main():
    parser = argparse.ArgumentParser(description="University Timetable Generator")
    parser.add_argument("--cli", action="store_true")
    args = parser.parse_args()
    if args.cli:
        run_cli()
    else:
        root = tk.Tk()
        TimetableGUI(root)
        root.mainloop()

if __name__ == "__main__":
    main()
