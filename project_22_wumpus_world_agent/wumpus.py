import heapq
import itertools
import os
import random
import time

DIRS = [(-1, 0), (1, 0), (0, -1), (0, 1)]

def create_wumpus_world(size=4, pit_prob=0.15, seed=None):
    rng = random.Random(seed)
    cells = [(r, c) for r in range(size) for c in range(size) if (r, c) != (0, 0)]
    wumpus = rng.choice(cells)
    gold = rng.choice([c for c in cells if c != wumpus])
    pits = {c for c in cells if c != wumpus and c != gold and rng.random() < pit_prob}
    return {"size": size, "wumpus": wumpus, "wumpus_alive": True, "gold": gold, "pits": pits}

def neighbors(pos, size):
    r, c = pos
    return [(r + dr, c + dc) for dr, dc in DIRS if 0 <= r + dr < size and 0 <= c + dc < size]

def get_percepts(world, pos):
    size = world["size"]
    nbrs = neighbors(pos, size)
    stench = world["wumpus_alive"] and (world["wumpus"] in nbrs)
    breeze = any(n in world["pits"] for n in nbrs)
    glitter = (pos == world["gold"])
    return {"stench": stench, "breeze": breeze, "glitter": glitter}

def astar_path(start, goal, allowed, size):

    def h(p):
        return abs(p[0] - goal[0]) + abs(p[1] - goal[1])

    pq = [(h(start), 0, start)]
    best = {start: 0}
    parent = {start: None}
    vis = set()
    while pq:
        _, g, cur = heapq.heappop(pq)
        if cur in vis:
            continue
        vis.add(cur)
        if cur == goal:
            path = []
            while cur is not None:
                path.append(cur)
                cur = parent[cur]
            path.reverse()
            return path
        for nxt in neighbors(cur, size):
            if nxt in allowed or nxt == goal:
                ng = g + 1
                if ng < best.get(nxt, 1e9):
                    best[nxt] = ng
                    parent[nxt] = cur
                    heapq.heappush(pq, (ng + h(nxt), ng, nxt))
    return []

def infer_safe_forward_chaining(visited_percepts, candidate, size, wumpus_dead=False):

    no_pit = False
    no_wumpus = wumpus_dead
    for nbr in neighbors(candidate, size):
        if nbr in visited_percepts:
            p = visited_percepts[nbr]
            if not p["breeze"]:
                no_pit = True
            if not p["stench"]:
                no_wumpus = True
    return no_pit and no_wumpus

def infer_safe_truth_table(visited_percepts, candidate, size, wumpus_dead=False):

    relevant_obs = [n for n in neighbors(candidate, size) if n in visited_percepts]
    if not relevant_obs:
        return False

    unknown_cells = sorted({nb for obs in relevant_obs for nb in neighbors(obs, size) if nb not in visited_percepts})
    if len(unknown_cells) > 10:
        return infer_safe_forward_chaining(visited_percepts, candidate, size, wumpus_dead)

    pit_safe = True
    for vals in itertools.product([False, True], repeat=len(unknown_cells)):
        pit_map = dict(zip(unknown_cells, vals))
        kb_ok = True
        for obs in relevant_obs:
            has_pit_nbr = any(pit_map.get(nb, False) for nb in neighbors(obs, size))
            if visited_percepts[obs]["breeze"] != has_pit_nbr:
                kb_ok = False
                break
        if kb_ok and pit_map.get(candidate, False):
            pit_safe = False
            break

    if not pit_safe:
        return False
    if wumpus_dead:
        return True

    wump_safe = True
    for vals in itertools.product([False, True], repeat=len(unknown_cells)):
        w_map = dict(zip(unknown_cells, vals))
        kb_ok = True
        for obs in relevant_obs:
            has_w_nbr = any(w_map.get(nb, False) for nb in neighbors(obs, size))
            if visited_percepts[obs]["stench"] != has_w_nbr:
                kb_ok = False
                break
        if kb_ok and w_map.get(candidate, False):
            wump_safe = False
            break
    return wump_safe

def infer_safe_resolution(visited_percepts, candidate, size, wumpus_dead=False):

    safe_pits = {c for c in visited_percepts}
    safe_wump = {c for c in visited_percepts}
    for obs, p in visited_percepts.items():
        if not p["breeze"]:
            safe_pits.update(neighbors(obs, size))
        if not p["stench"] or wumpus_dead:
            safe_wump.update(neighbors(obs, size))

    return (candidate in safe_pits) and (candidate in safe_wump)

INFERENCE_METHODS = {
    "Truth Table": infer_safe_truth_table,
    "Resolution": infer_safe_resolution,
    "Forward Chaining": infer_safe_forward_chaining,
}

def run_wumpus_agent(world, method="Resolution", max_steps=120):
    t0 = time.perf_counter()
    size = world["size"]
    w = {
        "size": size,
        "wumpus": world["wumpus"],
        "wumpus_alive": True,
        "gold": world["gold"],
        "pits": set(world["pits"]),
    }
    infer_fn = INFERENCE_METHODS[method]

    pos = (0, 0)
    safe = {(0, 0)}
    visited = {}
    has_gold = False
    arrow = True
    scream = False
    steps = 0
    inference_ms = 0.0
    trace = []

    while steps < max_steps:
        p = get_percepts(w, pos)
        visited[pos] = p
        trace.append((pos, set(safe), dict(p), has_gold, w["wumpus_alive"]))

        if p["glitter"] and not has_gold:
            has_gold = True
            home_path = astar_path(pos, (0, 0), safe, size)
            steps += max(0, len(home_path) - 1)
            pos = (0, 0)
            trace.append((pos, set(safe), dict(p), True, w["wumpus_alive"]))
            return {"won": True, "steps": steps, "inference_ms": inference_ms, "trace": trace, "scream": scream}

        if p["stench"] and arrow:

            suspects = [n for n in neighbors(pos, size) if n not in safe]
            if len(suspects) == 1:
                arrow = False
                if suspects[0] == w["wumpus"]:
                    w["wumpus_alive"] = False
                    scream = True
                    safe.add(suspects[0])

        t_inf = time.perf_counter()
        frontier_cands = {nb for v in visited for nb in neighbors(v, size) if nb not in safe}
        for cand in frontier_cands:
            if infer_fn(visited, cand, size, wumpus_dead=not w["wumpus_alive"]):
                safe.add(cand)
        inference_ms += (time.perf_counter() - t_inf) * 1000.0

        unvisited_safe = [c for c in safe if c not in visited]
        if not unvisited_safe:
            break

        best_path = None
        for target in unvisited_safe:
            pth = astar_path(pos, target, safe, size)
            if pth and (best_path is None or len(pth) < len(best_path)):
                best_path = pth
        if not best_path or len(best_path) < 2:
            break
        pos = best_path[1]
        steps += 1
        if pos in w["pits"] or (pos == w["wumpus"] and w["wumpus_alive"]):
            return {"won": False, "steps": steps, "inference_ms": inference_ms, "trace": trace, "scream": scream}

    return {"won": False, "steps": steps, "inference_ms": inference_ms, "trace": trace, "scream": scream}

def benchmark_100_worlds(size=4):
    summary = {}
    for m in INFERENCE_METHODS:
        wins, tot_steps, tot_ms = 0, 0, 0.0
        for i in range(100):
            w = create_wumpus_world(size=size, seed=500 + i)
            r = run_wumpus_agent(w, method=m)
            if r["won"]:
                wins += 1
            tot_steps += r["steps"]
            tot_ms += r["inference_ms"]
        summary[m] = {"win_rate": wins, "avg_steps": tot_steps / 100.0, "avg_inf_ms": tot_ms / 100.0}
    return summary
