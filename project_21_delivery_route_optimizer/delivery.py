import heapq
import itertools
import os
import random
import time

def create_city(size=18, num_points=20, seed=42):
    rng = random.Random(seed)
    grid = [["." for _ in range(size)] for _ in range(size)]
    for r in range(size):
        for c in range(size):
            if (r, c) != (0, 0) and rng.random() < 0.16:
                grid[r][c] = "#"

    free = [(r, c) for r in range(size) for c in range(size) if grid[r][c] == "." and (r, c) != (0, 0)]
    rng.shuffle(free)
    points = [(0, 0)] + free[:num_points]
    return grid, points

def grid_shortest_path(grid, start, goal, algo="A*"):
    rows, cols = len(grid), len(grid[0])

    def h(p):
        return 0 if algo == "UCS" else abs(p[0] - goal[0]) + abs(p[1] - goal[1])

    pq = [(h(start), 0, start)]
    best = {start: 0}
    vis = set()
    exp = 0
    while pq:
        _, g, cur = heapq.heappop(pq)
        if cur in vis:
            continue
        vis.add(cur)
        exp += 1
        if cur == goal:
            return g, exp
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = cur[0] + dr, cur[1] + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#":
                ng = g + 1
                if ng < best.get((nr, nc), 1e9):
                    best[(nr, nc)] = ng
                    heapq.heappush(pq, (ng + h((nr, nc)), ng, (nr, nc)))
    return 1e6, exp

def build_distance_matrix(grid, points):
    n = len(points)
    dist = [[0] * n for _ in range(n)]
    astar_exp, ucs_exp = 0, 0
    for i in range(n):
        for j in range(i + 1, n):
            d_a, ea = grid_shortest_path(grid, points[i], points[j], "A*")
            _, eu = grid_shortest_path(grid, points[i], points[j], "UCS")
            dist[i][j] = dist[j][i] = d_a
            astar_exp += ea
            ucs_exp += eu
    return dist, astar_exp, ucs_exp

def route_distance(order, dist):
    total = dist[0][order[0]]
    for i in range(len(order) - 1):
        total += dist[order[i]][order[i + 1]]
    total += dist[order[-1]][0]
    return total

def brute_force_tsp(indices, dist):
    best_ord, best_d = None, 1e18
    for perm in itertools.permutations(indices):
        d = route_distance(list(perm), dist)
        if d < best_d:
            best_d, best_ord = d, list(perm)
    return best_ord, best_d

def hill_climbing_tsp(indices, dist, restarts=1, max_iters=250):
    best_global_ord, best_global_d = None, 1e18
    for _ in range(restarts):
        curr = indices[:]
        random.shuffle(curr)
        curr_d = route_distance(curr, dist)
        for _ in range(max_iters):
            improved = False
            for i in range(len(curr)):
                for j in range(i + 1, len(curr)):
                    cand = curr[:]
                    cand[i], cand[j] = cand[j], cand[i]
                    d = route_distance(cand, dist)
                    if d < curr_d:
                        curr, curr_d = cand, d
                        improved = True
            if not improved:
                break
        if curr_d < best_global_d:
            best_global_d, best_global_ord = curr_d, curr
    return best_global_ord, best_global_d

def order_crossover(p1, p2):
    n = len(p1)
    a, b = sorted(random.sample(range(n), 2))
    child = [None] * n
    child[a:b] = p1[a:b]
    fill = [x for x in p2 if x not in child]
    idx = 0
    for i in range(n):
        if child[i] is None:
            child[i] = fill[idx]
            idx += 1
    return child

def ga_tsp(indices, dist, pop_size=40, generations=100, mut_rate=0.2):
    pop = [random.sample(indices, len(indices)) for _ in range(pop_size)]
    history = []
    best_ord, best_d = None, 1e18

    for _ in range(generations):
        scored = [(route_distance(ind, dist), ind) for ind in pop]
        scored.sort(key=lambda x: x[0])
        if scored[0][0] < best_d:
            best_d, best_ord = scored[0][0], scored[0][1][:]
        history.append(best_d)

        new_pop = [best_ord[:]]
        while len(new_pop) < pop_size:
            p1 = min(random.sample(scored, 3), key=lambda x: x[0])[1]
            p2 = min(random.sample(scored, 3), key=lambda x: x[0])[1]
            child = order_crossover(p1, p2)
            if random.random() < mut_rate:
                i, j = random.sample(range(len(child)), 2)
                child[i], child[j] = child[j], child[i]
            new_pop.append(child)
        pop = new_pop
    return best_ord, best_d, history

def multi_courier_ga(indices, dist, couriers=2):

    pts = indices[:]
    random.shuffle(pts)
    chunks = [pts[i::couriers] for i in range(couriers)]
    routes = []
    total = 0
    for ch in chunks:
        if ch:
            ord_c, d_c, _ = ga_tsp(ch, dist, pop_size=30, generations=60)
            routes.append(ord_c)
            total += d_c
    return routes, total

def save_ga_chart(history, show_plot=True):
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.plot(history, color="#0984E3", linewidth=2)
    ax.set_title("Delivery Route Optimizer: Best Distance Across GA Generations")
    ax.set_xlabel("Generation")
    ax.set_ylabel("Total Distance (grid steps)")
    ax.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "delivery_ga_chart.png")
    plt.savefig(out, dpi=140)
    if show_plot:
        plt.show()
    else:
        plt.close(fig)
    return out
