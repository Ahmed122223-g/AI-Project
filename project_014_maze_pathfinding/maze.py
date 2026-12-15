import os
import random
from collections import deque

CELL_COSTS = {
    ".": 1,
    "S": 1,
    "E": 1,
    "M": 3,
    "W": 5,
}

VALID_CELLS = {".", "S", "E", "#", "M", "W"}

DIRECTIONS = [(-1, 0), (1, 0), (0, -1), (0, 1)]

def get_cell_cost(cell):
    return CELL_COSTS.get(cell, 1)

def find_start_and_goal(grid):
    start = None
    goal = None
    for r in range(len(grid)):
        for c in range(len(grid[r])):
            if grid[r][c] == "S":
                start = (r, c)
            elif grid[r][c] == "E":
                goal = (r, c)
    return start, goal

def get_neighbors(grid, row, col):
    rows = len(grid)
    cols = len(grid[0])
    neighbors = []

    for dr, dc in DIRECTIONS:
        nr = row + dr
        nc = col + dc
        if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#":
            neighbors.append((nr, nc))

    return neighbors

def calculate_path_cost(grid, path):
    if not path or len(path) < 2:
        return 0

    total = 0
    for r, c in path[1:]:
        total += get_cell_cost(grid[r][c])
    return total

def has_any_path(grid, start, goal):
    if start is None or goal is None:
        return False

    queue = deque([start])
    visited = {start}

    while queue:
        r, c = queue.popleft()
        if (r, c) == goal:
            return True
        for nr, nc in get_neighbors(grid, r, c):
            if (nr, nc) not in visited:
                visited.add((nr, nc))
                queue.append((nr, nc))

    return False

def load_maze_from_file(file_path):
    resolved_path = os.path.abspath(file_path)
    if not os.path.isfile(resolved_path):
        raise FileNotFoundError(f"Maze file not found: {file_path}")

    grid = []
    with open(resolved_path, "r", encoding="utf-8") as f:
        for line in f:
            stripped = line.strip().upper()
            if not stripped:
                continue
            row = list(stripped)
            for ch in row:
                if ch not in VALID_CELLS:
                    raise ValueError(
                        f"Invalid character '{ch}' in maze file. "
                        f"Allowed: {sorted(VALID_CELLS)}"
                    )
            grid.append(row)

    if not grid:
        raise ValueError("Maze file is empty.")

    width = len(grid[0])
    for row in grid:
        if len(row) != width:
            raise ValueError("All rows in the maze file must have the same length.")

    start, goal = find_start_and_goal(grid)
    if start is None or goal is None:
        raise ValueError("Maze file must contain both 'S' (start) and 'E' (end).")

    return grid

def save_maze_to_file(grid, file_path):
    resolved_path = os.path.abspath(file_path)
    parent = os.path.dirname(resolved_path)
    if parent:
        os.makedirs(parent, exist_ok=True)

    with open(resolved_path, "w", encoding="utf-8") as f:
        for row in grid:
            f.write("".join(row) + "\n")

def generate_random_maze(
    rows=15,
    cols=15,
    wall_prob=0.25,
    mud_prob=0.12,
    water_prob=0.08,
    seed=None,
    max_attempts=50,
):
    rng = random.Random(seed)
    start = (0, 0)
    goal = (rows - 1, cols - 1)

    for _ in range(max_attempts):
        grid = []
        for r in range(rows):
            row = []
            for c in range(cols):
                roll = rng.random()
                if roll < wall_prob:
                    row.append("#")
                elif roll < wall_prob + mud_prob:
                    row.append("M")
                elif roll < wall_prob + mud_prob + water_prob:
                    row.append("W")
                else:
                    row.append(".")
            grid.append(row)

        grid[start[0]][start[1]] = "S"
        grid[goal[0]][goal[1]] = "E"

        if has_any_path(grid, start, goal):
            return grid

    r, c = start
    while (r, c) != goal:
        if grid[r][c] == "#":
            grid[r][c] = "."
        if r < goal[0] and (c == goal[1] or rng.random() < 0.5):
            r += 1
        elif c < goal[1]:
            c += 1
    grid[start[0]][start[1]] = "S"
    grid[goal[0]][goal[1]] = "E"
    return grid

def print_maze_with_path(grid, path=None):
    path_set = set(path) if path else set()
    for r in range(len(grid)):
        line_chars = []
        for c in range(len(grid[r])):
            cell = grid[r][c]
            if (r, c) in path_set and cell not in ("S", "E"):
                line_chars.append("*")
            else:
                line_chars.append(cell)
        print(" ".join(line_chars))
