import math
import os
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, ttk

from algorithms import alphabeta_trace, minimax_trace
from comparison import run_benchmark
from tree_model import (
    compute_exact_values,
    compute_tree_layout,
    count_leaves,
    generate_random_tree,
    get_all_nodes,
    load_tree_from_file,
    reorder_tree,
)

def _fmt(v):
    if v is None:
        return "-"
    if v == -math.inf:
        return "-∞"
    if v == math.inf:
        return "+∞"
    return str(v)

class MinimaxGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Project 02: Minimax & Alpha-Beta Tree Tracer")
        self.root.geometry("1120x700")

        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.trees_dir = os.path.join(self.base_dir, "trees")
        default_tree = os.path.join(self.trees_dir, "sample_lecture_classic.json")
        if os.path.isfile(default_tree):
            self.raw_tree = load_tree_from_file(default_tree)
        else:
            self.raw_tree = generate_random_tree(depth=3, branching=2, seed=42)

        self.active_tree = self.raw_tree
        self.positions = {}
        self.trace_result = None
        self.step_index = -1
        self.is_playing = False
        self.quiz_mode = False
        self.quiz_answers = {}
        self.exact_values = {}

        self._build_ui()
        self._load_and_run()

    def _build_ui(self):

        top = tk.Frame(self.root, padx=8, pady=6, bg="#f0f2f5")
        top.pack(fill=tk.X)

        tk.Button(top, text="Load JSON", command=self._open_json).pack(side=tk.LEFT, padx=3)
        tk.Button(top, text="Random Tree", command=self._new_random_tree).pack(side=tk.LEFT, padx=3)

        tk.Label(top, text="Algo:", bg="#f0f2f5").pack(side=tk.LEFT, padx=(10, 2))
        self.algo_var = tk.StringVar(value="Alpha-Beta")
        algo_cb = ttk.Combobox(top, textvariable=self.algo_var, values=["Alpha-Beta", "Minimax"], width=11, state="readonly")
        algo_cb.pack(side=tk.LEFT, padx=2)
        algo_cb.bind("<<ComboboxSelected>>", lambda _e: self._load_and_run())

        tk.Label(top, text="Ordering:", bg="#f0f2f5").pack(side=tk.LEFT, padx=(10, 2))
        self.order_var = tk.StringVar(value="original")
        ord_cb = ttk.Combobox(top, textvariable=self.order_var, values=["original", "best", "worst"], width=9, state="readonly")
        ord_cb.pack(side=tk.LEFT, padx=2)
        ord_cb.bind("<<ComboboxSelected>>", lambda _e: self._load_and_run())

        tk.Button(top, text="|< Reset", command=self._reset_trace).pack(side=tk.LEFT, padx=(12, 2))
        tk.Button(top, text="< Prev", command=self._prev_step).pack(side=tk.LEFT, padx=2)
        tk.Button(top, text="Next >", command=self._next_step).pack(side=tk.LEFT, padx=2)
        self.play_btn = tk.Button(top, text="Auto Play", command=self._toggle_play)
        self.play_btn.pack(side=tk.LEFT, padx=2)
        tk.Button(top, text="Show Final", command=self._show_final).pack(side=tk.LEFT, padx=2)

        self.quiz_btn = tk.Button(top, text="Quiz Mode: OFF", command=self._toggle_quiz, bg="#fff3cd")
        self.quiz_btn.pack(side=tk.RIGHT, padx=4)
        tk.Button(top, text="Grade Quiz", command=self._grade_quiz).pack(side=tk.RIGHT, padx=2)
        tk.Button(top, text="Benchmark Chart", command=self._open_benchmark).pack(side=tk.RIGHT, padx=4)

        self.canvas = tk.Canvas(self.root, bg="white", height=480)
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=8, pady=4)
        self.canvas.bind("<Button-1>", self._on_canvas_click)
        self.canvas.bind("<Configure>", lambda _e: self._redraw())

        bottom = tk.Frame(self.root, padx=8, pady=6, bg="#f8f9fa")
        bottom.pack(fill=tk.X)

        self.status_var = tk.StringVar(value="Ready.")
        tk.Label(bottom, textvariable=self.status_var, font=("Consolas", 10), bg="#f8f9fa", anchor="w").pack(fill=tk.X)

        self.stats_var = tk.StringVar(value="")
        tk.Label(bottom, textvariable=self.stats_var, font=("Consolas", 10, "bold"), fg="#1a5276", bg="#f8f9fa", anchor="w").pack(fill=tk.X)

        legend = tk.Frame(bottom, bg="#f8f9fa")
        legend.pack(fill=tk.X, pady=(4, 0))
        for color, text in [
            ("#3498db", "MAX Node"),
            ("#e67e22", "MIN Node"),
            ("#2ecc71", "Evaluated / Value Set"),
            ("#f1c40f", "Active Step"),
            ("#e74c3c", "Pruned Branch (X)"),
        ]:
            tk.Label(legend, text="  ", bg=color).pack(side=tk.LEFT, padx=(8, 2))
            tk.Label(legend, text=text, bg="#f8f9fa", font=("Arial", 9)).pack(side=tk.LEFT)

    def _open_json(self):
        path = filedialog.askopenfilename(
            initialdir=self.trees_dir if os.path.isdir(self.trees_dir) else self.base_dir,
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
        )
        if not path:
            return
        try:
            self.raw_tree = load_tree_from_file(path)
            self._load_and_run()
        except Exception as exc:
            messagebox.showerror("Error loading tree", str(exc))

    def _new_random_tree(self):
        depth = simpledialog.askinteger("Random Tree", "Enter depth (2-4):", initialvalue=3, minvalue=2, maxvalue=4)
        if depth is None:
            return
        branching = simpledialog.askinteger("Random Tree", "Enter branching factor (2-3):", initialvalue=2, minvalue=2, maxvalue=3)
        if branching is None:
            return
        self.raw_tree = generate_random_tree(depth=depth, branching=branching)
        self._load_and_run()

    def _load_and_run(self):
        self.is_playing = False
        self.play_btn.config(text="Auto Play")
        self.active_tree = reorder_tree(self.raw_tree, self.order_var.get())
        self.exact_values = compute_exact_values(self.active_tree["root"])
        self.quiz_answers = {}
        if self.algo_var.get() == "Minimax":
            self.trace_result = minimax_trace(self.active_tree["root"])
        else:
            self.trace_result = alphabeta_trace(self.active_tree["root"])
        self.step_index = -1
        self._update_info()
        self._redraw()

    def _reset_trace(self):
        self.is_playing = False
        self.play_btn.config(text="Auto Play")
        self.step_index = -1
        self._update_info()
        self._redraw()

    def _next_step(self):
        if self.trace_result and self.step_index < len(self.trace_result["steps"]) - 1:
            self.step_index += 1
            self._update_info()
            self._redraw()
        else:
            self.is_playing = False
            self.play_btn.config(text="Auto Play")

    def _prev_step(self):
        if self.step_index >= 0:
            self.step_index -= 1
            self._update_info()
            self._redraw()

    def _show_final(self):
        self.is_playing = False
        self.play_btn.config(text="Auto Play")
        if self.trace_result:
            self.step_index = len(self.trace_result["steps"]) - 1
            self._update_info()
            self._redraw()

    def _toggle_play(self):
        self.is_playing = not self.is_playing
        self.play_btn.config(text="Pause" if self.is_playing else "Auto Play")
        if self.is_playing:
            self._auto_tick()

    def _auto_tick(self):
        if not self.is_playing:
            return
        if self.step_index < len(self.trace_result["steps"]) - 1:
            self._next_step()
            self.root.after(550, self._auto_tick)
        else:
            self.is_playing = False
            self.play_btn.config(text="Auto Play")

    def _toggle_quiz(self):
        self.quiz_mode = not self.quiz_mode
        self.quiz_btn.config(
            text="Quiz Mode: ON" if self.quiz_mode else "Quiz Mode: OFF",
            bg="#d4edda" if self.quiz_mode else "#fff3cd",
        )
        if self.quiz_mode:
            self.step_index = -1
            self.status_var.set("QUIZ MODE: Click any internal (MAX/MIN) node to enter its Minimax value, then click 'Grade Quiz'.")
        self._redraw()

    def _grade_quiz(self):
        if not self.quiz_mode:
            messagebox.showinfo("Quiz Mode", "Turn ON Quiz Mode first, then click nodes to answer.")
            return
        internal_nodes = [n for n in get_all_nodes(self.active_tree["root"]) if n["type"] != "LEAF"]
        correct = 0
        wrong_details = []
        for n in internal_nodes:
            nid = n["id"]
            expected = self.exact_values[nid]
            user_ans = self.quiz_answers.get(nid)
            if user_ans == expected:
                correct += 1
            else:
                wrong_details.append(f"  {nid}: your={user_ans}, correct={expected}")
        msg = f"Score: {correct} / {len(internal_nodes)}"
        if wrong_details:
            msg += "\n\nCorrections:\n" + "\n".join(wrong_details)
        else:
            msg += "\n\nPerfect! Every node value is correct."
        messagebox.showinfo("Quiz Grade", msg)

    def _open_benchmark(self):
        run_benchmark(depths=(2, 3, 4, 5), branching=2, show_plot=True)

    def _on_canvas_click(self, event):
        if not self.quiz_mode:
            return
        for node in get_all_nodes(self.active_tree["root"]):
            if node["type"] == "LEAF":
                continue
            x, y = self.positions.get(node["id"], (0, 0))
            if (event.x - x) ** 2 + (event.y - y) ** 2 <= 28 ** 2:
                val = simpledialog.askinteger(
                    "Quiz Answer",
                    f"Enter Minimax value for {node['type']} node '{node['id']}':",
                    initialvalue=self.quiz_answers.get(node["id"], 0),
                )
                if val is not None:
                    self.quiz_answers[node["id"]] = val
                    self._redraw()
                break

    def _collect_state_up_to_step(self):
        node_vals = {}
        node_bounds = {}
        pruned_edges = set()
        pruned_nodes = set()
        active_node = None

        if self.trace_result and self.step_index >= 0:
            for s in self.trace_result["steps"][: self.step_index + 1]:
                nid = s["node"]
                active_node = nid
                if s["value"] is not None:
                    node_vals[nid] = s["value"]
                if s["alpha"] is not None or s["beta"] is not None:
                    node_bounds[nid] = (s["alpha"], s["beta"])
                for e in s["pruned_edges"]:
                    pruned_edges.add(tuple(e))
                for pn in s["pruned_nodes"]:
                    pruned_nodes.add(pn)

        return node_vals, node_bounds, pruned_edges, pruned_nodes, active_node

    def _update_info(self):
        if not self.trace_result:
            return
        total_steps = len(self.trace_result["steps"])
        total_leaves = count_leaves(self.active_tree["root"])
        if self.step_index < 0:
            self.status_var.set(
                f"Tree: {self.active_tree.get('name', 'Game Tree')} | Ordering: {self.order_var.get()} | "
                f"Press 'Next >' or 'Auto Play' ({total_steps} steps)."
            )
        else:
            step = self.trace_result["steps"][self.step_index]
            self.status_var.set(f"Step {self.step_index + 1}/{total_steps}: {step['message']}")
        self.stats_var.set(
            f"Algo: {self.trace_result['algorithm']}  |  Root Value: {self.trace_result['value']}  |  "
            f"Evaluated Leaves: {self.trace_result['evaluated_leaves']}/{total_leaves}  |  "
            f"Time: {self.trace_result['time_ms']:.3f} ms"
        )

    def _redraw(self):
        self.canvas.delete("all")
        w = max(self.canvas.winfo_width(), 700)
        h = max(self.canvas.winfo_height(), 420)
        self.positions = compute_tree_layout(self.active_tree["root"], width=w, height=h, x_pad=48, y_pad=52)

        node_vals, node_bounds, pruned_edges, pruned_nodes, active_node = self._collect_state_up_to_step()

        def draw_edges(node):
            nid = node["id"]
            x1, y1 = self.positions[nid]
            for child in node.get("children", []):
                cid = child["id"]
                x2, y2 = self.positions[cid]
                if (nid, cid) in pruned_edges:
                    self.canvas.create_line(x1, y1, x2, y2, fill="#e74c3c", width=2, dash=(6, 4))
                    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
                    self.canvas.create_text(mx, my, text="X", fill="#e74c3c", font=("Arial", 12, "bold"))
                else:
                    self.canvas.create_line(x1, y1, x2, y2, fill="#5d6d7e", width=2)
                draw_edges(child)

        draw_edges(self.active_tree["root"])

        for node in get_all_nodes(self.active_tree["root"]):
            nid = node["id"]
            ntype = node["type"]
            x, y = self.positions[nid]
            r = 22 if ntype != "LEAF" else 18

            if nid in pruned_nodes:
                fill = "#fadbd8"
                outline = "#e74c3c"
            elif nid == active_node and not self.quiz_mode:
                fill = "#f1c40f"
                outline = "#b7950b"
            elif nid in node_vals and not self.quiz_mode:
                fill = "#d4efdf"
                outline = "#1e8449"
            elif ntype == "MAX":
                fill = "#d6eaf8"
                outline = "#2e86c1"
            elif ntype == "MIN":
                fill = "#fdebd0"
                outline = "#d35400"
            else:
                fill = "#f4f6f7"
                outline = "#5d6d7e"

            if ntype == "MAX":

                self.canvas.create_oval(x - r, y - r, x + r, y + r, fill=fill, outline=outline, width=2.5)
            elif ntype == "MIN":
                self.canvas.create_rectangle(x - r, y - r, x + r, y + r, fill=fill, outline=outline, width=2.5)
            else:
                self.canvas.create_oval(x - r, y - r, x + r, y + r, fill=fill, outline=outline, width=2)

            if ntype == "LEAF":
                label = str(node["value"])
                self.canvas.create_text(x, y, text=label, font=("Arial", 10, "bold"))
                self.canvas.create_text(x, y + r + 11, text=nid, font=("Arial", 8), fill="#566573")
            else:
                if self.quiz_mode:
                    ans = self.quiz_answers.get(nid, "?")
                    self.canvas.create_text(x, y - 4, text=f"{nid}", font=("Arial", 8, "bold"))
                    self.canvas.create_text(x, y + 8, text=f"={ans}", font=("Arial", 9, "bold"), fill="#1a5276")
                else:
                    val_str = str(node_vals[nid]) if nid in node_vals else "?"
                    self.canvas.create_text(x, y - 5, text=nid, font=("Arial", 8, "bold"))
                    self.canvas.create_text(x, y + 7, text=val_str, font=("Arial", 9, "bold"), fill="#1a5276")

                if not self.quiz_mode and nid in node_bounds:
                    a, b = node_bounds[nid]
                    self.canvas.create_text(
                        x, y - r - 10, text=f"α={_fmt(a)} β={_fmt(b)}", font=("Consolas", 8), fill="#6c3483"
                    )

def launch_gui():
    root = tk.Tk()
    MinimaxGUI(root)
    root.mainloop()
