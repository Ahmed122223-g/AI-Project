import csv
import os
import random

FEATURE_COLS = ["area", "rooms", "location_score", "age"]
PRICE_COL = "price"
LABEL_COL = "category"

def default_data_path():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_dir, "data", "houses.csv")

def price_to_category(price, low_thresh=180000.0, high_thresh=340000.0):

    if price < low_thresh:
        return "cheap"
    if price < high_thresh:
        return "medium"
    return "expensive"

def load_houses_csv(path=None):

    if path is None:
        path = default_data_path()
    rows = []
    with open(path, "r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(dict(row))
    return rows

def clean_houses_data(raw_rows, clean=True):

    parsed = []
    seen = set()

    col_values = {col: [] for col in FEATURE_COLS + [PRICE_COL]}
    temp_rows = []
    for row in raw_rows:
        item = {}
        ok_all = True
        for col in FEATURE_COLS + [PRICE_COL]:
            val_str = str(row.get(col, "")).strip()
            if val_str == "" or val_str.lower() in ("nan", "none", "null"):
                item[col] = None
                ok_all = False
            else:
                try:
                    val = float(val_str)
                    item[col] = val
                    if val > 0:
                        col_values[col].append(val)
                except ValueError:
                    item[col] = None
                    ok_all = False
        if not clean:
            if ok_all:
                item[LABEL_COL] = price_to_category(item[PRICE_COL])
                parsed.append(item)
        else:
            temp_rows.append(item)

    if not clean:
        return parsed, {"raw": len(raw_rows), "kept": len(parsed), "dropped": len(raw_rows) - len(parsed)}

    medians = {}
    for col, vals in col_values.items():
        if vals:
            s = sorted(vals)
            mid = len(s) // 2
            medians[col] = s[mid] if len(s) % 2 == 1 else (s[mid - 1] + s[mid]) / 2.0
        else:
            medians[col] = 0.0

    filled = 0
    duplicates = 0
    outliers = 0
    for item in temp_rows:

        if item[PRICE_COL] is None or item[PRICE_COL] <= 0:
            outliers += 1
            continue
        for col in FEATURE_COLS:
            if item[col] is None:
                item[col] = medians[col]
                filled += 1

        if (
            item["area"] < 25 or item["area"] > 500
            or item["rooms"] < 1 or item["rooms"] > 12
            or item["location_score"] < 1 or item["location_score"] > 10
            or item["age"] < 0 or item["age"] > 100
            or item[PRICE_COL] < 30000 or item[PRICE_COL] > 1500000
        ):
            outliers += 1
            continue
        key = tuple(round(item[col], 2) for col in FEATURE_COLS + [PRICE_COL])
        if key in seen:
            duplicates += 1
            continue
        seen.add(key)
        item[LABEL_COL] = price_to_category(item[PRICE_COL])
        parsed.append(item)

    stats = {
        "raw": len(raw_rows),
        "kept": len(parsed),
        "imputed": filled,
        "duplicates_removed": duplicates,
        "outliers_removed": outliers,
    }
    return parsed, stats

def train_test_split_rows(rows, test_ratio=0.25, seed=42):

    data = list(rows)
    rng = random.Random(seed)
    rng.shuffle(data)
    split_idx = int(len(data) * (1.0 - test_ratio))
    return data[:split_idx], data[split_idx:]

def fit_minmax_scaler(train_rows, feature_cols=FEATURE_COLS):

    mins = {}
    maxs = {}
    for col in feature_cols:
        vals = [r[col] for r in train_rows]
        mins[col] = min(vals)
        maxs[col] = max(vals)
    return {"min": mins, "max": maxs, "cols": list(feature_cols)}

def transform_features(rows, scaler=None, feature_cols=FEATURE_COLS):

    vectors = []
    for r in rows:
        vec = []
        for col in feature_cols:
            v = float(r[col])
            if scaler is not None:
                lo = scaler["min"][col]
                hi = scaler["max"][col]
                v = (v - lo) / (hi - lo) if hi > lo else 0.0
            vec.append(v)
        vectors.append(vec)
    return vectors

def transform_single(feature_dict, scaler=None, feature_cols=FEATURE_COLS):

    return transform_features([feature_dict], scaler=scaler, feature_cols=feature_cols)[0]
