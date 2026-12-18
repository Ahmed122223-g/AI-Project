import math
import tkinter as tk
from tkinter import ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure

from knn_engine import (
    evaluate_live_2d,
    fit_standardizer,
    knn_predict_detailed,
    run_full_experiments,
    transform_standardizer,
)

BG_APP = "#F1F5F9"
BG_CARD = "#FFFFFF"
BG_NAV = "#0F172A"
BORDER = "#CBD5E1"
TEXT_MAIN = "#1E293B"
TEXT_MUTED = "#64748B"
PRIMARY = "#2563EB"

SPECIES_COLORS = ["#DC2626", "#16A34A", "#2563EB"]

class FlowerClassifierGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("KNN Flower Classifier — Project 12")
        self.root.geometry("1120x720")
        self.root.configure(bg=BG_APP)

        self.iris_data = run_full_experiments("Iris", k_default=5)
        self.wine_data = run_full_experiments("Wine", k_default=5)

        self.points_edited = False
        self._reset_points_data()

        self.star_pos = [4.8, 1.7]
        self.last_trace = None

        self.dragging_star = False
        self.pan_start = None
        self.xlim = (0.0, 8.0)
        self.ylim = (0.0, 3.5)

        self._setup_styles()
        self._build_header()
        self._build_pages()

        self.draw_predict_plot()
        self.update_comparison_page()
        self.update_k_curve_page()

    def _reset_points_data(self):
        self.points_2d = [
            [row[2], row[3]] for row in self.iris_data["X_train"]
        ]
        self.labels_2d = list(self.iris_data["y_train"])

    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TNotebook", background=BG_APP, borderwidth=0)
        style.configure(
            "TNotebook.Tab",
            font=("Segoe UI", 10, "bold"),
            padding=[18, 8],
            background="#E2E8F0",
            foreground=TEXT_MAIN,
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", BG_CARD)],
            foreground=[("selected", PRIMARY)],
        )
        style.configure("Treeview", font=("Segoe UI", 9), rowheight=24)
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))

    def _build_header(self):
        bar = tk.Frame(self.root, bg=BG_NAV, padx=20, pady=12)
        bar.pack(fill=tk.X)

        tk.Label(
            bar,
            text="KNN Flower Classifier",
            bg=BG_NAV,
            fg="white",
            font=("Segoe UI", 16, "bold"),
        ).pack(side=tk.LEFT)

        tk.Label(
            bar,
            text="Project 12  •  Interactive Visual Demo",
            bg=BG_NAV,
            fg="#94A3B8",
            font=("Segoe UI", 10),
        ).pack(side=tk.RIGHT)

    def _build_pages(self):
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=14, pady=10)
        self.notebook.bind("<<NotebookTabChanged>>", self._on_tab_changed)

        self.page_predict = tk.Frame(self.notebook, bg=BG_APP)
        self.page_compare = tk.Frame(self.notebook, bg=BG_APP)
        self.page_curve = tk.Frame(self.notebook, bg=BG_APP)

        self.notebook.add(self.page_predict, text="  Classify a Flower  ")
        self.notebook.add(self.page_compare, text="  Accuracy & Comparison  ")
        self.notebook.add(self.page_curve, text="  Effect of K (Overfitting)  ")

        self._build_predict_page()
        self._build_compare_page()
        self._build_k_curve_page()

    def _build_predict_page(self):

        h_pane = tk.PanedWindow(
            self.page_predict,
            orient=tk.HORIZONTAL,
            bg=BG_APP,
            sashwidth=6,
            sashrelief="flat",
            bd=0,
        )
        h_pane.pack(fill=tk.BOTH, expand=True, padx=4, pady=8)

        left = tk.Frame(
            h_pane,
            bg=BG_CARD,
            highlightbackground=BORDER,
            highlightthickness=1,
            padx=16,
            pady=12,
        )
        h_pane.add(left, minsize=250, width=320)

        tk.Label(
            left,
            text="1. Your Flower (Star)",
            bg=BG_CARD,
            fg=TEXT_MAIN,
            font=("Segoe UI", 11, "bold"),
        ).pack(anchor="w")

        coord_box = tk.Frame(left, bg="#F8FAFC", highlightbackground=BORDER, highlightthickness=1, padx=10, pady=6)
        coord_box.pack(fill=tk.X, pady=(4, 8))
        self.coord_lbl = tk.Label(
            coord_box,
            text=self._format_coords(),
            bg="#F8FAFC",
            fg=TEXT_MAIN,
            font=("Consolas", 9, "bold"),
            justify="left",
        )
        self.coord_lbl.pack(anchor="w")

        tk.Label(
            left,
            text="2. Mouse Action on Plot",
            bg=BG_CARD,
            fg=TEXT_MAIN,
            font=("Segoe UI", 11, "bold"),
        ).pack(anchor="w", pady=(2, 4))

        self.mouse_mode = tk.StringVar(value="move_star")
        modes = [
            ("Move Star (Classify)", "move_star"),
            ("Add New Point", "add_point"),
            ("Delete Point", "delete_point"),
        ]
        for label, val in modes:
            tk.Radiobutton(
                left,
                text=label,
                variable=self.mouse_mode,
                value=val,
                bg=BG_CARD,
                fg=TEXT_MAIN,
                font=("Segoe UI", 9),
            ).pack(anchor="w")

        add_row = tk.Frame(left, bg=BG_CARD)
        add_row.pack(fill=tk.X, pady=(2, 8))
        tk.Label(add_row, text="New Point Group:", bg=BG_CARD, fg=TEXT_MUTED, font=("Segoe UI", 8)).pack(side=tk.LEFT)
        self.add_species_var = tk.StringVar(value="Setosa (Red)")
        ttk.Combobox(
            add_row,
            textvariable=self.add_species_var,
            values=["Setosa (Red)", "Versicolor (Green)", "Virginica (Blue)"],
            state="readonly",
            width=16,
        ).pack(side=tk.RIGHT)

        tk.Button(
            left,
            text="Reset Original Points",
            command=self.reset_points,
            bg="#F1F5F9",
            fg=TEXT_MAIN,
            relief="flat",
            font=("Segoe UI", 8, "bold"),
            pady=4,
            cursor="hand2",
        ).pack(fill=tk.X, pady=(0, 10))

        tk.Label(
            left,
            text="3. KNN Settings",
            bg=BG_CARD,
            fg=TEXT_MAIN,
            font=("Segoe UI", 11, "bold"),
        ).pack(anchor="w", pady=(0, 4))

        set_row = tk.Frame(left, bg=BG_CARD)
        set_row.pack(fill=tk.X, pady=3)
        tk.Label(set_row, text="Neighbors (K):", bg=BG_CARD, fg=TEXT_MAIN, font=("Segoe UI", 9)).pack(side=tk.LEFT)
        self.k_var = tk.IntVar(value=5)
        ttk.Combobox(set_row, textvariable=self.k_var, values=[1, 3, 5, 7, 9, 11, 15], state="readonly", width=6).pack(side=tk.RIGHT)

        dist_row = tk.Frame(left, bg=BG_CARD)
        dist_row.pack(fill=tk.X, pady=3)
        tk.Label(dist_row, text="Distance:", bg=BG_CARD, fg=TEXT_MAIN, font=("Segoe UI", 9)).pack(side=tk.LEFT)
        self.metric_var = tk.StringVar(value="euclidean")
        ttk.Combobox(dist_row, textvariable=self.metric_var, values=["euclidean", "manhattan"], state="readonly", width=11).pack(side=tk.RIGHT)

        self.norm_var = tk.BooleanVar(value=False)
        tk.Checkbutton(
            left,
            text="Normalize Features (Z-score)",
            variable=self.norm_var,
            bg=BG_CARD,
            fg=TEXT_MAIN,
            font=("Segoe UI", 9),
        ).pack(anchor="w", pady=(3, 4))

        act_row = tk.Frame(left, bg=BG_CARD)
        act_row.pack(fill=tk.X, pady=(10, 8))
        tk.Button(
            act_row,
            text="Predict Flower",
            command=self.run_prediction,
            bg=PRIMARY,
            fg="white",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            pady=8,
            cursor="hand2",
        ).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 6))
        tk.Button(
            act_row,
            text="Clear",
            command=self._clear_prediction_only,
            bg="#E2E8F0",
            fg=TEXT_MAIN,
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            padx=12,
            pady=8,
            cursor="hand2",
        ).pack(side=tk.RIGHT)

        self.result_card = tk.Frame(left, bg="#64748B", padx=12, pady=10)
        self.result_card.pack(fill=tk.X, side=tk.BOTTOM)
        self.result_title = tk.Label(
            self.result_card,
            text="Ready to Predict",
            bg="#64748B",
            fg="white",
            font=("Segoe UI", 12, "bold"),
        )
        self.result_title.pack(anchor="w")
        self.result_sub = tk.Label(
            self.result_card,
            text="Click 'Predict Flower' to calculate",
            bg="#64748B",
            fg="white",
            font=("Segoe UI", 9),
        )
        self.result_sub.pack(anchor="w", pady=(2, 0))

        v_pane = tk.PanedWindow(
            h_pane,
            orient=tk.VERTICAL,
            bg=BG_APP,
            sashwidth=6,
            sashrelief="flat",
            bd=0,
        )
        h_pane.add(v_pane, minsize=420)

        plot_card = tk.Frame(v_pane, bg=BG_CARD, highlightbackground=BORDER, highlightthickness=1, padx=8, pady=6)
        v_pane.add(plot_card, minsize=220, height=380)

        plot_bar = tk.Frame(plot_card, bg=BG_CARD)
        plot_bar.pack(fill=tk.X, padx=4, pady=(0, 2))
        self.hover_lbl = tk.Label(
            plot_bar,
            text="Hover any dot to see (X, Y)  •  Right-Drag: Pan  •  Scroll: Zoom",
            bg=BG_CARD,
            fg=TEXT_MUTED,
            font=("Segoe UI", 8, "bold"),
        )
        self.hover_lbl.pack(side=tk.LEFT)
        tk.Button(
            plot_bar,
            text="Reset Zoom",
            command=self.reset_zoom,
            bg="#E2E8F0",
            fg=TEXT_MAIN,
            relief="flat",
            font=("Segoe UI", 8, "bold"),
            padx=8,
            pady=2,
            cursor="hand2",
        ).pack(side=tk.RIGHT)

        self.fig_pred = Figure(figsize=(6.5, 3.5), dpi=100)
        self.ax_pred = self.fig_pred.add_subplot(111)
        self.canvas_pred = FigureCanvasTkAgg(self.fig_pred, master=plot_card)
        self.canvas_pred.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        self.canvas_pred.mpl_connect("scroll_event", self._on_scroll_zoom)
        self.canvas_pred.mpl_connect("button_press_event", self._on_mouse_press)
        self.canvas_pred.mpl_connect("motion_notify_event", self._on_mouse_move)
        self.canvas_pred.mpl_connect("button_release_event", self._on_mouse_release)

        table_card = tk.Frame(v_pane, bg=BG_CARD, highlightbackground=BORDER, highlightthickness=1, padx=10, pady=8)
        v_pane.add(table_card, minsize=120)

        tk.Label(
            table_card,
            text="Exact K Nearest Neighbors (Sorted by Shortest Distance)",
            bg=BG_CARD,
            fg=TEXT_MAIN,
            font=("Segoe UI", 10, "bold"),
        ).pack(anchor="w", pady=(0, 4))

        cols = ("rank", "species", "distance", "coords")
        self.nbr_table = ttk.Treeview(table_card, columns=cols, show="headings", height=6)
        self.nbr_table.heading("rank", text="Rank")
        self.nbr_table.heading("species", text="Flower Species")
        self.nbr_table.heading("distance", text="Distance")
        self.nbr_table.heading("coords", text="Coordinates (Petal L, Petal W)")
        self.nbr_table.column("rank", width=60, anchor="center")
        self.nbr_table.column("species", width=130, anchor="center")
        self.nbr_table.column("distance", width=100, anchor="center")
        self.nbr_table.column("coords", width=230, anchor="center")
        self.nbr_table.pack(fill=tk.BOTH, expand=True)

    def _format_coords(self):
        return (
            f"Petal Length (X): {self.star_pos[0]:.2f} cm\n"
            f"Petal Width  (Y): {self.star_pos[1]:.2f} cm"
        )

    def _on_tab_changed(self, _event):
        tab_idx = self.notebook.index(self.notebook.select())
        if tab_idx == 1:
            self.update_comparison_page()
        elif tab_idx == 2:
            self.update_k_curve_page()

    def _get_active_dataset_result(self, ds_name):
        if ds_name == "Wine":
            return self.wine_data
        if self.points_edited:
            x_test_2d = [[row[2], row[3]] for row in self.iris_data["X_test"]]
            return evaluate_live_2d(
                self.points_2d,
                self.labels_2d,
                x_test_2d,
                self.iris_data["y_test"],
                self.iris_data["target_names"],
                k_default=int(self.k_var.get()),
            )
        return self.iris_data

    def reset_points(self):
        self.points_edited = False
        self._reset_points_data()
        self._clear_prediction_only()
        self.update_comparison_page()
        self.update_k_curve_page()

    def reset_zoom(self):
        self.xlim = (0.0, 8.0)
        self.ylim = (0.0, 3.5)
        self.draw_predict_plot()

    def _on_scroll_zoom(self, event):
        if event.inaxes != self.ax_pred or event.xdata is None or event.ydata is None:
            return
        scale = 0.8 if event.button == "up" else 1.25
        x0, x1 = self.xlim
        y0, y1 = self.ylim
        cx, cy = event.xdata, event.ydata
        self.xlim = (cx - (cx - x0) * scale, cx + (x1 - cx) * scale)
        self.ylim = (cy - (cy - y0) * scale, cy + (y1 - cy) * scale)
        self.draw_predict_plot()

    def _find_nearest_point_idx(self, x, y, max_dist=0.18):
        best_idx, best_d = None, max_dist
        for idx, (px, py) in enumerate(self.points_2d):
            d = math.hypot(x - px, y - py)
            if d < best_d:
                best_d, best_idx = d, idx
        return best_idx

    def _on_mouse_press(self, event):
        if event.inaxes != self.ax_pred or event.xdata is None or event.ydata is None:
            return
        if event.button == 3:
            self.pan_start = (event.xdata, event.ydata)
            return
        if event.button != 1:
            return

        mode = self.mouse_mode.get()
        x, y = round(float(event.xdata), 2), round(float(event.ydata), 2)

        if mode == "move_star":
            self.dragging_star = True
            self.star_pos = [x, y]
            self.coord_lbl.config(text=self._format_coords())
            self._clear_prediction_only()
        elif mode == "add_point":
            sp_map = {"Setosa (Red)": 0, "Versicolor (Green)": 1, "Virginica (Blue)": 2}
            cid = sp_map[self.add_species_var.get()]
            self.points_2d.append([x, y])
            self.labels_2d.append(cid)
            self.points_edited = True
            self._clear_prediction_only()
        elif mode == "delete_point":
            idx = self._find_nearest_point_idx(event.xdata, event.ydata)
            if idx is not None and len(self.points_2d) > 3:
                self.points_2d.pop(idx)
                self.labels_2d.pop(idx)
                self.points_edited = True
                self._clear_prediction_only()

    def _on_mouse_move(self, event):
        if event.inaxes != self.ax_pred or event.xdata is None or event.ydata is None:
            return

        if self.dragging_star:
            self.star_pos = [round(float(event.xdata), 2), round(float(event.ydata), 2)]
            self.coord_lbl.config(text=self._format_coords())
            self._clear_prediction_only()
            return

        if self.pan_start is not None:
            dx = self.pan_start[0] - event.xdata
            dy = self.pan_start[1] - event.ydata
            self.xlim = (self.xlim[0] + dx, self.xlim[1] + dx)
            self.ylim = (self.ylim[0] + dy, self.ylim[1] + dy)
            self.draw_predict_plot()
            return

        idx = self._find_nearest_point_idx(event.xdata, event.ydata, max_dist=0.14)
        if idx is not None:
            px, py = self.points_2d[idx]
            same = [
                self.iris_data["target_names"][self.labels_2d[i]].title()
                for i, (ox, oy) in enumerate(self.points_2d)
                if abs(ox - px) < 1e-6 and abs(oy - py) < 1e-6
            ]
            if len(same) > 1:
                self.hover_lbl.config(
                    text=f"Point ({px:.2f}, {py:.2f}) — {len(same)} overlapping flowers: {', '.join(same)}",
                    fg=PRIMARY,
                )
            else:
                self.hover_lbl.config(
                    text=f"Point ({px:.2f}, {py:.2f}) — {same[0]}",
                    fg=PRIMARY,
                )
        else:
            self.hover_lbl.config(
                text=f"Cursor: ({event.xdata:.2f}, {event.ydata:.2f})  •  Right-Drag: Pan  •  Scroll: Zoom",
                fg=TEXT_MUTED,
            )

    def _on_mouse_release(self, _event):
        self.dragging_star = False
        self.pan_start = None

    def _clear_prediction_only(self):
        self.last_trace = None
        self.result_card.config(bg="#64748B")
        self.result_title.config(bg="#64748B", text="Ready to Predict")
        self.result_sub.config(bg="#64748B", text="Click 'Predict Flower' to calculate")
        for item in self.nbr_table.get_children():
            self.nbr_table.delete(item)
        self.draw_predict_plot()

    def run_prediction(self):
        k = min(int(self.k_var.get()), len(self.points_2d))
        metric = self.metric_var.get()
        use_norm = self.norm_var.get()

        if use_norm:
            means, stds = fit_standardizer(self.points_2d)
            x_tr = transform_standardizer(self.points_2d, means, stds)
            q_vec = transform_standardizer([self.star_pos], means, stds)[0]
        else:
            x_tr = self.points_2d
            q_vec = self.star_pos

        trace = knn_predict_detailed(
            x_tr,
            self.labels_2d,
            q_vec,
            k=k,
            metric=metric,
            target_names=self.iris_data["target_names"],
        )
        self.last_trace = trace

        cls_id = trace["predicted_class"]
        color = SPECIES_COLORS[cls_id]
        self.result_card.config(bg=color)
        self.result_title.config(bg=color, text=f"Predicted: {trace['predicted_name'].upper()}")
        votes_str = ", ".join(f"{name}: {cnt}" for name, cnt in trace["vote_breakdown"].items())
        self.result_sub.config(bg=color, text=f"Confidence: {trace['confidence']:.0f}%  |  Votes: {votes_str}")

        for item in self.nbr_table.get_children():
            self.nbr_table.delete(item)
        for nb in trace["neighbors"]:
            px, py = self.points_2d[nb["train_index"]]
            self.nbr_table.insert(
                "",
                tk.END,
                values=(f"#{nb['rank']}", nb["species"].title(), f"{nb['distance']:.3f}", f"({px:.2f}, {py:.2f})"),
            )

        self.draw_predict_plot()

    def draw_predict_plot(self):
        self.ax_pred.clear()

        for cid, sp in enumerate(self.iris_data["target_names"]):
            xs = [self.points_2d[i][0] for i, lbl in enumerate(self.labels_2d) if lbl == cid]
            ys = [self.points_2d[i][1] for i, lbl in enumerate(self.labels_2d) if lbl == cid]
            self.ax_pred.scatter(xs, ys, color=SPECIES_COLORS[cid], label=sp.title(), alpha=0.82, s=50, edgecolors="white")

        qx, qy = self.star_pos
        if self.last_trace is not None:

            grouped = {}
            for nb in self.last_trace["neighbors"]:
                px, py = self.points_2d[nb["train_index"]]
                grouped.setdefault((px, py), []).append(f"#{nb['rank']}")

            for (px, py), ranks in grouped.items():
                self.ax_pred.plot([qx, px], [qy, py], color="#334155", linestyle="--", linewidth=1.3)
                self.ax_pred.scatter([px], [py], facecolors="none", edgecolors="black", s=140, linewidths=1.8)
                tag = ",".join(ranks) + f" ({px:.1f},{py:.1f})"
                self.ax_pred.annotate(
                    tag,
                    (px, py),
                    textcoords="offset points",
                    xytext=(6, 6),
                    fontsize=7.5,
                    fontweight="bold",
                    bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#CBD5E1", alpha=0.9),
                )

            title = f"Closest K={len(self.last_trace['neighbors'])} Neighbors ({self.metric_var.get().title()})"
        else:
            title = "Click on the plot according to your Mouse Action, then click 'Predict Flower'"

        self.ax_pred.axhline(0, color="#94A3B8", linewidth=1.0, zorder=1)
        self.ax_pred.axvline(0, color="#94A3B8", linewidth=1.0, zorder=1)
        self.ax_pred.scatter([qx], [qy], marker="*", color="#FACC15", edgecolors="black", s=290, zorder=10, label="Your Flower")
        self.ax_pred.set_title(title, fontsize=10)
        self.ax_pred.set_xlabel("Petal Length (cm)")
        self.ax_pred.set_ylabel("Petal Width (cm)")
        self.ax_pred.set_xlim(self.xlim)
        self.ax_pred.set_ylim(self.ylim)
        self.ax_pred.legend(loc="upper left", fontsize=8)
        self.ax_pred.grid(True, linestyle="--", alpha=0.3)
        self.fig_pred.tight_layout()
        self.canvas_pred.draw()

    def _build_compare_page(self):
        top = tk.Frame(self.page_compare, bg=BG_CARD, highlightbackground=BORDER, highlightthickness=1, padx=14, pady=10)
        top.pack(fill=tk.X, padx=4, pady=8)

        tk.Label(top, text="Choose Dataset to Test:", bg=BG_CARD, fg=TEXT_MAIN, font=("Segoe UI", 10, "bold")).pack(side=tk.LEFT)
        self.ds_comp_var = tk.StringVar(value="Iris")
        cb = ttk.Combobox(top, textvariable=self.ds_comp_var, values=["Iris", "Wine"], state="readonly", width=10)
        cb.pack(side=tk.LEFT, padx=8)
        cb.bind("<<ComboboxSelected>>", lambda _e: self.update_comparison_page())

        self.comp_summary_lbl = tk.Label(top, text="", bg=BG_CARD, fg=PRIMARY, font=("Segoe UI", 10, "bold"))
        self.comp_summary_lbl.pack(side=tk.RIGHT)

        pane = tk.PanedWindow(self.page_compare, orient=tk.HORIZONTAL, bg=BG_APP, sashwidth=6, sashrelief="flat", bd=0)
        pane.pack(fill=tk.BOTH, expand=True, padx=4, pady=(0, 8))

        left_card = tk.Frame(pane, bg=BG_CARD, highlightbackground=BORDER, highlightthickness=1, padx=14, pady=12)
        pane.add(left_card, minsize=320, width=420)

        tk.Label(
            left_card,
            text="1. How Accurate Is Our KNN Code?",
            bg=BG_CARD,
            fg=TEXT_MAIN,
            font=("Segoe UI", 11, "bold"),
        ).pack(anchor="w")
        tk.Label(
            left_card,
            text="We hide the answers for 25% of the data and test if KNN guesses them right:",
            bg=BG_CARD,
            fg=TEXT_MUTED,
            font=("Segoe UI", 8),
            wraplength=380,
            justify="left",
        ).pack(anchor="w", pady=(0, 6))

        cols = ("method", "score", "acc")
        self.comp_table = ttk.Treeview(left_card, columns=cols, show="headings", height=6)
        self.comp_table.heading("method", text="Method")
        self.comp_table.heading("score", text="Correct")
        self.comp_table.heading("acc", text="Accuracy")
        self.comp_table.column("method", width=220, anchor="w")
        self.comp_table.column("score", width=75, anchor="center")
        self.comp_table.column("acc", width=80, anchor="center")
        self.comp_table.pack(fill=tk.X)

        tk.Label(
            left_card,
            text="2. Mistakes Breakdown (Per Class)",
            bg=BG_CARD,
            fg=TEXT_MAIN,
            font=("Segoe UI", 11, "bold"),
        ).pack(anchor="w", pady=(14, 2))
        tk.Label(
            left_card,
            text="Shows how many items of each type were guessed right vs wrong:",
            bg=BG_CARD,
            fg=TEXT_MUTED,
            font=("Segoe UI", 8),
        ).pack(anchor="w", pady=(0, 6))

        b_cols = ("cls", "right", "wrong")
        self.breakdown_table = ttk.Treeview(left_card, columns=b_cols, show="headings", height=4)
        self.breakdown_table.heading("cls", text="Actual Type")
        self.breakdown_table.heading("right", text="Guessed Right")
        self.breakdown_table.heading("wrong", text="Mistakes")
        self.breakdown_table.column("cls", width=120, anchor="w")
        self.breakdown_table.column("right", width=110, anchor="center")
        self.breakdown_table.column("wrong", width=145, anchor="center")
        self.breakdown_table.pack(fill=tk.X)

        self.comp_note = tk.Label(
            left_card,
            text="",
            bg="#EFF6FF",
            fg=TEXT_MAIN,
            font=("Segoe UI", 9),
            justify="left",
            wraplength=375,
            padx=10,
            pady=10,
        )
        self.comp_note.pack(fill=tk.X, pady=(14, 0))

        right_card = tk.Frame(pane, bg=BG_CARD, highlightbackground=BORDER, highlightthickness=1, padx=8, pady=8)
        pane.add(right_card, minsize=400)

        self.fig_comp = Figure(figsize=(6.0, 5.0), dpi=100)
        self.canvas_comp = FigureCanvasTkAgg(self.fig_comp, master=right_card)
        toolbar_comp = NavigationToolbar2Tk(self.canvas_comp, right_card)
        toolbar_comp.update()
        self.canvas_comp.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        self.canvas_comp.mpl_connect("scroll_event", self._on_generic_scroll_zoom)

    def _on_generic_scroll_zoom(self, event):
        ax = event.inaxes
        if ax is None or event.xdata is None or event.ydata is None:
            return
        scale = 0.85 if event.button == "up" else 1.18
        x0, x1 = ax.get_xlim()
        y0, y1 = ax.get_ylim()
        cx, cy = event.xdata, event.ydata
        ax.set_xlim(cx - (cx - x0) * scale, cx + (x1 - cx) * scale)
        ax.set_ylim(cy - (cy - y0) * scale, cy + (y1 - cy) * scale)
        event.canvas.draw_idle()

    def update_comparison_page(self):
        ds = self.ds_comp_var.get()
        res = self._get_active_dataset_result(ds)
        n_test = len(res["y_test"])

        selected = [
            ("Our Code (Euclidean, Raw)", res["comparison"][0]),
            ("Our Code (Manhattan, Raw)", res["comparison"][1]),
            ("Our Code (Euclidean, Norm)", res["comparison"][2]),
            ("Our Code (Manhattan, Norm)", res["comparison"][3]),
            ("scikit-learn (Euclidean, Norm)", res["comparison"][4]),
            ("scikit-learn (Manhattan, Norm)", res["comparison"][5]),
        ]

        best_correct = round(selected[2][1]["accuracy"] * n_test / 100.0)
        self.comp_summary_lbl.config(
            text=f"Tested on {n_test} unseen samples  •  Our Code got {best_correct}/{n_test} right ({selected[2][1]['accuracy']:.1f}%)"
        )

        for item in self.comp_table.get_children():
            self.comp_table.delete(item)
        for label, row in selected:
            correct_cnt = round(row["accuracy"] * n_test / 100.0)
            self.comp_table.insert("", tk.END, values=(label, f"{correct_cnt}/{n_test}", f"{row['accuracy']:.1f}%"))

        cm = selected[2][1]["confusion_matrix"]
        names = [n.title() for n in res["target_names"]]
        for item in self.breakdown_table.get_children():
            self.breakdown_table.delete(item)
        for i, name in enumerate(names):
            total_i = sum(cm[i])
            right_i = cm[i][i]
            wrong_i = total_i - right_i
            self.breakdown_table.insert("", tk.END, values=(name, f"{right_i} / {total_i}", f"{wrong_i} wrong"))

        if ds == "Wine":
            raw_c = round(selected[0][1]["accuracy"] * n_test / 100.0)
            self.comp_note.config(
                text=f"Why did Normalization jump from {raw_c}/{n_test} to {best_correct}/{n_test}?\n"
                     "In Wine data, some measurements are ~13 and others are ~1500. "
                     "Without Normalization, big numbers hide small numbers. "
                     "Normalization puts all features on the same scale!"
            )
        else:
            self.comp_note.config(
                text="What does this prove?\n"
                     "Our KNN code written from scratch gets the exact same result as "
                     "the professional scikit-learn library!"
            )

        self.fig_comp.clear()
        ax_bar = self.fig_comp.add_subplot(211)
        ax_cm = self.fig_comp.add_subplot(212)

        bar_labels = ["Our\nEucl Raw", "Our\nManh Raw", "Our\nEucl Norm", "Our\nManh Norm", "sklearn\nEucl", "sklearn\nManh"]
        bar_accs = [row["accuracy"] for _, row in selected]
        bars = ax_bar.bar(bar_labels, bar_accs, color=["#94A3B8", "#94A3B8", "#2563EB", "#0EA5E9", "#16A34A", "#14B8A6"], width=0.55)
        ax_bar.set_ylim(0, 118)
        ax_bar.set_ylabel("Accuracy (%)")
        ax_bar.set_title(f"{ds}: Euclidean vs Manhattan & Raw vs Normalized", fontsize=10, fontweight="bold")
        ax_bar.tick_params(axis="x", labelsize=8)
        ax_bar.grid(axis="y", linestyle="--", alpha=0.35)
        for bar, acc in zip(bars, bar_accs):
            ax_bar.text(bar.get_x() + bar.get_width() / 2, acc + 3, f"{acc:.1f}%", ha="center", fontweight="bold", fontsize=8)

        ax_cm.imshow(cm, cmap="Blues")
        ax_cm.set_title("Confusion Matrix: Where Did KNN Make Mistakes? (Diagonal = Correct)", fontsize=9, fontweight="bold")
        ax_cm.set_xticks(range(len(names)))
        ax_cm.set_yticks(range(len(names)))
        ax_cm.set_xticklabels(names, fontsize=8)
        ax_cm.set_yticklabels(names, fontsize=8)
        ax_cm.set_xlabel("What KNN Guessed")
        ax_cm.set_ylabel("Actual Type")
        max_v = max(max(row) for row in cm) or 1
        for i in range(len(cm)):
            for j in range(len(cm[i])):
                ax_cm.text(j, i, str(cm[i][j]), ha="center", va="center", color="white" if cm[i][j] > max_v / 2 else "black", fontweight="bold")

        self.fig_comp.tight_layout()
        self.canvas_comp.draw()

    def _build_k_curve_page(self):
        top = tk.Frame(self.page_curve, bg=BG_CARD, highlightbackground=BORDER, highlightthickness=1, padx=14, pady=10)
        top.pack(fill=tk.X, padx=4, pady=8)

        tk.Label(top, text="Dataset:", bg=BG_CARD, fg=TEXT_MAIN, font=("Segoe UI", 10, "bold")).pack(side=tk.LEFT)
        self.ds_curve_var = tk.StringVar(value="Iris")
        cb = ttk.Combobox(top, textvariable=self.ds_curve_var, values=["Iris", "Wine"], state="readonly", width=10)
        cb.pack(side=tk.LEFT, padx=8)
        cb.bind("<<ComboboxSelected>>", lambda _e: self.update_k_curve_page())

        tk.Label(
            top,
            text="K = 1 memorizes training data (Overfitting)   |   Very large K blurs classes (Underfitting)",
            bg=BG_CARD,
            fg=TEXT_MUTED,
            font=("Segoe UI", 9),
        ).pack(side=tk.RIGHT)

        body = tk.Frame(self.page_curve, bg=BG_APP)
        body.pack(fill=tk.BOTH, expand=True, padx=4, pady=(0, 8))

        chart_card = tk.Frame(body, bg=BG_CARD, highlightbackground=BORDER, highlightthickness=1, padx=8, pady=8)
        chart_card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 8))

        self.fig_curve = Figure(figsize=(6.8, 4.6), dpi=100)
        self.canvas_curve = FigureCanvasTkAgg(self.fig_curve, master=chart_card)
        toolbar_curve = NavigationToolbar2Tk(self.canvas_curve, chart_card)
        toolbar_curve.update()
        self.canvas_curve.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        self.canvas_curve.mpl_connect("scroll_event", self._on_generic_scroll_zoom)

        right_card = tk.Frame(body, bg=BG_CARD, highlightbackground=BORDER, highlightthickness=1, padx=12, pady=12, width=290)
        right_card.pack(side=tk.RIGHT, fill=tk.Y)
        right_card.pack_propagate(False)

        tk.Label(right_card, text="Accuracy by K", bg=BG_CARD, fg=TEXT_MAIN, font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 8))
        cols = ("k", "train", "test", "note")
        self.k_table = ttk.Treeview(right_card, columns=cols, show="headings", height=12)
        self.k_table.heading("k", text="K")
        self.k_table.heading("train", text="Train")
        self.k_table.heading("test", text="Test")
        self.k_table.heading("note", text="Status")
        self.k_table.column("k", width=40, anchor="center")
        self.k_table.column("train", width=65, anchor="center")
        self.k_table.column("test", width=65, anchor="center")
        self.k_table.column("note", width=90, anchor="center")
        self.k_table.pack(fill=tk.BOTH, expand=True)

    def update_k_curve_page(self):
        ds = self.ds_curve_var.get()
        res = self._get_active_dataset_result(ds)

        self.fig_curve.clear()
        ax = self.fig_curve.add_subplot(111)
        ax.plot(res["k_values"], res["train_accs"], marker="o", linewidth=2.2, color="#2563EB", label="Train Accuracy")
        ax.plot(res["k_values"], res["test_accs"], marker="s", linewidth=2.2, color="#16A34A", label="Test Accuracy")
        ax.axvline(x=1, color="#DC2626", linestyle="--", label="K=1 (Overfitting)")
        ax.axvline(x=res["best_k"], color="#F59E0B", linestyle=":", linewidth=2.2, label=f"Best K={res['best_k']}")
        ax.set_title(f"{ds}: Accuracy vs K")
        ax.set_xlabel("Number of Neighbors (K)")
        ax.set_ylabel("Accuracy (%)")
        ax.set_xticks(res["k_values"])
        ax.set_ylim(55, 103)
        ax.grid(True, linestyle="--", alpha=0.35)
        ax.legend()
        self.fig_curve.tight_layout()
        self.canvas_curve.draw()

        for item in self.k_table.get_children():
            self.k_table.delete(item)
        for k, tr, te in zip(res["k_values"], res["train_accs"], res["test_accs"]):
            status = "Overfit" if k == 1 else ("Best K" if k == res["best_k"] else ("Underfit" if k >= 25 else "Good"))
            self.k_table.insert("", tk.END, values=(k, f"{tr:.1f}%", f"{te:.1f}%", status))

def launch_gui():
    root = tk.Tk()
    FlowerClassifierGUI(root)
    root.mainloop()

if __name__ == "__main__":
    launch_gui()
