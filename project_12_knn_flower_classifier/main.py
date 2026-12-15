import argparse
import tkinter as tk
from tkinter import messagebox, ttk

from knn_flowers import knn_predict_one, load_dataset, run_experiments, save_accuracy_chart
from sklearn.preprocessing import StandardScaler

class FlowerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("KNN Flower Classifier (Project 12 - Team of 6)")
        self.root.geometry("760x520")
        self._build_ui()

    def _build_ui(self):
        top = tk.Frame(self.root, padx=10, pady=8)
        top.pack(fill=tk.X)

        tk.Label(top, text="Dataset:").pack(side=tk.LEFT)
        self.ds_var = tk.StringVar(value="Iris")
        ttk.Combobox(top, textvariable=self.ds_var, values=["Iris", "Wine"], state="readonly", width=10).pack(side=tk.LEFT, padx=4)

        tk.Label(top, text="K:").pack(side=tk.LEFT)
        self.k_var = tk.IntVar(value=5)
        tk.Spinbox(top, from_=1, to=25, textvariable=self.k_var, width=4).pack(side=tk.LEFT, padx=4)

        tk.Button(top, text="Run Experiments", command=self.run_exp, bg="#2ECC71", fg="white").pack(side=tk.LEFT, padx=4)
        tk.Button(top, text="Accuracy vs K Chart", command=lambda: save_accuracy_chart(self.ds_var.get(), True), bg="#E17055", fg="white").pack(side=tk.LEFT, padx=4)

        pred = tk.Frame(self.root, padx=10, pady=4)
        pred.pack(fill=tk.X)
        tk.Label(pred, text="Iris [sepal_l, sepal_w, petal_l, petal_w]:").pack(side=tk.LEFT)
        self.iris_entry = tk.Entry(pred, width=22)
        self.iris_entry.insert(0, "5.1, 3.5, 1.4, 0.2")
        self.iris_entry.pack(side=tk.LEFT, padx=5)
        tk.Button(pred, text="Predict Flower", command=self.predict_iris, bg="#0984E3", fg="white").pack(side=tk.LEFT)

        self.log = tk.Text(self.root, font=("Consolas", 10), padx=10, pady=8)
        self.log.pack(fill=tk.BOTH, expand=True, padx=10, pady=8)
        self.run_exp()

    def run_exp(self):
        res = run_experiments(self.ds_var.get())
        self.log.delete("1.0", tk.END)
        self.log.insert(tk.END, f"=== Dataset: {res['dataset']} ===\n")
        for label, acc, cm in res["comparison"]:
            self.log.insert(tk.END, f"{label:<24} -> Accuracy: {acc:.2f}%\n")
        self.log.insert(tk.END, f"\nConfusion Matrix (sklearn Norm, K=5):\n{res['comparison'][-1][2]}\n")
        self.log.insert(tk.END, "\nOverfitting vs Underfitting (Train vs Test Accuracy):\n")
        for k, tr, te in zip(res["ks"], res["train_accs"], res["test_accs"]):
            self.log.insert(tk.END, f"  K={k:<2} -> Train={tr:.1f}% | Test={te:.1f}%\n")

    def predict_iris(self):
        try:
            vals = [float(x.strip()) for x in self.iris_entry.get().split(",")]
            if len(vals) != 4:
                raise ValueError("Enter 4 numbers for Iris.")
            X, y, _, names = load_dataset("Iris")
            scaler = StandardScaler()
            Xn = scaler.fit_transform(X).tolist()
            qn = scaler.transform([vals]).tolist()[0]
            lbl, nbrs = knn_predict_one(Xn, y, qn, k=self.k_var.get())
            messagebox.showinfo("Prediction", f"Predicted Species: {names[lbl]}\nNearest classes: {[names[c] for _, c in nbrs]}")
        except Exception as err:
            messagebox.showerror("Error", str(err))

def run_cli():
    for ds in ("Iris", "Wine"):
        res = run_experiments(ds)
        print(f"\n=== Project 12: {ds} Dataset ===")
        for label, acc, _ in res["comparison"]:
            print(f"{label:<24} -> {acc:.2f}%")
        print("Saved chart:", save_accuracy_chart(ds, show_plot=False))

def main():
    parser = argparse.ArgumentParser(description="KNN Flower Classifier")
    parser.add_argument("--cli", action="store_true")
    args = parser.parse_args()
    if args.cli:
        run_cli()
    else:
        root = tk.Tk()
        FlowerGUI(root)
        root.mainloop()

if __name__ == "__main__":
    main()
