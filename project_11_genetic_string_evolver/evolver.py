import os
import random
import string
import time

CHARSET = string.ascii_letters + string.digits + " !.,?"

def fitness(candidate, target):
    return sum(1 for a, b in zip(candidate, target) if a == b)

def random_string(length):
    return "".join(random.choice(CHARSET) for _ in range(length))

def evolve_ga(target, pop_size=80, mutation_rate=0.04, crossover_type="single", max_gens=500):
    t0 = time.perf_counter()
    n = len(target)
    pop = [random_string(n) for _ in range(pop_size)]
    best_hist, avg_hist = [], []

    for gen in range(1, max_gens + 1):
        scored = [(fitness(s, target), s) for s in pop]
        scored.sort(reverse=True)
        best_fit, best_str = scored[0]
        avg_fit = sum(f for f, _ in scored) / pop_size
        best_hist.append(best_fit)
        avg_hist.append(avg_fit)

        if best_str == target:
            return {"name": f"GA ({crossover_type})", "found": True, "gens": gen, "best": best_str, "best_hist": best_hist, "avg_hist": avg_hist, "time_ms": (time.perf_counter() - t0) * 1000}

        new_pop = [best_str]
        while len(new_pop) < pop_size:
            p1 = max(random.sample(scored, 4))[1]
            p2 = max(random.sample(scored, 4))[1]
            if n > 2 and crossover_type == "multi":
                c1, c2 = sorted(random.sample(range(1, n), 2))
                child = list(p1[:c1] + p2[c1:c2] + p1[c2:])
            elif n > 1:
                cut = random.randint(1, n - 1)
                child = list(p1[:cut] + p2[cut:])
            else:
                child = list(p1)
            for i in range(n):
                if random.random() < mutation_rate:
                    child[i] = random.choice(CHARSET)
            new_pop.append("".join(child))
        pop = new_pop

    return {"name": f"GA ({crossover_type})", "found": False, "gens": max_gens, "best": scored[0][1], "best_hist": best_hist, "avg_hist": avg_hist, "time_ms": (time.perf_counter() - t0) * 1000}

def hill_climbing_string(target, variant="steepest", max_steps=1000):
    t0 = time.perf_counter()
    n = len(target)
    curr = list(random_string(n))
    curr_fit = fitness(curr, target)
    hist = [curr_fit]
    steps = 0

    for _ in range(max_steps):
        if curr_fit == n:
            return {"name": f"HC ({variant})", "found": True, "gens": steps, "best": "".join(curr), "best_hist": hist, "time_ms": (time.perf_counter() - t0) * 1000}
        steps += 1

        if variant == "steepest":
            best_cand, best_f = None, curr_fit
            for i in range(n):
                if curr[i] != target[i]:
                    for ch in CHARSET:
                        cand = curr[:]
                        cand[i] = ch
                        f = fitness(cand, target)
                        if f > best_f:
                            best_f, best_cand = f, cand
            if best_cand is None:
                break
            curr, curr_fit = best_cand, best_f

        elif variant == "stochastic":
            better = []
            for i in range(n):
                for _ in range(5):
                    cand = curr[:]
                    cand[i] = random.choice(CHARSET)
                    f = fitness(cand, target)
                    if f > curr_fit:
                        better.append((f, cand))
            if not better:
                break
            curr_fit, curr = random.choice(better)

        elif variant == "first_choice":
            moved = False
            for _ in range(80):
                cand = curr[:]
                cand[random.randrange(n)] = random.choice(CHARSET)
                f = fitness(cand, target)
                if f > curr_fit:
                    curr, curr_fit = cand, f
                    moved = True
                    break
            if not moved:
                break

        elif variant == "random_restart":
            cand = curr[:]
            idx = random.randrange(n)
            cand[idx] = random.choice(CHARSET)
            f = fitness(cand, target)
            if f > curr_fit:
                curr, curr_fit = cand, f
            elif steps % 60 == 0:
                curr = list(random_string(n))
                curr_fit = fitness(curr, target)

        hist.append(curr_fit)

    return {"name": f"HC ({variant})", "found": curr_fit == n, "gens": steps, "best": "".join(curr), "best_hist": hist, "time_ms": (time.perf_counter() - t0) * 1000}

def save_fitness_chart(target="HELLO AI!", show_plot=True):
    import matplotlib.pyplot as plt

    ga1 = evolve_ga(target, crossover_type="single")
    ga2 = evolve_ga(target, crossover_type="multi")
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.plot(ga1["best_hist"], label="GA Single-Point (Best)")
    ax.plot(ga1["avg_hist"], linestyle="--", label="GA Single-Point (Avg)")
    ax.plot(ga2["best_hist"], label="GA Multi-Point (Best)")
    ax.set_title(f"Genetic String Evolver Fitness ('{target}')")
    ax.set_xlabel("Generation")
    ax.set_ylabel("Matching Characters")
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend()
    plt.tight_layout()

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "string_evolution.png")
    plt.savefig(out, dpi=140)
    if show_plot:
        plt.show()
    else:
        plt.close(fig)
    return out
