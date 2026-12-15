import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from data_loader import (
    LABEL_COL,
    PRICE_COL,
    clean_houses_data,
    fit_minmax_scaler,
    load_houses_csv,
    train_test_split_rows,
    transform_features,
)
from knn_models import (
    SKLEARN_AVAILABLE,
    classification_accuracy,
    confusion_matrix_dict,
    knn_predict_classification,
    knn_predict_regression,
    regression_metrics,
    sklearn_knn_classification,
    sklearn_knn_regression,
)

def prepare_dataset(clean=True, normalize=True, test_ratio=0.25, seed=42):
    raw = load_houses_csv()
    rows, stats = clean_houses_data(raw, clean=clean)
    train_rows, test_rows = train_test_split_rows(rows, test_ratio=test_ratio, seed=seed)
    scaler = fit_minmax_scaler(train_rows) if normalize else None
    X_train = transform_features(train_rows, scaler=scaler)
    X_test = transform_features(test_rows, scaler=scaler)
    y_train_reg = [r[PRICE_COL] for r in train_rows]
    y_test_reg = [r[PRICE_COL] for r in test_rows]
    y_train_cls = [r[LABEL_COL] for r in train_rows]
    y_test_cls = [r[LABEL_COL] for r in test_rows]
    return {
        "stats": stats,
        "scaler": scaler,
        "train_rows": train_rows,
        "test_rows": test_rows,
        "X_train": X_train,
        "X_test": X_test,
        "y_train_reg": y_train_reg,
        "y_test_reg": y_test_reg,
        "y_train_cls": y_train_cls,
        "y_test_cls": y_test_cls,
    }

def run_comparison_table(k=5):

    results = []
    configs = [
        ("Scratch KNN (Eucl, Norm)", "euclidean", True, False),
        ("Scratch KNN (Manh, Norm)", "manhattan", True, False),
        ("Scratch KNN (Eucl, Raw)", "euclidean", False, False),
        ("Scratch KNN (Manh, Raw)", "manhattan", False, False),
    ]
    if SKLEARN_AVAILABLE:
        configs.extend([
            ("sklearn KNN (Eucl, Norm)", "euclidean", True, True),
            ("sklearn KNN (Manh, Norm)", "manhattan", True, True),
        ])

    for name, metric, norm, use_sk in configs:
        data = prepare_dataset(clean=True, normalize=norm)
        if use_sk:
            pred_reg = sklearn_knn_regression(data["X_train"], data["y_train_reg"], data["X_test"], k=k, metric=metric)
            pred_cls = sklearn_knn_classification(data["X_train"], data["y_train_cls"], data["X_test"], k=k, metric=metric)
        else:
            pred_reg = knn_predict_regression(data["X_train"], data["y_train_reg"], data["X_test"], k=k, metric=metric)
            pred_cls = knn_predict_classification(data["X_train"], data["y_train_cls"], data["X_test"], k=k, metric=metric)
        m = regression_metrics(data["y_test_reg"], pred_reg)
        acc = classification_accuracy(data["y_test_cls"], pred_cls)
        results.append({
            "name": name,
            "K": k,
            "MAE": m["MAE"],
            "RMSE": m["RMSE"],
            "R2": m["R2"],
            "Accuracy": acc,
        })
    return results

def format_comparison_table(results):
    header = f"{'Model':<28} {'K':>3} {'MAE ($)':>12} {'RMSE ($)':>12} {'R2':>8} {'Cls Acc':>9}"
    lines = [header, "-" * len(header)]
    for r in results:
        lines.append(
            f"{r['name']:<28} {r['K']:>3} {r['MAE']:>12,.0f} {r['RMSE']:>12,.0f} {r['R2']:>8.3f} {r['Accuracy']*100:>8.1f}%"
        )
    return "\n".join(lines)

def format_confusion_matrix(matrix, labels=("cheap", "medium", "expensive")):
    lines = [f"{'Actual \\ Pred':<14}" + "".join(f"{lbl:>12}" for lbl in labels)]
    lines.append("-" * (14 + 12 * len(labels)))
    for a in labels:
        row_str = f"{a:<14}" + "".join(f"{matrix[a][p]:>12}" for p in labels)
        lines.append(row_str)
    return "\n".join(lines)

def run_overfitting_experiment(k_values=None, save_path=None):

    if k_values is None:
        k_values = [1, 2, 3, 5, 7, 9, 13, 19, 25, 35, 45]
    data = prepare_dataset(clean=True, normalize=True)

    train_rmse, test_rmse = [], []
    train_acc, test_acc = [], []
    for k in k_values:
        tr_reg = knn_predict_regression(data["X_train"], data["y_train_reg"], data["X_train"], k=k)
        te_reg = knn_predict_regression(data["X_train"], data["y_train_reg"], data["X_test"], k=k)
        train_rmse.append(regression_metrics(data["y_train_reg"], tr_reg)["RMSE"])
        test_rmse.append(regression_metrics(data["y_test_reg"], te_reg)["RMSE"])

        tr_cls = knn_predict_classification(data["X_train"], data["y_train_cls"], data["X_train"], k=k)
        te_cls = knn_predict_classification(data["X_train"], data["y_train_cls"], data["X_test"], k=k)
        train_acc.append(classification_accuracy(data["y_train_cls"], tr_cls))
        test_acc.append(classification_accuracy(data["y_test_cls"], te_cls))

    if save_path is None:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        save_path = os.path.join(base_dir, "overfitting_curve.png")

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    axes[0].plot(k_values, train_rmse, marker="o", label="Train RMSE (K=1 -> 0 overfit)")
    axes[0].plot(k_values, test_rmse, marker="s", label="Test RMSE")
    axes[0].set_title("House Price Regression: RMSE vs K")
    axes[0].set_xlabel("K (Number of Neighbors)")
    axes[0].set_ylabel("RMSE ($)")
    axes[0].grid(True, alpha=0.3)
    axes[0].legend()

    axes[1].plot(k_values, [a * 100 for a in train_acc], marker="o", label="Train Accuracy")
    axes[1].plot(k_values, [a * 100 for a in test_acc], marker="s", label="Test Accuracy")
    axes[1].set_title("Price Category Classification: Accuracy vs K")
    axes[1].set_xlabel("K (Number of Neighbors)")
    axes[1].set_ylabel("Accuracy (%)")
    axes[1].grid(True, alpha=0.3)
    axes[1].legend()

    plt.tight_layout()
    plt.savefig(save_path, dpi=120)
    plt.close(fig)

    return {
        "k_values": k_values,
        "train_rmse": train_rmse,
        "test_rmse": test_rmse,
        "train_acc": train_acc,
        "test_acc": test_acc,
        "chart_path": save_path,
    }

def save_confusion_matrix_plot(matrix, labels=("cheap", "medium", "expensive"), save_path=None):
    if save_path is None:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        save_path = os.path.join(base_dir, "confusion_matrix.png")

    grid = [[matrix[a][p] for p in labels] for a in labels]
    fig, ax = plt.subplots(figsize=(5, 4.2))
    im = ax.imshow(grid, cmap="Blues")
    ax.set_xticks(range(len(labels)))
    ax.set_yticks(range(len(labels)))
    ax.set_xticklabels(labels)
    ax.set_yticklabels(labels)
    ax.set_xlabel("Predicted")
    ax.set_ylabel("Actual")
    ax.set_title("Confusion Matrix (KNN House Price)")
    for i in range(len(labels)):
        for j in range(len(labels)):
            ax.text(j, i, str(grid[i][j]), ha="center", va="center", color="black", fontsize=11)
    fig.colorbar(im, ax=ax)
    plt.tight_layout()
    plt.savefig(save_path, dpi=120)
    plt.close(fig)
    return save_path
