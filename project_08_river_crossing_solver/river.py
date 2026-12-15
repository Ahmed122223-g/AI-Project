import os
import time
from collections import deque

def fwgc_valid(st):
    f, w, g, c = st
    if w == g and f != w:
        return False
    if g == c and f != g:
        return False
    return True

def fwgc_successors(st):
    f, w, g, c = st
    opp = "R" if f == "L" else "L"
    items = [("alone", None), ("Wolf", 1), ("Goat", 2), ("Cabbage", 3)]
    out = []
    for label, idx in items:
        nxt = list(st)
        nxt[0] = opp
        if idx is not None:
            if st[idx] != f:
                continue
            nxt[idx] = opp
        nxt_t = tuple(nxt)
        if fwgc_valid(nxt_t):
            act = f"Farmer crosses {'alone' if idx is None else 'with ' + label} to {opp}"
            out.append((nxt_t, act))
    return out

def mc_valid(st, n):
    ml, cl, _ = st
    mr, cr = n - ml, n - cl
    if ml < 0 or cl < 0 or mr < 0 or cr < 0:
        return False
    if ml > 0 and cl > ml:
        return False
    if mr > 0 and cr > mr:
        return False
    return True

def mc_successors(st, n, boat_cap):
    ml, cl, side = st
    out = []
    for dm in range(boat_cap + 1):
        for dc in range(boat_cap + 1 - dm):
            if dm + dc == 0:
                continue
            if dm > 0 and dc > dm:
                continue
            if side == "L":
                nxt = (ml - dm, cl - dc, "R")
                direction = "L -> R"
            else:
                nxt = (ml + dm, cl + dc, "L")
                direction = "R -> L"
            if mc_valid(nxt, n):
                out.append((nxt, f"Move {dm}M, {dc}C ({direction})"))
    return out

def solve_puzzle(puzzle_type, algo, n=3, boat_cap=2, dls_limit=15):
    t0 = time.perf_counter()
    if puzzle_type == "FWGC":
        start = ("L", "L", "L", "L")
        goal = ("R", "R", "R", "R")
        succ_fn = fwgc_successors
    else:
        start = (n, n, "L")
        goal = (0, 0, "R")
        succ_fn = lambda s: mc_successors(s, n, boat_cap)

    if algo == "BFS":
        q = deque([(start, [(start, "Start")])])
        vis = {start}
        exp = 0
        while q:
            st, path = q.popleft()
            exp += 1
            if st == goal:
                return {"algo": algo, "found": True, "path": path, "steps": len(path) - 1, "expanded": exp, "time_ms": (time.perf_counter() - t0) * 1000}
            for nxt, act in succ_fn(st):
                if nxt not in vis:
                    vis.add(nxt)
                    q.append((nxt, path + [(nxt, act)]))
        return {"algo": algo, "found": False, "path": [], "steps": 0, "expanded": exp, "time_ms": (time.perf_counter() - t0) * 1000}

    if algo == "DFS":
        stack = [(start, [(start, "Start")])]
        vis = {start}
        exp = 0
        while stack:
            st, path = stack.pop()
            exp += 1
            if st == goal:
                return {"algo": algo, "found": True, "path": path, "steps": len(path) - 1, "expanded": exp, "time_ms": (time.perf_counter() - t0) * 1000}
            for nxt, act in reversed(succ_fn(st)):
                if nxt not in vis:
                    vis.add(nxt)
                    stack.append((nxt, path + [(nxt, act)]))
        return {"algo": algo, "found": False, "path": [], "steps": 0, "expanded": exp, "time_ms": (time.perf_counter() - t0) * 1000}

    if algo == "DLS":
        stack = [(start, [(start, "Start")], 0)]
        best = {start: 0}
        exp = 0
        while stack:
            st, path, d = stack.pop()
            exp += 1
            if st == goal:
                return {"algo": f"DLS({dls_limit})", "found": True, "path": path, "steps": len(path) - 1, "expanded": exp, "time_ms": (time.perf_counter() - t0) * 1000}
            if d < dls_limit:
                for nxt, act in reversed(succ_fn(st)):
                    if d + 1 < best.get(nxt, 1e9):
                        best[nxt] = d + 1
                        stack.append((nxt, path + [(nxt, act)], d + 1))
        return {"algo": f"DLS({dls_limit})", "found": False, "path": [], "steps": 0, "expanded": exp, "time_ms": (time.perf_counter() - t0) * 1000}

    if algo == "IDS":
        total_exp = 0
        for lim in range(35):
            stack = [(start, [(start, "Start")], 0)]
            best = {start: 0}
            while stack:
                st, path, d = stack.pop()
                total_exp += 1
                if st == goal:
                    return {"algo": "IDS", "found": True, "path": path, "steps": len(path) - 1, "expanded": total_exp, "time_ms": (time.perf_counter() - t0) * 1000}
                if d < lim:
                    for nxt, act in reversed(succ_fn(st)):
                        if d + 1 < best.get(nxt, 1e9):
                            best[nxt] = d + 1
                            stack.append((nxt, path + [(nxt, act)], d + 1))
        return {"algo": "IDS", "found": False, "path": [], "steps": 0, "expanded": total_exp, "time_ms": (time.perf_counter() - t0) * 1000}

    if algo == "Bidirectional":
        qf = deque([start])
        qb = deque([goal])
        pf = {start: (None, "Start")}
        pb = {goal: (None, "Goal")}
        exp = 0

        def rebuild(mid):
            left_part = []
            cur = mid
            while cur is not None:
                prev, act = pf[cur]
                left_part.append((cur, act))
                cur = prev
            left_part.reverse()
            right_part = []
            cur = mid
            while pb[cur][0] is not None:
                nxt, _ = pb[cur]
                right_part.append((nxt, f"Step to {nxt}"))
                cur = nxt
            return left_part + right_part

        while qf and qb:
            sf = qf.popleft()
            exp += 1
            for nxt, act in succ_fn(sf):
                if nxt not in pf:
                    pf[nxt] = (sf, act)
                    if nxt in pb:
                        p = rebuild(nxt)
                        return {"algo": algo, "found": True, "path": p, "steps": len(p) - 1, "expanded": exp, "time_ms": (time.perf_counter() - t0) * 1000}
                    qf.append(nxt)
            sb = qb.popleft()
            exp += 1
            for nxt, act in succ_fn(sb):
                if nxt not in pb:
                    pb[nxt] = (sb, act)
                    if nxt in pf:
                        p = rebuild(nxt)
                        return {"algo": algo, "found": True, "path": p, "steps": len(p) - 1, "expanded": exp, "time_ms": (time.perf_counter() - t0) * 1000}
                    qb.append(nxt)
        return {"algo": algo, "found": False, "path": [], "steps": 0, "expanded": exp, "time_ms": (time.perf_counter() - t0) * 1000}

    raise ValueError(f"Unknown algo: {algo}")

def benchmark_n_scaling(show_plot=True):
    import matplotlib.pyplot as plt

    ns = [2, 3, 4, 5, 6]
    algos = ["BFS", "DFS", "IDS", "DLS", "Bidirectional"]
    data = {a: [] for a in algos}
    for n in ns:
        cap = 2 if n <= 3 else 3
        for a in algos:
            r = solve_puzzle("MC", a, n=n, boat_cap=cap, dls_limit=20)
            data[a].append(r["expanded"])

    fig, ax = plt.subplots(figsize=(8, 4.5))
    for a in algos:
        ax.plot(ns, data[a], marker="o", label=a)
    ax.set_title("Missionaries & Cannibals: Expanded Nodes vs N")
    ax.set_xlabel("N (Missionaries / Cannibals)")
    ax.set_ylabel("Expanded Nodes")
    ax.set_xticks(ns)
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend()
    plt.tight_layout()

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "river_scaling.png")
    plt.savefig(out, dpi=140)
    if show_plot:
        plt.show()
    else:
        plt.close(fig)
    return out
