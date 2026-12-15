import math
import tkinter as tk
from tkinter import messagebox, ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from optimizer import (
    FUNCTIONS,
    compare_100_runs,
    first_choice_hc,
    genetic_algorithm,
    make_custom_fn,
    random_restart_hc,
    save_convergence_chart,
    steepest_ascent_hc,
    stochastic_hc,
)

class HillClimbingGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Hill Climbing Function Optimizer (Project 04 - Team of 6)")
        self.root.geometry("950x650")

        self.after_id = None
        self._build_ui()
        self.plot_base_function()

    def _build_ui(self):
        top = tk.Frame(self.root, padx=10, pady=6)
        top.pack(fill=tk.X)

        r1 = tk.Frame(top)
        r1.pack(fill=tk.X, pady=2)
        tk.Label(r1, text="Function:").pack(side=tk.LEFT)
        self.func_var = tk.StringVar(value=list(FUNCTIONS.keys())[1])
        ttk.Combobox(r1, textvariable=self.func_var, values=list(FUNCTIONS.keys()), state="readonly", width=34).pack(side=tk.LEFT, padx=5)

        tk.Label(r1, text="Algorithm:").pack(side=tk.LEFT, padx=(8, 2))
        self.algo_var = tk.StringVar(value="Random-Restart HC")
        ttk.Combobox(
            r1,
            textvariable=self.algo_var,
            values=["Steepest-Ascent", "Stochastic HC", "First-Choice HC", "Random-Restart HC", "Genetic Algorithm"],
            state="readonly",
            width=20,
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(r1, text="Run Animated", command=self.run_animated, bg="#2ECC71", fg="white").pack(side=tk.LEFT, padx=4)
        tk.Button(r1, text="100-Run Comparison", command=self.show_comparison, bg="#6C5CE7", fg="white").pack(side=tk.LEFT, padx=4)
        tk.Button(r1, text="Convergence Chart", command=lambda: save_convergence_chart(self.func_var.get(), True), bg="#E17055", fg="white").pack(side=tk.LEFT, padx=4)

        r2 = tk.Frame(top)
        r2.pack(fill=tk.X, pady=3)
        self.use_custom = tk.BooleanVar(value=False)
        tk.Checkbutton(r2, text="Use Custom 1D f(x):", variable=self.use_custom).pack(side=tk.LEFT)
        self.custom_entry = tk.Entry(r2, width=32, font=("Consolas", 10))
        self.custom_entry.insert(0, "x * sin(x) + cos(2*x)")
        self.custom_entry.pack(side=tk.LEFT, padx=5)

        tk.Label(r2, text="GA Mut:").pack(side=tk.LEFT, padx=(8, 2))
        self.mut_var = tk.DoubleVar(value=0.05)
        tk.Entry(r2, textvariable=self.mut_var, width=5).pack(side=tk.LEFT)

        tk.Label(r2, text="GA Cross:").pack(side=tk.LEFT, padx=(8, 2))
        self.cross_var = tk.DoubleVar(value=0.8)
        tk.Entry(r2, textvariable=self.cross_var, width=5).pack(side=tk.LEFT)

        self.fig = Figure(figsize=(8.8, 4.6), dpi=100)
        self.ax = self.fig.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.root)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        self.status_var = tk.StringVar(value="Ready.")
        tk.Label(self.root, textvariable=self.status_var, bg="#2D3436", fg="white", anchor="w", padx=10, pady=5).pack(fill=tk.X, side=tk.BOTTOM)

    def _get_spec(self):
        if self.use_custom.get():
            return {"dim": 1, "bounds": (-10.0, 10.0), "fn": make_custom_fn(self.custom_entry.get(), 1)}
        return FUNCTIONS[self.func_var.get()]

    def plot_base_function(self):
        spec = self._get_spec()
        fn, dim, (lo, hi) = spec["fn"], spec["dim"], spec["bounds"]
        self.ax.clear()
        if dim == 1:
            xs = [lo + (hi - lo) * i / 250 for i in range(251)]
            ys = [fn(x) for x in xs]
            self.ax.plot(xs, ys, color="#0984E3", linewidth=2, label="f(x)")
            self.ax.set_xlabel("x")
            self.ax.set_ylabel("f(x)")
        else:
            n = 45
            xs = [lo + (hi - lo) * i / n for i in range(n + 1)]
            ys = [lo + (hi - lo) * j / n for j in range(n + 1)]
            zs = [[fn(x, y) for x in xs] for y in ys]
            self.ax.contourf(xs, ys, zs, levels=20, cmap="viridis")
            self.ax.set_xlabel("x")
            self.ax.set_ylabel("y")
        self.ax.grid(True, alpha=0.3)
        self.canvas.draw()

    def run_animated(self):
        if self.after_id:
            self.root.after_cancel(self.after_id)
            self.after_id = None

        spec = self._get_spec()
        fn, dim, bounds = spec["fn"], spec["dim"], spec["bounds"]
        algo = self.algo_var.get()

        if algo == "Steepest-Ascent":
            res = steepest_ascent_hc(fn, dim, bounds)
        elif algo == "Stochastic HC":
            res = stochastic_hc(fn, dim, bounds)
        elif algo == "First-Choice HC":
            res = first_choice_hc(fn, dim, bounds)
        elif algo == "Random-Restart HC":
            res = random_restart_hc(fn, dim, bounds)
        else:
            res = genetic_algorithm(fn, dim, bounds, mutation_rate=self.mut_var.get(), crossover_rate=self.cross_var.get())

        path = res["path"]
        self.plot_base_function()

        def draw_step(idx):
            if idx >= len(path):
                pt_str = ", ".join(f"{v:.3f}" for v in res["best_point"])
                self.status_var.set(f"{algo} Done | Best=({pt_str}) | Value={res['best_value']:.4f} | Steps={res['steps']}")
                return
            pt = path[idx]
            if dim == 1:
                self.ax.scatter([pt[0]], [fn(pt[0])], color="red", s=45, zorder=5)
            else:
                self.ax.scatter([pt[0]], [pt[1]], color="red", s=45, zorder=5)
            self.canvas.draw()
            self.after_id = self.root.after(40, lambda: draw_step(idx + 1))

        draw_step(0)

    def show_comparison(self):
        if self.use_custom.get():
            messagebox.showinfo("Note", "100-Run comparison uses built-in functions with known global max.")
            return
        rows = compare_100_runs(self.func_var.get(), runs=100)
        lines = [f"100-Run Comparison on: {self.func_var.get()}", "-" * 65]
        lines.append(f"{'Algorithm':<22} {'Global Max %':>13} {'Avg Steps':>12} {'Best Found':>12}")
        for r in rows:
            lines.append(f"{r['name']:<22} {r['success_rate']:>12.1f}% {r['avg_steps']:>12.1f} {r['best_val']:>12.4f}")
        messagebox.showinfo("100-Run Comparison", "\n".join(lines))

def launch_gui():
    root = tk.Tk()
    HillClimbingGUI(root)
    root.mainloop()
