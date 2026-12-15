import os
import random

from sklearn.metrics import accuracy_score, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier

SYMPTOMS = [
    "fever", "cough", "sore_throat", "runny_nose", "sneezing",
    "body_aches", "fatigue", "headache", "nausea", "chills",
    "itchy_eyes", "shortness_of_breath",
]

HORN_RULES = [
    (("fever", "cough", "body_aches"), "Flu"),
    (("fever", "chills", "body_aches"), "Flu"),
    (("fever", "fatigue", "headache"), "Flu"),
    (("cough", "chills", "fatigue"), "Flu"),
    (("runny_nose", "sneezing", "sore_throat"), "Common Cold"),
    (("runny_nose", "cough"), "Common Cold"),
    (("sneezing", "sore_throat"), "Common Cold"),
    (("sore_throat", "fatigue", "headache"), "Common Cold"),
    (("sneezing", "itchy_eyes"), "Allergy"),
    (("runny_nose", "itchy_eyes"), "Allergy"),
    (("sneezing", "runny_nose", "itchy_eyes"), "Allergy"),
    (("sore_throat", "fever"), "Strep Throat"),
    (("sore_throat", "fever", "headache"), "Strep Throat"),
    (("sore_throat", "chills"), "Strep Throat"),
    (("headache", "nausea"), "Migraine"),
    (("headache", "fatigue", "nausea"), "Migraine"),
    (("fever", "cough", "shortness_of_breath"), "Bronchitis"),
    (("cough", "fatigue", "shortness_of_breath"), "Bronchitis"),
    (("fever", "nausea", "fatigue"), "Stomach Flu"),
    (("nausea", "chills", "body_aches"), "Stomach Flu"),
    (("fever", "nausea", "body_aches"), "Stomach Flu"),
    (("cough", "sore_throat", "fatigue"), "Common Cold"),
    (("fever", "headache", "chills"), "Flu"),
    (("itchy_eyes", "cough"), "Allergy"),
    (("shortness_of_breath", "itchy_eyes"), "Allergy"),
    (("headache", "sore_throat", "body_aches"), "Strep Throat"),
    (("fever", "shortness_of_breath", "chills"), "Bronchitis"),
    (("nausea", "headache", "fatigue"), "Migraine"),
    (("runny_nose", "fatigue", "sneezing"), "Common Cold"),
    (("fever", "cough", "fatigue"), "Flu"),
]

def detect_contradictions(rules=HORN_RULES):

    seen = {}
    contradictions = []
    for conds, concl in rules:
        key = frozenset(conds)
        if key in seen and seen[key] != concl:
            contradictions.append((sorted(key), seen[key], concl))
        seen[key] = concl
    return contradictions

def forward_chaining(active_symptoms):

    facts = set(active_symptoms)
    fired = []
    for conds, concl in HORN_RULES:
        if all(c in facts for c in conds):
            fired.append(f"IF {' AND '.join(conds)} THEN {concl}")
            return concl, fired
    return None, []

def backward_chaining(target_illness, active_symptoms):

    facts = set(active_symptoms)
    for conds, concl in HORN_RULES:
        if concl == target_illness:
            missing = [c for c in conds if c not in facts]
            if not missing:
                return True, f"Proved {target_illness} via: {' AND '.join(conds)}"
    return False, f"Cannot prove {target_illness} from current symptoms."

def generate_patient_dataset(n=240, seed=42):
    rng = random.Random(seed)
    profiles = {
        "Flu": ["fever", "cough", "body_aches", "fatigue", "chills"],
        "Common Cold": ["runny_nose", "sneezing", "sore_throat", "cough"],
        "Allergy": ["sneezing", "itchy_eyes", "runny_nose"],
        "Strep Throat": ["sore_throat", "fever", "headache", "chills"],
        "Migraine": ["headache", "nausea", "fatigue"],
        "Bronchitis": ["cough", "shortness_of_breath", "fever", "fatigue"],
        "Stomach Flu": ["nausea", "fever", "body_aches", "chills"],
    }
    X, y = [], []
    illnesses = list(profiles.keys())
    for i in range(n):
        ill = illnesses[i % len(illnesses)]
        vec = []
        for s in SYMPTOMS:
            prob = 0.8 if s in profiles[ill] else 0.08
            vec.append(1 if rng.random() < prob else 0)
        X.append(vec)
        y.append(ill)
    return X, y

def evaluate_systems(show_plot=True):
    import matplotlib.pyplot as plt

    X, y = generate_patient_dataset(280, seed=42)
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)

    knn = KNeighborsClassifier(n_neighbors=5).fit(X_tr, y_tr)
    knn_preds = knn.predict(X_te).tolist()

    kb_preds, hybrid_preds = [], []
    for vec in X_te:
        active = [SYMPTOMS[i] for i, v in enumerate(vec) if v == 1]
        diag, _ = forward_chaining(active)
        kb_preds.append(diag if diag else "Unknown")
        if diag:
            hybrid_preds.append(diag)
        else:
            hybrid_preds.append(knn.predict([vec])[0])

    acc_kb = accuracy_score(y_te, kb_preds) * 100
    acc_knn = accuracy_score(y_te, knn_preds) * 100
    acc_hyb = accuracy_score(y_te, hybrid_preds) * 100
    cm = confusion_matrix(y_te, hybrid_preds)

    fig, ax = plt.subplots(figsize=(7, 4.2))
    ax.bar(["KB Rules", "KNN (K=5)", "Hybrid (KB+KNN)"], [acc_kb, acc_knn, acc_hyb], color=["#0984E3", "#E17055", "#2ECC71"])
    ax.set_title("Medical Diagnosis (Educational): KB vs KNN vs Hybrid")
    ax.set_ylabel("Accuracy (%)")
    ax.set_ylim(0, 105)
    ax.grid(axis="y", linestyle="--", alpha=0.5)
    plt.tight_layout()

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "medical_comparison.png")
    plt.savefig(out, dpi=140)
    if show_plot:
        plt.show()
    else:
        plt.close(fig)

    return {
        "acc_kb": acc_kb,
        "acc_knn": acc_knn,
        "acc_hyb": acc_hyb,
        "cm": cm,
        "knn": knn,
        "X_tr": X_tr,
        "y_tr": y_tr,
        "chart": out,
    }
