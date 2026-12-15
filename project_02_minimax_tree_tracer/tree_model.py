import copy
import json
import random

def load_tree_from_file(file_path):

    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if "root" not in data:
        raise ValueError("JSON file must contain a 'root' node.")
    normalize_node(data["root"], expected_type=data["root"].get("type", "MAX"))
    return data

def normalize_node(node, expected_type="MAX"):

    children = node.get("children", [])
    if children:
        node["type"] = node.get("type", expected_type).upper()
        next_type = "MIN" if node["type"] == "MAX" else "MAX"
        for child in children:
            normalize_node(child, expected_type=next_type)
    else:
        node["type"] = "LEAF"
        node["children"] = []
        if "value" not in node:
            raise ValueError(f"Leaf node '{node.get('id', '?')}' is missing a 'value'.")

def generate_random_tree(depth=3, branching=2, seed=None, value_range=(-10, 20)):

    rng = random.Random(seed)
    internal_counter = [0]
    leaf_counter = [0]

    def build_node(level, is_max):
        if level == depth:
            leaf_counter[0] += 1
            return {
                "id": f"L{leaf_counter[0]}",
                "type": "LEAF",
                "value": rng.randint(value_range[0], value_range[1]),
                "children": [],
            }

        internal_counter[0] += 1
        node_id = "Root" if level == 0 else f"N{internal_counter[0]}"
        children = [build_node(level + 1, not is_max) for _ in range(branching)]
        return {
            "id": node_id,
            "type": "MAX" if is_max else "MIN",
            "children": children,
        }

    root = build_node(0, True)
    return {
        "name": f"Random Tree (depth={depth}, b={branching}, seed={seed})",
        "description": "Randomly generated game tree.",
        "root": root,
    }

def compute_exact_values(node):

    values = {}

    def dfs(curr):
        if curr["type"] == "LEAF":
            values[curr["id"]] = curr["value"]
            return curr["value"]
        child_vals = [dfs(c) for c in curr["children"]]
        val = max(child_vals) if curr["type"] == "MAX" else min(child_vals)
        values[curr["id"]] = val
        return val

    dfs(node)
    return values

def reorder_tree(tree_data, ordering="original"):

    cloned = copy.deepcopy(tree_data)
    if ordering == "original":
        return cloned

    values = compute_exact_values(cloned["root"])

    def sort_children(node):
        if node["type"] == "LEAF":
            return
        for c in node["children"]:
            sort_children(c)
        reverse = (node["type"] == "MAX" and ordering == "best") or (
            node["type"] == "MIN" and ordering == "worst"
        )
        node["children"].sort(key=lambda c: values[c["id"]], reverse=reverse)

    sort_children(cloned["root"])
    return cloned

def count_leaves(node):

    if not node.get("children"):
        return 1
    return sum(count_leaves(c) for c in node["children"])

def get_tree_depth(node):

    if not node.get("children"):
        return 0
    return 1 + max(get_tree_depth(c) for c in node["children"])

def get_all_nodes(node):

    result = [node]
    for child in node.get("children", []):
        result.extend(get_all_nodes(child))
    return result

def compute_tree_layout(root, width=900, height=460, x_pad=50, y_pad=50):

    depth = max(get_tree_depth(root), 1)
    total_leaves = max(count_leaves(root), 1)
    usable_w = max(width - 2 * x_pad, 100)
    usable_h = max(height - 2 * y_pad, 100)

    positions = {}
    leaf_index = [0]

    def place(node, level):
        y = y_pad + (level / depth) * usable_h
        children = node.get("children", [])
        if not children:
            if total_leaves == 1:
                x = width / 2
            else:
                x = x_pad + (leaf_index[0] / (total_leaves - 1)) * usable_w
            leaf_index[0] += 1
        else:
            child_xs = [place(c, level + 1) for c in children]
            x = sum(child_xs) / len(child_xs)
        positions[node["id"]] = (x, y)
        return x

    place(root, 0)
    return positions
