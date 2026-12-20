# Open the web lab before loading any desktop dependencies.
if __name__ == "__main__":
    import sys
    if "--cli" not in sys.argv:
        from pathlib import Path
        from runpy import run_path
        run_path(str(Path(__file__).resolve().parents[1] / "web_start.py"))["launch"](22)
        raise SystemExit

import argparse
import tkinter as tk
from tkinter import messagebox, ttk

from wumpus import benchmark_100_worlds, create_wumpus_world, run_wumpus_agent

class WumpusGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Wumpus World Agent (Project 22 - Team of 6)")
        self.root.geometry("620x600")
        self.size = 5
        self.world = create_wumpus_world(self.size, seed=42)
        self.after_id = None
        self._build_ui()
        self.draw_world((0, 0), {(0, 0)}, True)

    def _build_ui(self):
        top = tk.Frame(self.root, padx=10, pady=8)
        top.pack(fill=tk.X)

        tk.Label(top, text="Size:").pack(side=tk.LEFT)
        self.size_var = tk.IntVar(value=5)
        tk.Spinbox(top, from_=4, to=8, textvariable=self.size_var, width=3).pack(side=tk.LEFT, padx=4)

        tk.Label(top, text="Inference:").pack(side=tk.LEFT)
        self.method_var = tk.StringVar(value="Resolution")
        ttk.Combobox(top, textvariable=self.method_var, values=["Truth Table", "Resolution", "Forward Chaining"], state="readonly", width=16).pack(side=tk.LEFT, padx=4)

        tk.Button(top, text="Run Agent", command=self.run_agent, bg="#2ECC71", fg="white").pack(side=tk.LEFT, padx=4)
        tk.Button(top, text="New World", command=self.new_world).pack(side=tk.LEFT, padx=4)
        tk.Button(top, text="100-World Benchmark", command=self.show_bench, bg="#6C5CE7", fg="white").pack(side=tk.LEFT, padx=4)

        self.canvas = tk.Canvas(self.root, width=480, height=480, bg="white")
        self.canvas.pack(padx=10, pady=8)

        self.status = tk.StringVar(value="Green=Known Safe, Gray=Unknown, Blue=Agent, G=Gold, W=Wumpus, P=Pit")
        tk.Label(self.root, textvariable=self.status, bg="#2D3436", fg="white", anchor="w", padx=10, pady=6).pack(fill=tk.X, side=tk.BOTTOM)

    def new_world(self):
        if self.after_id:
            self.root.after_cancel(self.after_id)
        self.size = self.size_var.get()
        self.world = create_wumpus_world(self.size)
        self.draw_world((0, 0), {(0, 0)}, True)

    def draw_world(self, agent_pos, safe_set, wumpus_alive):
        self.canvas.delete("all")
        cell = 480 // self.size
        for r in range(self.size):
            for c in range(self.size):
                bg = "#D5F5E3" if (r, c) in safe_set else "#EAECEE"
                self.canvas.create_rectangle(c * cell, r * cell, (c + 1) * cell, (r + 1) * cell, fill=bg, outline="#B2BEC3")
                tags = []
                if (r, c) == self.world["gold"]:
                    tags.append("G")
                if (r, c) == self.world["wumpus"] and wumpus_alive:
                    tags.append("W")
                if (r, c) in self.world["pits"]:
                    tags.append("P")
                if tags:
                    self.canvas.create_text(c * cell + cell // 2, r * cell + cell // 2 + 12, text=",".join(tags), font=("Arial", 9, "bold"), fill="#7F8C8D")
        ar, ac = agent_pos
        self.canvas.create_oval(ac * cell + 12, ar * cell + 8, (ac + 1) * cell - 12, (ar + 1) * cell - 20, fill="#0984E3", outline="")

    def run_agent(self):
        if self.after_id:
            self.root.after_cancel(self.after_id)
        res = run_wumpus_agent(self.world, method=self.method_var.get())
        trace = res["trace"]

        def tick(i):
            if i >= len(trace):
                self.status.set(f"{self.method_var.get()} | Won={res['won']} | Steps={res['steps']} | Inf={res['inference_ms']:.3f} ms | Scream={res['scream']}")
                return
            pos, safe, p, gold, w_alive = trace[i]
            self.draw_world(pos, safe, w_alive)
            self.status.set(f"Step {i}: pos={pos} | Stench={p['stench']} Breeze={p['breeze']} Gold={gold}")
            self.after_id = self.root.after(280, lambda: tick(i + 1))

        tick(0)

    def show_bench(self):
        s = benchmark_100_worlds(self.size_var.get())
        lines = [f"100 Random {self.size_var.get()}x{self.size_var.get()} Worlds", "-" * 50]
        for m, v in s.items():
            lines.append(f"{m:<18}: Win={v['win_rate']}% | AvgSteps={v['avg_steps']:.1f} | Inf={v['avg_inf_ms']:.3f} ms")
        messagebox.showinfo("Benchmark", "\n".join(lines))

def run_cli():
    print("=== Project 22: Wumpus World Agent (100 Random 4x4 Worlds) ===")
    summary = benchmark_100_worlds(4)
    for m, v in summary.items():
        print(f"{m:<18} | WinRate={v['win_rate']:>3}% | AvgSteps={v['avg_steps']:>5.1f} | AvgInf={v['avg_inf_ms']:.4f} ms")

def main():
    parser = argparse.ArgumentParser(description="Wumpus World Agent")
    parser.add_argument("--cli", action="store_true")
    args = parser.parse_args()
    if args.cli:
        run_cli()
    else:
        root = tk.Tk()
        WumpusGUI(root)
        root.mainloop()

if __name__ == "__main__":
    main()
