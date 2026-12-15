import heapq
import time
from collections import deque

from graph import get_adjacency_list, get_heuristic

def format_num(value):

    if abs(value - round(value)) < 1e-9:
        return str(int(round(value)))
    return f"{value:.2f}"

def make_step(step_num, expanded, g, h, added, frontier_items, explored_list, note=""):

    f = g + h
    frontier_labels = [item["label"] for item in frontier_items]
    frontier_nodes = [item["node"] for item in frontier_items]
    return {
        "step": step_num,
        "expanded": expanded,
        "g": g,
        "h": h,
        "f": f,
        "added": list(added),
        "frontier": frontier_labels,
        "frontier_nodes": frontier_nodes,
        "explored": list(explored_list),
        "note": note,
    }

def make_result(name, path, cost, steps, start_time, optimal_cost=None, expanded_count=None):

    elapsed_ms = (time.perf_counter() - start_time) * 1000.0
    found = len(path) > 0
    if not found:
        optimality = "No Path"
    elif optimal_cost is None:
        optimality = "Unknown"
    elif abs(cost - optimal_cost) < 1e-9:
        optimality = "Optimal"
    else:
        optimality = f"Suboptimal (+{format_num(cost - optimal_cost)})"

    return {
        "name": name,
        "found": found,
        "path": path,
        "path_cost": cost if found else 0.0,
        "expanded_nodes": expanded_count if expanded_count is not None else len(steps),
        "time_ms": elapsed_ms,
        "optimality": optimality,
        "steps": steps,
    }

def format_entry(node, g, h):

    f = g + h
    return f"{node}(g={format_num(g)},h={format_num(h)},f={format_num(f)})"

def bfs(graph, start, goal):
    start_time = time.perf_counter()
    adj = get_adjacency_list(graph)

    queue = deque([(start, [start], 0.0)])
    in_frontier = {start}
    explored = []
    explored_set = set()
    steps = []

    while queue:
        node, path, g = queue.popleft()
        in_frontier.discard(node)
        h = get_heuristic(graph, node)

        if node in explored_set:
            continue

        explored.append(node)
        explored_set.add(node)

        if node == goal:
            frontier_items = [
                {"node": n, "label": format_entry(n, ng, get_heuristic(graph, n))}
                for n, _, ng in queue
            ]
            steps.append(make_step(len(steps) + 1, node, g, h, [], frontier_items, explored, "Goal found"))
            return make_result("BFS", path, g, steps, start_time)

        added = []
        for neighbor, edge_cost in adj.get(node, []):
            if neighbor not in explored_set and neighbor not in in_frontier:
                new_g = g + edge_cost
                queue.append((neighbor, path + [neighbor], new_g))
                in_frontier.add(neighbor)
                added.append(neighbor)

        frontier_items = [
            {"node": n, "label": format_entry(n, ng, get_heuristic(graph, n))}
            for n, _, ng in queue
        ]
        steps.append(make_step(len(steps) + 1, node, g, h, added, frontier_items, explored))

    return make_result("BFS", [], 0.0, steps, start_time)

def dfs(graph, start, goal):
    start_time = time.perf_counter()
    adj = get_adjacency_list(graph)

    stack = [(start, [start], 0.0)]
    explored = []
    explored_set = set()
    steps = []

    while stack:
        node, path, g = stack.pop()
        if node in explored_set:
            continue

        h = get_heuristic(graph, node)
        explored.append(node)
        explored_set.add(node)

        if node == goal:
            frontier_items = [
                {"node": n, "label": format_entry(n, ng, get_heuristic(graph, n))}
                for n, _, ng in reversed(stack)
            ]
            steps.append(make_step(len(steps) + 1, node, g, h, [], frontier_items, explored, "Goal found"))
            return make_result("DFS", path, g, steps, start_time)

        added = []

        for neighbor, edge_cost in reversed(adj.get(node, [])):
            if neighbor not in explored_set:
                stack.append((neighbor, path + [neighbor], g + edge_cost))
                added.append(neighbor)

        frontier_items = [
            {"node": n, "label": format_entry(n, ng, get_heuristic(graph, n))}
            for n, _, ng in reversed(stack)
        ]
        steps.append(make_step(len(steps) + 1, node, g, h, list(reversed(added)), frontier_items, explored))

    return make_result("DFS", [], 0.0, steps, start_time)

def ucs(graph, start, goal):
    start_time = time.perf_counter()
    adj = get_adjacency_list(graph)

    counter = 0
    pq = [(0.0, counter, start, [start])]
    explored = []
    explored_set = set()
    steps = []

    while pq:
        g, _, node, path = heapq.heappop(pq)
        if node in explored_set:
            continue

        h = get_heuristic(graph, node)
        explored.append(node)
        explored_set.add(node)

        if node == goal:
            frontier_items = [
                {"node": n, "label": format_entry(n, ng, get_heuristic(graph, n))}
                for ng, _, n, _ in sorted(pq)
            ]
            steps.append(make_step(len(steps) + 1, node, g, h, [], frontier_items, explored, "Goal found"))
            return make_result("UCS", path, g, steps, start_time)

        added = []
        for neighbor, edge_cost in adj.get(node, []):
            if neighbor not in explored_set:
                counter += 1
                new_g = g + edge_cost
                heapq.heappush(pq, (new_g, counter, neighbor, path + [neighbor]))
                added.append(neighbor)

        frontier_items = [
            {"node": n, "label": format_entry(n, ng, get_heuristic(graph, n))}
            for ng, _, n, _ in sorted(pq)
        ]
        steps.append(make_step(len(steps) + 1, node, g, h, added, frontier_items, explored))

    return make_result("UCS", [], 0.0, steps, start_time)

def greedy_best_first(graph, start, goal):
    start_time = time.perf_counter()
    adj = get_adjacency_list(graph)

    h_start = get_heuristic(graph, start)
    counter = 0
    pq = [(h_start, counter, 0.0, start, [start])]
    explored = []
    explored_set = set()
    steps = []

    while pq:
        h, _, g, node, path = heapq.heappop(pq)
        if node in explored_set:
            continue

        explored.append(node)
        explored_set.add(node)

        if node == goal:
            frontier_items = [
                {"node": n, "label": format_entry(n, ng, nh)}
                for nh, _, ng, n, _ in sorted(pq)
            ]
            steps.append(make_step(len(steps) + 1, node, g, h, [], frontier_items, explored, "Goal found"))
            return make_result("Greedy Best-First", path, g, steps, start_time)

        added = []
        for neighbor, edge_cost in adj.get(node, []):
            if neighbor not in explored_set:
                counter += 1
                new_g = g + edge_cost
                nh = get_heuristic(graph, neighbor)
                heapq.heappush(pq, (nh, counter, new_g, neighbor, path + [neighbor]))
                added.append(neighbor)

        frontier_items = [
            {"node": n, "label": format_entry(n, ng, nh)}
            for nh, _, ng, n, _ in sorted(pq)
        ]
        steps.append(make_step(len(steps) + 1, node, g, h, added, frontier_items, explored))

    return make_result("Greedy Best-First", [], 0.0, steps, start_time)

def astar(graph, start, goal):
    start_time = time.perf_counter()
    adj = get_adjacency_list(graph)

    h_start = get_heuristic(graph, start)
    counter = 0
    pq = [(h_start, counter, 0.0, start, [start])]
    explored = []
    explored_set = set()
    steps = []

    while pq:
        f, _, g, node, path = heapq.heappop(pq)
        if node in explored_set:
            continue

        h = get_heuristic(graph, node)
        explored.append(node)
        explored_set.add(node)

        if node == goal:
            frontier_items = [
                {"node": n, "label": format_entry(n, ng, get_heuristic(graph, n))}
                for nf, _, ng, n, _ in sorted(pq)
            ]
            steps.append(make_step(len(steps) + 1, node, g, h, [], frontier_items, explored, "Goal found"))
            return make_result("A*", path, g, steps, start_time)

        added = []
        for neighbor, edge_cost in adj.get(node, []):
            if neighbor not in explored_set:
                counter += 1
                new_g = g + edge_cost
                nh = get_heuristic(graph, neighbor)
                new_f = new_g + nh
                heapq.heappush(pq, (new_f, counter, new_g, neighbor, path + [neighbor]))
                added.append(neighbor)

        frontier_items = [
            {"node": n, "label": format_entry(n, ng, get_heuristic(graph, n))}
            for nf, _, ng, n, _ in sorted(pq)
        ]
        steps.append(make_step(len(steps) + 1, node, g, h, added, frontier_items, explored))

    return make_result("A*", [], 0.0, steps, start_time)

def _dls_trace(graph, start, goal, limit, start_step=1):

    adj = get_adjacency_list(graph)

    stack = [(start, [start], 0.0, 0)]
    explored = []
    steps = []

    while stack:
        node, path, g, depth = stack.pop()
        h = get_heuristic(graph, node)
        explored.append(node)

        if node == goal:
            frontier_items = [
                {"node": n, "label": format_entry(n, ng, get_heuristic(graph, n))}
                for n, _, ng, _ in reversed(stack)
            ]
            steps.append(
                make_step(
                    start_step + len(steps),
                    node,
                    g,
                    h,
                    [],
                    frontier_items,
                    explored,
                    f"Goal found (limit={limit})",
                )
            )
            return path, g, steps

        added = []
        note = ""
        if depth < limit:
            for neighbor, edge_cost in reversed(adj.get(node, [])):

                if neighbor not in path:
                    stack.append((neighbor, path + [neighbor], g + edge_cost, depth + 1))
                    added.append(neighbor)
        else:
            note = f"Cutoff (depth={depth} == limit={limit})"

        frontier_items = [
            {"node": n, "label": format_entry(n, ng, get_heuristic(graph, n))}
            for n, _, ng, _ in reversed(stack)
        ]
        steps.append(
            make_step(
                start_step + len(steps),
                node,
                g,
                h,
                list(reversed(added)),
                frontier_items,
                explored,
                note,
            )
        )

    return [], 0.0, steps

def dls(graph, start, goal, limit=3):
    start_time = time.perf_counter()
    path, cost, steps = _dls_trace(graph, start, goal, limit)
    return make_result(f"DLS (limit={limit})", path, cost, steps, start_time)

def ids(graph, start, goal, max_depth=None):
    start_time = time.perf_counter()
    if max_depth is None:
        max_depth = len(graph["nodes"])

    all_steps = []
    for limit in range(max_depth + 1):
        path, cost, pass_steps = _dls_trace(
            graph, start, goal, limit, start_step=len(all_steps) + 1
        )

        for s in pass_steps:
            prefix = f"[limit={limit}] "
            s["note"] = prefix + s["note"] if s["note"] else f"[limit={limit}]"
        all_steps.extend(pass_steps)

        if path:
            return make_result("IDS", path, cost, all_steps, start_time)

    return make_result("IDS", [], 0.0, all_steps, start_time)

ALGORITHMS = {
    "BFS": bfs,
    "DFS": dfs,
    "UCS": ucs,
    "Greedy Best-First": greedy_best_first,
    "A*": astar,
    "DLS": dls,
    "IDS": ids,
}

def run_algorithm(algo_name, graph, start, goal, dls_limit=3):

    if algo_name == "DLS":
        return dls(graph, start, goal, limit=dls_limit)
    if algo_name not in ALGORITHMS:
        raise ValueError(f"Unknown algorithm: {algo_name}")
    return ALGORITHMS[algo_name](graph, start, goal)

def run_all_algorithms(graph, start, goal, dls_limit=3):

    ucs_result = ucs(graph, start, goal)
    optimal_cost = ucs_result["path_cost"] if ucs_result["found"] else None

    results = []
    for name in ALGORITHMS:
        r = ucs_result if name == "UCS" else run_algorithm(name, graph, start, goal, dls_limit=dls_limit)

        if not r["found"]:
            r["optimality"] = "No Path"
        elif optimal_cost is None:
            r["optimality"] = "Unknown"
        elif abs(r["path_cost"] - optimal_cost) < 1e-9:
            r["optimality"] = "Optimal"
        else:
            r["optimality"] = f"Suboptimal (+{format_num(r['path_cost'] - optimal_cost)})"
        results.append(r)

    return results
