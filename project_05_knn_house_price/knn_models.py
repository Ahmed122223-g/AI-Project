import math
from collections import Counter

try:
    from sklearn.neighbors import KNeighborsClassifier, KNeighborsRegressor
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False

def euclidean_distance(a, b):
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))

def manhattan_distance(a, b):
    return sum(abs(x - y) for x, y in zip(a, b))

def get_distance_fn(metric="euclidean"):
    if metric.lower() == "manhattan":
        return manhattan_distance
    return euclidean_distance

def find_k_nearest(X_train, query_vec, k=5, metric="euclidean"):

    dist_fn = get_distance_fn(metric)
    dists = [(dist_fn(x, query_vec), idx) for idx, x in enumerate(X_train)]
    dists.sort(key=lambda pair: pair[0])
    return dists[: max(1, min(k, len(dists)))]

def knn_predict_regression_one(X_train, y_train, query_vec, k=5, metric="euclidean"):

    neighbors = find_k_nearest(X_train, query_vec, k=k, metric=metric)
    pred = sum(y_train[idx] for _, idx in neighbors) / len(neighbors)
    return pred, neighbors

def knn_predict_regression(X_train, y_train, X_test, k=5, metric="euclidean"):
    preds = []
    for vec in X_test:
        p, _ = knn_predict_regression_one(X_train, y_train, vec, k=k, metric=metric)
        preds.append(p)
    return preds

def knn_predict_classification_one(X_train, y_train, query_vec, k=5, metric="euclidean"):

    neighbors = find_k_nearest(X_train, query_vec, k=k, metric=metric)
    votes = Counter(y_train[idx] for _, idx in neighbors)

    max_votes = max(votes.values())
    tied = {lbl for lbl, cnt in votes.items() if cnt == max_votes}
    for _, idx in neighbors:
        if y_train[idx] in tied:
            return y_train[idx], neighbors
    return neighbors[0][1], neighbors

def knn_predict_classification(X_train, y_train, X_test, k=5, metric="euclidean"):
    preds = []
    for vec in X_test:
        p, _ = knn_predict_classification_one(X_train, y_train, vec, k=k, metric=metric)
        preds.append(p)
    return preds

def sklearn_knn_regression(X_train, y_train, X_test, k=5, metric="euclidean"):
    if not SKLEARN_AVAILABLE:
        return None
    sk_metric = "manhattan" if metric.lower() == "manhattan" else "euclidean"
    model = KNeighborsRegressor(n_neighbors=k, metric=sk_metric)
    model.fit(X_train, y_train)
    return [float(v) for v in model.predict(X_test)]

def sklearn_knn_classification(X_train, y_train, X_test, k=5, metric="euclidean"):
    if not SKLEARN_AVAILABLE:
        return None
    sk_metric = "manhattan" if metric.lower() == "manhattan" else "euclidean"
    model = KNeighborsClassifier(n_neighbors=k, metric=sk_metric)
    model.fit(X_train, y_train)
    return list(model.predict(X_test))

def regression_metrics(y_true, y_pred):

    n = len(y_true)
    mae = sum(abs(a - b) for a, b in zip(y_true, y_pred)) / n
    mse = sum((a - b) ** 2 for a, b in zip(y_true, y_pred)) / n
    rmse = math.sqrt(mse)
    mean_y = sum(y_true) / n
    ss_tot = sum((a - mean_y) ** 2 for a in y_true)
    ss_res = sum((a - b) ** 2 for a, b in zip(y_true, y_pred))
    r2 = 1.0 - (ss_res / ss_tot) if ss_tot > 0 else 0.0
    return {"MAE": mae, "RMSE": rmse, "R2": r2}

def classification_accuracy(y_true, y_pred):
    if not y_true:
        return 0.0
    correct = sum(1 for a, b in zip(y_true, y_pred) if a == b)
    return correct / len(y_true)

def confusion_matrix_dict(y_true, y_pred, labels=("cheap", "medium", "expensive")):

    matrix = {actual: {pred: 0 for pred in labels} for actual in labels}
    for a, p in zip(y_true, y_pred):
        if a in matrix and p in matrix[a]:
            matrix[a][p] += 1
    return matrix
