import math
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
    target_names = [str(name) for name in data.target_names]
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


def knn_predict_detailed(X_train, y_train, x_query, k=5, metric="euclidean"):
    if not 1 <= k <= len(X_train):
        raise ValueError("K must be between 1 and the training size.")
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
    highest = max(votes.values())
    # Break vote ties by class ID, as in scikit-learn.
    predicted_class = min(label for label in votes if votes[label] == highest)
    neighbors = [item[1] for item in k_nearest]

    return {
        "predicted_class": predicted_class,
        "neighbors": neighbors,
    }


def predict_flower(res, measurements, k=5, metric="euclidean", normalize=True):
    flower = [float(value) for value in measurements]
    if len(flower) != 4 or not all(math.isfinite(v) and v > 0 for v in flower):
        raise ValueError("Enter four positive, finite measurements in cm.")
    training = res["X_train"]
    if normalize:
        training = res["X_train_norm"]
        flower = transform_standardizer([flower], res["means"], res["stds"])[0]
    return knn_predict_detailed(training, res["y_train"], flower, k, metric)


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
        })

    k_values = [1, 3, 5, 7, 11, 15, 21, 31, 51, 75, len(X_train)]
    train_accs = []
    test_accs = []
    sklearn_accs = []
    for k in k_values:
        tr_preds = knn_predict_batch(X_train_norm, y_train, X_train_norm, k=k, metric="euclidean")
        te_preds = knn_predict_batch(X_train_norm, y_train, X_test_norm, k=k, metric="euclidean")
        train_accs.append(compute_accuracy(y_train, tr_preds))
        test_accs.append(compute_accuracy(y_test, te_preds))
        clf = KNeighborsClassifier(n_neighbors=k, metric="euclidean")
        clf.fit(X_train_norm, y_train)
        sklearn_accs.append(clf.score(X_test_norm, y_test) * 100)

    return {
        "dataset": dataset_name,
        "feature_names": feature_names,
        "target_names": target_names,
        "stats": stats,
        "X_train": X_train,
        "y_train": y_train,
        "test_size": len(y_test),
        "X_train_norm": X_train_norm,
        "means": means,
        "stds": stds,
        "comparison": comparison,
        "k_values": k_values,
        "train_accs": train_accs,
        "test_accs": test_accs,
        "sklearn_accs": sklearn_accs,
    }
