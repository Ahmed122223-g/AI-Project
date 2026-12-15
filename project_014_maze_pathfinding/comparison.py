import os

from algorithms import ALGORITHMS, run_all_algorithms
from maze import find_start_and_goal, generate_random_maze

def format_comparison_table(results):
    header = (
        f"{'Algorithm':<25} {'Found':<6} {'Length':>7} "
        f"{'Cost':>7} {'Expanded':>10} {'Time (ms)':>11}"
    )
    divider = "-" * len(header)
    lines = [header, divider]

    for r in results:
        found_text = "Yes" if r["found"] else "No"
        lines.append(
            f"{r['name']:<25} {found_text:<6} {r['path_length']:>7} "
            f"{r['path_cost']:>7} {r['expanded_nodes']:>10} {r['time_ms']:>11.3f}"
        )

    return "\n".join(lines)

def print_comparison_table(results):
    print("\n" + format_comparison_table(results))

def format_heuristic_analysis(results):
    by_name = {r["name"]: r for r in results}
    optimal_result = by_name.get("UCS")
    optimal_cost = optimal_result["path_cost"] if optimal_result and optimal_result["found"] else None

    lines = [
        "=== A* Heuristic Optimality Analysis ===",
        f"Optimal path cost (from UCS): {optimal_cost if optimal_cost is not None else 'No path'}",
        "",
    ]

    heuristic_names = [
        "A*",
        "A* (Euclidean)",
        "A* (Non-Admissible 3x)",
    ]

    for name in heuristic_names:
        r = by_name.get(name)
        if not r or not r["found"]:
            lines.append(f"- {name}: No path found")
            continue

        is_optimal = (optimal_cost is not None and r["path_cost"] == optimal_cost)
        status = "OPTIMAL" if is_optimal else f"NOT OPTIMAL (+{r['path_cost'] - optimal_cost} extra cost)"
        lines.append(
            f"- {name}: cost={r['path_cost']}, expanded={r['expanded_nodes']}, "
            f"time={r['time_ms']:.3f} ms -> {status}"
        )

    lines.append("")
    lines.append("Why this happens:")
    lines.append("1. Manhattan (|dr| + |dc|): Admissible & consistent on 4-dir grids (min step cost = 1).")
    lines.append("   Always finds the optimal path and usually expands fewer nodes than Euclidean.")
    lines.append("2. Euclidean (sqrt(dr^2 + dc^2)): Also admissible & consistent, so always optimal.")
    lines.append("   Slightly smaller estimate than Manhattan, so it expands slightly more nodes.")
    lines.append("3. Non-Admissible (3 * Manhattan): Overestimates true cost h(n) > h*(n).")
    lines.append("   Runs faster with fewer expanded nodes, but can lock in a suboptimal path first.")

    return "\n".join(lines)

def run_benchmark_10_mazes(save_path=None, show_plot=True):
    import matplotlib.pyplot as plt

    sizes = [7, 9, 11, 13, 15, 17, 19, 21, 23, 25]

    algo_names = list(ALGORITHMS.keys())
    ids_max_size = 13

    metrics = {
        name: {"expanded": [], "cost": [], "length": [], "time": [], "sizes": []}
        for name in algo_names
    }

    print(f"\nRunning benchmark across {len(sizes)} mazes (sizes {sizes[0]}x{sizes[0]} to {sizes[-1]}x{sizes[-1]})...")

    for i, size in enumerate(sizes):
        grid = generate_random_maze(
            rows=size,
            cols=size,
            wall_prob=0.22,
            mud_prob=0.12,
            water_prob=0.08,
            seed=100 + i,
        )
        start, goal = find_start_and_goal(grid)
        include_ids = size <= ids_max_size
        results = run_all_algorithms(grid, start, goal, include_ids=include_ids)

        for r in results:
            name = r["name"]
            metrics[name]["sizes"].append(size)
            metrics[name]["expanded"].append(r["expanded_nodes"])
            metrics[name]["cost"].append(r["path_cost"])
            metrics[name]["length"].append(r["path_length"])
            metrics[name]["time"].append(r["time_ms"])

    print("\n=== Average Results Over 10 Mazes ===")
    header = f"{'Algorithm':<25} {'Mazes':>6} {'Avg Len':>9} {'Avg Cost':>10} {'Avg Exp':>10} {'Avg ms':>10}"
    print(header)
    print("-" * len(header))
    for name in algo_names:
        m = metrics[name]
        count = len(m["sizes"])
        if count == 0:
            continue
        print(
            f"{name:<25} {count:>6} "
            f"{sum(m['length']) / count:>9.1f} "
            f"{sum(m['cost']) / count:>10.1f} "
            f"{sum(m['expanded']) / count:>10.1f} "
            f"{sum(m['time']) / count:>10.3f}"
        )
    print(f"(Note: IDS ran on sizes up to {ids_max_size}x{ids_max_size} to avoid very slow runs.)")

    fig, axes = plt.subplots(2, 2, figsize=(13, 9))
    fig.suptitle("Maze Pathfinding Comparison Across 10 Mazes", fontsize=15, fontweight="bold")

    plot_configs = [
        (axes[0, 0], "expanded", "Expanded Nodes vs Maze Size", "Expanded Nodes"),
        (axes[0, 1], "cost", "Path Cost vs Maze Size", "Path Cost"),
        (axes[1, 0], "length", "Path Length (Steps) vs Maze Size", "Path Length"),
        (axes[1, 1], "time", "Running Time (ms) vs Maze Size", "Time (ms)"),
    ]

    for ax, key, title, ylabel in plot_configs:
        for name in algo_names:
            m = metrics[name]
            if m["sizes"]:
                ax.plot(m["sizes"], m[key], marker="o", linewidth=1.8, markersize=4, label=name)
        ax.set_title(title)
        ax.set_xlabel("Maze Size (N x N)")
        ax.set_ylabel(ylabel)
        ax.grid(True, linestyle="--", alpha=0.5)
        ax.set_xticks(sizes)

    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=3, fontsize=9)
    plt.tight_layout(rect=[0, 0.08, 1, 0.95])

    if save_path is None:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        save_path = os.path.join(base_dir, "benchmark_comparison.png")

    plt.savefig(save_path, dpi=150)
    print(f"\nSaved comparison chart to: {save_path}")

    if show_plot:
        plt.show()
    else:
        plt.close(fig)

    return metrics, save_path
