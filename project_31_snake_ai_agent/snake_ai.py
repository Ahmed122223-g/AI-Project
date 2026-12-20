import heapq
import os
import random
from collections import deque

DIRS = [(-1, 0), (1, 0), (0, -1), (0, 1)]

def find_path(grid_size, body, start, target, algo="A*"):
    blocked = set(body[:-1])
    if algo == "BFS":
        q = deque([(start, [start])])
        vis = {start}
        while q:
            cur, p = q.popleft()
            if cur == target:
                return p
            for dr, dc in DIRS:
                nr, nc = cur[0] + dr, cur[1] + dc
                if 0 <= nr < grid_size and 0 <= nc < grid_size and (nr, nc) not in blocked and (nr, nc) not in vis:
                    vis.add((nr, nc))
                    q.append(((nr, nc), p + [(nr, nc)]))
        return []

    def h(pos):
        return abs(pos[0] - target[0]) + abs(pos[1] - target[1])

    pq = [(h(start), 0, start, [start])]
    best = {start: 0}
    vis = set()
    while pq:
        _, g, cur, p = heapq.heappop(pq)
        if cur in vis:
            continue
        vis.add(cur)
        if cur == target:
            return p
        for dr, dc in DIRS:
            nr, nc = cur[0] + dr, cur[1] + dc
            if 0 <= nr < grid_size and 0 <= nc < grid_size and (nr, nc) not in blocked:
                ng = g + 1
                prio = h((nr, nc)) if algo == "Greedy" else ng + h((nr, nc))
                if algo == "Greedy" or ng < best.get((nr, nc), 1e9):
                    best[(nr, nc)] = ng
                    heapq.heappush(pq, (prio, ng, (nr, nc), p + [(nr, nc)]))
    return []

def reachable_count(grid_size, body, start):
    blocked = set(body)
    q = deque([start])
    vis = {start}
    while q:
        r, c = q.popleft()
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < grid_size and 0 <= nc < grid_size and (nr, nc) not in blocked and (nr, nc) not in vis:
                vis.add((nr, nc))
                q.append((nr, nc))
    return len(vis)

def cycle_order(n):
    """Reserve the first column for the return leg of a Hamiltonian cycle."""
    if n % 2:
        raise ValueError("A square cycle requires an even side.")
    route = [(0, 0)]
    for row in range(n):
        columns = range(1, n) if row % 2 == 0 else range(n - 1, 0, -1)
        route.extend((row, col) for col in columns)
    route.extend((row, 0) for row in range(n - 1, 0, -1))
    mid = n // 2
    if route[route.index((mid, mid)) - 1] != (mid, mid - 1):
        route.reverse()
    return {cell: index for index, cell in enumerate(route)}


def cycle_move(order, snake, food):
    # Never skip the food or overtake the tail. Entering the tail is legal
    # when it vacates its cell. A unit advance is always available.
    head = snake[0]
    def ahead(cell):
        return (order[cell] - order[head]) % len(order)

    limit = min(ahead(food), ahead(snake[-1]))
    candidates = [(head[0] + dr, head[1] + dc) for dr, dc in DIRS]
    return max((cell for cell in candidates if cell in order and ahead(cell) <= limit), key=ahead)


def choose_move(grid_size, snake, food, mode="Safe A*", weights=(1.0, 0.8, 0.3)):
    head = snake[0]
    valid = []
    blocked = set(snake[:-1])
    for dr, dc in DIRS:
        nr, nc = head[0] + dr, head[1] + dc
        if 0 <= nr < grid_size and 0 <= nc < grid_size and (nr, nc) not in blocked:
            valid.append((nr, nc))
    if not valid:
        return None, []

    if mode in ("BFS", "A*", "Greedy"):
        pth = find_path(grid_size, snake, head, food, mode)
        return (pth[1] if len(pth) > 1 else valid[0]), pth

    if mode == "Safe A*":
        pth = find_path(grid_size, snake, head, food, "A*")
        if len(pth) > 1:

            nxt = pth[1]
            sim_snake = [nxt] + (snake[:] if nxt == food else snake[:-1])
            if find_path(grid_size, sim_snake, nxt, sim_snake[-1], "BFS"):
                return nxt, pth

        best_mv = max(valid, key=lambda m: reachable_count(grid_size, [m] + snake[:-1], m))
        return best_mv, [head, best_mv]

    w_food, w_space, w_wall = weights
    best_mv = max(
        valid,
        key=lambda m: (
            -w_food * (abs(m[0] - food[0]) + abs(m[1] - food[1]))
            + w_space * reachable_count(grid_size, [m] + snake[:-1], m)
            + w_wall * min(m[0], m[1], grid_size - 1 - m[0], grid_size - 1 - m[1])
        ),
    )
    return best_mv, [head, best_mv]

def snake_moves(strategy,n,seed,weights=(1.0,0.8,0.3)):
    rng=random.Random(seed)
    snake=[(n//2,n//2),(n//2,n//2-1)]
    cells=[(r,c) for r in range(n) for c in range(n)]
    food=None
    order=cycle_order(n) if strategy=="Full board" and n%2==0 else None
    if strategy=="Full board" and not order:
        strategy="Safe A*"
    seen=set()
    while True:
        if food is None:
            occupied=set(snake)
            free=[p for p in cells if p not in occupied]
            food=rng.choice(free) if free else None
            seen.clear()
        yield snake,food
        if not food:
            return
        if order:
            nxt=cycle_move(order,snake,food)
        else:
            nxt,_=choose_move(n,snake,food,strategy,weights)
        if nxt is None:
            return
        state=None if order else tuple(snake)
        if not order and state in seen:
            r,c=snake[0]
            options=[(r+a,c+b) for a,b in DIRS
                     if 0<=r+a<n and 0<=c+b<n and (r+a,c+b) not in snake[:-1]]
            nxt=rng.choice(options)
            seen.clear()
        if not order:
            seen.add(state)
        snake=[nxt]+(snake if nxt==food else snake[:-1])
        if nxt==food:
            food=None


def play_snake_game(grid_size=10, mode="Safe A*", weights=(1.0, 0.8, 0.3), seed=None, max_steps=None):
    # Benchmarks may sample a fixed window. Only a full board counts as a win.
    for step, (snake, food) in enumerate(snake_moves(mode, grid_size, seed, weights)):
        if max_steps is not None and step >= max_steps:
            break
    return len(snake)-2, food is None


def evolve_snake_weights():
    pop = [(random.uniform(0.5, 2.0), random.uniform(0.2, 2.0), random.uniform(0.0, 1.0)) for _ in range(8)]
    fitness_hist = []
    best_w = pop[0]
    for _ in range(6):
        scored = []
        for w in pop:
            avg_s = sum(play_snake_game(8, "Weighted", w, seed=10 + i, max_steps=120)[0] for i in range(4)) / 4.0
            scored.append((avg_s, w))
        scored.sort(reverse=True)
        best_w = scored[0][1]
        fitness_hist.append(scored[0][0])
        pop = [scored[0][1], scored[1][1]] + [
            tuple(max(0.05, (scored[0][1][k] + scored[1][1][k]) / 2 + random.uniform(-0.3, 0.3)) for k in range(3))
            for _ in range(6)
        ]
    return best_w, fitness_hist

def benchmark_snake(show_plot=True):
    import matplotlib.pyplot as plt

    best_w, fit_hist = evolve_snake_weights()
    modes = ["BFS", "A*", "Greedy", "Safe A*", "Weighted"]
    avg_scores = {}
    for m in modes:
        scores = [play_snake_game(10, m, best_w, seed=300 + i, max_steps=200)[0] for i in range(15)]
        avg_scores[m] = sum(scores) / len(scores)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.2))
    ax1.bar(modes, [avg_scores[m] for m in modes], color="#00B894")
    ax1.set_title("Snake AI: Average Score (15 Games)")
    ax1.set_ylabel("Average Apples Eaten")
    ax1.grid(axis="y", linestyle="--", alpha=0.5)

    ax2.plot(range(1, len(fit_hist) + 1), fit_hist, marker="o", color="#0984E3")
    ax2.set_title("GA Fitness Evolution (Weighted Agent)")
    ax2.set_xlabel("Generation")
    ax2.set_ylabel("Avg Score")
    ax2.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "snake_chart.png")
    plt.savefig(out, dpi=140)
    if show_plot:
        plt.show()
    else:
        plt.close(fig)
    return out, avg_scores, best_w
