import os

from algorithms import alphabeta_trace, minimax_trace
from tree_model import generate_random_tree, reorder_tree

def print_comparison_table(results):

    print("\n=== Comparison Table: Minimax vs Alpha-Beta & Move Ordering ===")
    header = f"{'Algorithm / Ordering':<28} | {'Root Val':>8} | {'Leaves Eval':>11} | {'Total':>5} | {'Pruned %':>8} | {'Time (ms)':>9}"
    print("-" * len(header))
    print(header)
    print("-" * len(header))
    for r in results:
        total = r["total_leaves"]
        eval_n = r["evaluated_leaves"]
        pruned_pct = ((total - eval_n) / total * 100.0) if total else 0.0
        print(
            f"{r['label']:<28} | {r['value']:>8} | {eval_n:>11} | {total:>5} | {pruned_pct:>7.1f}% | {r['time_ms']:>9.3f}"
        )
    print("-" * len(header))

def run_benchmark(depths=(2, 3, 4, 5, 6), branching=2, seed=42, show_plot=True):

    import matplotlib

    if not show_plot:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    mm_counts = []
    ab_rand_counts = []
    ab_opt_counts = []

    print(f"\n=== Benchmark: Evaluated Leaves vs Depth (branching={branching}) ===")
    print(f"{'Depth':>5} | {'Total Leaves':>12} | {'Minimax':>8} | {'AB Random':>9} | {'AB Optimal':>10}")
    print("-" * 58)

    for d in depths:
        tree = generate_random_tree(depth=d, branching=branching, seed=seed + d)
        mm = minimax_trace(tree["root"])
        ab_rand = alphabeta_trace(tree["root"])
        opt_tree = reorder_tree(tree, ordering="best")
        ab_opt = alphabeta_trace(opt_tree["root"])

        mm_counts.append(mm["evaluated_leaves"])
        ab_rand_counts.append(ab_rand["evaluated_leaves"])
        ab_opt_counts.append(ab_opt["evaluated_leaves"])

        print(
            f"{d:>5} | {branching**d:>12} | {mm['evaluated_leaves']:>8} | "
            f"{ab_rand['evaluated_leaves']:>9} | {ab_opt['evaluated_leaves']:>10}"
        )

    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "benchmark_minimax.png")
    plt.figure(figsize=(8, 5))
    plt.plot(depths, mm_counts, marker="o", linewidth=2, label="Minimax (No Pruning)")
    plt.plot(depths, ab_rand_counts, marker="s", linewidth=2, label="Alpha-Beta (Random Order)")
    plt.plot(depths, ab_opt_counts, marker="^", linewidth=2, label="Alpha-Beta (Optimal Order)")
    plt.title(f"Evaluated Leaves vs Tree Depth (Branching Factor = {branching})")
    plt.xlabel("Tree Depth")
    plt.ylabel("Evaluated Leaf Nodes")
    plt.yscale("log")
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    print(f"\nSaved benchmark chart to: {out_path}")

    if show_plot:
        plt.show()
    else:
        plt.close()

    return out_path
