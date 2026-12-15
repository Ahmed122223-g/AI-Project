import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from algorithms import ALGORITHMS, run_algorithm, run_all_algorithms
from comparison import (
    format_comparison_table,
    format_heuristic_analysis,
    run_benchmark_10_mazes,
)
from maze import (
    find_start_and_goal,
    generate_random_maze,
    load_maze_from_file,
    save_maze_to_file,
)

COLORS = {
    ".": "#FFFFFF",
    "#": "#2C3E50",
    "M": "#C8A97E",
    "W": "#74B9FF",
    "S": "#2ECC71",
    "E": "#E74C3C",
    "explored": "#FFEAA7",
    "path": "#6C5CE7",
}

GRID_LINE_COLOR = "#DFE6E9"
DEFAULT_CANVAS_SIZE = 540

class MazeGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Maze Pathfinding Visualizer - AI Project #14 (Team of 6)")
        self.root.configure(bg="#F5F6FA")
        self.root.resizable(True, True)

        base_dir = os.path.dirname(os.path.abspath(__file__))
        starter_path = os.path.join(base_dir, "mazes", "sample_weights.txt")
        if os.path.isfile(starter_path):
            self.grid = load_maze_from_file(starter_path)
        else:
            self.grid = generate_random_maze(rows=15, cols=15, seed=42)

        self.after_id = None
        self.current_result = None
        self.explored_shown = set()
        self.path_shown = set()
        self.step_index = 0
        self.cell_rects = []
        self.cell_size = 30

        self._build_controls()
        self._build_canvas_and_legend()
        self._build_status_bar()
        self.draw_maze()

    def _build_controls(self):
        top = tk.Frame(self.root, bg="#F5F6FA", padx=10, pady=8)
        top.pack(fill=tk.X)

        row1 = tk.Frame(top, bg="#F5F6FA")
        row1.pack(fill=tk.X, pady=3)

        tk.Label(row1, text="Algorithm:", bg="#F5F6FA", font=("Arial", 10, "bold")).pack(side=tk.LEFT)
        self.algo_var = tk.StringVar(value="A*")
        algo_menu = ttk.Combobox(
            row1,
            textvariable=self.algo_var,
            values=list(ALGORITHMS.keys()),
            state="readonly",
            width=24,
        )
        algo_menu.pack(side=tk.LEFT, padx=(5, 12))

        tk.Label(row1, text="Speed (ms):", bg="#F5F6FA", font=("Arial", 10)).pack(side=tk.LEFT)
        self.speed_var = tk.IntVar(value=25)
        speed_scale = tk.Scale(
            row1,
            from_=1,
            to=200,
            orient=tk.HORIZONTAL,
            variable=self.speed_var,
            length=110,
            bg="#F5F6FA",
            highlightthickness=0,
        )
        speed_scale.pack(side=tk.LEFT, padx=(4, 12))

        tk.Button(row1, text="Run", command=self.run_animated, bg="#2ECC71", fg="white", width=8).pack(side=tk.LEFT, padx=3)
        tk.Button(row1, text="Next Step", command=self.next_step, bg="#0984E3", fg="white", width=9).pack(side=tk.LEFT, padx=3)
        tk.Button(row1, text="Clear Search", command=self.clear_search, width=11).pack(side=tk.LEFT, padx=3)

        row2 = tk.Frame(top, bg="#F5F6FA")
        row2.pack(fill=tk.X, pady=3)

        tk.Label(row2, text="Mouse Tool:", bg="#F5F6FA", font=("Arial", 10, "bold")).pack(side=tk.LEFT)
        self.tool_var = tk.StringVar(value="#")
        tools = [
            ("Wall (#)", "#"),
            ("Erase (.)", "."),
            ("Mud (M, cost 3)", "M"),
            ("Water (W, cost 5)", "W"),
            ("Move Start (S)", "S"),
            ("Move End (E)", "E"),
        ]
        for label, value in tools:
            tk.Radiobutton(
                row2,
                text=label,
                variable=self.tool_var,
                value=value,
                bg="#F5F6FA",
                font=("Arial", 9),
            ).pack(side=tk.LEFT, padx=4)

        row3 = tk.Frame(top, bg="#F5F6FA")
        row3.pack(fill=tk.X, pady=3)

        tk.Label(row3, text="Size:", bg="#F5F6FA", font=("Arial", 10)).pack(side=tk.LEFT)
        self.size_var = tk.IntVar(value=15)
        size_spin = tk.Spinbox(row3, from_=5, to=30, textvariable=self.size_var, width=4)
        size_spin.pack(side=tk.LEFT, padx=(4, 8))

        tk.Button(row3, text="Random Maze", command=self.new_random_maze).pack(side=tk.LEFT, padx=3)
        tk.Button(row3, text="Load File", command=self.load_file).pack(side=tk.LEFT, padx=3)
        tk.Button(row3, text="Save File", command=self.save_file).pack(side=tk.LEFT, padx=3)
        tk.Button(row3, text="Compare All (Table)", command=self.show_comparison_window, bg="#6C5CE7", fg="white").pack(side=tk.LEFT, padx=6)
        tk.Button(row3, text="Benchmark 10 Mazes (Chart)", command=self.run_benchmark_chart, bg="#E17055", fg="white").pack(side=tk.LEFT, padx=3)

    def _build_canvas_and_legend(self):
        middle = tk.Frame(self.root, bg="#F5F6FA", padx=10, pady=5)
        middle.pack()

        self.canvas = tk.Canvas(
            middle,
            width=DEFAULT_CANVAS_SIZE,
            height=DEFAULT_CANVAS_SIZE,
            bg="white",
            highlightthickness=1,
            highlightbackground="#B2BEC3",
        )
        self.canvas.pack()

        self.canvas.bind("<Button-1>", self.on_mouse_action)
        self.canvas.bind("<B1-Motion>", self.on_mouse_action)

        legend = tk.Frame(middle, bg="#F5F6FA", pady=6)
        legend.pack()
        legend_items = [
            ("Start (S)", COLORS["S"]),
            ("End (E)", COLORS["E"]),
            ("Wall (#)", COLORS["#"]),
            ("Empty (1)", COLORS["."]),
            ("Mud (3)", COLORS["M"]),
            ("Water (5)", COLORS["W"]),
            ("Explored", COLORS["explored"]),
            ("Path", COLORS["path"]),
        ]
        for label, color in legend_items:
            box = tk.Label(legend, bg=color, width=2, height=1, relief="solid", borderwidth=1)
            box.pack(side=tk.LEFT, padx=(8, 2))
            tk.Label(legend, text=label, bg="#F5F6FA", font=("Arial", 9)).pack(side=tk.LEFT)

    def _build_status_bar(self):
        self.status_var = tk.StringVar(
            value="Ready. Draw walls with the mouse, choose an algorithm, and press Run or Next Step."
        )
        bar = tk.Label(
            self.root,
            textvariable=self.status_var,
            bg="#2D3436",
            fg="white",
            font=("Consolas", 10),
            anchor="w",
            padx=10,
            pady=6,
        )
        bar.pack(fill=tk.X, side=tk.BOTTOM)

    def draw_maze(self):
        self.canvas.delete("all")
        rows = len(self.grid)
        cols = len(self.grid[0])

        self.cell_size = max(12, min(DEFAULT_CANVAS_SIZE // max(rows, cols), 48))
        canvas_w = cols * self.cell_size
        canvas_h = rows * self.cell_size
        self.canvas.config(width=canvas_w, height=canvas_h)

        self.cell_rects = []
        for r in range(rows):
            rect_row = []
            for c in range(cols):
                x1 = c * self.cell_size
                y1 = r * self.cell_size
                x2 = x1 + self.cell_size
                y2 = y1 + self.cell_size
                color = self._get_display_color(r, c)
                rect_id = self.canvas.create_rectangle(
                    x1, y1, x2, y2, fill=color, outline=GRID_LINE_COLOR
                )
                rect_row.append(rect_id)
            self.cell_rects.append(rect_row)

    def _get_display_color(self, r, c):
        cell = self.grid[r][c]
        if cell in ("S", "E"):
            return COLORS[cell]
        if (r, c) in self.path_shown:
            return COLORS["path"]
        if (r, c) in self.explored_shown:
            return COLORS["explored"]
        return COLORS.get(cell, COLORS["."])

    def _update_cell(self, r, c):
        if 0 <= r < len(self.cell_rects) and 0 <= c < len(self.cell_rects[0]):
            color = self._get_display_color(r, c)
            self.canvas.itemconfig(self.cell_rects[r][c], fill=color)

    def on_mouse_action(self, event):
        c = event.x // self.cell_size
        r = event.y // self.cell_size
        rows = len(self.grid)
        cols = len(self.grid[0])

        if not (0 <= r < rows and 0 <= c < cols):
            return

        self.clear_search()

        tool = self.tool_var.get()
        current_cell = self.grid[r][c]

        if tool in ("S", "E"):
            other = "E" if tool == "S" else "S"
            if current_cell == other:
                return
            old_start, old_goal = find_start_and_goal(self.grid)
            old_pos = old_start if tool == "S" else old_goal
            if old_pos is not None:
                self.grid[old_pos[0]][old_pos[1]] = "."
                self._update_cell(old_pos[0], old_pos[1])
            self.grid[r][c] = tool
            self._update_cell(r, c)
        else:
            if current_cell in ("S", "E"):
                return
            if current_cell != tool:
                self.grid[r][c] = tool
                self._update_cell(r, c)

    def _stop_animation(self):
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None

    def clear_search(self):
        self._stop_animation()
        self.current_result = None
        self.explored_shown.clear()
        self.path_shown.clear()
        self.step_index = 0
        self.draw_maze()
        self.status_var.set("Search cleared. Ready.")

    def _prepare_search(self):
        start, goal = find_start_and_goal(self.grid)
        if start is None or goal is None:
            messagebox.showwarning("Missing Start/End", "Maze must have both 'S' and 'E'.")
            return False

        self.clear_search()
        algo_name = self.algo_var.get()
        self.current_result = run_algorithm(algo_name, self.grid, start, goal)
        self.step_index = 0
        return True

    def run_animated(self):
        if not self._prepare_search():
            return
        self._animate_tick()

    def _animate_tick(self):
        if self.current_result is None:
            return

        done = self._advance_one_step()
        if not done:
            delay = max(1, self.speed_var.get())
            self.after_id = self.root.after(delay, self._animate_tick)
        else:
            self.after_id = None

    def next_step(self):
        self._stop_animation()
        if self.current_result is None:
            if not self._prepare_search():
                return
        self._advance_one_step()

    def _advance_one_step(self):
        explored = self.current_result["explored"]
        path = self.current_result["path"]

        if self.step_index < len(explored):
            r, c = explored[self.step_index]
            self.explored_shown.add((r, c))
            self._update_cell(r, c)
            self.step_index += 1
            self.status_var.set(
                f"{self.current_result['name']} | Step {self.step_index}/{len(explored)} | "
                f"Expanded: {self.current_result['expanded_nodes']}"
            )
            return False

        for r, c in path:
            self.path_shown.add((r, c))
            self._update_cell(r, c)

        r = self.current_result
        status_found = "Found" if r["found"] else "No Path"
        self.status_var.set(
            f"{r['name']} | {status_found} | Length: {r['path_length']} | "
            f"Cost: {r['path_cost']} | Expanded: {r['expanded_nodes']} | "
            f"Time: {r['time_ms']:.3f} ms"
        )
        return True

    def new_random_maze(self):
        size = self.size_var.get()
        size = max(5, min(size, 30))
        self.grid = generate_random_maze(rows=size, cols=size)
        self.clear_search()
        self.status_var.set(f"Generated random {size}x{size} maze.")

    def load_file(self):
        path = filedialog.askopenfilename(
            title="Open Maze File",
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")],
        )
        if not path:
            return
        try:
            self.grid = load_maze_from_file(path)
            self.size_var.set(len(self.grid))
            self.clear_search()
            self.status_var.set(f"Loaded maze: {os.path.basename(path)}")
        except Exception as err:
            messagebox.showerror("Error Loading Maze", str(err))

    def save_file(self):
        path = filedialog.asksaveasfilename(
            title="Save Maze File",
            defaultextension=".txt",
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")],
        )
        if not path:
            return
        try:
            save_maze_to_file(self.grid, path)
            self.status_var.set(f"Saved maze: {os.path.basename(path)}")
        except Exception as err:
            messagebox.showerror("Error Saving Maze", str(err))

    def show_comparison_window(self):
        start, goal = find_start_and_goal(self.grid)
        if start is None or goal is None:
            messagebox.showwarning("Missing Start/End", "Maze must have both 'S' and 'E'.")
            return

        include_ids = (len(self.grid) * len(self.grid[0])) <= 225
        results = run_all_algorithms(self.grid, start, goal, include_ids=include_ids)

        text = format_comparison_table(results) + "\n\n" + format_heuristic_analysis(results)
        if not include_ids:
            text += "\n\n(Note: IDS skipped for grids larger than 15x15 to keep GUI responsive.)"

        win = tk.Toplevel(self.root)
        win.title("Algorithm Comparison & Heuristic Analysis")
        win.geometry("760x460")

        txt = tk.Text(win, font=("Consolas", 10), wrap=tk.NONE, padx=10, pady=10)
        txt.insert("1.0", text)
        txt.config(state=tk.DISABLED)
        txt.pack(fill=tk.BOTH, expand=True)

    def run_benchmark_chart(self):
        self.status_var.set("Running benchmark across 10 mazes... please wait.")
        self.root.update()
        try:
            _, saved_path = run_benchmark_10_mazes(show_plot=True)
            self.status_var.set(f"Benchmark done! Chart saved to {os.path.basename(saved_path)}")
        except ImportError:
            messagebox.showerror(
                "Missing matplotlib",
                "Please install matplotlib first:\n\npip install matplotlib",
            )
            self.status_var.set("Benchmark failed: matplotlib not installed.")
        except Exception as err:
            messagebox.showerror("Benchmark Error", str(err))
            self.status_var.set("Benchmark failed.")

def launch_gui():
    root = tk.Tk()
    MazeGUI(root)
    root.mainloop()
