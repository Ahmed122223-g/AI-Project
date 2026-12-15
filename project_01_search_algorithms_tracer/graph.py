import heapq
import json
import os

def create_empty_graph():

    return {
        "start": None,
        "goal": None,
        "nodes": {},
        "edges": [],
        "directed": False,
    }

def load_graph_from_file(file_path):

    resolved = os.path.abspath(file_path)
    if not os.path.isfile(resolved):
        raise FileNotFoundError(f"Graph file not found: {file_path}")

    with open(resolved, "r", encoding="utf-8") as f:
        data = json.load(f)

    if "nodes" not in data or "edges" not in data:
        raise ValueError("Graph JSON must contain 'nodes' and 'edges'.")

    graph = {
        "start": data.get("start"),
        "goal": data.get("goal"),
        "nodes": {},
        "edges": [],
        "directed": bool(data.get("directed", False)),
    }

    for name, info in data["nodes"].items():
        graph["nodes"][str(name)] = {
            "x": float(info.get("x", 100)),
            "y": float(info.get("y", 100)),
            "h": float(info.get("h", 0)),
        }

    for edge in data["edges"]:
        u = str(edge["from"])
        v = str(edge["to"])
        cost = float(edge["cost"])
        if u not in graph["nodes"] or v not in graph["nodes"]:
            raise ValueError(f"Edge references unknown node: {u} -> {v}")
        if cost < 0:
            raise ValueError(f"Edge cost cannot be negative: {u} -> {v} ({cost})")
        graph["edges"].append({"from": u, "to": v, "cost": cost})

    return graph

def save_graph_to_file(graph, file_path):

    resolved = os.path.abspath(file_path)
    parent = os.path.dirname(resolved)
    if parent:
        os.makedirs(parent, exist_ok=True)

    with open(resolved, "w", encoding="utf-8") as f:
        json.dump(graph, f, indent=2)

def get_adjacency_list(graph):

    adj = {node: [] for node in graph["nodes"]}
    directed = graph.get("directed", False)

    for edge in graph["edges"]:
        u = edge["from"]
        v = edge["to"]
        cost = edge["cost"]
        if u in adj and v in adj:
            adj[u].append((v, cost))
            if not directed:
                adj[v].append((u, cost))

    for node in adj:
        adj[node].sort(key=lambda item: item[0])

    return adj

def get_heuristic(graph, node):

    return float(graph["nodes"].get(node, {}).get("h", 0))

def compute_exact_costs_to_goal(graph, goal):

    if goal not in graph["nodes"]:
        return {}

    rev_adj = {node: [] for node in graph["nodes"]}
    directed = graph.get("directed", False)
    for edge in graph["edges"]:
        u = edge["from"]
        v = edge["to"]
        cost = edge["cost"]
        if u in rev_adj and v in rev_adj:
            rev_adj[v].append((u, cost))
            if not directed:
                rev_adj[u].append((v, cost))

    dist = {goal: 0.0}
    pq = [(0.0, goal)]

    while pq:
        d, node = heapq.heappop(pq)
        if d > dist.get(node, float("inf")):
            continue
        for prev_node, cost in rev_adj[node]:
            new_d = d + cost
            if new_d < dist.get(prev_node, float("inf")):
                dist[prev_node] = new_d
                heapq.heappush(pq, (new_d, prev_node))

    return dist

def check_heuristic(graph):

    goal = graph.get("goal")
    if not goal or goal not in graph["nodes"]:
        return {
            "admissible": False,
            "consistent": False,
            "true_costs": {},
            "admissible_violations": [],
            "consistent_violations": [],
            "violating_nodes": set(),
            "violating_edges": set(),
            "summary": "Goal node is missing or invalid.",
        }

    true_costs = compute_exact_costs_to_goal(graph, goal)
    adj = get_adjacency_list(graph)

    admissible_violations = []
    consistent_violations = []
    violating_nodes = set()
    violating_edges = set()

    for node in sorted(graph["nodes"]):
        h = get_heuristic(graph, node)
        h_star = true_costs.get(node)
        if h_star is None:
            continue
        if h > h_star + 1e-9 or (node == goal and abs(h) > 1e-9):
            admissible_violations.append((node, h, h_star))
            violating_nodes.add(node)

    seen_pairs = set()
    for u in sorted(adj):
        hu = get_heuristic(graph, u)
        for v, cost in adj[u]:
            if (u, v) in seen_pairs:
                continue
            seen_pairs.add((u, v))
            hv = get_heuristic(graph, v)
            if hu > cost + hv + 1e-9:
                consistent_violations.append((u, v, hu, cost, hv))
                violating_nodes.add(u)
                violating_edges.add((u, v))

    is_admissible = len(admissible_violations) == 0
    is_consistent = len(consistent_violations) == 0

    lines = [
        "=== Heuristic Check (Admissibility & Consistency) ===",
        f"Goal node: {goal}",
        f"Admissible (h(n) <= h*(n)): {'YES' if is_admissible else 'NO'}",
    ]

    if admissible_violations:
        for node, h, h_star in admissible_violations:
            lines.append(f"  [Admissibility Violation] {node}: h={h:g} > h*={h_star:g}")
    else:
        lines.append("  All nodes satisfy h(n) <= h*(n).")

    lines.append(f"Consistent (h(u) <= c(u,v) + h(v)): {'YES' if is_consistent else 'NO'}")
    if consistent_violations:
        for u, v, hu, cost, hv in consistent_violations:
            lines.append(
                f"  [Consistency Violation] {u} -> {v}: "
                f"h({u})={hu:g} > c({u},{v})={cost:g} + h({v})={hv:g} (={cost + hv:g})"
            )
    else:
        lines.append("  All edges satisfy h(u) <= c(u,v) + h(v).")

    return {
        "admissible": is_admissible,
        "consistent": is_consistent,
        "true_costs": true_costs,
        "admissible_violations": admissible_violations,
        "consistent_violations": consistent_violations,
        "violating_nodes": violating_nodes,
        "violating_edges": violating_edges,
        "summary": "\n".join(lines),
    }
