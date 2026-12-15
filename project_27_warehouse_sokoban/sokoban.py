import heapq
import os
import time
from collections import deque

DIRS = [(-1, 0, "U"), (1, 0, "D"), (0, -1, "L"), (0, 1, "R")]

LEVELS = [
    ["#####", "#@$.#", "#####"],
    ["######", "#@ $.#", "#  #.#", "######"],
    ["######", "#@$. #", "# $ .#", "######"],
    ["#######", "#@ $ .#", "#  #  #", "#  .  #", "#######"],
    ["#######", "# .   #", "# $#@ #", "#  $ .#", "#######"],
    ["#######", "#@  $.#", "# #$$.#", "#   ..#", "#######"],
    ["########", "#@ $ . #", "# ##$# #", "#  .   #", "########"],
    ["########", "# .  . #", "#  $$  #", "#  #@# #", "########"],
    ["########", "#@ $.  #", "#  $#  #", "# .  $ #", "#  .   #", "########"],
    ["########", "#.  $  #", "# #@#  #", "#  $ . #", "#  .$  #", "########"],
    ["#########", "#@ $ .  #", "# ## ## #", "#  $ .  #", "#########"],
    ["#########", "# .   . #", "#  $$$  #", "#  #@#  #", "#   .   #", "#########"],
]

def parse_level(lines):
    walls, targets, boxes = set(), set(), set()
    player = None
    for r, row in enumerate(lines):
        for c, ch in enumerate(row):
            if ch == "#":
                walls.add((r, c))
            elif ch == ".":
                targets.add((r, c))
            elif ch == "$":
                boxes.add((r, c))
            elif ch == "@":
                player = (r, c)
            elif ch == "*":
                boxes.add((r, c))
                targets.add((r, c))
    return walls, frozenset(targets), player, frozenset(boxes), len(lines), len(lines[0])

def is_corner_deadlock(box, walls, targets):
    if box in targets:
        return False
    r, c = box
    up = (r - 1, c) in walls
    down = (r + 1, c) in walls
    left = (r, c - 1) in walls
    right = (r, c + 1) in walls
    return (up or down) and (left or right)

def h_simple(boxes, targets):
    return sum(min(abs(b[0] - t[0]) + abs(b[1] - t[1]) for t in targets) for b in boxes)

def h_matching(boxes, targets):

    rem_t = list(targets)
    total = 0
    for b in boxes:
        best_t = min(rem_t, key=lambda t: abs(b[0] - t[0]) + abs(b[1] - t[1]))
        total += abs(b[0] - best_t[0]) + abs(b[1] - best_t[1])
        rem_t.remove(best_t)
    return total

def solve_sokoban(level_idx=0, algo="A*", use_deadlock=True, heuristic_mode="matching", max_exp=25000):
    t0 = time.perf_counter()
    walls, targets, player, boxes, _, _ = parse_level(LEVELS[level_idx])
    start = (player, boxes)

    def successors(state):
        (pr, pc), bxs = state
        out = []
        for dr, dc, mv in DIRS:
            nr, nc = pr + dr, pc + dc
            if (nr, nc) in walls:
                continue
            if (nr, nc) in bxs:
                br, bc = nr + dr, nc + dc
                if (br, bc) in walls or (br, bc) in bxs:
                    continue
                if use_deadlock and is_corner_deadlock((br, bc), walls, targets):
                    continue
                nb = (bxs - {(nr, nc)}) | {(br, bc)}
                out.append((((nr, nc), nb), mv.upper(), 2))
            else:
                out.append((((nr, nc), bxs), mv.lower(), 1))
        return out

    def h_fn(bxs):
        return h_matching(bxs, targets) if heuristic_mode == "matching" else h_simple(bxs, targets)

    if algo == "BFS":
        q = deque([(start, [])])
        vis = {start}
        exp = 0
        while q and exp < max_exp:
            st, path = q.popleft()
            exp += 1
            if st[1] == targets:
                return {"algo": algo, "found": True, "path": path, "len": len(path), "exp": exp, "ms": (time.perf_counter() - t0) * 1000}
            for nxt, mv, _ in successors(st):
                if nxt not in vis:
                    vis.add(nxt)
                    q.append((nxt, path + [nxt]))
        return {"algo": algo, "found": False, "path": [], "len": 0, "exp": exp, "ms": (time.perf_counter() - t0) * 1000}

    if algo == "DFS":
        st_list = [(start, [])]
        vis = {start}
        exp = 0
        while st_list and exp < max_exp:
            st, path = st_list.pop()
            exp += 1
            if st[1] == targets:
                return {"algo": algo, "found": True, "path": path, "len": len(path), "exp": exp, "ms": (time.perf_counter() - t0) * 1000}
            if len(path) >= 80:
                continue
            for nxt, mv, _ in reversed(successors(st)):
                if nxt not in vis:
                    vis.add(nxt)
                    st_list.append((nxt, path + [nxt]))
        return {"algo": algo, "found": False, "path": [], "len": 0, "exp": exp, "ms": (time.perf_counter() - t0) * 1000}

    if algo == "IDS":
        tot = 0
        for lim in range(30):
            stk = [(start, [], 0)]
            best = {start: 0}
            while stk and tot < max_exp:
                st, path, d = stk.pop()
                tot += 1
                if st[1] == targets:
                    return {"algo": algo, "found": True, "path": path, "len": len(path), "exp": tot, "ms": (time.perf_counter() - t0) * 1000}
                if d < lim:
                    for nxt, _, _ in reversed(successors(st)):
                        if d + 1 < best.get(nxt, 1e9):
                            best[nxt] = d + 1
                            stk.append((nxt, path + [nxt], d + 1))
        return {"algo": algo, "found": False, "path": [], "len": 0, "exp": tot, "ms": (time.perf_counter() - t0) * 1000}

    c = 0
    pq = [(0, 0, 0, start, [])]
    best = {start: 0}
    vis = set()
    exp = 0
    while pq and exp < max_exp:
        _, g, _, st, path = heapq.heappop(pq)
        if st in vis:
            continue
        vis.add(st)
        exp += 1
        if st[1] == targets:
            return {"algo": algo, "found": True, "path": path, "len": len(path), "exp": exp, "ms": (time.perf_counter() - t0) * 1000}
        for nxt, _, cost in successors(st):
            if nxt in vis:
                continue
            ng = g + cost
            if algo == "UCS":
                prio = ng
            elif algo == "Greedy":
                prio = h_fn(nxt[1])
            else:
                prio = ng + h_fn(nxt[1])
            if algo == "Greedy" or ng < best.get(nxt, 1e9):
                best[nxt] = ng
                c += 1
                heapq.heappush(pq, (prio, ng, c, nxt, path + [nxt]))
    return {"algo": algo, "found": False, "path": [], "len": 0, "exp": exp, "ms": (time.perf_counter() - t0) * 1000}

def benchmark_sokoban(show_plot=True):
    import matplotlib.pyplot as plt

    algos = ["BFS", "UCS", "Greedy", "A*"]
    exp_avg = []
    for a in algos:
        tot = sum(solve_sokoban(i, a)["exp"] for i in range(6)) / 6.0
        exp_avg.append(tot)

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar(algos, exp_avg, color="#6C5CE7")
    ax.set_title("Sokoban: Avg Expanded Nodes (Levels 1-6)")
    ax.set_ylabel("Expanded Nodes")
    ax.grid(axis="y", linestyle="--", alpha=0.5)
    plt.tight_layout()

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sokoban_chart.png")
    plt.savefig(out, dpi=140)
    if show_plot:
        plt.show()
    else:
        plt.close(fig)
    return out
