# Open the web lab before loading any desktop dependencies.
if __name__ == "__main__":
    import sys
    if "--cli" not in sys.argv:
        from pathlib import Path
        from runpy import run_path
        run_path(str(Path(__file__).resolve().parents[1] / "web_start.py"))["launch"](16)
        raise SystemExit

import argparse
import tkinter as tk
from tkinter import messagebox, ttk

from planner import benchmark_10_trips, find_route, load_egypt_map, verify_heuristic

class EgyptGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Egypt Route Planner (Project 16 - Team of 6)")
        self.root.geometry("920x640")
        self.data = load_egypt_map()
        self.closed_roads = set()
        self._build_ui()
        self.draw_map()

    def _build_ui(self):
        top = tk.Frame(self.root, padx=10, pady=6)
        top.pack(fill=tk.X)

        cities = sorted(self.data["cities"].keys())
        tk.Label(top, text="From:").pack(side=tk.LEFT)
        self.start_var = tk.StringVar(value="Alexandria")
        ttk.Combobox(top, textvariable=self.start_var, values=cities, state="readonly", width=14).pack(side=tk.LEFT, padx=3)

        tk.Label(top, text="To:").pack(side=tk.LEFT)
        self.goal_var = tk.StringVar(value="Aswan")
        ttk.Combobox(top, textvariable=self.goal_var, values=cities, state="readonly", width=14).pack(side=tk.LEFT, padx=3)

        tk.Label(top, text="Algo:").pack(side=tk.LEFT)
        self.algo_var = tk.StringVar(value="A*")
        ttk.Combobox(top, textvariable=self.algo_var, values=["BFS", "DFS", "UCS", "Greedy", "A*", "Bidirectional"], state="readonly", width=13).pack(side=tk.LEFT, padx=3)

        tk.Label(top, text="Cost:").pack(side=tk.LEFT)
        self.cost_var = tk.StringVar(value="distance")
        ttk.Combobox(top, textvariable=self.cost_var, values=["distance", "time"], state="readonly", width=9).pack(side=tk.LEFT, padx=3)

        tk.Button(top, text="Find Route", command=self.run_route, bg="#2ECC71", fg="white").pack(side=tk.LEFT, padx=4)
        tk.Button(top, text="10-Trip Chart", command=lambda: benchmark_10_trips(self.data, True), bg="#E17055", fg="white").pack(side=tk.LEFT, padx=4)

        r2 = tk.Frame(self.root, padx=10, pady=3)
        r2.pack(fill=tk.X)
        road_labels = [f"{r['from']} - {r['to']}" for r in self.data["roads"]]
        tk.Label(r2, text="Toggle Road Closure:").pack(side=tk.LEFT)
        self.road_var = tk.StringVar(value=road_labels[0])
        ttk.Combobox(r2, textvariable=self.road_var, values=road_labels, state="readonly", width=26).pack(side=tk.LEFT, padx=4)
        tk.Button(r2, text="Close / Reopen Road", command=self.toggle_road).pack(side=tk.LEFT, padx=4)
        tk.Button(r2, text="Check Heuristic", command=self.check_h).pack(side=tk.LEFT, padx=4)

        self.canvas = tk.Canvas(self.root, width=620, height=560, bg="#FFFDF7")
        self.canvas.pack(side=tk.LEFT, padx=10, pady=6)

        self.log = tk.Text(self.root, width=36, font=("Consolas", 9), padx=8, pady=8)
        self.log.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(0, 10), pady=6)

    def draw_map(self, path=None, visited=None):
        self.canvas.delete("all")
        path = path or []
        visited_set = set(visited or [])
        path_edges = {(path[i], path[i + 1]) for i in range(len(path) - 1)} | {(path[i + 1], path[i]) for i in range(len(path) - 1)}

        for r in self.data["roads"]:
            u, v = r["from"], r["to"]
            p1, p2 = self.data["cities"][u], self.data["cities"][v]
            if (u, v) in self.closed_roads or (v, u) in self.closed_roads:
                self.canvas.create_line(p1["x"], p1["y"], p2["x"], p2["y"], fill="#D63031", dash=(4, 4), width=2)
            elif (u, v) in path_edges:
                self.canvas.create_line(p1["x"], p1["y"], p2["x"], p2["y"], fill="#6C5CE7", width=4)
            else:
                self.canvas.create_line(p1["x"], p1["y"], p2["x"], p2["y"], fill="#B2BEC3", width=1.5)

        for name, pos in self.data["cities"].items():
            fill = "#FFFFFF"
            if name == self.start_var.get():
                fill = "#2ECC71"
            elif name == self.goal_var.get():
                fill = "#E74C3C"
            elif name in path:
                fill = "#A29BFE"
            elif name in visited_set:
                fill = "#FFEAA7"
            self.canvas.create_oval(pos["x"] - 6, pos["y"] - 6, pos["x"] + 6, pos["y"] + 6, fill=fill, outline="#2D3436")
            self.canvas.create_text(pos["x"], pos["y"] - 11, text=name, font=("Arial", 7, "bold"))

    def toggle_road(self):
        u, v = self.road_var.get().split(" - ")
        if (u, v) in self.closed_roads:
            self.closed_roads.remove((u, v))
        else:
            self.closed_roads.add((u, v))
        self.run_route()

    def check_h(self):
        adm, con, _, _ = verify_heuristic(self.data, self.goal_var.get(), self.cost_var.get())
        messagebox.showinfo("Heuristic Check", f"Goal: {self.goal_var.get()}\nAdmissible: {adm}\nConsistent: {con}")

    def run_route(self):
        s, g = self.start_var.get(), self.goal_var.get()
        ct = self.cost_var.get()
        res = find_route(self.data, s, g, self.algo_var.get(), self.closed_roads, ct)
        self.draw_map(res["path"], res["visited"])
        self.log.delete("1.0", tk.END)
        unit = "km" if ct == "distance" else "hrs"
        self.log.insert(tk.END, f"Route: {' -> '.join(res['path'])}\nCost: {res['cost']:.2f} {unit}\nExpanded: {res['expanded']}\n\n--- All Algorithms ---\n")
        for a in ["BFS", "DFS", "UCS", "Greedy", "A*", "Bidirectional"]:
            r = find_route(self.data, s, g, a, self.closed_roads, ct)
            self.log.insert(tk.END, f"{a:<14} cost={r['cost']:>6.1f} exp={r['expanded']:>2}\n")

def run_cli():
    data = load_egypt_map()
    print("=== Project 16: Egypt Route Planner (Alexandria -> Aswan) ===")
    for a in ["BFS", "DFS", "UCS", "Greedy", "A*", "Bidirectional"]:
        r = find_route(data, "Alexandria", "Aswan", a)
        print(f"{a:<14} | cost={r['cost']:>6.1f} km | exp={r['expanded']:>2} | path={' -> '.join(r['path'])}")
    adm, con, _, _ = verify_heuristic(data, "Aswan")
    print(f"Heuristic Admissible={adm}, Consistent={con}")
    print("Saved chart:", benchmark_10_trips(data, show_plot=False))

def main():
    parser = argparse.ArgumentParser(description="Egypt Route Planner")
    parser.add_argument("--cli", action="store_true")
    args = parser.parse_args()
    if args.cli:
        run_cli()
    else:
        root = tk.Tk()
        EgyptGUI(root)
        root.mainloop()

if __name__ == "__main__":
    main()
