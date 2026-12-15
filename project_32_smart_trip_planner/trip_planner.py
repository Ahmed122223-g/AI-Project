import os
import random
import time

from sklearn.neighbors import NearestNeighbors

def generate_activities(n=50, seed=42):
    rng = random.Random(seed)
    names = [
        "Karnak Temple", "Luxor Temple", "Valley of the Kings", "Hatshepsut Temple",
        "Colossi of Memnon", "Luxor Museum", "Medinet Habu", "Ramesseum",
        "Philae Temple", "Abu Simbel", "Nubian Village", "Unfinished Obelisk",
        "Aswan High Dam", "Elephantine Island", "Kitchener Botanical Garden", "Nubian Museum",
        "Felucca Nile Ride", "Hot Air Balloon", "Sound & Light Show", "Kom Ombo Temple",
        "Edfu Temple", "Esna Temple", "Dendera Temple", "Abydos Temple",
        "Nile Corniche Walk", "Souk El-Khamis", "Aswan Spice Market", "St. Simeon Monastery",
        "Tombs of the Nobles", "Aga Khan Mausoleum", "Sehel Island", "Qubbet el-Hawa",
        "Deir el-Medina", "Howard Carter House", "Mummification Museum", "Banana Island",
        "Daraw Camel Market", "Khor Ambukol", "Kalabsha Temple", "Beit el-Wali",
        "Valley of the Queens", "Seti I Temple", "Malkata Palace", "Tod Temple",
        "Elkab Ruins", "Gabal el-Silsila", "Ferial Garden", "Nile Cruise Dinner",
        "Aswan Corniche Cafe", "Luxor Heritage Souk",
    ]
    acts = []
    for i in range(n):
        acts.append({
            "id": i,
            "name": names[i % len(names)],
            "price": rng.randint(50, 600),
            "hours": rng.choice([1, 2, 3, 4]),
            "rating": round(rng.uniform(3.2, 5.0), 1),
            "x": rng.uniform(0, 50),
            "y": rng.uniform(0, 50),
        })

    conflicts = {(17, 18), (18, 47), (5, 34), (9, 38)}
    return acts, conflicts

def fitness(sel, acts, max_budget, max_hours, conflicts):
    price = sum(acts[i]["price"] for i, b in enumerate(sel) if b)
    hours = sum(acts[i]["hours"] for i, b in enumerate(sel) if b)
    rating = sum(acts[i]["rating"] for i, b in enumerate(sel) if b)
    penalty = 0.0
    if price > max_budget:
        penalty += (price - max_budget) * 0.5
    if hours > max_hours:
        penalty += (hours - max_hours) * 10.0
    for a, b in conflicts:
        if a < len(sel) and b < len(sel) and sel[a] and sel[b]:
            penalty += 25.0
    return rating - penalty

def exhaustive_dfs(acts_sub, max_budget, max_hours, conflicts):

    n = len(acts_sub)
    best_sel, best_f = [0] * n, -1e9

    def dfs(idx, cur):
        nonlocal best_sel, best_f
        if idx == n:
            f = fitness(cur, acts_sub, max_budget, max_hours, conflicts)
            if f > best_f:
                best_f, best_sel = f, cur[:]
            return
        cur.append(0)
        dfs(idx + 1, cur)
        cur[-1] = 1
        dfs(idx + 1, cur)
        cur.pop()

    dfs(0, [])
    return best_sel, best_f

def solve_hc(acts, max_budget, max_hours, conflicts, variant="random_restart", max_steps=200):
    t0 = time.perf_counter()
    n = len(acts)
    curr = [random.randint(0, 1) for _ in range(n)]
    curr_f = fitness(curr, acts, max_budget, max_hours, conflicts)

    for _ in range(max_steps):
        if variant in ("steepest", "random_restart"):
            best, best_f = None, curr_f
            for i in range(n):
                cand = curr[:]
                cand[i] = 1 - cand[i]
                f = fitness(cand, acts, max_budget, max_hours, conflicts)
                if f > best_f:
                    best_f, best = f, cand
            if best is not None:
                curr, curr_f = best, best_f
            elif variant == "random_restart":
                cand = [random.randint(0, 1) for _ in range(n)]
                f = fitness(cand, acts, max_budget, max_hours, conflicts)
                if f > curr_f:
                    curr, curr_f = cand, f
            else:
                break
        elif variant == "stochastic":
            better = []
            for i in range(n):
                cand = curr[:]
                cand[i] = 1 - cand[i]
                f = fitness(cand, acts, max_budget, max_hours, conflicts)
                if f > curr_f:
                    better.append((f, cand))
            if not better:
                break
            curr_f, curr = random.choice(better)
        elif variant == "first_choice":
            moved = False
            for _ in range(n):
                cand = curr[:]
                i = random.randrange(n)
                cand[i] = 1 - cand[i]
                f = fitness(cand, acts, max_budget, max_hours, conflicts)
                if f > curr_f:
                    curr, curr_f = cand, f
                    moved = True
                    break
            if not moved:
                break

    return {"name": f"HC ({variant})", "sel": curr, "fitness": curr_f, "ms": (time.perf_counter() - t0) * 1000}

def solve_ga(acts, max_budget, max_hours, conflicts, pop_size=40, gens=80):
    t0 = time.perf_counter()
    n = len(acts)
    pop = [[random.randint(0, 1) for _ in range(n)] for _ in range(pop_size)]
    for _ in range(gens):
        scored = [(fitness(ind, acts, max_budget, max_hours, conflicts), ind) for ind in pop]
        scored.sort(reverse=True)
        new_pop = [scored[0][1][:]]
        while len(new_pop) < pop_size:
            p1 = max(random.sample(scored, 3))[1]
            p2 = max(random.sample(scored, 3))[1]
            cut = random.randint(1, n - 1)
            child = p1[:cut] + p2[cut:]
            if random.random() < 0.2:
                i = random.randrange(n)
                child[i] = 1 - child[i]
            new_pop.append(child)
        pop = new_pop
    best = max(pop, key=lambda ind: fitness(ind, acts, max_budget, max_hours, conflicts))
    return {"name": "Genetic Algorithm", "sel": best, "fitness": fitness(best, acts, max_budget, max_hours, conflicts), "ms": (time.perf_counter() - t0) * 1000}

def schedule_by_nearest_travel(selected_acts, days=3):

    rem = selected_acts[:]
    if not rem:
        return []
    ordered = [rem.pop(0)]
    while rem:
        last = ordered[-1]
        nxt = min(rem, key=lambda a: (a["x"] - last["x"]) ** 2 + (a["y"] - last["y"]) ** 2)
        ordered.append(nxt)
        rem.remove(nxt)
    chunk = max(1, (len(ordered) + days - 1) // days)
    return [ordered[i : i + chunk] for i in range(0, len(ordered), chunk)]

def knn_recommend_activities(acts, user_ratings_vec):

    rng = random.Random(99)
    n = len(acts)
    users = [[rng.randint(1, 5) for _ in range(n)] for _ in range(30)]
    nn = NearestNeighbors(n_neighbors=3).fit(users)
    _, idxs = nn.kneighbors([user_ratings_vec])
    avg_scores = [sum(users[u][i] for u in idxs[0]) / 3.0 for i in range(n)]
    top_ids = sorted(range(n), key=lambda i: avg_scores[i], reverse=True)[:3]
    return [acts[i]["name"] for i in top_ids]

def benchmark_trip(show_plot=True):
    import matplotlib.pyplot as plt

    acts, conflicts = generate_activities(50)
    runs = [
        solve_hc(acts, 3500, 24, conflicts, "steepest"),
        solve_hc(acts, 3500, 24, conflicts, "stochastic"),
        solve_hc(acts, 3500, 24, conflicts, "first_choice"),
        solve_hc(acts, 3500, 24, conflicts, "random_restart"),
        solve_ga(acts, 3500, 24, conflicts),
    ]
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.bar([r["name"] for r in runs], [r["fitness"] for r in runs], color="#6C5CE7")
    ax.set_title("Smart Trip Planner (50 Activities): Fitness Comparison")
    ax.set_ylabel("Total Rating Score")
    ax.grid(axis="y", linestyle="--", alpha=0.5)
    plt.xticks(rotation=15)
    plt.tight_layout()

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "trip_chart.png")
    plt.savefig(out, dpi=140)
    if show_plot:
        plt.show()
    else:
        plt.close(fig)
    return out, runs
