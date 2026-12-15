import tkinter as tk
from tkinter import messagebox, ttk

from data_loader import FEATURE_COLS, LABEL_COL, PRICE_COL, transform_single
from experiments import (
    format_comparison_table,
    prepare_dataset,
    run_comparison_table,
    run_overfitting_experiment,
)
from knn_models import (
    knn_predict_classification_one,
    knn_predict_regression_one,
)

class HousePriceGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Project 05 - KNN House Price Estimator")
        self.root.geometry("860x600")

        self.k_var = tk.IntVar(value=5)
        self.metric_var = tk.StringVar(value="euclidean")
        self.norm_var = tk.BooleanVar(value=True)
        self.clean_var = tk.BooleanVar(value=True)

        self.entries = {}
        self.build_ui()

    def build_ui(self):
        top = ttk.LabelFrame(self.root, text="Apartment Features & KNN Settings", padding=10)
        top.pack(fill="x", padx=10, pady=8)

        defaults = {"area": "135", "rooms": "3", "location_score": "7.5", "age": "8"}
        labels = {
            "area": "Area (m²)",
            "rooms": "Rooms",
            "location_score": "Location (1-10)",
            "age": "Age (years)",
        }
        for i, col in enumerate(FEATURE_COLS):
            ttk.Label(top, text=labels[col]).grid(row=0, column=i * 2, padx=4, pady=4, sticky="e")
            var = tk.StringVar(value=defaults[col])
            self.entries[col] = var
            ttk.Entry(top, textvariable=var, width=9).grid(row=0, column=i * 2 + 1, padx=4, pady=4)

        ttk.Label(top, text="K:").grid(row=1, column=0, padx=4, pady=4, sticky="e")
        ttk.Spinbox(top, from_=1, to=35, textvariable=self.k_var, width=7).grid(row=1, column=1, padx=4, pady=4)

        ttk.Label(top, text="Distance:").grid(row=1, column=2, padx=4, pady=4, sticky="e")
        ttk.Combobox(top, textvariable=self.metric_var, values=["euclidean", "manhattan"], state="readonly", width=11).grid(row=1, column=3, padx=4, pady=4)

        ttk.Checkbutton(top, text="Normalize", variable=self.norm_var).grid(row=1, column=4, columnspan=2, padx=6)
        ttk.Checkbutton(top, text="Clean Data", variable=self.clean_var).grid(row=1, column=6, columnspan=2, padx=6)

        btns = ttk.Frame(self.root, padding=(10, 0))
        btns.pack(fill="x")
        ttk.Button(btns, text="Estimate Price", command=self.on_predict).pack(side="left", padx=4)
        ttk.Button(btns, text="Run Comparison Table", command=self.on_compare).pack(side="left", padx=4)
        ttk.Button(btns, text="Generate Overfitting Chart", command=self.on_chart).pack(side="left", padx=4)

        self.result_var = tk.StringVar(value="Enter apartment details and click 'Estimate Price'.")
        ttk.Label(self.root, textvariable=self.result_var, font=("Segoe UI", 12, "bold"), padding=8).pack(fill="x", padx=10)

        nbr_frame = ttk.LabelFrame(self.root, text="K Most Similar Apartments", padding=8)
        nbr_frame.pack(fill="both", expand=True, padx=10, pady=4)

        cols = ("rank", "distance", "area", "rooms", "location", "age", "price", "category")
        self.tree = ttk.Treeview(nbr_frame, columns=cols, show="headings", height=10)
        for c, title, w in [
            ("rank", "#", 40),
            ("distance", "Distance", 85),
            ("area", "Area", 75),
            ("rooms", "Rooms", 60),
            ("location", "Location", 75),
            ("age", "Age", 60),
            ("price", "Price ($)", 110),
            ("category", "Category", 90),
        ]:
            self.tree.heading(c, text=title)
            self.tree.column(c, width=w, anchor="center")
        self.tree.pack(fill="both", expand=True)

        self.log = tk.Text(self.root, height=8, font=("Consolas", 9))
        self.log.pack(fill="x", padx=10, pady=6)

    def on_predict(self):
        try:
            query = {col: float(self.entries[col].get()) for col in FEATURE_COLS}
            k = int(self.k_var.get())
        except ValueError:
            messagebox.showerror("Input Error", "Please enter valid numeric values.")
            return

        data = prepare_dataset(clean=self.clean_var.get(), normalize=self.norm_var.get())
        q_vec = transform_single(query, scaler=data["scaler"])
        metric = self.metric_var.get()
        pred_price, neighbors = knn_predict_regression_one(data["X_train"], data["y_train_reg"], q_vec, k=k, metric=metric)
        pred_cls, _ = knn_predict_classification_one(data["X_train"], data["y_train_cls"], q_vec, k=k, metric=metric)

        self.result_var.set(f"Predicted Price: ${pred_price:,.0f}   |   Category: {pred_cls.upper()}   (K={k}, {metric})")

        for item in self.tree.get_children():
            self.tree.delete(item)
        for rank, (dist, idx) in enumerate(neighbors, start=1):
            r = data["train_rows"][idx]
            self.tree.insert(
                "",
                "end",
                values=(rank, f"{dist:.4f}", f"{r['area']:.1f}", f"{r['rooms']:.0f}", f"{r['location_score']:.1f}", f"{r['age']:.0f}", f"${r[PRICE_COL]:,.0f}", r[LABEL_COL]),
            )

    def on_compare(self):
        k = int(self.k_var.get())
        results = run_comparison_table(k=k)
        self.log.delete("1.0", "end")
        self.log.insert("end", format_comparison_table(results) + "\n")

    def on_chart(self):
        out = run_overfitting_experiment()
        self.log.delete("1.0", "end")
        self.log.insert("end", f"Saved overfitting/underfitting chart to: {out['chart_path']}\n")
        messagebox.showinfo("Chart Saved", f"Overfitting chart saved to:\n{out['chart_path']}")

def launch_gui():
    root = tk.Tk()
    HousePriceGUI(root)
    root.mainloop()
