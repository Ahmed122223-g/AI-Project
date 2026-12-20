import heapq
import os
import random
import time

DIRS = [(-1, 0), (1, 0), (0, -1), (0, 1)]

def create_labyrinth(size=10, num_keys=2, seed=None):
    rng = random.Random(seed)
    grid = [["." for _ in range(size)] for _ in range(size)]
    for r in range(size):
        for c in range(size):
            if (r, c) not in ((0, 0), (size - 1, size - 1)) and rng.random() < 0.18:
                grid[r][c] = "#"

    r, c = 0, 0
    while (r, c) != (size - 1, size - 1):
        grid[r][c] = "."
        if r < size - 1 and (c == size - 1 or rng.random() < 0.5):
            r += 1
        elif c < size - 1:
            c += 1

    free = [(rr, cc) for rr in range(size) for cc in range(size) if grid[rr][cc] == "." and (rr, cc) not in ((0, 0), (size - 1, size - 1))]
    rng.shuffle(free)
    keys = set(free[:num_keys])
    guards = [(0, size - 1), (size - 1, 0)]
    for gr, gc in guards:
        grid[gr][gc] = "."
    return {"size": size, "grid": grid, "player": (0, 0), "exit": (size - 1, size - 1), "keys": keys, "guards": guards}

def next_step_search(grid, start, goal, algo="A*"):
    size = len(grid)

    def h(p):
        return abs(p[0] - goal[0]) + abs(p[1] - goal[1])

    pq = [(h(start), 0, start, [start])]
    best = {start: 0}
    vis = set()
    while pq:
        _, g, cur, path = heapq.heappop(pq)
        if cur in vis:
            continue
        vis.add(cur)
        if cur == goal:
            return path
        for dr, dc in DIRS:
            nr, nc = cur[0] + dr, cur[1] + dc
            if 0 <= nr < size and 0 <= nc < size and grid[nr][nc] != "#":
                ng = g + 1
                prio = h((nr, nc)) if algo == "Greedy" else ng + h((nr, nc))
                if algo == "Greedy" or ng < best.get((nr, nc), 1e9):
                    best[(nr, nc)] = ng
                    heapq.heappush(pq, (prio, ng, (nr, nc), path + [(nr, nc)]))
    return [start]

def eval_state(grid, player, guards, keys, exit_pos, weights=(2.0, 3.0, 4.0)):
    w_exit, w_key, w_guard = weights
    if player in guards:
        return -10000
    if player == exit_pos and not keys:
        return 10000
    d_exit = abs(player[0] - exit_pos[0]) + abs(player[1] - exit_pos[1])
    d_key = min((abs(player[0] - k[0]) + abs(player[1] - k[1]) for k in keys), default=0)
    d_guard = min(abs(player[0] - g[0]) + abs(player[1] - g[1]) for g in guards)
    return -w_exit * d_exit - w_key * d_key + w_guard * d_guard

def minimax_player(grid, player, guards, keys, exit_pos, depth, maximizing, use_ab=True, alpha=-1e9, beta=1e9, weights=(2.0, 3.0, 4.0), stats=None):
    if stats is None:
        stats = {"nodes": 0}
    stats["nodes"] += 1

    if player in guards:
        return -10000 - depth, player
    if player == exit_pos and not keys:
        return 10000 + depth, player
    if depth == 0:
        return eval_state(grid, player, guards, keys, exit_pos, weights), player

    size = len(grid)
    if maximizing:
        best_v, best_m = -1e9, player
        for dr, dc in DIRS:
            nr, nc = player[0] + dr, player[1] + dc
            if 0 <= nr < size and 0 <= nc < size and grid[nr][nc] != "#":
                new_keys = keys - {(nr, nc)}
                val, _ = minimax_player(grid, (nr, nc), guards, new_keys, exit_pos, depth - 1, False, use_ab, alpha, beta, weights, stats)
                if val > best_v:
                    best_v, best_m = val, (nr, nc)
                if use_ab:
                    alpha = max(alpha, best_v)
                    if alpha >= beta:
                        break
        return best_v, best_m

    new_guards = []
    for idx, g in enumerate(guards):
        pth = next_step_search(grid, g, player, "A*" if idx == 0 else "Greedy")
        new_guards.append(pth[1] if len(pth) > 1 else g)
    return minimax_player(grid, player, tuple(new_guards), keys, exit_pos, depth - 1, True, use_ab, alpha, beta, weights, stats)

def escape_route(grid, start, guards, keys, goal, blocked):
    """Search alternative futures against the same deterministic guard moves."""
    from collections import deque
    from functools import lru_cache

    @lru_cache(maxsize=5000)
    def chase(index, guard, target):
        path = next_step_search(grid, guard, target, "Greedy" if index else "A*")
        return path[1] if len(path)>1 else guard

    initial=(start,tuple(guards),frozenset(keys))
    queue=deque([(initial,[])])
    seen=set(blocked)
    while queue and len(seen)<12000:
        ((r,c),positions,left),path=queue.popleft()
        for dr,dc in DIRS:
            y,x=r+dr,c+dc
            p=y,x
            if not (0<=y<len(grid) and 0<=x<len(grid)) or grid[y][x]=="#" or p in positions:
                continue
            remaining=left-{p}
            if p==goal and not remaining:
                return path+[p],len(seen)
            moved=tuple(chase(i,g,p) for i,g in enumerate(positions))
            state=p,moved,remaining
            if p not in moved and state not in seen:
                seen.add(state)
                queue.append((state,path+[p]))
    return [],len(seen)


def simulate_game(lab, mode="Alpha-Beta", weights=(2.0, 3.0, 4.0), max_turns=60, trace=None):
    grid = lab["grid"]
    player = lab["player"]
    guards = list(lab["guards"])
    keys = set(lab["keys"])
    exit_pos = lab["exit"]
    nodes_total = 0

    if trace is not None:
        trace.append((player, guards[:], keys.copy()))
    visited=set()
    route=[]
    for _ in range(max_turns):
        state=player,tuple(guards),frozenset(keys)
        if state in visited and not route:
            route,count=escape_route(grid,player,guards,keys,exit_pos,set())
            nodes_total+=count
            if not route:
                return False,nodes_total
        visited.add(state)
        if route:
            player=route.pop(0)
        elif mode == "Baseline A*":
            target = min(keys, key=lambda k: abs(player[0] - k[0]) + abs(player[1] - k[1])) if keys else exit_pos
            pth = next_step_search(grid, player, target, "A*")
            player = pth[1] if len(pth) > 1 else player
        else:
            st = {"nodes": 0}
            _, player = minimax_player(grid, player, tuple(guards), frozenset(keys), exit_pos, 3, True, use_ab=(mode == "Alpha-Beta"), weights=weights, stats=st)
            nodes_total += st["nodes"]

        keys.discard(player)
        if trace is not None:
            trace.append((player, guards[:], keys.copy()))
        if player == exit_pos and not keys:
            return True, nodes_total
        if player in guards:
            return False, nodes_total

        for idx, g in enumerate(guards):
            pth = next_step_search(grid, g, player, "A*" if idx == 0 else "Greedy")
            guards[idx] = pth[1] if len(pth) > 1 else g
        if trace is not None:
            trace[-1] = (player, guards[:], keys.copy())
        if player in guards:
            return False, nodes_total
    return False, nodes_total

def optimize_weights_ga():

    mazes = [create_labyrinth(9, 2, seed=700 + i) for i in range(6)]
    pop = [(random.uniform(1, 5), random.uniform(1, 5), random.uniform(1, 8)) for _ in range(8)]
    best_w = pop[0]
    best_fit = -1
    for _ in range(5):
        scored = []
        for w in pop:
            wins = sum(1 for m in mazes if simulate_game(m, "Alpha-Beta", weights=w, max_turns=45)[0])
            scored.append((wins, w))
        scored.sort(reverse=True)
        if scored[0][0] > best_fit:
            best_fit, best_w = scored[0]
        new_pop = [scored[0][1], scored[1][1]]
        while len(new_pop) < 8:
            p1, p2 = random.choice(scored[:4])[1], random.choice(scored[:4])[1]
            child = tuple(max(0.5, (p1[i] + p2[i]) / 2 + random.uniform(-0.8, 0.8)) for i in range(3))
            new_pop.append(child)
        pop = new_pop
    return best_w, best_fit

def benchmark_labyrinth(show_plot=True):
    import matplotlib.pyplot as plt

    mazes = [create_labyrinth(9, 2, seed=800 + i) for i in range(20)]
    modes = ["Baseline A*", "Minimax", "Alpha-Beta"]
    rates = []
    for m in modes:
        wins = sum(1 for lab in mazes if simulate_game(lab, m)[0])
        rates.append(100.0 * wins / len(mazes))

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar(modes, rates, color=["#E17055", "#0984E3", "#2ECC71"])
    ax.set_title("Escape the Labyrinth: Survival Rate Over 20 Mazes")
    ax.set_ylabel("Survival Rate (%)")
    ax.set_ylim(0, 105)
    ax.grid(axis="y", linestyle="--", alpha=0.5)
    plt.tight_layout()

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "labyrinth_chart.png")
    plt.savefig(out, dpi=140)
    if show_plot:
        plt.show()
    else:
        plt.close(fig)
    return out, dict(zip(modes, rates))
