import math
import os
from collections import Counter

from sklearn.datasets import load_iris, load_wine
from sklearn.metrics import accuracy_score, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler

def load_dataset(name="Iris"):
    data = load_iris() if name == "Iris" else load_wine()
    return data.data.tolist(), data.target.tolist(), list(data.feature_names), list(data.target_names)

def distance(a, b, metric="euclidean"):
    if metric == "manhattan":
        return sum(abs(x - y) for x, y in zip(a, b))
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))

def knn_predict_one(x_train, y_train, x_query, k=5, metric="euclidean"):
    dists = [(distance(x_query, xt, metric), yt) for xt, yt in zip(x_train, y_train)]
    dists.sort(key=lambda item: item[0])
    neighbors = dists[:k]
    votes = Counter(label for _, label in neighbors)
    return votes.most_common(1)[0][0], neighbors

def knn_predict_batch(x_train, y_train, x_test, k=5, metric="euclidean"):
    return [knn_predict_one(x_train, y_train, xq, k, metric)[0] for xq in x_test]

def run_experiments(dataset_name="Iris"):
    X, y, feat_names, target_names = load_dataset(dataset_name)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)

    scaler = StandardScaler()
    X_train_n = scaler.fit_transform(X_train).tolist()
    X_test_n = scaler.transform(X_test).tolist()

    configs = [
        ("Scratch (Eucl, Raw)", X_train, X_test, "euclidean", False),
        ("Scratch (Eucl, Norm)", X_train_n, X_test_n, "euclidean", False),
        ("Scratch (Manh, Norm)", X_train_n, X_test_n, "manhattan", False),
        ("sklearn (Eucl, Norm)", X_train_n, X_test_n, "euclidean", True),
    ]
    rows = []
    for label, xtr, xte, metric, use_sk in configs:
        if use_sk:
            clf = KNeighborsClassifier(n_neighbors=5, metric=metric)
            clf.fit(xtr, y_train)
            preds = clf.predict(xte).tolist()
        else:
            preds = knn_predict_batch(xtr, y_train, xte, k=5, metric=metric)
        acc = accuracy_score(y_test, preds) * 100.0
        rows.append((label, acc, confusion_matrix(y_test, preds)))

    ks = [1, 3, 5, 7, 11, 15, 25]
    train_accs, test_accs = [], []
    for k in ks:
        clf = KNeighborsClassifier(n_neighbors=min(k, len(X_train_n)))
        clf.fit(X_train_n, y_train)
        train_accs.append(accuracy_score(y_train, clf.predict(X_train_n)) * 100.0)
        test_accs.append(accuracy_score(y_test, clf.predict(X_test_n)) * 100.0)

    return {
        "dataset": dataset_name,
        "features": feat_names,
        "targets": target_names,
        "comparison": rows,
        "ks": ks,
        "train_accs": train_accs,
        "test_accs": test_accs,
    }

def save_accuracy_chart(dataset_name="Iris", show_plot=True):
    import matplotlib.pyplot as plt

    res = run_experiments(dataset_name)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.plot(res["ks"], res["train_accs"], marker="o", label="Train Accuracy (K=1 overfits)")
    ax.plot(res["ks"], res["test_accs"], marker="s", label="Test Accuracy")
    ax.set_title(f"{dataset_name}: Accuracy vs K (Overfitting & Underfitting)")
    ax.set_xlabel("K")
    ax.set_ylabel("Accuracy (%)")
    ax.set_xticks(res["ks"])
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend()
    plt.tight_layout()

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), f"knn_{dataset_name.lower()}_chart.png")
    plt.savefig(out, dpi=140)
    if show_plot:
        plt.show()
    else:
        plt.close(fig)
    return out
