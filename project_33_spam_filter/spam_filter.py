import csv
import os
import random

from sklearn.metrics import accuracy_score, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier

SPAM_WORDS = ["free", "win", "winner", "cash", "prize", "urgent", "claim", "offer", "click", "bonus"]

def ensure_sms_dataset():
    data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
    os.makedirs(data_dir, exist_ok=True)
    path = os.path.join(data_dir, "sms_spam.csv")
    if os.path.isfile(path):
        return path

    rng = random.Random(42)
    spam_templates = [
        "FREE entry! Win {amt} CASH now! Click http://win.example.com",
        "URGENT: You are a WINNER! Claim your PRIZE http://claim.example.com",
        "Special OFFER: get FREE bonus cash today! http://offer.example.com",
        "WIN a brand new phone! Urgent click http://prize.example.com",
    ]
    ham_templates = [
        "Hey, are we still meeting at the library at 3pm?",
        "Please send me the lecture notes when you get home.",
        "Happy birthday! Wishing you a great year ahead.",
        "I am on my way, will be there in 10 minutes.",
        "Can you review my part of the AI project tonight?",
    ]
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["label", "text"])
        for i in range(240):
            if i % 2 == 0:
                msg = rng.choice(spam_templates).format(amt=rng.choice(["$500", "$1000", "5000 EGP"]))
                w.writerow(["spam", msg])
            else:
                w.writerow(["ham", rng.choice(ham_templates)])
    return path

def extract_features(text, active_words=SPAM_WORDS):
    lower = text.lower()
    word_feats = [1 if w in lower else 0 for w in active_words]
    has_link = 1 if ("http://" in lower or "https://" in lower or "www." in lower) else 0
    caps_ratio = sum(1 for ch in text if ch.isupper()) / max(1, len(text))
    length = len(text) / 100.0
    return word_feats + [has_link, caps_ratio, length]

def rule_kb_predict(text):

    lower = text.lower()
    has_link = "http://" in lower or "https://" in lower or "www." in lower
    matched_words = [w for w in SPAM_WORDS if w in lower]
    caps_ratio = sum(1 for ch in text if ch.isupper()) / max(1, len(text))

    if "free" in matched_words and has_link:
        return "spam", "IF contains 'free' AND contains link THEN spam"
    if ("win" in matched_words or "winner" in matched_words or "prize" in matched_words) and (has_link or caps_ratio > 0.2):
        return "spam", "IF win/prize keyword AND (link OR high caps) THEN spam"
    if "urgent" in matched_words and "claim" in matched_words:
        return "spam", "IF 'urgent' AND 'claim' THEN spam"
    if len(matched_words) == 0 and not has_link:
        return "ham", "IF no spam keywords AND no link THEN ham"
    return "uncertain", "Rules uncertain (no strong spam/ham rule fired)"

def hill_climbing_feature_selection(X_tr, y_tr, X_te, y_te):

    n_words = len(SPAM_WORDS)
    curr = [1] * n_words

    def score_mask(mask):
        cols = [i for i, m in enumerate(mask) if m] + [n_words, n_words + 1, n_words + 2]
        if not cols:
            return 0.0
        X1 = [[row[c] for c in cols] for row in X_tr]
        X2 = [[row[c] for c in cols] for row in X_te]
        clf = KNeighborsClassifier(n_neighbors=5).fit(X1, y_tr)
        return accuracy_score(y_te, clf.predict(X2)) * 100

    curr_acc = score_mask(curr)
    for _ in range(15):
        best_m, best_a = None, curr_acc
        for i in range(n_words):
            cand = curr[:]
            cand[i] = 1 - cand[i]
            a = score_mask(cand)
            if a > best_a:
                best_a, best_m = a, cand
        if best_m is None:
            break
        curr, curr_acc = best_m, best_a
    selected = [SPAM_WORDS[i] for i, m in enumerate(curr) if m]
    return selected, curr_acc

def run_experiments(show_plot=True):
    import matplotlib.pyplot as plt

    rows = []
    with open(ensure_sms_dataset(), "r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            rows.append((row["text"], 1 if row["label"] == "spam" else 0))

    texts = [r[0] for r in rows]
    y = [r[1] for r in rows]
    X = [extract_features(t) for t in texts]

    X_tr, X_te, y_tr, y_te, _, te_texts = train_test_split(X, y, texts, test_size=0.25, random_state=42, stratify=y)

    word_rates = {
        w: sum(1 for t, lbl in rows if lbl == 1 and w in t.lower()) - sum(1 for t, lbl in rows if lbl == 0 and w in t.lower())
        for w in SPAM_WORDS
    }

    ks = [1, 3, 5, 7, 11, 15]
    tr_accs, te_accs = [], []
    for k in ks:
        c = KNeighborsClassifier(n_neighbors=k).fit(X_tr, y_tr)
        tr_accs.append(accuracy_score(y_tr, c.predict(X_tr)) * 100)
        te_accs.append(accuracy_score(y_te, c.predict(X_te)) * 100)

    knn = KNeighborsClassifier(n_neighbors=5).fit(X_tr, y_tr)
    knn_preds = knn.predict(X_te).tolist()

    rule_preds, hybrid_preds = [], []
    for t, vec in zip(te_texts, X_te):
        r_lbl, _ = rule_kb_predict(t)
        rule_preds.append(1 if r_lbl == "spam" else 0)
        if r_lbl == "uncertain":
            hybrid_preds.append(int(knn.predict([vec])[0]))
        else:
            hybrid_preds.append(1 if r_lbl == "spam" else 0)

    selected_words, hc_acc = hill_climbing_feature_selection(X_tr, y_tr, X_te, y_te)

    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    ax.plot(ks, tr_accs, marker="o", label="Train Acc")
    ax.plot(ks, te_accs, marker="s", label="Test Acc")
    ax.set_title("Spam Filter KNN: Overfitting vs Underfitting")
    ax.set_xlabel("K")
    ax.set_ylabel("Accuracy (%)")
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend()
    plt.tight_layout()

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "spam_chart.png")
    plt.savefig(out, dpi=140)
    if show_plot:
        plt.show()
    else:
        plt.close(fig)

    return {
        "rule_acc": accuracy_score(y_te, rule_preds) * 100,
        "knn_acc": accuracy_score(y_te, knn_preds) * 100,
        "hybrid_acc": accuracy_score(y_te, hybrid_preds) * 100,
        "cm_hybrid": confusion_matrix(y_te, hybrid_preds),
        "word_rates": word_rates,
        "hc_words": selected_words,
        "hc_acc": hc_acc,
        "knn": knn,
        "chart": out,
    }
