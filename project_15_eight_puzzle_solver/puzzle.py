import heapq
import os
import random
import time
from collections import deque

def goal_state(size=3):
    return tuple(list(range(1, size * size)) + [0])

def is_solvable(state, size=3):

    flat = [x for x in state if x != 0]
    inversions = 0
    for i in range(len(flat)):
        for j in range(i + 1, len(flat)):
            if flat[i] > flat[j]:
                inversions += 1
    if size % 2 == 1:
        return inversions % 2 == 0
    blank_row_from_bottom = size - (state.index(0) // size)
    if blank_row_from_bottom % 2 == 0:
        return inversions % 2 == 1
    return inversions % 2 == 0

def random_solvable_state(size=3, shuffle_moves=25, seed=None):
    rng = random.Random(seed)
    st = list(goal_state(size))
    last_blank = -1
    for _ in range(shuffle_moves):
        z = st.index(0)
        r, c = divmod(z, size)
        nbrs = []
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < size and 0 <= nc < size:
                nz = nr * size + nc
                if nz != last_blank:
                    nbrs.append(nz)
        nz = rng.choice(nbrs)
        st[z], st[nz] = st[nz], st[z]
        last_blank = z
    return tuple(st)

def get_neighbors(state, size=3):
    z = state.index(0)
    r, c = divmod(z, size)
    out = []
    for dr, dc, move_name in ((-1, 0, "Up"), (1, 0, "Down"), (0, -1, "Left"), (0, 1, "Right")):
        nr, nc = r + dr, c + dc
        if 0 <= nr < size and 0 <= nc < size:
            nz = nr * size + nc
            lst = list(state)
            lst[z], lst[nz] = lst[nz], lst[z]
            out.append((tuple(lst), move_name))
    return out

def misplaced_tiles(state, size=3):
    goal = goal_state(size)
    return sum(1 for a, b in zip(state, goal) if a != 0 and a != b)

def manhattan_distance(state, size=3):
    dist = 0
    for idx, val in enumerate(state):
        if val == 0:
            continue
        r, c = divmod(idx, size)
        gr, gc = divmod(val - 1, size)
        dist += abs(r - gr) + abs(c - gc)
    return dist

def solve_puzzle(start, algo="A* (Manhattan)", size=3, max_expanded=40000):
    t0 = time.perf_counter()
    goal = goal_state(size)
    if not is_solvable(start, size):
        return {"name": algo, "found": False, "path": [], "moves": [], "length": 0, "expanded": 0, "max_frontier": 0, "time_ms": 0.0}

    if algo == "BFS":
        q = deque([(start, [start], [])])
        vis = {start}
        exp, max_f = 0, 1
        while q and exp < max_expanded:
            max_f = max(max_f, len(q))
            st, path, mvs = q.popleft()
            exp += 1
            if st == goal:
                return {"name": algo, "found": True, "path": path, "moves": mvs, "length": len(mvs), "expanded": exp, "max_frontier": max_f, "time_ms": (time.perf_counter() - t0) * 1000}
            for nxt, mv in get_neighbors(st, size):
                if nxt not in vis:
                    vis.add(nxt)
                    q.append((nxt, path + [nxt], mvs + [mv]))
        return {"name": algo, "found": False, "path": [], "moves": [], "length": 0, "expanded": exp, "max_frontier": max_f, "time_ms": (time.perf_counter() - t0) * 1000}

    if algo == "IDS":
        total_exp, max_f = 0, 1
        for lim in range(32):
            stack = [(start, [start], [], 0)]
            best = {start: 0}
            while stack and total_exp < max_expanded:
                max_f = max(max_f, len(stack))
                st, path, mvs, d = stack.pop()
                total_exp += 1
                if st == goal:
                    return {"name": algo, "found": True, "path": path, "moves": mvs, "length": len(mvs), "expanded": total_exp, "max_frontier": max_f, "time_ms": (time.perf_counter() - t0) * 1000}
                if d < lim:
                    for nxt, mv in reversed(get_neighbors(st, size)):
                        if d + 1 < best.get(nxt, 1e9):
                            best[nxt] = d + 1
                            stack.append((nxt, path + [nxt], mvs + [mv], d + 1))
        return {"name": algo, "found": False, "path": [], "moves": [], "length": 0, "expanded": total_exp, "max_frontier": max_f, "time_ms": (time.perf_counter() - t0) * 1000}

    h_fn = misplaced_tiles if "Misplaced" in algo else manhattan_distance
    is_greedy = algo.startswith("Greedy")
    pq = [(h_fn(start, size), 0, 0, start, [start], [])]
    c = 0
    best_g = {start: 0}
    vis = set()
    exp, max_f = 0, 1

    while pq and exp < max_expanded:
        max_f = max(max_f, len(pq))
        _, g, _, st, path, mvs = heapq.heappop(pq)
        if st in vis:
            continue
        vis.add(st)
        exp += 1
        if st == goal:
            return {"name": algo, "found": True, "path": path, "moves": mvs, "length": len(mvs), "expanded": exp, "max_frontier": max_f, "time_ms": (time.perf_counter() - t0) * 1000}
        for nxt, mv in get_neighbors(st, size):
            if nxt in vis:
                continue
            ng = g + 1
            if is_greedy:
                if nxt not in best_g:
                    best_g[nxt] = ng
                    c += 1
                    heapq.heappush(pq, (h_fn(nxt, size), ng, c, nxt, path + [nxt], mvs + [mv]))
            elif ng < best_g.get(nxt, 1e9):
                best_g[nxt] = ng
                c += 1
                heapq.heappush(pq, (ng + h_fn(nxt, size), ng, c, nxt, path + [nxt], mvs + [mv]))

    return {"name": algo, "found": False, "path": [], "moves": [], "length": 0, "expanded": exp, "max_frontier": max_f, "time_ms": (time.perf_counter() - t0) * 1000}

def benchmark_20_configs(show_plot=True):
    import matplotlib.pyplot as plt

    algos = ["BFS", "IDS", "Greedy (Manhattan)", "A* (Misplaced)", "A* (Manhattan)"]
    depths = []
    data = {a: [] for a in algos}

    for i in range(20):
        shuf = 6 + (i // 2) * 2
        st = random_solvable_state(3, shuffle_moves=shuf, seed=200 + i)
        res_star = solve_puzzle(st, "A* (Manhattan)", 3)
        depths.append(res_star["length"])
        for a in algos:
            r = solve_puzzle(st, a, 3)
            data[a].append(r["expanded"])

    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    for a in algos:
        pairs = sorted(zip(depths, data[a]))
        ax.plot([p[0] for p in pairs], [p[1] for p in pairs], marker="o", linestyle="", alpha=0.8, label=a)
    ax.set_title("8-Puzzle: Solution Depth vs Expanded Nodes (20 Configs)")
    ax.set_xlabel("Optimal Solution Depth")
    ax.set_ylabel("Expanded Nodes")
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend()
    plt.tight_layout()

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "eight_puzzle_chart.png")
    plt.savefig(out, dpi=140)
    if show_plot:
        plt.show()
    else:
        plt.close(fig)
    return out
