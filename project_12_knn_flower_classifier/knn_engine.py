import math
import os
import random
from collections import Counter

from sklearn.datasets import load_iris, load_wine
from sklearn.metrics import accuracy_score as sk_accuracy_score
from sklearn.metrics import confusion_matrix as sk_confusion_matrix
from sklearn.neighbors import KNeighborsClassifier


def load_dataset(name="Iris"):
    if name == "Iris":
        data = load_iris()
    else:
        data = load_wine()

    X = []
    for row in data.data:
        clean_row = []
        for value in row:
            clean_row.append(float(value))
        X.append(clean_row)

    y = []
    for label in data.target:
        y.append(int(label))

    feature_names = list(data.feature_names)
    target_names = list(data.target_names)
    return X, y, feature_names, target_names


def explore_dataset(X, y, feature_names, target_names):
    n_samples = len(X)
    n_features = len(feature_names)
    class_counts = Counter(y)

    feature_stats = []
    for j in range(len(feature_names)):
        fname = feature_names[j]
        col = []
        for row in X:
            col.append(row[j])

        mean_val = sum(col) / n_samples

        sq_sum = 0.0
        for v in col:
            sq_sum = sq_sum + (v - mean_val) ** 2
        var_val = sq_sum / n_samples
        std_val = math.sqrt(var_val)

        feature_stats.append({
            "name": fname,
            "min": min(col),
            "max": max(col),
            "mean": mean_val,
            "std": std_val,
        })

    class_dist = {}
    for k in sorted(class_counts.keys()):
        class_name = target_names[k]
        class_dist[class_name] = class_counts[k]

    return {
        "n_samples": n_samples,
        "n_features": n_features,
        "class_distribution": class_dist,
        "feature_stats": feature_stats,
    }


def stratified_train_test_split(X, y, test_size=0.25, seed=42):
    rng = random.Random(seed)
    by_class = {}
    for idx in range(len(y)):
        label = y[idx]
        if label not in by_class:
            by_class[label] = []
        by_class[label].append(idx)

    train_idx = []
    test_idx = []
    for label in sorted(by_class.keys()):
        indices = list(by_class[label])
        rng.shuffle(indices)
        n_test = int(round(len(indices) * test_size))
        if n_test < 1:
            n_test = 1
        test_idx.extend(indices[:n_test])
        train_idx.extend(indices[n_test:])

    rng.shuffle(train_idx)
    rng.shuffle(test_idx)

    X_train = []
    y_train = []
    for i in train_idx:
        X_train.append(X[i])
        y_train.append(y[i])

    X_test = []
    y_test = []
    for i in test_idx:
        X_test.append(X[i])
        y_test.append(y[i])

    return X_train, X_test, y_train, y_test


def fit_standardizer(X_train):
    n = len(X_train)
    n_features = len(X_train[0])
    means = []
    stds = []

    for j in range(n_features):
        col = []
        for row in X_train:
            col.append(row[j])

        m = sum(col) / n

        sq_sum = 0.0
        for v in col:
            sq_sum = sq_sum + (v - m) ** 2
        s = math.sqrt(sq_sum / n)

        means.append(m)
        if s > 1e-12:
            stds.append(s)
        else:
            stds.append(1.0)

    return means, stds


def transform_standardizer(X, means, stds):
    normalized_X = []
    for row in X:
        new_row = []
        for j in range(len(row)):
            z = (row[j] - means[j]) / stds[j]
            new_row.append(z)
        normalized_X.append(new_row)
    return normalized_X


def euclidean_distance(a, b):
    total = 0.0
    for i in range(len(a)):
        diff = a[i] - b[i]
        total = total + (diff ** 2)
    return math.sqrt(total)


def manhattan_distance(a, b):
    total = 0.0
    for i in range(len(a)):
        diff = abs(a[i] - b[i])
        total = total + diff
    return total


def compute_distance(a, b, metric="euclidean"):
    if metric == "manhattan":
        return manhattan_distance(a, b)
    else:
        return euclidean_distance(a, b)


def knn_predict_detailed(X_train, y_train, x_query, k=5, metric="euclidean", target_names=None):
    distances = []
    for idx in range(len(X_train)):
        xt = X_train[idx]
        yt = y_train[idx]
        d = compute_distance(x_query, xt, metric)
        distances.append((d, idx, yt))

    distances.sort()
    k_nearest = distances[:k]

    k_labels = []
    for item in k_nearest:
        k_labels.append(item[2])

    votes = Counter(k_labels)
    predicted_class, top_votes = votes.most_common(1)[0]
    confidence = (top_votes / k) * 100.0

    neighbor_details = []
    rank = 1
    for item in k_nearest:
        d = item[0]
        idx = item[1]
        label = item[2]
        if target_names is not None:
            species_name = target_names[label]
        else:
            species_name = str(label)

        neighbor_details.append({
            "rank": rank,
            "train_index": idx,
            "distance": d,
            "label": label,
            "species": species_name,
            "features": X_train[idx],
        })
        rank = rank + 1

    vote_breakdown = {}
    for lbl in sorted(votes.keys()):
        if target_names is not None:
            name = target_names[lbl]
        else:
            name = str(lbl)
        vote_breakdown[name] = votes[lbl]

    if target_names is not None:
        predicted_name = target_names[predicted_class]
    else:
        predicted_name = str(predicted_class)

    return {
        "predicted_class": predicted_class,
        "predicted_name": predicted_name,
        "confidence": confidence,
        "neighbors": neighbor_details,
        "vote_breakdown": vote_breakdown,
    }


def knn_predict_batch(X_train, y_train, X_test, k=5, metric="euclidean"):
    predictions = []
    for xq in X_test:
        result = knn_predict_detailed(X_train, y_train, xq, k=k, metric=metric)
        predictions.append(result["predicted_class"])
    return predictions


def compute_accuracy(y_true, y_pred):
    correct = 0
    for i in range(len(y_true)):
        if y_true[i] == y_pred[i]:
            correct = correct + 1
    return (correct / len(y_true)) * 100.0


def compute_confusion_matrix(y_true, y_pred, num_classes):
    matrix = []
    for r in range(num_classes):
        row = []
        for c in range(num_classes):
            row.append(0)
        matrix.append(row)

    for i in range(len(y_true)):
        actual = y_true[i]
        pred = y_pred[i]
        matrix[actual][pred] = matrix[actual][pred] + 1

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
            preds = list(clf.predict(xte))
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

    all_k = [1, 2, 3, 5, 7, 9, 11, 15, 21, 25, 31]
    k_values = []
    for k in all_k:
        if k <= len(X_train_norm):
            k_values.append(k)

    train_accs = []
    test_accs = []
    for k in k_values:
        tr_preds = knn_predict_batch(X_train_norm, y_train, X_train_norm, k=k, metric="euclidean")
        te_preds = knn_predict_batch(X_train_norm, y_train, X_test_norm, k=k, metric="euclidean")
        train_accs.append(compute_accuracy(y_train, tr_preds))
        test_accs.append(compute_accuracy(y_test, te_preds))

    best_idx = 0
    for i in range(1, len(k_values)):
        if test_accs[i] > test_accs[best_idx]:
            best_idx = i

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
            clf = KNeighborsClassifier(n_neighbors=k_use, metric=metric)
            clf.fit(xtr, y_train)
            preds = list(clf.predict(xte))
            acc = sk_accuracy_score(y_test, preds) * 100.0
            cm_labels = list(range(num_classes))
            cm = sk_confusion_matrix(y_test, preds, labels=cm_labels).tolist()
        else:
            preds = knn_predict_batch(xtr, y_train, xte, k=k_use, metric=metric)
            acc = compute_accuracy(y_test, preds)
            cm = compute_confusion_matrix(y_test, preds, num_classes)

        comparison.append({
            "label": label,
            "accuracy": acc,
            "confusion_matrix": cm,
            "preds": preds,
        })

    all_k = [1, 2, 3, 5, 7, 9, 11, 15, 21, 25, 31]
    k_values = []
    for k in all_k:
        if k <= len(X_tr_n):
            k_values.append(k)

    train_accs = []
    test_accs = []
    for k in k_values:
        tr_p = knn_predict_batch(X_tr_n, y_train, X_tr_n, k=k, metric="euclidean")
        te_p = knn_predict_batch(X_tr_n, y_train, X_te_n, k=k, metric="euclidean")
        train_accs.append(compute_accuracy(y_train, tr_p))
        test_accs.append(compute_accuracy(y_test, te_p))

    best_idx = 0
    for i in range(1, len(k_values)):
        if test_accs[i] > test_accs[best_idx]:
            best_idx = i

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

    max_v = 1
    for row in cm:
        if max(row) > max_v:
            max_v = max(row)

    for i in range(len(cm)):
        for j in range(len(cm[i])):
            if cm[i][j] > max_v / 2:
                txt_color = "white"
            else:
                txt_color = "black"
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
