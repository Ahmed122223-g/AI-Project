import csv
import math
import os
import random
from collections import Counter

import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import accuracy_score, confusion_matrix, mean_absolute_error
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier, KNeighborsRegressor
from sklearn.preprocessing import StandardScaler

FEATURES = ["study_hours", "attendance", "prev_grade", "sleep_hours", "assignments"]

def ensure_dataset():
    data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
    os.makedirs(data_dir, exist_ok=True)
    path = os.path.join(data_dir, "students.csv")
    if os.path.isfile(path):
        return path

    rng = random.Random(42)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(FEATURES + ["final_grade", "passed"])
        for _ in range(220):
            sh = round(rng.uniform(1, 10), 1)
            att = round(rng.uniform(50, 100), 1)
            prev = round(rng.uniform(40, 98), 1)
            slp = round(rng.uniform(4.5, 9.0), 1)
            asg = round(rng.uniform(30, 100), 1)
            grade = 0.35 * prev + 0.25 * att + 2.5 * sh + 0.15 * asg + rng.gauss(0, 4.5)
            grade = round(max(0.0, min(100.0, grade)), 1)
            passed = 1 if grade >= 60.0 else 0
            w.writerow([sh, att, prev, slp, asg, grade, passed])
    return path

def scratch_knn_predict(X_tr, y_tr, X_te, k=5, regression=False):
    preds = []
    for xq in X_te:
        dists = sorted((math.sqrt(sum((a - b) ** 2 for a, b in zip(xq, xt))), yt) for xt, yt in zip(X_tr, y_tr))
        top_k = [lbl for _, lbl in dists[:k]]
        if regression:
            preds.append(sum(top_k) / len(top_k))
        else:
            preds.append(Counter(top_k).most_common(1)[0][0])
    return preds

def run_experiments(show_plot=True):
    import matplotlib.pyplot as plt

    df = pd.read_csv(ensure_dataset()).dropna()
    X = df[FEATURES].values
    y_cls = df["passed"].values
    y_reg = df["final_grade"].values

    X_tr, X_te, yc_tr, yc_te, yr_tr, yr_te = train_test_split(
        X, y_cls, y_reg, test_size=0.25, random_state=42, stratify=y_cls
    )
    scaler = StandardScaler()
    X_tr_n = scaler.fit_transform(X_tr)
    X_te_n = scaler.transform(X_te)

    scr_cls = scratch_knn_predict(X_tr_n.tolist(), yc_tr.tolist(), X_te_n.tolist(), k=5, regression=False)
    sk_cls = KNeighborsClassifier(n_neighbors=5).fit(X_tr_n, yc_tr).predict(X_te_n)
    scr_reg = scratch_knn_predict(X_tr_n.tolist(), yr_tr.tolist(), X_te_n.tolist(), k=5, regression=True)
    sk_reg = KNeighborsRegressor(n_neighbors=5).fit(X_tr_n, yr_tr).predict(X_te_n)

    ks = [1, 3, 5, 7, 11, 15, 25]
    tr_accs, te_accs = [], []
    for k in ks:
        c = KNeighborsClassifier(n_neighbors=k).fit(X_tr_n, yc_tr)
        tr_accs.append(accuracy_score(yc_tr, c.predict(X_tr_n)) * 100)
        te_accs.append(accuracy_score(yc_te, c.predict(X_te_n)) * 100)

    base_acc = accuracy_score(yc_te, sk_cls) * 100
    feat_imp = {}
    for i, fname in enumerate(FEATURES):
        cols = [j for j in range(len(FEATURES)) if j != i]
        c = KNeighborsClassifier(n_neighbors=5).fit(X_tr_n[:, cols], yc_tr)
        drop = base_acc - accuracy_score(yc_te, c.predict(X_te_n[:, cols])) * 100
        feat_imp[fname] = drop

    km = KMeans(n_clusters=3, random_state=42, n_init=10).fit(X_tr_n)
    cluster_counts = Counter(km.labels_.tolist())

    fig, ax = plt.subplots(figsize=(8, 4.3))
    ax.plot(ks, tr_accs, marker="o", label="Train Accuracy")
    ax.plot(ks, te_accs, marker="s", label="Test Accuracy")
    ax.set_title("Student Performance: Accuracy vs K")
    ax.set_xlabel("K")
    ax.set_ylabel("Accuracy (%)")
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend()
    plt.tight_layout()

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "student_knn_chart.png")
    plt.savefig(out, dpi=140)
    if show_plot:
        plt.show()
    else:
        plt.close(fig)

    return {
        "scr_acc": accuracy_score(yc_te, scr_cls) * 100,
        "sk_acc": accuracy_score(yc_te, sk_cls) * 100,
        "scr_mae": mean_absolute_error(yr_te, scr_reg),
        "sk_mae": mean_absolute_error(yr_te, sk_reg),
        "cm": confusion_matrix(yc_te, sk_cls),
        "feat_imp": feat_imp,
        "clusters": dict(cluster_counts),
        "scaler": scaler,
        "X_tr_n": X_tr_n,
        "yc_tr": yc_tr,
        "yr_tr": yr_tr,
        "chart": out,
    }
