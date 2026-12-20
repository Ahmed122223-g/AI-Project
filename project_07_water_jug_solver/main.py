# Open the web lab before loading any desktop dependencies.
if __name__ == "__main__":
    import sys
    if "--cli" not in sys.argv:
        from pathlib import Path
        from runpy import run_path
        run_path(str(Path(__file__).resolve().parents[1] / "web_start.py"))["launch"](7)
        raise SystemExit

import argparse
import tkinter as tk
from tkinter import messagebox, ttk

from water_jug import (
    benchmark_10_instances,
    solve_astar,
    solve_bfs,
    solve_dfs,
    solve_ids,
    solve_ucs,
)

class WaterJugGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Water Jug Problem Solver (Project 07 - Team of 6)")
        self.root.geometry("760x560")
        self.after_id = None
        self._build_ui()

    def _build_ui(self):
        top = tk.Frame(self.root, padx=10, pady=8)
        top.pack(fill=tk.X)

        tk.Label(top, text="Capacities (e.g. 4,3 or 8,5,3):").pack(side=tk.LEFT)
        self.caps_var = tk.StringVar(value="8,5,3")
        tk.Entry(top, textvariable=self.caps_var, width=10).pack(side=tk.LEFT, padx=4)

        tk.Label(top, text="Target:").pack(side=tk.LEFT, padx=(6, 2))
        self.target_var = tk.IntVar(value=4)
        tk.Entry(top, textvariable=self.target_var, width=5).pack(side=tk.LEFT, padx=4)

        tk.Label(top, text="Algorithm:").pack(side=tk.LEFT, padx=(6, 2))
        self.algo_var = tk.StringVar(value="BFS")
        ttk.Combobox(top, textvariable=self.algo_var, values=["BFS", "DFS", "IDS", "UCS", "A*"], state="readonly", width=7).pack(side=tk.LEFT, padx=4)

        tk.Button(top, text="Solve & Animate", command=self.solve, bg="#2ECC71", fg="white").pack(side=tk.LEFT, padx=4)
        tk.Button(top, text="Compare All", command=self.compare_all, bg="#6C5CE7", fg="white").pack(side=tk.LEFT, padx=4)
        tk.Button(top, text="10-Instance Chart", command=lambda: benchmark_10_instances(True), bg="#E17055", fg="white").pack(side=tk.LEFT, padx=4)

        self.canvas = tk.Canvas(self.root, width=720, height=340, bg="white")
        self.canvas.pack(padx=10, pady=6)

        self.log = tk.Text(self.root, height=8, font=("Consolas", 9))
        self.log.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 8))

    def _parse_inputs(self):
        caps = tuple(int(x.strip()) for x in self.caps_var.get().split(",") if x.strip())
        if len(caps) not in (2, 3) or any(c <= 0 for c in caps):
            raise ValueError("Enter 2 or 3 positive integer capacities.")
        return caps, int(self.target_var.get())

    def draw_jugs(self, caps, state, label=""):
        self.canvas.delete("all")
        n = len(caps)
        max_cap = max(caps)
        spacing = 720 // (n + 1)
        for i in range(n):
            cx = spacing * (i + 1)
            w = 70
            h_full = 220
            y_bottom = 290
            y_top = y_bottom - int(h_full * (caps[i] / max_cap))
            water_h = int((y_bottom - y_top) * (state[i] / caps[i]))
            self.canvas.create_rectangle(cx - w // 2, y_top, cx + w // 2, y_bottom, outline="#2C3E50", width=3)
            if water_h > 0:
                self.canvas.create_rectangle(cx - w // 2 + 2, y_bottom - water_h, cx + w // 2 - 2, y_bottom - 2, fill="#74B9FF", outline="")
            self.canvas.create_text(cx, y_bottom + 20, text=f"Jug {i+1}: {state[i]}/{caps[i]}L", font=("Arial", 10, "bold"))
        self.canvas.create_text(360, 24, text=label, font=("Arial", 11, "bold"), fill="#2D3436")

    def solve(self):
        if self.after_id:
            self.root.after_cancel(self.after_id)
        try:
            caps, tgt = self._parse_inputs()
        except Exception as err:
            messagebox.showerror("Input Error", str(err))
            return

        solvers = {"BFS": solve_bfs, "DFS": solve_dfs, "IDS": solve_ids, "UCS": solve_ucs, "A*": solve_astar}
        res = solvers[self.algo_var.get()](caps, tgt)
        self.log.delete("1.0", tk.END)
        if not res["found"]:
            self.log.insert("1.0", f"No solution found for caps={caps}, target={tgt}.")
            self.draw_jugs(caps, tuple(0 for _ in caps), "No Solution")
            return

        for idx, (st, act) in enumerate(res["path"]):
            self.log.insert(tk.END, f"Step {idx}: {st}  <- {act}\n")

        def tick(i):
            if i >= len(res["path"]):
                return
            st, act = res["path"][i]
            self.draw_jugs(caps, st, f"{res['name']} | Step {i}/{len(res['path'])-1}: {act}")
            self.after_id = self.root.after(450, lambda: tick(i + 1))

        tick(0)

    def compare_all(self):
        try:
            caps, tgt = self._parse_inputs()
        except Exception as err:
            messagebox.showerror("Input Error", str(err))
            return
        lines = [f"Comparison for caps={caps}, target={tgt}", "-" * 58]
        lines.append(f"{'Algo':<6} {'Found':<6} {'Steps':>6} {'Cost':>6} {'Expanded':>10} {'ms':>8}")
        for fn in (solve_bfs, solve_dfs, solve_ids, solve_ucs, solve_astar):
            r = fn(caps, tgt)
            lines.append(f"{r['name']:<6} {str(r['found']):<6} {r['steps']:>6} {r['cost']:>6} {r['expanded']:>10} {r['time_ms']:>8.3f}")
        messagebox.showinfo("Comparison", "\n".join(lines))

def run_cli():
    caps, tgt = (8, 5, 3), 4
    print(f"=== Project 07: Water Jug Solver (caps={caps}, target={tgt}) ===")
    print(f"{'Algo':<6} {'Found':<6} {'Steps':>6} {'Cost':>6} {'Expanded':>10} {'ms':>8}")
    for fn in (solve_bfs, solve_dfs, solve_ids, solve_ucs, solve_astar):
        r = fn(caps, tgt)
        print(f"{r['name']:<6} {str(r['found']):<6} {r['steps']:>6} {r['cost']:>6} {r['expanded']:>10} {r['time_ms']:>8.3f}")
    bfs_res = solve_bfs(caps, tgt)
    print("\nFirst BFS Tree Edges:", bfs_res["tree_edges"][:8])
    chart = benchmark_10_instances(show_plot=False)
    print("Saved chart:", chart)

def main():
    parser = argparse.ArgumentParser(description="Water Jug Problem Solver")
    parser.add_argument("--cli", action="store_true")
    args = parser.parse_args()
    if args.cli:
        run_cli()
    else:
        root = tk.Tk()
        WaterJugGUI(root)
        root.mainloop()

if __name__ == "__main__":
    main()
