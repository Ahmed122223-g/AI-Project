import heapq
import os
import random
from collections import deque

DIRS = [(-1, 0), (1, 0), (0, -1), (0, 1)]

def create_room(rows=8, cols=8, wall_prob=0.15, dirt_prob=0.25, seed=None):
    rng = random.Random(seed)
    grid = [["." for _ in range(cols)] for _ in range(rows)]
    for r in range(rows):
        for c in range(cols):
            if (r, c) == (0, 0):
                continue
            roll = rng.random()
            if roll < wall_prob:
                grid[r][c] = "#"
            elif roll < wall_prob + dirt_prob:
                grid[r][c] = "D"
    grid[0][0] = "C"

    q = deque([(0, 0)])
    reachable = {(0, 0)}
    while q:
        r, c = q.popleft()
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#" and (nr, nc) not in reachable:
                reachable.add((nr, nc))
                q.append((nr, nc))
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == "D" and (r, c) not in reachable:
                grid[r][c] = "."

    if sum(cell == "D" for row in grid for cell in row) < 3:
        for r, c in sorted(reachable):
            if grid[r][c] == "." and (r, c) != (0, 0):
                grid[r][c] = "D"
                if sum(cell == "D" for row in grid for cell in row) >= 3:
                    return grid
    return grid

def shortest_path_bfs(grid, start, targets):

    if not targets:
        return [], 0
    rows, cols = len(grid), len(grid[0])
    q = deque([start])
    parent = {start: None}
    expanded = 0

    while q:
        r, c = q.popleft()
        expanded += 1
        if (r, c) in targets:
            path = []
            cur = (r, c)
            while cur is not None:
                path.append(cur)
                cur = parent[cur]
            path.reverse()
            return path, expanded
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#" and (nr, nc) not in parent:
                parent[(nr, nc)] = (r, c)
                q.append((nr, nc))
    return [], expanded

def shortest_path_astar(grid, start, targets):

    if not targets:
        return [], 0
    rows, cols = len(grid), len(grid[0])

    def h(pos):
        return min(abs(pos[0] - t[0]) + abs(pos[1] - t[1]) for t in targets)

    pq = [(h(start), 0, start)]
    best_g = {start: 0}
    parent = {start: None}
    visited = set()
    expanded = 0

    while pq:
        _, g, cur = heapq.heappop(pq)
        if cur in visited:
            continue
        visited.add(cur)
        expanded += 1
        if cur in targets:
            path = []
            node = cur
            while node is not None:
                path.append(node)
                node = parent[node]
            path.reverse()
            return path, expanded
        for dr, dc in DIRS:
            nr, nc = cur[0] + dr, cur[1] + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#":
                ng = g + 1
                if (nr, nc) not in best_g or ng < best_g[(nr, nc)]:
                    best_g[(nr, nc)] = ng
                    parent[(nr, nc)] = cur
                    heapq.heappush(pq, (ng + h((nr, nc)), ng, (nr, nc)))
    return [], expanded

def plan_complete_order_astar(grid, start, dirt_cells):

    if len(dirt_cells) > 8 or not dirt_cells:
        return None, 0

    rows, cols = len(grid), len(grid[0])
    init_dirt = frozenset(dirt_cells)

    def h(pos, rem):
        if not rem:
            return 0

        return max(abs(pos[0] - d[0]) + abs(pos[1] - d[1]) for d in rem)

    start_state = (start, init_dirt)
    pq = [(h(start, init_dirt), 0, 0, start_state)]
    counter = 0
    best_g = {start_state: 0}
    parent = {start_state: None}
    expanded = 0

    while pq:
        _, g, _, state = heapq.heappop(pq)
        if g > best_g.get(state, 1e9):
            continue
        expanded += 1
        pos, rem = state
        if not rem:

            seq = []
            cur = state
            while cur is not None:
                seq.append(cur[0])
                cur = parent[cur]
            seq.reverse()
            return seq, expanded

        if pos in rem:
            nxt_state = (pos, rem - {pos})
            ng = g + 1
            if ng < best_g.get(nxt_state, 1e9):
                best_g[nxt_state] = ng
                parent[nxt_state] = state
                counter += 1
                heapq.heappush(pq, (ng + h(pos, nxt_state[1]), ng, counter, nxt_state))
            continue

        for dr, dc in DIRS:
            nr, nc = pos[0] + dr, pos[1] + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#":
                nxt_state = ((nr, nc), rem)
                ng = g + 1
                if ng < best_g.get(nxt_state, 1e9):
                    best_g[nxt_state] = ng
                    parent[nxt_state] = state
                    counter += 1
                    heapq.heappush(pq, (ng + h((nr, nc), rem), ng, counter, nxt_state))
    return None, expanded

def simulate_agent(base_grid, agent_type="A* Nearest", max_battery=30, dynamic_dirt=False, max_steps=400, seed=42):

    rng = random.Random(seed)
    rows, cols = len(base_grid), len(base_grid[0])
    grid = [row[:] for row in base_grid]
    charger = (0, 0)
    pos = charger
    battery = max_battery
    recharges = 0
    expanded_total = 0
    steps = 0
    history = [(pos, set((r, c) for r in range(rows) for c in range(cols) if grid[r][c] == "D"), battery)]

    def current_dirt():
        return {(r, c) for r in range(rows) for c in range(cols) if grid[r][c] == "D"}

    planned_seq = None
    plan_idx = 1
    if agent_type == "A* Complete" and not dynamic_dirt:
        planned_seq, exp = plan_complete_order_astar(grid, pos, current_dirt())
        expanded_total += exp

    while steps < max_steps:
        dirt = current_dirt()
        if not dirt:
            break

        dist_to_charger = abs(pos[0] - charger[0]) + abs(pos[1] - charger[1])
        if pos == charger and battery < max_battery:
            battery = max_battery
            recharges += 1
        elif battery <= dist_to_charger + 2 and pos != charger:
            path, exp = shortest_path_astar(grid, pos, {charger})
            expanded_total += exp
            if len(path) >= 2:
                pos = path[1]
                battery -= 1
                steps += 1
                if pos == charger:
                    battery = max_battery
                    recharges += 1
                history.append((pos, current_dirt(), battery))
                continue

        if grid[pos[0]][pos[1]] == "D":
            grid[pos[0]][pos[1]] = "."
            battery -= 1
            steps += 1
            if planned_seq and plan_idx < len(planned_seq) and planned_seq[plan_idx] == pos:
                plan_idx += 1
        elif agent_type == "Random":
            nbrs = [
                (pos[0] + dr, pos[1] + dc)
                for dr, dc in DIRS
                if 0 <= pos[0] + dr < rows and 0 <= pos[1] + dc < cols and grid[pos[0] + dr][pos[1] + dc] != "#"
            ]
            if nbrs:
                pos = rng.choice(nbrs)
            battery -= 1
            steps += 1
        elif agent_type == "A* Complete" and planned_seq and plan_idx < len(planned_seq):
            pos = planned_seq[plan_idx]
            plan_idx += 1
            battery -= 1
            steps += 1
        else:
            if agent_type == "BFS Nearest":
                path, exp = shortest_path_bfs(grid, pos, dirt)
            else:
                path, exp = shortest_path_astar(grid, pos, dirt)
            expanded_total += exp
            if len(path) >= 2:
                pos = path[1]
                battery -= 1
                steps += 1
            else:
                break

        if battery <= 0:
            battery = max_battery
            recharges += 1

        if dynamic_dirt and steps % 15 == 0 and rng.random() < 0.35:
            clean_cells = [(r, c) for r in range(rows) for c in range(cols) if grid[r][c] == "."]
            if clean_cells:
                dr, dc = rng.choice(clean_cells)
                grid[dr][dc] = "D"

        history.append((pos, current_dirt(), battery))

    remaining = len(current_dirt())
    return {
        "agent": agent_type,
        "steps": steps,
        "recharges": recharges,
        "expanded": expanded_total,
        "remaining_dirt": remaining,
        "cleaned_all": remaining == 0,
        "history": history,
    }

def benchmark_grid_sizes(show_plot=True):
    import matplotlib.pyplot as plt

    sizes = [5, 7, 9, 11, 13]
    agents = ["Random", "BFS Nearest", "A* Nearest", "A* Complete"]
    results = {a: [] for a in agents}

    for sz in sizes:
        room = create_room(sz, sz, wall_prob=0.15, dirt_prob=0.20, seed=10 + sz)
        for a in agents:
            r = simulate_agent(room, agent_type=a, max_battery=sz * 3, max_steps=350, seed=sz)
            results[a].append(r["steps"])

    fig, ax = plt.subplots(figsize=(8, 4.5))
    for a in agents:
        ax.plot(sizes, results[a], marker="o", label=a)
    ax.set_title("Vacuum Agent Steps vs Grid Size")
    ax.set_xlabel("Grid Size (N x N)")
    ax.set_ylabel("Steps to Clean")
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend()
    plt.tight_layout()

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "vacuum_benchmark.png")
    plt.savefig(out, dpi=140)
    if show_plot:
        plt.show()
    else:
        plt.close(fig)
    return out, sizes, results
