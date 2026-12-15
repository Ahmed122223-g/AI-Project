import heapq
import os
import time
from collections import deque

def get_successors(state, caps):

    n = len(caps)
    out = []
    for i in range(n):
        if state[i] < caps[i]:
            nxt = list(state)
            added = caps[i] - state[i]
            nxt[i] = caps[i]
            out.append((tuple(nxt), f"Fill Jug {i+1}", added))
        if state[i] > 0:
            nxt = list(state)
            nxt[i] = 0
            out.append((tuple(nxt), f"Empty Jug {i+1}", 1))
        for j in range(n):
            if i != j and state[i] > 0 and state[j] < caps[j]:
                pour = min(state[i], caps[j] - state[j])
                nxt = list(state)
                nxt[i] -= pour
                nxt[j] += pour
                out.append((tuple(nxt), f"Pour Jug {i+1} -> Jug {j+1} ({pour}L)", 1))
    return out

def is_goal(state, target):
    return target in state

def solve_bfs(caps, target):
    t0 = time.perf_counter()
    start = tuple(0 for _ in caps)
    q = deque([(start, [])])
    visited = {start}
    expanded = 0
    tree_edges = []

    while q:
        state, path = q.popleft()
        expanded += 1
        if is_goal(state, target):
            return {"name": "BFS", "found": True, "path": path + [(state, "Goal")], "steps": len(path), "cost": len(path), "expanded": expanded, "time_ms": (time.perf_counter() - t0) * 1000, "tree_edges": tree_edges[:18]}
        for nxt, act, _ in get_successors(state, caps):
            if nxt not in visited:
                visited.add(nxt)
                if len(tree_edges) < 18:
                    tree_edges.append((state, nxt, act))
                q.append((nxt, path + [(state, act)]))
    return {"name": "BFS", "found": False, "path": [], "steps": 0, "cost": 0, "expanded": expanded, "time_ms": (time.perf_counter() - t0) * 1000, "tree_edges": tree_edges[:18]}

def solve_dfs(caps, target, max_steps=60):
    t0 = time.perf_counter()
    start = tuple(0 for _ in caps)
    stack = [(start, [])]
    visited = {start}
    expanded = 0

    while stack:
        state, path = stack.pop()
        expanded += 1
        if is_goal(state, target):
            return {"name": "DFS", "found": True, "path": path + [(state, "Goal")], "steps": len(path), "cost": len(path), "expanded": expanded, "time_ms": (time.perf_counter() - t0) * 1000}
        if len(path) >= max_steps:
            continue
        for nxt, act, _ in reversed(get_successors(state, caps)):
            if nxt not in visited:
                visited.add(nxt)
                stack.append((nxt, path + [(state, act)]))
    return {"name": "DFS", "found": False, "path": [], "steps": 0, "cost": 0, "expanded": expanded, "time_ms": (time.perf_counter() - t0) * 1000}

def solve_ids(caps, target, max_depth=25):
    t0 = time.perf_counter()
    start = tuple(0 for _ in caps)
    total_exp = 0

    for limit in range(max_depth + 1):
        stack = [(start, [], 0)]
        best_d = {start: 0}
        while stack:
            state, path, d = stack.pop()
            total_exp += 1
            if is_goal(state, target):
                return {"name": "IDS", "found": True, "path": path + [(state, "Goal")], "steps": len(path), "cost": len(path), "expanded": total_exp, "time_ms": (time.perf_counter() - t0) * 1000}
            if d < limit:
                for nxt, act, _ in reversed(get_successors(state, caps)):
                    if d + 1 < best_d.get(nxt, 1e9):
                        best_d[nxt] = d + 1
                        stack.append((nxt, path + [(state, act)], d + 1))
    return {"name": "IDS", "found": False, "path": [], "steps": 0, "cost": 0, "expanded": total_exp, "time_ms": (time.perf_counter() - t0) * 1000}

def solve_ucs(caps, target):
    t0 = time.perf_counter()
    start = tuple(0 for _ in caps)
    pq = [(0, 0, start, [])]
    c = 0
    best = {start: 0}
    expanded = 0

    while pq:
        cost, _, state, path = heapq.heappop(pq)
        if cost > best.get(state, 1e9):
            continue
        expanded += 1
        if is_goal(state, target):
            return {"name": "UCS", "found": True, "path": path + [(state, "Goal")], "steps": len(path), "cost": cost, "expanded": expanded, "time_ms": (time.perf_counter() - t0) * 1000}
        for nxt, act, step_cost in get_successors(state, caps):
            nc = cost + step_cost
            if nc < best.get(nxt, 1e9):
                best[nxt] = nc
                c += 1
                heapq.heappush(pq, (nc, c, nxt, path + [(state, act)]))
    return {"name": "UCS", "found": False, "path": [], "steps": 0, "cost": 0, "expanded": expanded, "time_ms": (time.perf_counter() - t0) * 1000}

def solve_astar(caps, target):

    t0 = time.perf_counter()
    start = tuple(0 for _ in caps)

    def h(st):
        return 0 if target in st else 1

    pq = [(h(start), 0, 0, start, [])]
    c = 0
    best = {start: 0}
    expanded = 0

    while pq:
        _, cost, _, state, path = heapq.heappop(pq)
        if cost > best.get(state, 1e9):
            continue
        expanded += 1
        if is_goal(state, target):
            return {"name": "A*", "found": True, "path": path + [(state, "Goal")], "steps": len(path), "cost": cost, "expanded": expanded, "time_ms": (time.perf_counter() - t0) * 1000}
        for nxt, act, step_cost in get_successors(state, caps):
            nc = cost + step_cost
            if nc < best.get(nxt, 1e9):
                best[nxt] = nc
                c += 1
                heapq.heappush(pq, (nc + h(nxt), nc, c, nxt, path + [(state, act)]))
    return {"name": "A*", "found": False, "path": [], "steps": 0, "cost": 0, "expanded": expanded, "time_ms": (time.perf_counter() - t0) * 1000}

def benchmark_10_instances(show_plot=True):
    import matplotlib.pyplot as plt

    instances = [
        ((4, 3), 2),
        ((5, 3), 4),
        ((7, 5), 6),
        ((8, 5), 3),
        ((9, 4), 6),
        ((8, 5, 3), 4),
        ((10, 7, 3), 5),
        ((12, 8, 5), 7),
        ((9, 6, 4), 5),
        ((11, 7, 4), 6),
    ]
    solvers = [solve_bfs, solve_dfs, solve_ids, solve_ucs, solve_astar]
    names = ["BFS", "DFS", "IDS", "UCS", "A*"]
    exp_data = {n: [] for n in names}

    for caps, tgt in instances:
        for name, fn in zip(names, solvers):
            r = fn(caps, tgt)
            exp_data[name].append(r["expanded"])

    x = list(range(1, 11))
    fig, ax = plt.subplots(figsize=(9, 4.5))
    for n in names:
        ax.plot(x, exp_data[n], marker="o", label=n)
    ax.set_title("Water Jug Expanded Nodes Over 10 Instances")
    ax.set_xlabel("Instance #")
    ax.set_ylabel("Expanded Nodes")
    ax.set_xticks(x)
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend()
    plt.tight_layout()

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "water_jug_chart.png")
    plt.savefig(out, dpi=140)
    if show_plot:
        plt.show()
    else:
        plt.close(fig)
    return out
