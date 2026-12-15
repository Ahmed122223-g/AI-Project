import os

from facts_kb import format_fact, generate_synthetic_family
from rules import backward_chaining, forward_chaining

def print_inference_comparison(fc_res, bc_res, goal):

    print("\n=== Inference Method Comparison ===")
    print(f"Query: {format_fact(goal)}")
    print(f"{'Method':<22} | {'Proven':<8} | {'Facts/Visited':<15} | {'Time (ms)':<10}")
    print("-" * 64)
    fc_proven = "YES" if goal in fc_res["facts"] else "NO"
    bc_proven = "YES" if bc_res["proven"] else "NO"
    print(
        f"{'Forward Chaining':<22} | {fc_proven:<8} | {len(fc_res['facts']):<15} | {fc_res['time_ms']:<10.3f}"
    )
    print(
        f"{'Backward Chaining':<22} | {bc_proven:<8} | {bc_res['visited_goals']:<15} | {bc_res['time_ms']:<10.3f}"
    )

def run_runtime_benchmark(show_plot=False, save_path=None):

    import matplotlib
    if not show_plot:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    sizes = [2, 4, 6, 8, 10, 12]
    fact_counts = []
    fc_times = []
    bc_times = []

    for n in sizes:
        kb = generate_synthetic_family(num_families=n)
        fact_counts.append(len(kb.facts))
        fc = forward_chaining(kb.facts)
        fc_times.append(fc["time_ms"])
        goal = ("grandfather", "gp_0", "c1_0")
        bc = backward_chaining(kb.facts, goal)
        bc_times.append(bc["time_ms"])

    print("\n=== Runtime vs Family Size Benchmark ===")
    print(f"{'Family Units':<13} | {'Base Facts':<11} | {'FC Time (ms)':<13} | {'BC Time (ms)':<13}")
    print("-" * 58)
    for n, fcount, fct, bct in zip(sizes, fact_counts, fc_times, bc_times):
        print(f"{n:<13} | {fcount:<11} | {fct:<13.3f} | {bct:<13.3f}")

    if save_path is None:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        save_path = os.path.join(base_dir, "runtime_benchmark.png")

    fig, ax = plt.subplots(figsize=(8, 4.8))
    ax.plot(fact_counts, fc_times, marker="o", linewidth=2, color="#2563eb", label="Forward Chaining (all facts)")
    ax.plot(fact_counts, bc_times, marker="s", linewidth=2, color="#16a34a", label="Backward Chaining (single query)")
    ax.set_title("Family Relations Reasoner: Runtime vs Family Size")
    ax.set_xlabel("Number of Base Facts")
    ax.set_ylabel("Runtime (ms)")
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend()
    plt.tight_layout()
    plt.savefig(save_path, dpi=140)
    if show_plot:
        plt.show()
    plt.close(fig)
    print(f"Saved chart to: {save_path}")
    return save_path
