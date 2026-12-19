import tkinter as tk
from tkinter import ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from knn_engine import predict_flower, run_full_experiments


class FlowerClassifierGUI:
    def __init__(self, root):
        root.title("KNN Flower Classifier | Project 12")
        root.geometry("1080x690")
        self.results = {name: run_full_experiments(name) for name in ("Iris", "Wine")}
        style = ttk.Style()
        style.configure("TNotebook.Tab", padding=(18, 9))
        style.configure("Title.TLabel", font=("Segoe UI", 13, "bold"), foreground="#144968")
        ttk.Label(root, text="KNN   /   Flower classifier", style="Title.TLabel").pack(anchor="w", padx=20, pady=10)
        tabs = ttk.Notebook(root)
        tabs.pack(fill="both", expand=True, padx=14, pady=8)
        predict = ttk.Frame(tabs, padding=12)
        tabs.add(predict, text="Classify Iris")
        self.build_predict(predict)
        self.build_report(tabs, "Accuracy & confusion matrix", self.compare)
        self.build_report(tabs, "Accuracy vs K", self.curve)

    def build_predict(self, page):
        left = ttk.Frame(page, padding=6)
        left.pack(side="left", fill="y")
        iris = self.results["Iris"]
        self.entries = []
        for name, value in zip(iris["feature_names"], (5.9, 3.0, 4.8, 1.8)):
            ttk.Label(left, text=name.title()).pack(anchor="w")
            entry = ttk.Entry(left, width=24)
            entry.insert(0, value)
            entry.pack(fill="x", pady=(0, 7))
            self.entries.append(entry)
        ttk.Label(left, text="Neighbors (K)").pack(anchor="w")
        self.k = tk.IntVar(value=5)
        ttk.Combobox(left, textvariable=self.k, values=iris["k_values"], state="readonly").pack(fill="x")
        self.metric = tk.StringVar(value="euclidean")
        ttk.Label(left, text="Distance").pack(anchor="w", pady=(8, 0))
        ttk.Combobox(left, textvariable=self.metric, values=["euclidean", "manhattan"], state="readonly").pack(fill="x")
        self.norm = tk.BooleanVar(value=True)
        ttk.Checkbutton(left, text="Standardize (Z-score)", variable=self.norm).pack(anchor="w", pady=8)
        ttk.Button(left, text="Predict flower", command=self.predict).pack(fill="x")
        self.answer = ttk.Label(left, style="Title.TLabel", wraplength=220)
        self.answer.pack(anchor="w", pady=10)
        self.plot = FigureCanvasTkAgg(Figure(layout="constrained"), master=page)
        self.plot.get_tk_widget().pack(fill="both", expand=True)
        self.predict()

    def predict(self):
        iris = self.results["Iris"]
        fig = self.plot.figure
        fig.clear()
        try:
            flower = [float(entry.get()) for entry in self.entries]
            k = self.k.get()
            result = predict_flower(iris, flower, k, self.metric.get(), self.norm.get())
        except ValueError:
            self.answer.config(text="Enter four positive numbers in cm.")
            self.plot.draw()
            return
        names = iris["target_names"]
        self.answer.config(text="Prediction\n" + names[result["predicted_class"]].title())
        points = iris["X_train"]
        near = [points[i] for i in result["neighbors"]]
        fig.suptitle(f"Same {k} neighbors in both views  |  All four measurements determine distance")
        colors = ["#008275", "#db7314", "#7353ba"]
        for axis, j in zip(fig.subplots(1, 2), (0, 2)):
            for label, name in enumerate(names):
                rows = [p for p, y in zip(points, iris["y_train"]) if y == label]
                axis.scatter([p[j] for p in rows], [p[j+1] for p in rows], color=colors[label], label=name, alpha=0.7)
            axis.scatter([p[j] for p in near], [p[j+1] for p in near], s=120, facecolors="none", edgecolors="black", label="Neighbors")
            axis.scatter(flower[j], flower[j+1], marker="*", s=230, color="#ffd430", edgecolors="black", label="Query")
            axis.set_xlabel(iris["feature_names"][j])
            axis.set_ylabel(iris["feature_names"][j+1])
            axis.legend(fontsize=8)
        self.plot.draw()

    def build_report(self, tabs, title, draw):
        page = ttk.Frame(tabs, padding=10)
        tabs.add(page, text=title)
        choice = ttk.Combobox(page, values=["Iris", "Wine"], state="readonly")
        choice.current(0)
        choice.pack(anchor="w")
        canvas = FigureCanvasTkAgg(Figure(layout="constrained"), master=page)
        canvas.get_tk_widget().pack(fill="both", expand=True)

        def refresh(event=None):
            canvas.figure.clear()
            draw(canvas.figure, self.results[choice.get()])
            canvas.draw()

        choice.bind("<<ComboboxSelected>>", refresh)
        refresh()

    def compare(self, fig, res):
        bars, grid = fig.subplots(1, 2)
        rows = res["comparison"]
        fig.suptitle(f"{res['dataset']}   |   K = 5   |   {res['test_size']} test samples")
        chart = bars.barh([r["label"] for r in rows], [r["accuracy"] for r in rows], color=["#748798"]*2 + ["#116f91"]*2 + ["#008275"]*2)
        bars.bar_label(chart, fmt="%.2f%%", padding=3)
        bars.set_xlim(0, 130)
        bars.set_xticks(range(0, 101, 20))
        bars.invert_yaxis()
        bars.set_xlabel("Test accuracy (%)    |    Norm = Z-score")
        cm = rows[2]["confusion_matrix"]
        grid.imshow(cm, cmap="Blues")
        grid.set_title("Scratch KNN · Euclidean · Z-score")
        names = res["target_names"]
        grid.set_xticks(range(len(names)), names, rotation=20)
        grid.set_yticks(range(len(names)), names)
        grid.set_xlabel("Predicted")
        grid.set_ylabel("Actual")
        maximum = max(max(row) for row in cm)
        for i, row in enumerate(cm):
            for j, value in enumerate(row):
                color = "white" if value > maximum / 2 else "black"
                grid.text(j, i, str(value), color=color, ha="center", va="center")

    def curve(self, fig, res):
        axis = fig.subplots()
        ks = res["k_values"]
        train = res["train_accs"]
        test = res["test_accs"]
        fig.suptitle(f"{res['dataset']}   |   Euclidean distance after Z-score standardization")
        axis.plot(ks, train, "o-", label="Scratch train")
        axis.plot(ks, test, "s-", label="Scratch test")
        axis.plot(ks, res["sklearn_accs"], "kx", label="sklearn test")
        axis.set_xlabel("Number of neighbors (K)")
        axis.set_ylabel("Accuracy (%)")
        axis.set_ylim(0, 105)
        axis.grid(alpha=0.25)
        axis.legend(loc="lower left")
        axis.set_title(f"K=1 · Overfitting risk: train {train[0]:.1f}%, test {test[0]:.1f}%\n"
                       f"K={ks[-1]} · Underfitting: train {train[-1]:.1f}%, test {test[-1]:.1f}% "
                       "(every query gets the same class)", fontsize=10)


def launch_gui():
    root = tk.Tk()
    FlowerClassifierGUI(root)
    root.mainloop()


if __name__ == "__main__":
    launch_gui()
