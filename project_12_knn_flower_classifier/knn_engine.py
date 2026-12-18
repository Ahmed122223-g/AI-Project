import math
import os
import random
from collections import Counter

from sklearn.datasets import load_iris, load_wine
from sklearn.metrics import accuracy_score as sk_accuracy_score
from sklearn.metrics import confusion_matrix as sk_confusion_matrix
from sklearn.neighbors import KNeighborsClassifier

def load_dataset(name="Iris"):

    data = load_iris() if name == "Iris" else load_wine()
    X = [list(map(float, row)) for row in data.data]
    y = [int(label) for label in data.target]
    return X, y, list(data.feature_names), list(data.target_names)

def explore_dataset(X, y, feature_names, target_names):

    n_samples = len(X)
    n_features = len(feature_names)
    class_counts = Counter(y)

    feature_stats = []
    for j, fname in enumerate(feature_names):
        col = [row[j] for row in X]
        mean_val = sum(col) / n_samples
        var_val = sum((v - mean_val) ** 2 for v in col) / n_samples
        std_val = math.sqrt(var_val)
        feature_stats.append({
            "name": fname,
            "min": min(col),
            "max": max(col),
            "mean": mean_val,
            "std": std_val,
        })

    return {
        "n_samples": n_samples,
        "n_features": n_features,
        "class_distribution": {target_names[k]: v for k, v in sorted(class_counts.items())},
        "feature_stats": feature_stats,
    }

def stratified_train_test_split(X, y, test_size=0.25, seed=42):

    rng = random.Random(seed)
    by_class = {}
    for idx, label in enumerate(y):
        by_class.setdefault(label, []).append(idx)

    train_idx, test_idx = [], []
    for label in sorted(by_class):
        indices = by_class[label][:]
        rng.shuffle(indices)
        n_test = max(1, int(round(len(indices) * test_size)))
        test_idx.extend(indices[:n_test])
        train_idx.extend(indices[n_test:])

    rng.shuffle(train_idx)
    rng.shuffle(test_idx)

    X_train = [X[i] for i in train_idx]
    y_train = [y[i] for i in train_idx]
    X_test = [X[i] for i in test_idx]
    y_test = [y[i] for i in test_idx]
    return X_train, X_test, y_train, y_test

def fit_standardizer(X_train):

    n = len(X_train)
    n_features = len(X_train[0])
    means, stds = [], []
    for j in range(n_features):
        col = [row[j] for row in X_train]
        m = sum(col) / n
        s = math.sqrt(sum((v - m) ** 2 for v in col) / n)
        means.append(m)
        stds.append(s if s > 1e-12 else 1.0)
    return means, stds

def transform_standardizer(X, means, stds):

    return [[(row[j] - means[j]) / stds[j] for j in range(len(row))] for row in X]

def euclidean_distance(a, b):

    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))

def manhattan_distance(a, b):

    return sum(abs(x - y) for x, y in zip(a, b))

def compute_distance(a, b, metric="euclidean"):
    if metric == "manhattan":
        return manhattan_distance(a, b)
    return euclidean_distance(a, b)

def knn_predict_detailed(X_train, y_train, x_query, k=5, metric="euclidean", target_names=None):

    distances = []
    for idx, (xt, yt) in enumerate(zip(X_train, y_train)):
        d = compute_distance(x_query, xt, metric)
        distances.append((d, idx, yt))

    distances.sort(key=lambda item: item[0])
    k_nearest = distances[:k]

    votes = Counter(label for _, _, label in k_nearest)
    predicted_class, top_votes = votes.most_common(1)[0]
    confidence = (top_votes / k) * 100.0

    neighbor_details = []
    for rank, (d, idx, label) in enumerate(k_nearest, start=1):
        neighbor_details.append({
            "rank": rank,
            "train_index": idx,
            "distance": d,
            "label": label,
            "species": target_names[label] if target_names else str(label),
            "features": X_train[idx],
        })

    vote_breakdown = {
        (target_names[lbl] if target_names else str(lbl)): cnt
        for lbl, cnt in sorted(votes.items())
    }

    return {
        "predicted_class": predicted_class,
        "predicted_name": target_names[predicted_class] if target_names else str(predicted_class),
        "confidence": confidence,
        "neighbors": neighbor_details,
        "vote_breakdown": vote_breakdown,
    }

def knn_predict_batch(X_train, y_train, X_test, k=5, metric="euclidean"):
    return [
        knn_predict_detailed(X_train, y_train, xq, k=k, metric=metric)["predicted_class"]
        for xq in X_test
    ]

def compute_accuracy(y_true, y_pred):
    correct = sum(1 for a, b in zip(y_true, y_pred) if a == b)
    return (correct / len(y_true)) * 100.0

def compute_confusion_matrix(y_true, y_pred, num_classes):
    matrix = [[0 for _ in range(num_classes)] for _ in range(num_classes)]
    for actual, pred in zip(y_true, y_pred):
        matrix[actual][pred] += 1
    return matrix

def run_full_experiments(dataset_name="Iris", k_default=5):
    X, y, feature_names, target_names = load_dataset(dataset_name)
    stats = explore_dataset(X, y, feature_names, target_names)
    X_train, X_test, y_train, y_test = stratified_train_test_split(X, y, test_size=0.25, seed=42)

    means, stds = fit_standardizer(X_train)
    X_train_norm = transform_standardizer(X_train, means, stds)
    X_test_norm = transform_standardizer(X_test, means, stds)

    num_classes = len(target_names)
    configs = [
        ("Scratch KNN (Euclidean, Raw)", X_train, X_test, "euclidean", False),
        ("Scratch KNN (Manhattan, Raw)", X_train, X_test, "manhattan", False),
        ("Scratch KNN (Euclidean, Norm)", X_train_norm, X_test_norm, "euclidean", False),
        ("Scratch KNN (Manhattan, Norm)", X_train_norm, X_test_norm, "manhattan", False),
        ("sklearn KNN (Euclidean, Norm)", X_train_norm, X_test_norm, "euclidean", True),
        ("sklearn KNN (Manhattan, Norm)", X_train_norm, X_test_norm, "manhattan", True),
    ]

    comparison = []
    for label, xtr, xte, metric, use_sklearn in configs:
        if use_sklearn:
            clf = KNeighborsClassifier(n_neighbors=k_default, metric=metric)
            clf.fit(xtr, y_train)
            preds = clf.predict(xte).tolist()
            acc = sk_accuracy_score(y_test, preds) * 100.0
            cm = sk_confusion_matrix(y_test, preds).tolist()
        else:
            preds = knn_predict_batch(xtr, y_train, xte, k=k_default, metric=metric)
            acc = compute_accuracy(y_test, preds)
            cm = compute_confusion_matrix(y_test, preds, num_classes)

        comparison.append({
            "label": label,
            "accuracy": acc,
            "confusion_matrix": cm,
            "preds": preds,
        })

    k_values = [1, 2, 3, 5, 7, 9, 11, 15, 21, 25, 31]
    k_values = [k for k in k_values if k <= len(X_train_norm)]
    train_accs, test_accs = [], []
    for k in k_values:
        tr_preds = knn_predict_batch(X_train_norm, y_train, X_train_norm, k=k, metric="euclidean")
        te_preds = knn_predict_batch(X_train_norm, y_train, X_test_norm, k=k, metric="euclidean")
        train_accs.append(compute_accuracy(y_train, tr_preds))
        test_accs.append(compute_accuracy(y_test, te_preds))

    best_idx = max(range(len(k_values)), key=lambda i: test_accs[i])

    return {
        "dataset": dataset_name,
        "feature_names": feature_names,
        "target_names": target_names,
        "stats": stats,
        "X_train": X_train,
        "X_test": X_test,
        "y_train": y_train,
        "y_test": y_test,
        "X_train_norm": X_train_norm,
        "X_test_norm": X_test_norm,
        "means": means,
        "stds": stds,
        "comparison": comparison,
        "k_values": k_values,
        "train_accs": train_accs,
        "test_accs": test_accs,
        "best_k": k_values[best_idx],
        "best_test_acc": test_accs[best_idx],
    }

def evaluate_live_2d(X_train_2d, y_train, X_test_2d, y_test, target_names, k_default=5):

    means, stds = fit_standardizer(X_train_2d)
    X_tr_n = transform_standardizer(X_train_2d, means, stds)
    X_te_n = transform_standardizer(X_test_2d, means, stds)
    num_classes = len(target_names)
    k_use = min(k_default, len(X_train_2d))

    configs = [
        ("Scratch KNN (Euclidean, Raw)", X_train_2d, X_test_2d, "euclidean", False),
        ("Scratch KNN (Manhattan, Raw)", X_train_2d, X_test_2d, "manhattan", False),
        ("Scratch KNN (Euclidean, Norm)", X_tr_n, X_te_n, "euclidean", False),
        ("Scratch KNN (Manhattan, Norm)", X_tr_n, X_te_n, "manhattan", False),
        ("sklearn KNN (Euclidean, Norm)", X_tr_n, X_te_n, "euclidean", True),
        ("sklearn KNN (Manhattan, Norm)", X_tr_n, X_te_n, "manhattan", True),
    ]

    comparison = []
    for label, xtr, xte, metric, use_sklearn in configs:
        if use_sklearn:
            clf = KNeighborsClassifier(n_neighbors=k_use, metric=metric).fit(xtr, y_train)
            preds = clf.predict(xte).tolist()
            acc = sk_accuracy_score(y_test, preds) * 100.0
            cm = sk_confusion_matrix(y_test, preds, labels=list(range(num_classes))).tolist()
        else:
            preds = knn_predict_batch(xtr, y_train, xte, k=k_use, metric=metric)
            acc = compute_accuracy(y_test, preds)
            cm = compute_confusion_matrix(y_test, preds, num_classes)
        comparison.append({"label": label, "accuracy": acc, "confusion_matrix": cm, "preds": preds})

    k_values = [k for k in [1, 2, 3, 5, 7, 9, 11, 15, 21, 25, 31] if k <= len(X_tr_n)]
    train_accs, test_accs = [], []
    for k in k_values:
        tr_p = knn_predict_batch(X_tr_n, y_train, X_tr_n, k=k, metric="euclidean")
        te_p = knn_predict_batch(X_tr_n, y_train, X_te_n, k=k, metric="euclidean")
        train_accs.append(compute_accuracy(y_train, tr_p))
        test_accs.append(compute_accuracy(y_test, te_p))

    best_idx = max(range(len(k_values)), key=lambda i: test_accs[i])
    return {
        "dataset": "Iris (Live Edited)",
        "target_names": target_names,
        "stats": {"n_samples": len(X_train_2d) + len(X_test_2d), "n_features": 2},
        "X_train": X_train_2d,
        "y_test": y_test,
        "comparison": comparison,
        "k_values": k_values,
        "train_accs": train_accs,
        "test_accs": test_accs,
        "best_k": k_values[best_idx],
        "best_test_acc": test_accs[best_idx],
    }

def save_report_charts(dataset_name="Iris", show_plot=False):

    import matplotlib.pyplot as plt

    res = run_full_experiments(dataset_name)
    cm = res["comparison"][2]["confusion_matrix"]
    names = res["target_names"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.6))

    ax1.plot(res["k_values"], res["train_accs"], marker="o", linewidth=2, label="Train Accuracy")
    ax1.plot(res["k_values"], res["test_accs"], marker="s", linewidth=2, label="Test Accuracy")
    ax1.axvline(x=1, color="#E74C3C", linestyle="--", alpha=0.6, label="K=1 (Overfitting)")
    ax1.axvline(x=res["best_k"], color="#2ECC71", linestyle=":", linewidth=2, label=f"Best K={res['best_k']}")
    ax1.set_title(f"{dataset_name}: Accuracy vs K (Overfitting & Underfitting)")
    ax1.set_xlabel("Number of Neighbors (K)")
    ax1.set_ylabel("Accuracy (%)")
    ax1.set_ylim(50, 103)
    ax1.grid(True, linestyle="--", alpha=0.4)
    ax1.legend(fontsize=8)

    im = ax2.imshow(cm, cmap="Blues")
    ax2.set_title(f"{dataset_name}: Confusion Matrix (Scratch KNN, K=5)")
    ax2.set_xticks(range(len(names)))
    ax2.set_yticks(range(len(names)))
    ax2.set_xticklabels(names, rotation=20, fontsize=8)
    ax2.set_yticklabels(names, fontsize=8)
    ax2.set_xlabel("Predicted Label")
    ax2.set_ylabel("Actual Label")

    max_v = max(max(row) for row in cm) or 1
    for i in range(len(cm)):
        for j in range(len(cm[i])):
            txt_color = "white" if cm[i][j] > max_v / 2 else "black"
            ax2.text(j, i, str(cm[i][j]), ha="center", va="center", color=txt_color, fontweight="bold")

    fig.colorbar(im, ax=ax2, fraction=0.046, pad=0.04)
    plt.tight_layout()

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), f"knn_{dataset_name.lower()}_chart.png")
    plt.savefig(out, dpi=150)
    if show_plot:
        plt.show()
    else:
        plt.close(fig)
    return out
