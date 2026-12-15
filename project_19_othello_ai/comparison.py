import os

from ai import HAND_TUNED_WEIGHTS, choose_move, play_game
from game import BLACK, WHITE, create_initial_board, player_name
from optimizer import WEIGHT_KEYS, run_genetic_algorithm, run_hill_climbing

def compare_search_algorithms(depth=2):

    board = create_initial_board()
    mm = choose_move(board, BLACK, algorithm="minimax", depth=depth, weights=HAND_TUNED_WEIGHTS)
    ab = choose_move(board, BLACK, algorithm="alphabeta", depth=depth, weights=HAND_TUNED_WEIGHTS)
    return [
        {"algorithm": f"Minimax (d={depth})", **mm},
        {"algorithm": f"Alpha-Beta (d={depth})", **ab},
    ]

def run_strategy_tournament(ga_weights, hc_weights, depth=1):

    players = {
        "Hand-Tuned": HAND_TUNED_WEIGHTS,
        "GA Evolved": ga_weights,
        "Hill Climbing": hc_weights,
    }
    stats = {
        name: {"wins": 0, "draws": 0, "losses": 0, "piece_diff": 0}
        for name in players
    }
    matches = []
    names = list(players.keys())

    for i in range(len(names)):
        for j in range(len(names)):
            if i == j:
                continue
            b_name, w_name = names[i], names[j]
            res = play_game(players[b_name], players[w_name], depth=depth)
            diff = res["black_score"] - res["white_score"]
            stats[b_name]["piece_diff"] += diff
            stats[w_name]["piece_diff"] -= diff
            if res["winner"] == BLACK:
                stats[b_name]["wins"] += 1
                stats[w_name]["losses"] += 1
            elif res["winner"] == WHITE:
                stats[w_name]["wins"] += 1
                stats[b_name]["losses"] += 1
            else:
                stats[b_name]["draws"] += 1
                stats[w_name]["draws"] += 1
            matches.append({
                "black": b_name,
                "white": w_name,
                "black_score": res["black_score"],
                "white_score": res["white_score"],
                "winner": player_name(res["winner"]),
            })

    return stats, matches

def print_search_table(results):
    print("\n=== Minimax vs Alpha-Beta (Opening Position) ===")
    print(f"{'Algorithm':<22} | {'Move':<8} | {'Nodes':<8} | {'Cutoffs':<8} | {'Time (ms)':<10}")
    print("-" * 68)
    for r in results:
        print(
            f"{r['algorithm']:<22} | {str(r['move']):<8} | {r['nodes']:<8} | "
            f"{r['cutoffs']:<8} | {r['time_ms']:<10.2f}"
        )

def print_weights_table(ga_weights, hc_weights):
    print("\n=== Strategy Weights Comparison ===")
    print(f"{'Weight':<12} | {'Hand-Tuned':<12} | {'GA Evolved':<12} | {'Hill Climb':<12}")
    print("-" * 56)
    for k in WEIGHT_KEYS:
        print(
            f"{k:<12} | {HAND_TUNED_WEIGHTS[k]:<12.2f} | "
            f"{ga_weights[k]:<12.2f} | {hc_weights[k]:<12.2f}"
        )

def print_tournament_table(stats, matches):
    print("\n=== Strategy Tournament (Round-Robin, Both Colors) ===")
    print(f"{'Strategy':<16} | {'Wins':<6} | {'Draws':<6} | {'Losses':<6} | {'Total Diff':<10}")
    print("-" * 56)
    for name, s in stats.items():
        print(f"{name:<16} | {s['wins']:<6} | {s['draws']:<6} | {s['losses']:<6} | {s['piece_diff']:<+10}")

    print("\nMatch Details:")
    for m in matches:
        print(f"  {m['black']} (X) {m['black_score']} - {m['white_score']} {m['white']} (O)  -> {m['winner']}")

def save_comparison_charts(ga_result, hc_result, stats, output_path=None, show_plot=False):

    import matplotlib
    if not show_plot:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if output_path is None:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        output_path = os.path.join(base_dir, "othello_comparison.png")

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))

    ax1 = axes[0]
    gens = list(range(1, len(ga_result["best_history"]) + 1))
    ax1.plot(gens, ga_result["best_history"], marker="o", label="GA Best Fitness", linewidth=2)
    ax1.plot(gens, ga_result["avg_history"], marker="s", linestyle="--", label="GA Avg Fitness")
    hc_x = [1 + i * (len(gens) - 1) / max(1, len(hc_result["best_history"]) - 1)
            for i in range(len(hc_result["best_history"]))]
    ax1.plot(hc_x, hc_result["best_history"], marker="^", alpha=0.85, label="Hill Climbing")
    ax1.set_title("Fitness Evolution (GA vs Hill Climbing)")
    ax1.set_xlabel("Generation (scaled)")
    ax1.set_ylabel("Fitness Score")
    ax1.grid(True, alpha=0.3)
    ax1.legend()

    ax2 = axes[1]
    names = list(stats.keys())
    wins = [stats[n]["wins"] for n in names]
    colors = ["#4c72b0", "#55a868", "#dd8452"]
    bars = ax2.bar(names, wins, color=colors)
    ax2.set_title("Tournament Wins (Round-Robin)")
    ax2.set_ylabel("Wins (out of 4 games)")
    ax2.set_ylim(0, 4.5)
    for bar, name in zip(bars, names):
        diff = stats[name]["piece_diff"]
        ax2.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.1,
            f"{int(bar.get_height())}W ({diff:+d})",
            ha="center",
            fontsize=9,
        )
    ax2.grid(True, axis="y", alpha=0.3)

    plt.tight_layout()
    plt.savefig(output_path, dpi=120)
    if show_plot:
        plt.show()
    plt.close(fig)
    return output_path

def run_full_benchmark(depth=2, pop_size=8, generations=6, show_plot=False):

    search_results = compare_search_algorithms(depth=depth)
    print_search_table(search_results)

    print("\nRunning Genetic Algorithm optimization...")
    ga_result = run_genetic_algorithm(pop_size=pop_size, generations=generations)
    print(f"GA Best Fitness: {ga_result['best_fitness']}")

    print("Running Hill Climbing optimization...")
    hc_result = run_hill_climbing(steps=generations * 2)
    print(f"Hill Climbing Best Fitness: {hc_result['best_fitness']}")

    print_weights_table(ga_result["best_weights"], hc_result["best_weights"])
    stats, matches = run_strategy_tournament(ga_result["best_weights"], hc_result["best_weights"], depth=1)
    print_tournament_table(stats, matches)

    chart_path = save_comparison_charts(ga_result, hc_result, stats, show_plot=show_plot)
    print(f"\nSaved comparison chart to: {chart_path}")
    return ga_result, hc_result, stats
