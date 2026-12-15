import math
import os
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, ttk

from algorithms import ALGORITHMS, format_num, run_algorithm, run_all_algorithms
from graph import (
    check_heuristic,
    create_empty_graph,
    load_graph_from_file,
    save_graph_to_file,
)
from tracer import export_step_table, format_comparison_table

NODE_RADIUS = 22
CANVAS_W = 840
CANVAS_H = 460

COLORS = {
    "default": "#FFFFFF",
    "start": "#2ECC71",
    "goal": "#E74C3C",
    "frontier": "#74B9FF",
    "explored": "#FFEAA7",
    "current": "#F39C12",
    "path": "#A29BFE",
    "violation_outline": "#D63031",
}

class SearchTracerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Search Algorithms Tracer - AI Project #01 (Team of 6)")
        self.root.configure(bg="#F5F6FA")

        base_dir = os.path.dirname(os.path.abspath(__file__))
        romania_path = os.path.join(base_dir, "graphs", "romania.json")
        if os.path.isfile(romania_path):
            self.graph = load_graph_from_file(romania_path)
        else:
            self.graph = create_empty_graph()

        self.result = None
        self.step_idx = -1
        self.after_id = None

        self.violating_nodes = set()
        self.violating_edges = set()

        self.edge_first_node = None
        self.dragging_node = None

        self._build_controls()
        self._build_canvas_and_legend()
        self._build_step_table()
        self._build_status_bar()
        self.redraw_graph()

    def _build_controls(self):
        top = tk.Frame(self.root, bg="#F5F6FA", padx=10, pady=6)
        top.pack(fill=tk.X)

        r1 = tk.Frame(top, bg="#F5F6FA")
        r1.pack(fill=tk.X, pady=2)

        tk.Label(r1, text="Algorithm:", bg="#F5F6FA", font=("Arial", 9, "bold")).pack(side=tk.LEFT)
        self.algo_var = tk.StringVar(value="A*")
        ttk.Combobox(
            r1,
            textvariable=self.algo_var,
            values=list(ALGORITHMS.keys()),
            state="readonly",
            width=18,
        ).pack(side=tk.LEFT, padx=(4, 8))

        tk.Label(r1, text="DLS Limit:", bg="#F5F6FA", font=("Arial", 9)).pack(side=tk.LEFT)
        self.limit_var = tk.IntVar(value=3)
        tk.Spinbox(r1, from_=0, to=20, textvariable=self.limit_var, width=4).pack(side=tk.LEFT, padx=(3, 10))

        tk.Button(r1, text="Run Auto", command=self.run_auto, bg="#2ECC71", fg="white").pack(side=tk.LEFT, padx=2)
        tk.Button(r1, text="Prev Step", command=self.prev_step).pack(side=tk.LEFT, padx=2)
        tk.Button(r1, text="Next Step", command=self.next_step, bg="#0984E3", fg="white").pack(side=tk.LEFT, padx=2)
        tk.Button(r1, text="Clear Search", command=self.clear_search).pack(side=tk.LEFT, padx=2)

        tk.Label(r1, text="Delay(ms):", bg="#F5F6FA", font=("Arial", 9)).pack(side=tk.LEFT, padx=(8, 2))
        self.delay_var = tk.IntVar(value=600)
        tk.Scale(r1, from_=100, to=1500, orient=tk.HORIZONTAL, variable=self.delay_var, length=90, bg="#F5F6FA", highlightthickness=0).pack(side=tk.LEFT)

        r2 = tk.Frame(top, bg="#F5F6FA")
        r2.pack(fill=tk.X, pady=2)

        tk.Label(r2, text="Mouse Tool:", bg="#F5F6FA", font=("Arial", 9, "bold")).pack(side=tk.LEFT)
        self.tool_var = tk.StringVar(value="move")
        tools = [
            ("Move Node", "move"),
            ("Add Node", "add_node"),
            ("Add Edge", "add_edge"),
            ("Set Start", "set_start"),
            ("Set Goal", "set_goal"),
            ("Delete Node", "delete"),
        ]
        for label, value in tools:
            tk.Radiobutton(
                r2,
                text=label,
                variable=self.tool_var,
                value=value,
                command=self._reset_tool_state,
                bg="#F5F6FA",
                font=("Arial", 9),
            ).pack(side=tk.LEFT, padx=4)

        r3 = tk.Frame(top, bg="#F5F6FA")
        r3.pack(fill=tk.X, pady=2)

        tk.Button(r3, text="New Empty Graph", command=self.new_graph).pack(side=tk.LEFT, padx=2)
        tk.Button(r3, text="Load Graph", command=self.load_graph).pack(side=tk.LEFT, padx=2)
        tk.Button(r3, text="Save Graph", command=self.save_graph).pack(side=tk.LEFT, padx=2)
        tk.Button(r3, text="Check Heuristic", command=self.run_heuristic_check, bg="#E17055", fg="white").pack(side=tk.LEFT, padx=6)
        tk.Button(r3, text="Export Step Table", command=self.export_steps).pack(side=tk.LEFT, padx=2)
        tk.Button(r3, text="Compare All", command=self.show_compare_window, bg="#6C5CE7", fg="white").pack(side=tk.LEFT, padx=6)

    def _build_canvas_and_legend(self):
        frame = tk.Frame(self.root, bg="#F5F6FA", padx=10, pady=3)
        frame.pack()

        self.canvas = tk.Canvas(
            frame,
            width=CANVAS_W,
            height=CANVAS_H,
            bg="white",
            highlightthickness=1,
            highlightbackground="#B2BEC3",
        )
        self.canvas.pack()

        self.canvas.bind("<Button-1>", self.on_canvas_click)
        self.canvas.bind("<B1-Motion>", self.on_canvas_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_canvas_release)

        legend = tk.Frame(frame, bg="#F5F6FA", pady=3)
        legend.pack()
        items = [
            ("Start", COLORS["start"]),
            ("Goal", COLORS["goal"]),
            ("Current", COLORS["current"]),
            ("Frontier", COLORS["frontier"]),
            ("Explored", COLORS["explored"]),
            ("Final Path", COLORS["path"]),
            ("Heuristic Violation (Red Border)", COLORS["violation_outline"]),
        ]
        for label, color in items:
            tk.Label(legend, bg=color, width=2, height=1, relief="solid", borderwidth=1).pack(side=tk.LEFT, padx=(8, 2))
            tk.Label(legend, text=label, bg="#F5F6FA", font=("Arial", 8)).pack(side=tk.LEFT)

    def _build_step_table(self):
        table_frame = tk.Frame(self.root, bg="#F5F6FA", padx=10, pady=4)
        table_frame.pack(fill=tk.BOTH, expand=True)

        cols = ("step", "expanded", "g", "h", "f", "added", "explored", "frontier")
        self.tree = ttk.Treeview(table_frame, columns=cols, show="headings", height=7)

        headings = [
            ("step", "Step", 45),
            ("expanded", "Expanded", 105),
            ("g", "g(n)", 55),
            ("h", "h(n)", 55),
            ("f", "f(n)", 55),
            ("added", "Added", 130),
            ("explored", "Explored Set", 180),
            ("frontier", "Frontier", 250),
        ]
        for col, text, width in headings:
            self.tree.heading(col, text=text)
            self.tree.column(col, width=width, anchor="w")

        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

    def _build_status_bar(self):
        self.status_var = tk.StringVar(
            value="Ready. Loaded Romania map. Click 'Next Step' or 'Run Auto' to trace."
        )
        tk.Label(
            self.root,
            textvariable=self.status_var,
            bg="#2D3436",
            fg="white",
            font=("Consolas", 9),
            anchor="w",
            padx=10,
            pady=5,
        ).pack(fill=tk.X, side=tk.BOTTOM)

    def _get_node_color(self, node):
        if self.result and self.step_idx >= 0:
            step = self.result["steps"][self.step_idx]
            is_last = self.step_idx == len(self.result["steps"]) - 1
            if is_last and self.result["found"] and node in self.result["path"]:
                return COLORS["path"]
            if node == step["expanded"]:
                return COLORS["current"]
            if node in step["explored"]:
                return COLORS["explored"]
            if node in step["frontier_nodes"]:
                return COLORS["frontier"]

        if node == self.graph.get("start"):
            return COLORS["start"]
        if node == self.graph.get("goal"):
            return COLORS["goal"]
        return COLORS["default"]

    def _get_path_edges(self):
        if not self.result or not self.result["found"]:
            return set()
        if self.step_idx != len(self.result["steps"]) - 1:
            return set()
        path = self.result["path"]
        edges = set()
        for i in range(len(path) - 1):
            edges.add((path[i], path[i + 1]))
            edges.add((path[i + 1], path[i]))
        return edges

    def redraw_graph(self):
        self.canvas.delete("all")
        nodes = self.graph["nodes"]
        path_edges = self._get_path_edges()

        for edge in self.graph["edges"]:
            u, v, cost = edge["from"], edge["to"], edge["cost"]
            if u not in nodes or v not in nodes:
                continue
            x1, y1 = nodes[u]["x"], nodes[u]["y"]
            x2, y2 = nodes[v]["x"], nodes[v]["y"]

            is_violation = (u, v) in self.violating_edges or (v, u) in self.violating_edges
            is_path = (u, v) in path_edges

            if is_violation:
                color, width, dash = COLORS["violation_outline"], 3, (6, 4)
            elif is_path:
                color, width, dash = "#6C5CE7", 4, None
            else:
                color, width, dash = "#636E72", 2, None

            self.canvas.create_line(x1, y1, x2, y2, fill=color, width=width, dash=dash)

            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            self.canvas.create_rectangle(mx - 14, my - 8, mx + 14, my + 8, fill="white", outline="")
            self.canvas.create_text(mx, my, text=format_num(cost), font=("Arial", 8, "bold"), fill="#2D3436")

        for name, info in nodes.items():
            x, y, h = info["x"], info["y"], info["h"]
            fill = self._get_node_color(name)
            outline = COLORS["violation_outline"] if name in self.violating_nodes else "#2D3436"
            outline_width = 4 if name in self.violating_nodes else 2
            if name == self.edge_first_node:
                outline = "#0984E3"
                outline_width = 4

            self.canvas.create_oval(
                x - NODE_RADIUS,
                y - NODE_RADIUS,
                x + NODE_RADIUS,
                y + NODE_RADIUS,
                fill=fill,
                outline=outline,
                width=outline_width,
            )

            short_label = name if len(name) <= 9 else name[:8] + "."
            self.canvas.create_text(x, y - 3, text=short_label, font=("Arial", 8, "bold"))
            self.canvas.create_text(x, y + 10, text=f"h={format_num(h)}", font=("Arial", 7), fill="#2D3436")

    def _reset_tool_state(self):
        self.edge_first_node = None
        self.dragging_node = None
        self.redraw_graph()

    def _find_node_at(self, x, y):
        for name, info in self.graph["nodes"].items():
            dist = math.hypot(x - info["x"], y - info["y"])
            if dist <= NODE_RADIUS + 4:
                return name
        return None

    def on_canvas_click(self, event):
        tool = self.tool_var.get()
        clicked = self._find_node_at(event.x, event.y)

        if tool == "move":
            self.dragging_node = clicked
            return

        if tool == "add_node":
            if clicked is not None:
                return
            name = simpledialog.askstring("New Node", "Node name:", parent=self.root)
            if not name:
                return
            name = name.strip()
            if name in self.graph["nodes"]:
                messagebox.showwarning("Duplicate", f"Node '{name}' already exists.")
                return
            h_val = simpledialog.askfloat("Heuristic", f"Heuristic h({name}):", initialvalue=0.0, minvalue=0.0, parent=self.root)
            if h_val is None:
                return
            self.graph["nodes"][name] = {"x": event.x, "y": event.y, "h": h_val}
            if self.graph["start"] is None:
                self.graph["start"] = name
            elif self.graph["goal"] is None:
                self.graph["goal"] = name
            self.clear_search()
            return

        if tool == "add_edge":
            if clicked is None:
                self.edge_first_node = None
                self.redraw_graph()
                return
            if self.edge_first_node is None:
                self.edge_first_node = clicked
                self.status_var.set(f"Add Edge: selected '{clicked}'. Click second node.")
                self.redraw_graph()
            elif self.edge_first_node != clicked:
                u, v = self.edge_first_node, clicked
                cost = simpledialog.askfloat("Edge Cost", f"Cost between {u} and {v}:", initialvalue=1.0, minvalue=0.0, parent=self.root)
                self.edge_first_node = None
                if cost is not None:
                    self.graph["edges"].append({"from": u, "to": v, "cost": cost})
                    self.clear_search()
                else:
                    self.redraw_graph()
            return

        if tool == "set_start" and clicked is not None:
            self.graph["start"] = clicked
            self.clear_search()
            return

        if tool == "set_goal" and clicked is not None:
            self.graph["goal"] = clicked
            self.clear_search()
            return

        if tool == "delete" and clicked is not None:
            del self.graph["nodes"][clicked]
            self.graph["edges"] = [
                e for e in self.graph["edges"] if e["from"] != clicked and e["to"] != clicked
            ]
            if self.graph["start"] == clicked:
                self.graph["start"] = None
            if self.graph["goal"] == clicked:
                self.graph["goal"] = None
            self.clear_search()

    def on_canvas_drag(self, event):
        if self.tool_var.get() == "move" and self.dragging_node:
            nx = max(NODE_RADIUS, min(event.x, CANVAS_W - NODE_RADIUS))
            ny = max(NODE_RADIUS, min(event.y, CANVAS_H - NODE_RADIUS))
            self.graph["nodes"][self.dragging_node]["x"] = nx
            self.graph["nodes"][self.dragging_node]["y"] = ny
            self.redraw_graph()

    def on_canvas_release(self, _event):
        self.dragging_node = None

    def _stop_auto(self):
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None

    def clear_search(self):
        self._stop_auto()
        self.result = None
        self.step_idx = -1
        for item in self.tree.get_children():
            self.tree.delete(item)
        self.redraw_graph()
        self.status_var.set("Search cleared. Ready.")

    def _prepare_search(self):
        start = self.graph.get("start")
        goal = self.graph.get("goal")
        if not start or not goal or start not in self.graph["nodes"] or goal not in self.graph["nodes"]:
            messagebox.showwarning("Missing Start/Goal", "Please set both Start and Goal nodes first.")
            return False

        self.clear_search()
        algo_name = self.algo_var.get()
        limit = self.limit_var.get()
        self.result = run_algorithm(algo_name, self.graph, start, goal, dls_limit=limit)

        for s in self.result["steps"]:
            self.tree.insert(
                "",
                tk.END,
                iid=str(s["step"]),
                values=(
                    s["step"],
                    s["expanded"],
                    format_num(s["g"]),
                    format_num(s["h"]),
                    format_num(s["f"]),
                    ", ".join(s["added"]) if s["added"] else "-",
                    ", ".join(s["explored"]),
                    ", ".join(s["frontier"]) if s["frontier"] else "[]",
                ),
            )
        return True

    def _show_step(self, index):
        if not self.result or not self.result["steps"]:
            return
        self.step_idx = max(0, min(index, len(self.result["steps"]) - 1))
        step = self.result["steps"][self.step_idx]
        iid = str(step["step"])
        self.tree.selection_set(iid)
        self.tree.see(iid)
        self.redraw_graph()

        if self.step_idx == len(self.result["steps"]) - 1:
            path_text = " -> ".join(self.result["path"]) if self.result["found"] else "No path"
            self.status_var.set(
                f"{self.result['name']} DONE | Path: {path_text} | "
                f"Cost: {format_num(self.result['path_cost'])} | Expanded: {self.result['expanded_nodes']}"
            )
        else:
            self.status_var.set(
                f"{self.result['name']} | Step {step['step']}/{len(self.result['steps'])} | "
                f"Expanded: {step['expanded']} (g={format_num(step['g'])}, h={format_num(step['h'])}, f={format_num(step['f'])})"
            )

    def next_step(self):
        self._stop_auto()
        if self.result is None:
            if not self._prepare_search():
                return
            self._show_step(0)
            return
        if self.step_idx < len(self.result["steps"]) - 1:
            self._show_step(self.step_idx + 1)

    def prev_step(self):
        self._stop_auto()
        if self.result and self.step_idx > 0:
            self._show_step(self.step_idx - 1)

    def run_auto(self):
        self._stop_auto()
        if self.result is None:
            if not self._prepare_search():
                return
        self._auto_tick()

    def _auto_tick(self):
        if not self.result or not self.result["steps"]:
            return
        if self.step_idx < len(self.result["steps"]) - 1:
            self._show_step(self.step_idx + 1)
            self.after_id = self.root.after(max(50, self.delay_var.get()), self._auto_tick)
        else:
            self.after_id = None

    def run_heuristic_check(self):
        report = check_heuristic(self.graph)
        self.violating_nodes = report["violating_nodes"]
        self.violating_edges = report["violating_edges"]
        self.redraw_graph()

        if report["admissible"] and report["consistent"]:
            messagebox.showinfo("Heuristic Check", report["summary"])
        else:
            messagebox.showwarning("Heuristic Violations Found", report["summary"])

    def export_steps(self):
        if self.result is None:
            if not self._prepare_search():
                return

        path = filedialog.asksaveasfilename(
            title="Export Step Table",
            defaultextension=".csv",
            filetypes=[("CSV File", "*.csv"), ("Text File", "*.txt")],
        )
        if not path:
            return
        try:
            saved = export_step_table(self.result, path)
            self.status_var.set(f"Exported step table to: {os.path.basename(saved)}")
        except Exception as err:
            messagebox.showerror("Export Error", str(err))

    def show_compare_window(self):
        start = self.graph.get("start")
        goal = self.graph.get("goal")
        if not start or not goal:
            messagebox.showwarning("Missing Start/Goal", "Please set Start and Goal nodes first.")
            return

        results = run_all_algorithms(self.graph, start, goal, dls_limit=self.limit_var.get())
        heuristic_report = check_heuristic(self.graph)
        text = format_comparison_table(results) + "\n\n" + heuristic_report["summary"]

        win = tk.Toplevel(self.root)
        win.title("Comparison Table & Heuristic Report")
        win.geometry("920x400")
        txt = tk.Text(win, font=("Consolas", 9), wrap=tk.NONE, padx=10, pady=10)
        txt.insert("1.0", text)
        txt.config(state=tk.DISABLED)
        txt.pack(fill=tk.BOTH, expand=True)

    def new_graph(self):
        self.graph = create_empty_graph()
        self.violating_nodes.clear()
        self.violating_edges.clear()
        self.clear_search()
        self.status_var.set("Empty graph created. Switch to 'Add Node' to draw.")

    def load_graph(self):
        path = filedialog.askopenfilename(
            title="Open Graph JSON",
            filetypes=[("JSON Files", "*.json"), ("All Files", "*.*")],
        )
        if not path:
            return
        try:
            self.graph = load_graph_from_file(path)
            self.violating_nodes.clear()
            self.violating_edges.clear()
            self.clear_search()
            self.status_var.set(f"Loaded graph: {os.path.basename(path)}")
        except Exception as err:
            messagebox.showerror("Load Error", str(err))

    def save_graph(self):
        path = filedialog.asksaveasfilename(
            title="Save Graph JSON",
            defaultextension=".json",
            filetypes=[("JSON Files", "*.json"), ("All Files", "*.*")],
        )
        if not path:
            return
        try:
            save_graph_to_file(self.graph, path)
            self.status_var.set(f"Saved graph: {os.path.basename(path)}")
        except Exception as err:
            messagebox.showerror("Save Error", str(err))

def launch_gui():
    root = tk.Tk()
    SearchTracerGUI(root)
    root.mainloop()
