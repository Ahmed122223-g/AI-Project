import csv
import os
import random

import pandas as pd
from sklearn.metrics import accuracy_score, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler

FEATURES = ["income", "debt", "age", "credit_score", "collateral"]

def ensure_loan_dataset():
    data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
    os.makedirs(data_dir, exist_ok=True)
    path = os.path.join(data_dir, "loans.csv")
    if os.path.isfile(path):
        return path

    rng = random.Random(42)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(FEATURES + ["approved"])
        for _ in range(220):
            inc = round(rng.uniform(1500, 12000), 0)
            debt = round(rng.uniform(0, 6000), 0)
            age = rng.randint(19, 65)
            cs = rng.randint(450, 820)
            col = round(rng.uniform(0, 15000), 0)
            approved = 1 if (inc >= 3500 and debt <= inc * 0.45 and age >= 21 and (cs >= 620 or col >= 5000)) else 0
            w.writerow([inc, debt, age, cs, col, approved])
    return path

def evaluate_policy_rules(customer):

    reasons = []
    unmet = []
    if customer["income"] < 3500:
        unmet.append("income >= 3500")
    if customer["debt"] > customer["income"] * 0.45:
        unmet.append("debt <= 45% of income")
    if customer["age"] < 21:
        unmet.append("age >= 21")
    if customer["credit_score"] < 620 and customer["collateral"] < 5000:
        unmet.append("credit_score >= 620 OR collateral >= 5000")

    if not unmet:
        reasons.append("IF income>=3500 AND debt<=0.45*income AND age>=21 AND (credit>=620 OR collateral>=5000) THEN Approved")
        return True, reasons, []
    return False, reasons, unmet

def what_if_hill_climbing(customer, max_steps=60):

    curr = dict(customer)
    if evaluate_policy_rules(curr)[0]:
        return curr, ["Already approved!"]

    def gap(c):
        g = max(0, 3500 - c["income"]) + max(0, c["debt"] - 0.45 * c["income"]) + max(0, 21 - c["age"]) * 500
        if c["credit_score"] < 620 and c["collateral"] < 5000:
            g += min((620 - c["credit_score"]) * 20, 5000 - c["collateral"])
        return g

    curr_g = gap(curr)
    for _ in range(max_steps):
        if evaluate_policy_rules(curr)[0]:
            break
        cands = [
            {**curr, "income": curr["income"] + 250},
            {**curr, "debt": max(0, curr["debt"] - 250)},
            {**curr, "credit_score": min(850, curr["credit_score"] + 20)},
            {**curr, "collateral": curr["collateral"] + 500},
            {**curr, "age": curr["age"] + 1},
        ]
        best = min(cands, key=gap)
        if gap(best) >= curr_g:
            break
        curr, curr_g = best, gap(best)

    changes = [f"{k}: {customer[k]} -> {curr[k]}" for k in FEATURES if curr[k] != customer[k]]
    return curr, changes

def run_experiments(show_plot=True):
    import matplotlib.pyplot as plt

    df = pd.read_csv(ensure_loan_dataset()).dropna()
    X = df[FEATURES].values
    y = df["approved"].values
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)

    scaler = StandardScaler()
    X_tr_n = scaler.fit_transform(X_tr)
    X_te_n = scaler.transform(X_te)

    rule_preds = [1 if evaluate_policy_rules(dict(zip(FEATURES, row)))[0] else 0 for row in X_te]
    ks = [1, 3, 5, 7, 11, 15]
    tr_accs, te_accs = [], []
    for k in ks:
        c = KNeighborsClassifier(n_neighbors=k).fit(X_tr_n, y_tr)
        tr_accs.append(accuracy_score(y_tr, c.predict(X_tr_n)) * 100)
        te_accs.append(accuracy_score(y_te, c.predict(X_te_n)) * 100)

    knn = KNeighborsClassifier(n_neighbors=5).fit(X_tr_n, y_tr)
    knn_preds = knn.predict(X_te_n)

    fig, ax = plt.subplots(figsize=(7.5, 4))
    ax.plot(ks, tr_accs, marker="o", label="Train Acc")
    ax.plot(ks, te_accs, marker="s", label="Test Acc")
    ax.set_title("Loan Advisor: KNN Overfitting vs Underfitting")
    ax.set_xlabel("K")
    ax.set_ylabel("Accuracy (%)")
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend()
    plt.tight_layout()

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "loan_knn_chart.png")
    plt.savefig(out, dpi=140)
    if show_plot:
        plt.show()
    else:
        plt.close(fig)

    return {
        "rule_acc": accuracy_score(y_te, rule_preds) * 100,
        "knn_acc": accuracy_score(y_te, knn_preds) * 100,
        "cm_knn": confusion_matrix(y_te, knn_preds),
        "knn": knn,
        "scaler": scaler,
        "y_tr": y_tr,
        "chart": out,
    }
