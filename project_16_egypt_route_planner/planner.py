import heapq
import json
import math
import os
import time
from collections import deque

def load_egypt_map():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "egypt_map.json")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def straight_line_km(data, c1, c2):

    p1 = data["cities"][c1]
    p2 = data["cities"][c2]
    return math.hypot(p1["x"] - p2["x"], p1["y"] - p2["y"]) * 1.6

def build_adj(data, closed_roads=None, cost_type="distance"):
    closed = closed_roads or set()
    adj = {c: [] for c in data["cities"]}
    for r in data["roads"]:
        u, v = r["from"], r["to"]
        if (u, v) in closed or (v, u) in closed:
            continue
        w = r["km"] if cost_type == "distance" else round(r["km"] / r["speed"], 3)
        adj[u].append((v, w))
        adj[v].append((u, w))
    for c in adj:
        adj[c].sort()
    return adj

def heuristic(data, node, goal, cost_type="distance"):
    d = straight_line_km(data, node, goal)

    h_km = d * 0.75
    return h_km if cost_type == "distance" else h_km / 110.0

def find_route(data, start, goal, algo="A*", closed_roads=None, cost_type="distance"):
    t0 = time.perf_counter()
    adj = build_adj(data, closed_roads, cost_type)

    if algo == "BFS":
        q = deque([(start, [start], 0.0)])
        vis = {start}
        exp = 0
        while q:
            u, path, cost = q.popleft()
            exp += 1
            if u == goal:
                return {"algo": algo, "found": True, "path": path, "cost": cost, "expanded": exp, "visited": list(vis), "ms": (time.perf_counter() - t0) * 1000}
            for v, w in adj[u]:
                if v not in vis:
                    vis.add(v)
                    q.append((v, path + [v], cost + w))
        return {"algo": algo, "found": False, "path": [], "cost": 0, "expanded": exp, "visited": list(vis), "ms": (time.perf_counter() - t0) * 1000}

    if algo == "DFS":
        st = [(start, [start], 0.0)]
        vis = set()
        exp = 0
        while st:
            u, path, cost = st.pop()
            if u in vis:
                continue
            vis.add(u)
            exp += 1
            if u == goal:
                return {"algo": algo, "found": True, "path": path, "cost": cost, "expanded": exp, "visited": list(vis), "ms": (time.perf_counter() - t0) * 1000}
            for v, w in reversed(adj[u]):
                if v not in vis:
                    st.append((v, path + [v], cost + w))
        return {"algo": algo, "found": False, "path": [], "cost": 0, "expanded": exp, "visited": list(vis), "ms": (time.perf_counter() - t0) * 1000}

    if algo == "Bidirectional":
        qf, qb = deque([start]), deque([goal])
        pf, pb = {start: None}, {goal: None}
        exp = 0

        def join(mid):
            left = []
            cur = mid
            while cur:
                left.append(cur)
                cur = pf[cur]
            left.reverse()
            cur = pb[mid]
            while cur:
                left.append(cur)
                cur = pb[cur]
            total = 0.0
            for i in range(len(left) - 1):
                for nbr, w in adj[left[i]]:
                    if nbr == left[i + 1]:
                        total += w
                        break
            return left, total

        while qf and qb:
            u = qf.popleft()
            exp += 1
            for v, _ in adj[u]:
                if v not in pf:
                    pf[v] = u
                    if v in pb:
                        p, c = join(v)
                        return {"algo": algo, "found": True, "path": p, "cost": c, "expanded": exp, "visited": list(set(pf) | set(pb)), "ms": (time.perf_counter() - t0) * 1000}
                    qf.append(v)
            u2 = qb.popleft()
            exp += 1
            for v, _ in adj[u2]:
                if v not in pb:
                    pb[v] = u2
                    if v in pf:
                        p, c = join(v)
                        return {"algo": algo, "found": True, "path": p, "cost": c, "expanded": exp, "visited": list(set(pf) | set(pb)), "ms": (time.perf_counter() - t0) * 1000}
                    qb.append(v)
        return {"algo": algo, "found": False, "path": [], "cost": 0, "expanded": exp, "visited": [], "ms": (time.perf_counter() - t0) * 1000}

    c = 0
    h0 = 0.0 if algo == "UCS" else heuristic(data, start, goal, cost_type)
    pq = [(h0, c, 0.0, start, [start])]
    vis = set()
    exp = 0
    while pq:
        _, _, g, u, path = heapq.heappop(pq)
        if u in vis:
            continue
        vis.add(u)
        exp += 1
        if u == goal:
            return {"algo": algo, "found": True, "path": path, "cost": g, "expanded": exp, "visited": list(vis), "ms": (time.perf_counter() - t0) * 1000}
        for v, w in adj[u]:
            if v not in vis:
                ng = g + w
                hv = heuristic(data, v, goal, cost_type)
                prio = ng if algo == "UCS" else (hv if algo == "Greedy" else ng + hv)
                c += 1
                heapq.heappush(pq, (prio, c, ng, v, path + [v]))
    return {"algo": algo, "found": False, "path": [], "cost": 0, "expanded": exp, "visited": list(vis), "ms": (time.perf_counter() - t0) * 1000}

def verify_heuristic(data, goal="Aswan", cost_type="distance"):
    adj = build_adj(data, None, cost_type)

    dist = {goal: 0.0}
    pq = [(0.0, goal)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]:
            continue
        for v, w in adj[u]:
            if d + w < dist.get(v, 1e18):
                dist[v] = d + w
                heapq.heappush(pq, (dist[v], v))

    adm_bad = []
    con_bad = []
    for city in data["cities"]:
        h = heuristic(data, city, goal, cost_type)
        if h > dist[city] + 1e-6:
            adm_bad.append((city, h, dist[city]))
        for nbr, w in adj[city]:
            if h > w + heuristic(data, nbr, goal, cost_type) + 1e-6:
                con_bad.append((city, nbr, h, w + heuristic(data, nbr, goal, cost_type)))
    return len(adm_bad) == 0, len(con_bad) == 0, adm_bad, con_bad

def benchmark_10_trips(data, show_plot=True):
    import matplotlib.pyplot as plt

    trips = [
        ("Alexandria", "Cairo"),
        ("Cairo", "Aswan"),
        ("Marsa Matruh", "Suez"),
        ("Tanta", "Luxor"),
        ("Damietta", "Assiut"),
        ("Giza", "Marsa Alam"),
        ("Port Said", "Minya"),
        ("Fayoum", "Hurghada"),
        ("Mansoura", "Qena"),
        ("Benha", "Aswan"),
    ]
    algos = ["BFS", "DFS", "UCS", "Greedy", "A*", "Bidirectional"]
    exp_avg = {a: 0.0 for a in algos}
    for s, g in trips:
        for a in algos:
            exp_avg[a] += find_route(data, s, g, a)["expanded"] / len(trips)

    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.bar(algos, [exp_avg[a] for a in algos], color="#0984E3")
    ax.set_title("Egypt Route Planner: Avg Expanded Cities Over 10 Trips")
    ax.set_ylabel("Average Expanded Cities")
    ax.grid(axis="y", linestyle="--", alpha=0.5)
    plt.tight_layout()

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "egypt_trips_chart.png")
    plt.savefig(out, dpi=140)
    if show_plot:
        plt.show()
    else:
        plt.close(fig)
    return out
