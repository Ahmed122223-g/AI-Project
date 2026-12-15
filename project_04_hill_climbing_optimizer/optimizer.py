import math
import os
import random

SAFE_MATH = {
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "exp": math.exp,
    "sqrt": math.sqrt,
    "abs": abs,
    "pi": math.pi,
    "e": math.e,
}

def make_custom_fn(expr_str, dim=1):

    code = compile(expr_str, "<custom_fn>", "eval")

    def fn(*args):
        env = dict(SAFE_MATH)
        env["x"] = args[0]
        if dim == 2:
            env["y"] = args[1]
        try:
            val = float(eval(code, {"__builtins__": {}}, env))
            return val if math.isfinite(val) else -1e9
        except Exception:
            return -1e9

    return fn

FUNCTIONS = {
    "1D Single Peak: -(x-2)^2 + 10": {
        "dim": 1,
        "bounds": (-5.0, 9.0),
        "fn": lambda x: -((x - 2.0) ** 2) + 10.0,
        "global_max": 10.0,
    },
    "1D Local Maxima: x*sin(x)": {
        "dim": 1,
        "bounds": (0.0, 10.0),
        "fn": lambda x: x * math.sin(x),
        "global_max": 7.9167,
    },
    "1D Plateau: flat + peak": {
        "dim": 1,
        "bounds": (-6.0, 6.0),
        "fn": lambda x: 5.0 if 1.5 <= x <= 3.0 else (2.0 if x < 0 else 2.0 + max(0.0, 1.0 - abs(x - 0.5))),
        "global_max": 5.0,
    },
    "2D Multi-Peak: sin(x)+cos(y)": {
        "dim": 2,
        "bounds": (-4.0, 4.0),
        "fn": lambda x, y: math.sin(x) + math.cos(y) - 0.05 * (x * x + y * y),
        "global_max": 1.946,
    },
    "2D Bowl Peak: 10 - (x-1)^2 - (y+1)^2": {
        "dim": 2,
        "bounds": (-5.0, 5.0),
        "fn": lambda x, y: 10.0 - (x - 1.0) ** 2 - (y + 1.0) ** 2,
        "global_max": 10.0,
    },
}

def get_neighbors(point, step, bounds):
    lo, hi = bounds
    neighbors = []
    for i in range(len(point)):
        for delta in (-step, step):
            nxt = list(point)
            nxt[i] = max(lo, min(hi, nxt[i] + delta))
            if tuple(nxt) != point:
                neighbors.append(tuple(nxt))
    return neighbors

def steepest_ascent_hc(fn, dim, bounds, start=None, step=0.1, max_iters=200):
    lo, hi = bounds
    curr = start if start is not None else tuple(random.uniform(lo, hi) for _ in range(dim))
    curr_val = fn(*curr)
    path = [curr]
    history = [curr_val]

    for _ in range(max_iters):
        neighbors = get_neighbors(curr, step, bounds)
        best_n = max(neighbors, key=lambda p: fn(*p))
        best_v = fn(*best_n)
        if best_v <= curr_val:
            break
        curr, curr_val = best_n, best_v
        path.append(curr)
        history.append(curr_val)

    return {"best_point": curr, "best_value": curr_val, "path": path, "history": history, "steps": len(path) - 1}

def stochastic_hc(fn, dim, bounds, step=0.1, max_iters=200):
    lo, hi = bounds
    curr = tuple(random.uniform(lo, hi) for _ in range(dim))
    curr_val = fn(*curr)
    path = [curr]
    history = [curr_val]

    for _ in range(max_iters):
        better = [(n, fn(*n)) for n in get_neighbors(curr, step, bounds) if fn(*n) > curr_val]
        if not better:
            break
        curr, curr_val = random.choice(better)
        path.append(curr)
        history.append(curr_val)

    return {"best_point": curr, "best_value": curr_val, "path": path, "history": history, "steps": len(path) - 1}

def first_choice_hc(fn, dim, bounds, step=0.1, max_iters=200):
    lo, hi = bounds
    curr = tuple(random.uniform(lo, hi) for _ in range(dim))
    curr_val = fn(*curr)
    path = [curr]
    history = [curr_val]

    for _ in range(max_iters):
        moved = False
        for _ in range(20):
            nxt = list(curr)
            idx = random.randrange(dim)
            nxt[idx] = max(lo, min(hi, nxt[idx] + random.choice([-step, step])))
            nxt_t = tuple(nxt)
            v = fn(*nxt_t)
            if v > curr_val:
                curr, curr_val = nxt_t, v
                path.append(curr)
                history.append(curr_val)
                moved = True
                break
        if not moved:
            break

    return {"best_point": curr, "best_value": curr_val, "path": path, "history": history, "steps": len(path) - 1}

def random_restart_hc(fn, dim, bounds, restarts=15, step=0.1, max_iters=150):
    best_res = None
    best_so_far = -1e18
    history = []

    for _ in range(restarts):
        res = steepest_ascent_hc(fn, dim, bounds, step=step, max_iters=max_iters)
        for v in res["history"]:
            best_so_far = max(best_so_far, v)
            history.append(best_so_far)
        if best_res is None or res["best_value"] > best_res["best_value"]:
            best_res = res

    return {
        "best_point": best_res["best_point"],
        "best_value": best_res["best_value"],
        "path": best_res["path"],
        "history": history,
        "steps": len(history),
    }

def genetic_algorithm(fn, dim, bounds, pop_size=30, generations=60, mutation_rate=0.05, crossover_rate=0.8, bits=12):

    lo, hi = bounds
    chrom_len = dim * bits

    def decode(chrom):
        coords = []
        max_int = (1 << bits) - 1
        for d in range(dim):
            chunk = chrom[d * bits : (d + 1) * bits]
            val_int = int("".join(str(b) for b in chunk), 2)
            coords.append(lo + (val_int / max_int) * (hi - lo))
        return tuple(coords)

    population = [[random.randint(0, 1) for _ in range(chrom_len)] for _ in range(pop_size)]
    best_point = None
    best_val = -1e18
    history = []

    for _ in range(generations):
        scored = []
        for ind in population:
            pt = decode(ind)
            val = fn(*pt)
            scored.append((val, pt, ind))
            if val > best_val:
                best_val = val
                best_point = pt
        history.append(best_val)

        new_pop = []
        while len(new_pop) < pop_size:
            p1 = max(random.sample(scored, 3), key=lambda x: x[0])[2]
            p2 = max(random.sample(scored, 3), key=lambda x: x[0])[2]
            if random.random() < crossover_rate:
                cut = random.randint(1, chrom_len - 1)
                c1 = p1[:cut] + p2[cut:]
                c2 = p2[:cut] + p1[cut:]
            else:
                c1, c2 = p1[:], p2[:]
            for child in (c1, c2):
                for i in range(chrom_len):
                    if random.random() < mutation_rate:
                        child[i] = 1 - child[i]
                if len(new_pop) < pop_size:
                    new_pop.append(child)
        population = new_pop

    return {"best_point": best_point, "best_value": best_val, "path": [best_point], "history": history, "steps": generations}

def compare_100_runs(func_name, runs=100):

    spec = FUNCTIONS[func_name]
    fn, dim, bounds, gmax = spec["fn"], spec["dim"], spec["bounds"], spec["global_max"]
    algos = {
        "Steepest-Ascent": lambda: steepest_ascent_hc(fn, dim, bounds),
        "Stochastic HC": lambda: stochastic_hc(fn, dim, bounds),
        "First-Choice HC": lambda: first_choice_hc(fn, dim, bounds),
        "Random-Restart HC": lambda: random_restart_hc(fn, dim, bounds, restarts=10),
        "Genetic Algorithm": lambda: genetic_algorithm(fn, dim, bounds, pop_size=24, generations=40),
    }
    summary = []
    for name, runner in algos.items():
        hits = 0
        steps_list = []
        best_seen = -1e18
        for _ in range(runs):
            r = runner()
            if r["best_value"] >= gmax - 0.15:
                hits += 1
            best_seen = max(best_seen, r["best_value"])
            steps_list.append(r["steps"])
        summary.append({
            "name": name,
            "success_rate": 100.0 * hits / runs,
            "avg_steps": sum(steps_list) / runs,
            "best_val": best_seen,
        })
    return summary

def save_convergence_chart(func_name, show_plot=True):
    import matplotlib.pyplot as plt

    spec = FUNCTIONS[func_name]
    fn, dim, bounds = spec["fn"], spec["dim"], spec["bounds"]
    runs = {
        "Steepest-Ascent": steepest_ascent_hc(fn, dim, bounds),
        "Stochastic HC": stochastic_hc(fn, dim, bounds),
        "First-Choice HC": first_choice_hc(fn, dim, bounds),
        "Random-Restart HC": random_restart_hc(fn, dim, bounds, restarts=10),
        "GA (mut=0.05)": genetic_algorithm(fn, dim, bounds, mutation_rate=0.05),
        "GA (mut=0.15)": genetic_algorithm(fn, dim, bounds, mutation_rate=0.15),
    }

    fig, ax = plt.subplots(figsize=(8, 4.5))
    for label, res in runs.items():
        ax.plot(res["history"], label=f"{label} (best={res['best_value']:.2f})")
    ax.set_title(f"Best Value Over Time - {func_name}")
    ax.set_xlabel("Iteration / Generation")
    ax.set_ylabel("Function Value")
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend(fontsize=8)
    plt.tight_layout()

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "convergence_chart.png")
    plt.savefig(out, dpi=140)
    if show_plot:
        plt.show()
    else:
        plt.close(fig)
    return out
