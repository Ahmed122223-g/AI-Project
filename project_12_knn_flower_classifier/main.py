import argparse

from knn_engine import predict_flower, run_full_experiments


def run_cli():
    for ds_name in ("Iris", "Wine"):
        res = run_full_experiments(ds_name)
        st = res["stats"]
        print(f"\n{ds_name} | {st['n_samples']} samples | {st['n_features']} features")
        print("Class distribution:", st["class_distribution"])
        print(f"Train: {len(res['X_train'])} | Test: {res['test_size']}")
        if ds_name == "Iris":
            iris = res
            for col in st["feature_stats"]:
                print(f"{col['name']:<20} min {col['min']:.1f}  mean {col['mean']:.2f}  max {col['max']:.1f}")

        print("\nAccuracy at K=5")
        for row in res["comparison"]:
            print(f"{row['label']:<34} {row['accuracy']:6.2f}%")

        print("\nConfusion matrix | Scratch, Euclidean, normalized, K=5")
        print("Actual / Pred".ljust(15), *[name.rjust(12) for name in res["target_names"]])
        for name, row in zip(res["target_names"], res["comparison"][2]["confusion_matrix"]):
            print(name.ljust(15), *[str(value).rjust(12) for value in row])

        print("\nNormalized Euclidean accuracy (%)")
        print("   K   Scratch train   Scratch test   sklearn test")
        for k, train, test, sk in zip(res["k_values"], res["train_accs"], res["test_accs"], res["sklearn_accs"]):
            print(f"{k:4} {train:15.2f} {test:14.2f} {sk:14.2f}")

    print("\nClassify an Iris flower | K=5, normalized Euclidean")
    print("Enter sepal length, sepal width, petal length and petal width in cm.")
    while True:
        try:
            values = input("Four numbers separated by spaces (Enter to skip): ").split()
            if not values:
                return
            result = predict_flower(iris, values)
        except EOFError:
            return
        except ValueError:
            print("Enter four positive, finite numbers, e.g. 5.9 3.0 4.8 1.8")
            continue
        print("Prediction:", iris["target_names"][result["predicted_class"]])
        return


def main():
    parser = argparse.ArgumentParser(description="Project 12: KNN Flower Classifier")
    parser.add_argument("--gui", action="store_true", help="Launch the standalone GUI")
    args = parser.parse_args()

    if args.gui:
        from gui import launch_gui
        launch_gui()
    else:
        run_cli()


if __name__ == "__main__":
    main()
