import os
import random
import time

def conflicts(state):

    n = len(state)
    rows = {}
    d1 = {}
    d2 = {}
    for c, r in enumerate(state):
        rows[r] = rows.get(r, 0) + 1
        d1[r - c] = d1.get(r - c, 0) + 1
        d2[r + c] = d2.get(r + c, 0) + 1
    total = 0
    for counts in (rows, d1, d2):
        for k in counts.values():
            total += k * (k - 1) // 2
    return total

def random_state(n):
    return [random.randrange(n) for _ in range(n)]

def solve_hc(n, variant="random_restart", max_steps=300, trace=None):
    t0 = time.perf_counter()
    curr = random_state(n)
    curr_h = conflicts(curr)
    history = [curr_h]
    if trace is not None: trace.append(curr[:])
    steps = 0

    for _ in range(max_steps):
        if curr_h == 0:
            break
        steps += 1

        if variant in ("steepest", "random_restart"):

            best_h = curr_h
            best_cands = []
            cols = list(range(n))
            random.shuffle(cols)
            for c in cols[: min(n, 25)]:
                orig = curr[c]
                for r in range(n):
                    if r != orig:
                        curr[c] = r
                        h = conflicts(curr)
                        if h < best_h:
                            best_h = h
                            best_cands = [(c, r)]
                        elif h == best_h:
                            best_cands.append((c, r))
                curr[c] = orig
            if best_h < curr_h and best_cands:
                c, r = random.choice(best_cands)
                curr[c] = r
                curr_h = best_h
            elif variant == "random_restart":
                curr = random_state(n)
                curr_h = conflicts(curr)
            else:
                break

        elif variant == "stochastic":
            better = []
            for _ in range(min(40, n * 2)):
                c = random.randrange(n)
                r = random.randrange(n)
                if r != curr[c]:
                    orig = curr[c]
                    curr[c] = r
                    h = conflicts(curr)
                    if h < curr_h:
                        better.append((c, r, h))
                    curr[c] = orig
            if not better:
                break
            c, r, curr_h = random.choice(better)
            curr[c] = r

        elif variant == "first_choice":
            moved = False
            for _ in range(min(60, n * 3)):
                c = random.randrange(n)
                r = random.randrange(n)
                if r != curr[c]:
                    orig = curr[c]
                    curr[c] = r
                    h = conflicts(curr)
                    if h < curr_h:
                        curr_h = h
                        moved = True
                        break
                    curr[c] = orig
            if not moved:
                break

        history.append(curr_h)
        if trace is not None: trace.append(curr[:])

    return {"name": f"HC ({variant})", "state": curr, "conflicts": curr_h, "solved": curr_h == 0, "steps": steps, "history": history, "ms": (time.perf_counter() - t0) * 1000}

def solve_ga(n, pop_size=40, mutation_rate=0.2, crossover_type="single", max_gens=250, trace=None):
    t0 = time.perf_counter()
    pop = [random_state(n) for _ in range(pop_size)]
    history = []

    for gen in range(1, max_gens + 1):
        scored = [(conflicts(ind), ind) for ind in pop]
        scored.sort(key=lambda x: x[0])
        best_h, best_ind = scored[0]
        history.append(best_h)
        if trace is not None: trace.append(best_ind[:])
        if best_h == 0:
            return {"name": "Genetic Algorithm", "state": best_ind, "conflicts": 0, "solved": True, "steps": gen, "history": history, "ms": (time.perf_counter() - t0) * 1000}

        new_pop = [best_ind[:]]
        while len(new_pop) < pop_size:
            p1 = min(random.sample(scored, 3), key=lambda x: x[0])[1]
            p2 = min(random.sample(scored, 3), key=lambda x: x[0])[1]
            if crossover_type == "multi" and n > 3:
                c1, c2 = sorted(random.sample(range(1, n), 2))
                child = p1[:c1] + p2[c1:c2] + p1[c2:]
            else:
                cut = random.randint(1, n - 1)
                child = p1[:cut] + p2[cut:]
            if random.random() < mutation_rate:
                child[random.randrange(n)] = random.randrange(n)
            new_pop.append(child)
        pop = new_pop

    return {"name": "Genetic Algorithm", "state": scored[0][1], "conflicts": scored[0][0], "solved": False, "steps": max_gens, "history": history, "ms": (time.perf_counter() - t0) * 1000}

def save_conflicts_chart(n=16, show_plot=True):
    import matplotlib.pyplot as plt

    runs = [
        solve_hc(n, "steepest"),
        solve_hc(n, "stochastic"),
        solve_hc(n, "first_choice"),
        solve_hc(n, "random_restart"),
        solve_ga(n),
    ]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    for r in runs:
        ax.plot(r["history"], label=f"{r['name']} (final={r['conflicts']})")
    ax.set_title(f"{n}-Queens: Conflicts Over Time")
    ax.set_xlabel("Step / Generation")
    ax.set_ylabel("Attacking Pairs")
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend(fontsize=8)
    plt.tight_layout()

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "n_queens_chart.png")
    plt.savefig(out, dpi=140)
    if show_plot:
        plt.show()
    else:
        plt.close(fig)
    return out
