import argparse

from knn_engine import (
    knn_predict_detailed,
    run_full_experiments,
    save_report_charts,
    transform_standardizer,
)

def print_section(title):
    print("\n" + "=" * 72)
    print(f"  {title}")
    print("=" * 72)

def print_step_by_step_sample(res):

    sample_raw = [5.9, 3.0, 4.8, 1.8]
    sample_norm = transform_standardizer([sample_raw], res["means"], res["stds"])[0]

    raw_rounded = []
    for v in sample_raw:
        raw_rounded.append(round(v, 2))

    norm_rounded = []
    for v in sample_norm:
        norm_rounded.append(round(v, 3))

    print_section("STEP-BY-STEP KNN PREDICTION TRACE (Sample Iris Flower)")
    print(f"1. Raw Input Features:        {raw_rounded}")
    print(f"2. Normalized (Z-score):      {norm_rounded}")
    print("3. Computing Euclidean Distance to all training samples & sorting...")

    trace = knn_predict_detailed(
        res["X_train_norm"],
        res["y_train"],
        sample_norm,
        k=5,
        metric="euclidean",
        target_names=res["target_names"],
    )

    print("\n4. Top K=5 Nearest Neighbors:")
    print(f"   {'Rank':<6} {'TrainIdx':<10} {'Distance':>10}   {'Species'}")
    print("   " + "-" * 42)
    for nb in trace["neighbors"]:
        print(f"   {nb['rank']:<6} {nb['train_index']:<10} {nb['distance']:>10.4f}   {nb['species']}")

    print(f"\n5. Majority Vote Tally: {trace['vote_breakdown']}")
    print(f"6. Final Prediction:    {trace['predicted_name'].upper()} (Confidence: {trace['confidence']:.1f}%)")

def run_cli(save_charts=False):
    for ds_name in ("Iris", "Wine"):
        res = run_full_experiments(ds_name, k_default=5)
        st = res["stats"]

        print_section(f"DATASET: {ds_name} ({st['n_samples']} samples, {st['n_features']} features)")
        print("Class Distribution:", st["class_distribution"])
        print(f"Train Split: {len(res['X_train'])} samples | Test Split: {len(res['X_test'])} samples")

        print("\nFeature Summary (First 4 features):")
        print(f"  {'Feature':<32} {'Min':>7} {'Max':>7} {'Mean':>8} {'Std':>8}")
        print("  " + "-" * 66)
        for fs in st["feature_stats"][:4]:
            print(f"  {fs['name']:<32} {fs['min']:>7.2f} {fs['max']:>7.2f} {fs['mean']:>8.2f} {fs['std']:>8.2f}")

        print("\n--- Model Comparison (K=5) ---")
        print(f"  {'Configuration':<32} {'Accuracy':>10}")
        print("  " + "-" * 44)
        for row in res["comparison"]:
            print(f"  {row['label']:<32} {row['accuracy']:>9.2f}%")

        print("\n--- Confusion Matrix (Scratch KNN, Euclidean, Normalized) ---")
        names = res["target_names"]
        cm = res["comparison"][2]["confusion_matrix"]
        header = "  " + f"{'Actual \\ Pred':<16}"
        for n in names:
            header = header + f"{n[:10]:>12}"
        print(header)
        for i in range(len(cm)):
            row = cm[i]
            row_text = "  " + f"{names[i][:15]:<16}"
            for val in row:
                row_text = row_text + f"{val:>12}"
            print(row_text)

        print("\n--- Overfitting (K=1) vs Underfitting (Large K) ---")
        print(f"  {'K':<5} {'Train Acc':>12} {'Test Acc':>12}   {'Diagnosis'}")
        print("  " + "-" * 52)
        for i in range(len(res["k_values"])):
            k = res["k_values"][i]
            tr = res["train_accs"][i]
            te = res["test_accs"][i]
            if k == 1:
                note = "Overfitting (memorizes train)"
            elif k == res["best_k"]:
                note = "Best K"
            elif k >= 25:
                note = "Underfitting"
            else:
                note = ""
            print(f"  {k:<5} {tr:>11.2f}% {te:>11.2f}%   {note}")

        if ds_name == "Iris":
            print_step_by_step_sample(res)

        if save_charts:
            chart_path = save_report_charts(ds_name, show_plot=False)
            print(f"\nSaved report chart to: {chart_path}")

def main():
    parser = argparse.ArgumentParser(description="Project 12: KNN Flower Classifier")
    parser.add_argument("--gui", action="store_true", help="Launch the standalone GUI")
    parser.add_argument("--save-charts", action="store_true", help="Save static PNG charts")
    args = parser.parse_args()

    if args.gui:
        from gui import launch_gui
        launch_gui()
    else:
        run_cli(save_charts=args.save_charts)

if __name__ == "__main__":
    main()
