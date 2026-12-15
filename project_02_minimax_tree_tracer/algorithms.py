import math
import time

def _fmt_bound(value):

    if value == -math.inf:
        return "-inf"
    if value == math.inf:
        return "+inf"
    return str(value)

def _collect_subtree_edges(node):

    nodes = [node["id"]]
    edges = []
    for child in node.get("children", []):
        edges.append((node["id"], child["id"]))
        sub_nodes, sub_edges = _collect_subtree_edges(child)
        nodes.extend(sub_nodes)
        edges.extend(sub_edges)
    return nodes, edges

def minimax_trace(root):

    t0 = time.perf_counter()
    steps = []
    node_values = {}
    evaluated_leaves = 0
    best_child = {}

    def rec(node):
        nonlocal evaluated_leaves
        nid = node["id"]
        ntype = node["type"]

        if ntype == "LEAF":
            val = node["value"]
            evaluated_leaves += 1
            node_values[nid] = val
            steps.append({
                "node": nid,
                "action": "EVAL_LEAF",
                "value": val,
                "alpha": None,
                "beta": None,
                "message": f"Evaluate leaf {nid} = {val}",
                "pruned_edges": [],
                "pruned_nodes": [],
            })
            return val

        steps.append({
            "node": nid,
            "action": "ENTER",
            "value": None,
            "alpha": None,
            "beta": None,
            "message": f"Enter {ntype} node {nid}",
            "pruned_edges": [],
            "pruned_nodes": [],
        })

        best_val = -math.inf if ntype == "MAX" else math.inf
        chosen = None
        for child in node["children"]:
            cval = rec(child)
            if (ntype == "MAX" and cval > best_val) or (ntype == "MIN" and cval < best_val):
                best_val = cval
                chosen = child["id"]

        node_values[nid] = best_val
        best_child[nid] = chosen
        steps.append({
            "node": nid,
            "action": "SET_VALUE",
            "value": best_val,
            "alpha": None,
            "beta": None,
            "message": f"Set {ntype} node {nid} = {best_val} (best child: {chosen})",
            "pruned_edges": [],
            "pruned_nodes": [],
        })
        return best_val

    root_val = rec(root)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0

    pv_path = [root["id"]]
    curr_id = root["id"]
    while curr_id in best_child and best_child[curr_id] is not None:
        curr_id = best_child[curr_id]
        pv_path.append(curr_id)

    return {
        "algorithm": "Minimax",
        "value": root_val,
        "evaluated_leaves": evaluated_leaves,
        "node_values": node_values,
        "pruned_edges": [],
        "pruned_nodes": [],
        "best_path": pv_path,
        "steps": steps,
        "time_ms": elapsed_ms,
    }

def alphabeta_trace(root):

    t0 = time.perf_counter()
    steps = []
    node_values = {}
    pruned_edges = []
    pruned_nodes = []
    evaluated_leaves = 0
    best_child = {}

    def rec(node, alpha, beta):
        nonlocal evaluated_leaves
        nid = node["id"]
        ntype = node["type"]

        if ntype == "LEAF":
            val = node["value"]
            evaluated_leaves += 1
            node_values[nid] = val
            steps.append({
                "node": nid,
                "action": "EVAL_LEAF",
                "value": val,
                "alpha": alpha,
                "beta": beta,
                "message": (
                    f"Evaluate leaf {nid} = {val} "
                    f"[alpha={_fmt_bound(alpha)}, beta={_fmt_bound(beta)}]"
                ),
                "pruned_edges": [],
                "pruned_nodes": [],
            })
            return val

        steps.append({
            "node": nid,
            "action": "ENTER",
            "value": None,
            "alpha": alpha,
            "beta": beta,
            "message": (
                f"Enter {ntype} node {nid} "
                f"[alpha={_fmt_bound(alpha)}, beta={_fmt_bound(beta)}]"
            ),
            "pruned_edges": [],
            "pruned_nodes": [],
        })

        if ntype == "MAX":
            best_val = -math.inf
            chosen = None
            children = node["children"]
            for i, child in enumerate(children):
                cval = rec(child, alpha, beta)
                if cval > best_val:
                    best_val = cval
                    chosen = child["id"]
                if best_val > alpha:
                    alpha = best_val
                steps.append({
                    "node": nid,
                    "action": "UPDATE_BOUND",
                    "value": best_val,
                    "alpha": alpha,
                    "beta": beta,
                    "message": (
                        f"At MAX {nid}: value={best_val}, "
                        f"alpha={_fmt_bound(alpha)}, beta={_fmt_bound(beta)}"
                    ),
                    "pruned_edges": [],
                    "pruned_nodes": [],
                })
                if beta <= alpha and i + 1 < len(children):
                    new_p_edges = []
                    new_p_nodes = []
                    for rem in children[i + 1 :]:
                        edge = (nid, rem["id"])
                        new_p_edges.append(edge)
                        sub_n, sub_e = _collect_subtree_edges(rem)
                        new_p_nodes.extend(sub_n)
                        new_p_edges.extend(sub_e)
                    pruned_edges.extend(new_p_edges)
                    pruned_nodes.extend(new_p_nodes)
                    steps.append({
                        "node": nid,
                        "action": "PRUNE",
                        "value": best_val,
                        "alpha": alpha,
                        "beta": beta,
                        "message": (
                            f"PRUNE at MAX {nid} (beta={_fmt_bound(beta)} <= "
                            f"alpha={_fmt_bound(alpha)}): cut {[c['id'] for c in children[i+1:]]}"
                        ),
                        "pruned_edges": new_p_edges,
                        "pruned_nodes": new_p_nodes,
                    })
                    break
        else:
            best_val = math.inf
            chosen = None
            children = node["children"]
            for i, child in enumerate(children):
                cval = rec(child, alpha, beta)
                if cval < best_val:
                    best_val = cval
                    chosen = child["id"]
                if best_val < beta:
                    beta = best_val
                steps.append({
                    "node": nid,
                    "action": "UPDATE_BOUND",
                    "value": best_val,
                    "alpha": alpha,
                    "beta": beta,
                    "message": (
                        f"At MIN {nid}: value={best_val}, "
                        f"alpha={_fmt_bound(alpha)}, beta={_fmt_bound(beta)}"
                    ),
                    "pruned_edges": [],
                    "pruned_nodes": [],
                })
                if beta <= alpha and i + 1 < len(children):
                    new_p_edges = []
                    new_p_nodes = []
                    for rem in children[i + 1 :]:
                        edge = (nid, rem["id"])
                        new_p_edges.append(edge)
                        sub_n, sub_e = _collect_subtree_edges(rem)
                        new_p_nodes.extend(sub_n)
                        new_p_edges.extend(sub_e)
                    pruned_edges.extend(new_p_edges)
                    pruned_nodes.extend(new_p_nodes)
                    steps.append({
                        "node": nid,
                        "action": "PRUNE",
                        "value": best_val,
                        "alpha": alpha,
                        "beta": beta,
                        "message": (
                            f"PRUNE at MIN {nid} (beta={_fmt_bound(beta)} <= "
                            f"alpha={_fmt_bound(alpha)}): cut {[c['id'] for c in children[i+1:]]}"
                        ),
                        "pruned_edges": new_p_edges,
                        "pruned_nodes": new_p_nodes,
                    })
                    break

        node_values[nid] = best_val
        best_child[nid] = chosen
        steps.append({
            "node": nid,
            "action": "SET_VALUE",
            "value": best_val,
            "alpha": alpha,
            "beta": beta,
            "message": f"Set {ntype} node {nid} = {best_val} (best child: {chosen})",
            "pruned_edges": [],
            "pruned_nodes": [],
        })
        return best_val

    root_val = rec(root, -math.inf, math.inf)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0

    pv_path = [root["id"]]
    curr_id = root["id"]
    while curr_id in best_child and best_child[curr_id] is not None:
        curr_id = best_child[curr_id]
        pv_path.append(curr_id)

    return {
        "algorithm": "Alpha-Beta",
        "value": root_val,
        "evaluated_leaves": evaluated_leaves,
        "node_values": node_values,
        "pruned_edges": pruned_edges,
        "pruned_nodes": pruned_nodes,
        "best_path": pv_path,
        "steps": steps,
        "time_ms": elapsed_ms,
    }

def run_all_orderings(tree_data):

    from tree_model import count_leaves, reorder_tree

    total_leaves = count_leaves(tree_data["root"])
    results = []

    mm = minimax_trace(tree_data["root"])
    mm["label"] = "Minimax (Original)"
    mm["total_leaves"] = total_leaves
    results.append(mm)

    for ordering, label in [
        ("original", "Alpha-Beta (Original)"),
        ("best", "Alpha-Beta (Best Order)"),
        ("worst", "Alpha-Beta (Worst Order)"),
    ]:
        ordered = reorder_tree(tree_data, ordering=ordering)
        res = alphabeta_trace(ordered["root"])
        res["label"] = label
        res["total_leaves"] = total_leaves
        results.append(res)

    return results
