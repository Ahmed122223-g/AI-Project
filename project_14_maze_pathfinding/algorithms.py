import heapq
import math
import time
from collections import deque

from maze import calculate_path_cost, get_cell_cost, get_neighbors

def build_path(parent, goal):
    path = []
    node = goal
    while node is not None:
        path.append(node)
        node = parent.get(node)
    path.reverse()
    return path

def make_result(name, grid, path, explored, start_time, expanded_count=None):
    elapsed_ms = (time.perf_counter() - start_time) * 1000.0
    found = len(path) > 0
    return {
        "name": name,
        "path": path,
        "explored": explored,
        "expanded_nodes": expanded_count if expanded_count is not None else len(explored),
        "path_length": len(path) - 1 if found else 0,
        "path_cost": calculate_path_cost(grid, path) if found else 0,
        "time_ms": elapsed_ms,
        "found": found,
    }

def manhattan_distance(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])

def euclidean_distance(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])

def non_admissible_heuristic(a, b):
    return 3 * (abs(a[0] - b[0]) + abs(a[1] - b[1]))

HEURISTICS = {
    "manhattan": manhattan_distance,
    "euclidean": euclidean_distance,
    "weighted": non_admissible_heuristic,
}

def bfs(grid, start, goal):
    start_time = time.perf_counter()
    queue = deque([start])
    visited = {start}
    parent = {start: None}
    explored = []

    while queue:
        current = queue.popleft()
        explored.append(current)

        if current == goal:
            return make_result("BFS", grid, build_path(parent, goal), explored, start_time)

        for neighbor in get_neighbors(grid, current[0], current[1]):
            if neighbor not in visited:
                visited.add(neighbor)
                parent[neighbor] = current
                queue.append(neighbor)

    return make_result("BFS", grid, [], explored, start_time)

def dfs(grid, start, goal):
    start_time = time.perf_counter()
    stack = [start]
    visited = {start}
    parent = {start: None}
    explored = []

    while stack:
        current = stack.pop()
        explored.append(current)

        if current == goal:
            return make_result("DFS", grid, build_path(parent, goal), explored, start_time)

        for neighbor in reversed(get_neighbors(grid, current[0], current[1])):
            if neighbor not in visited:
                visited.add(neighbor)
                parent[neighbor] = current
                stack.append(neighbor)

    return make_result("DFS", grid, [], explored, start_time)

def ucs(grid, start, goal):
    start_time = time.perf_counter()
    pq = []
    counter = 0
    heapq.heappush(pq, (0, counter, start))

    best_cost = {start: 0}
    parent = {start: None}
    visited = set()
    explored = []

    while pq:
        cost, _, current = heapq.heappop(pq)

        if current in visited:
            continue
        visited.add(current)
        explored.append(current)

        if current == goal:
            return make_result("UCS", grid, build_path(parent, goal), explored, start_time)

        for neighbor in get_neighbors(grid, current[0], current[1]):
            new_cost = cost + get_cell_cost(grid[neighbor[0]][neighbor[1]])
            if neighbor not in best_cost or new_cost < best_cost[neighbor]:
                best_cost[neighbor] = new_cost
                parent[neighbor] = current
                counter += 1
                heapq.heappush(pq, (new_cost, counter, neighbor))

    return make_result("UCS", grid, [], explored, start_time)

def _dls_iterative(grid, start, goal, limit):
    stack = [(start, 0)]
    parent = {start: None}
    best_depth = {start: 0}
    explored = []

    while stack:
        current, depth = stack.pop()
        explored.append(current)

        if current == goal:
            return build_path(parent, goal), explored

        if depth < limit:
            for neighbor in reversed(get_neighbors(grid, current[0], current[1])):
                next_depth = depth + 1
                if neighbor not in best_depth or next_depth < best_depth[neighbor]:
                    best_depth[neighbor] = next_depth
                    parent[neighbor] = current
                    stack.append((neighbor, next_depth))

    return [], explored

def ids(grid, start, goal, max_depth=None):
    start_time = time.perf_counter()
    rows = len(grid)
    cols = len(grid[0])
    if max_depth is None:
        max_depth = rows * cols

    total_expanded = 0
    last_explored = []

    for limit in range(max_depth + 1):
        path, pass_explored = _dls_iterative(grid, start, goal, limit)
        total_expanded += len(pass_explored)
        last_explored = pass_explored

        if path:
            return make_result(
                "IDS",
                grid,
                path,
                last_explored,
                start_time,
                expanded_count=total_expanded,
            )

    return make_result(
        "IDS",
        grid,
        [],
        last_explored,
        start_time,
        expanded_count=total_expanded,
    )

def greedy_best_first(grid, start, goal, heuristic_name="manhattan"):
    start_time = time.perf_counter()
    heuristic = HEURISTICS[heuristic_name]

    pq = []
    counter = 0
    heapq.heappush(pq, (heuristic(start, goal), counter, start))

    visited = {start}
    parent = {start: None}
    explored = []

    while pq:
        _, _, current = heapq.heappop(pq)
        explored.append(current)

        if current == goal:
            return make_result(
                f"Greedy ({heuristic_name.title()})",
                grid,
                build_path(parent, goal),
                explored,
                start_time,
            )

        for neighbor in get_neighbors(grid, current[0], current[1]):
            if neighbor not in visited:
                visited.add(neighbor)
                parent[neighbor] = current
                counter += 1
                h = heuristic(neighbor, goal)
                heapq.heappush(pq, (h, counter, neighbor))

    return make_result(
        f"Greedy ({heuristic_name.title()})",
        grid,
        [],
        explored,
        start_time,
    )

def astar(grid, start, goal, heuristic_name="manhattan"):
    start_time = time.perf_counter()
    heuristic = HEURISTICS[heuristic_name]

    labels = {
        "manhattan": "A*",
        "euclidean": "A* (Euclidean)",
        "weighted": "A* (Non-Admissible 3x)",
    }
    algo_name = labels.get(heuristic_name, f"A* ({heuristic_name})")

    pq = []
    counter = 0
    heapq.heappush(pq, (heuristic(start, goal), counter, 0, start))

    best_g = {start: 0}
    parent = {start: None}
    visited = set()
    explored = []

    while pq:
        _, _, g_cost, current = heapq.heappop(pq)

        if current in visited:
            continue
        visited.add(current)
        explored.append(current)

        if current == goal:
            return make_result(
                algo_name,
                grid,
                build_path(parent, goal),
                explored,
                start_time,
            )

        for neighbor in get_neighbors(grid, current[0], current[1]):
            new_g = g_cost + get_cell_cost(grid[neighbor[0]][neighbor[1]])
            if neighbor not in best_g or new_g < best_g[neighbor]:
                best_g[neighbor] = new_g
                parent[neighbor] = current
                f_cost = new_g + heuristic(neighbor, goal)
                counter += 1
                heapq.heappush(pq, (f_cost, counter, new_g, neighbor))

    return make_result(algo_name, grid, [], explored, start_time)

def bidirectional_search(grid, start, goal):
    start_time = time.perf_counter()

    if start == goal:
        return make_result("Bidirectional", grid, [start], [start], start_time)

    q_start = deque([start])
    q_goal = deque([goal])

    parent_start = {start: None}
    parent_goal = {goal: None}

    visited_start = {start}
    visited_goal = {goal}
    explored = []

    def join_paths(meeting_node):
        first_half = build_path(parent_start, meeting_node)
        second_half = []
        node = parent_goal.get(meeting_node)
        while node is not None:
            second_half.append(node)
            node = parent_goal.get(node)
        return first_half + second_half

    while q_start and q_goal:
        curr_s = q_start.popleft()
        explored.append(curr_s)
        for neighbor in get_neighbors(grid, curr_s[0], curr_s[1]):
            if neighbor not in visited_start:
                visited_start.add(neighbor)
                parent_start[neighbor] = curr_s
                if neighbor in visited_goal:
                    path = join_paths(neighbor)
                    return make_result("Bidirectional", grid, path, explored, start_time)
                q_start.append(neighbor)

        curr_g = q_goal.popleft()
        explored.append(curr_g)
        for neighbor in get_neighbors(grid, curr_g[0], curr_g[1]):
            if neighbor not in visited_goal:
                visited_goal.add(neighbor)
                parent_goal[neighbor] = curr_g
                if neighbor in visited_start:
                    path = join_paths(neighbor)
                    return make_result("Bidirectional", grid, path, explored, start_time)
                q_goal.append(neighbor)

    return make_result("Bidirectional", grid, [], explored, start_time)

ALGORITHMS = {
    "BFS": bfs,
    "DFS": dfs,
    "UCS": ucs,
    "IDS": ids,
    "Greedy": lambda g, s, e: greedy_best_first(g, s, e, "manhattan"),
    "A*": lambda g, s, e: astar(g, s, e, "manhattan"),
    "A* (Euclidean)": lambda g, s, e: astar(g, s, e, "euclidean"),
    "A* (Non-Admissible 3x)": lambda g, s, e: astar(g, s, e, "weighted"),
    "Bidirectional": bidirectional_search,
}

def run_algorithm(algo_name, grid, start, goal):
    if algo_name not in ALGORITHMS:
        raise ValueError(f"Unknown algorithm: {algo_name}")
    return ALGORITHMS[algo_name](grid, start, goal)

def run_all_algorithms(grid, start, goal, include_ids=True):
    results = []
    for name, func in ALGORITHMS.items():
        if name == "IDS" and not include_ids:
            continue
        results.append(func(grid, start, goal))
    return results
