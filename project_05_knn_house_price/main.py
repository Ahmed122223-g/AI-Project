# Open the web lab before loading any desktop dependencies.
if __name__ == "__main__":
    import sys
    if "--cli" not in sys.argv:
        from pathlib import Path
        from runpy import run_path
        run_path(str(Path(__file__).resolve().parents[1] / "web_start.py"))["launch"](5)
        raise SystemExit

import argparse

from data_loader import LABEL_COL
from experiments import (
    format_comparison_table,
    format_confusion_matrix,
    prepare_dataset,
    run_comparison_table,
    run_overfitting_experiment,
    save_confusion_matrix_plot,
)
from knn_models import (
    SKLEARN_AVAILABLE,
    classification_accuracy,
    confusion_matrix_dict,
    knn_predict_classification,
)

def run_cli(k=5):
    print("=== Project 05: KNN House Price Estimator ===")
    data_dirty = prepare_dataset(clean=False, normalize=True)
    data_clean = prepare_dataset(clean=True, normalize=True)
    print(f"Dataset cleaning stats: {data_clean['stats']}")
    print(f"Rows without cleaning: {len(data_dirty['train_rows']) + len(data_dirty['test_rows'])} | With cleaning: {len(data_clean['train_rows']) + len(data_clean['test_rows'])}")
    print(f"scikit-learn available: {SKLEARN_AVAILABLE}")

    print("\n=== Comparison Table (Scratch vs sklearn, Euclidean vs Manhattan, Norm vs Raw) ===")
    results = run_comparison_table(k=k)
    print(format_comparison_table(results))

    preds = knn_predict_classification(data_clean["X_train"], data_clean["y_train_cls"], data_clean["X_test"], k=k, metric="euclidean")
    acc = classification_accuracy(data_clean["y_test_cls"], preds)
    cm = confusion_matrix_dict(data_clean["y_test_cls"], preds)
    print(f"\n=== Classification Confusion Matrix (K={k}, Accuracy={acc*100:.1f}%) ===")
    print(format_confusion_matrix(cm))

    cm_path = save_confusion_matrix_plot(cm)
    ov = run_overfitting_experiment()
    print(f"\nSaved confusion matrix chart: {cm_path}")
    print(f"Saved overfitting/underfitting chart: {ov['chart_path']}")
    best_i = min(range(len(ov["k_values"])), key=lambda i: ov["test_rmse"][i])
    print(f"Best K on test RMSE: K={ov['k_values'][best_i]} (RMSE=${ov['test_rmse'][best_i]:,.0f})")

def main():
    parser = argparse.ArgumentParser(description="KNN House Price Estimator (Team of 6)")
    parser.add_argument("--cli", action="store_true", help="Run console demo & experiments")
    parser.add_argument("--k", type=int, default=5, help="Number of neighbors K")
    args = parser.parse_args()

    if args.cli:
        run_cli(k=args.k)
    else:
        from gui import launch_gui
        launch_gui()

if __name__ == "__main__":
    main()
