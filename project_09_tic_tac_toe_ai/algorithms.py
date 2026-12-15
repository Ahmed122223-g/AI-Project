import math
import random
import time

from board import (
    PLAYER_X,
    check_winner,
    evaluate_board,
    get_legal_moves,
    make_move,
    other_player,
)

def random_move(board, player, rng=None):

    t0 = time.perf_counter()
    moves = get_legal_moves(board)
    if not moves:
        return {"move": None, "score": 0, "nodes": 0, "pruned": 0, "time_ms": 0.0}
    chooser = rng if rng is not None else random
    move = chooser.choice(moves)
    elapsed = (time.perf_counter() - t0) * 1000
    return {
        "move": move,
        "score": 0,
        "nodes": 1,
        "pruned": 0,
        "time_ms": elapsed,
        "algorithm": "Random",
    }

def _terminal_score(winner, ai_player, depth):

    if winner == ai_player:
        return 1000 - depth
    if winner == other_player(ai_player):
        return -1000 + depth
    return 0

def minimax(board, depth, is_maximizing, ai_player, current_player, max_depth=None, stats=None):

    if stats is not None:
        stats["nodes"] += 1

    winner = check_winner(board)
    if winner is not None:
        return _terminal_score(winner, ai_player, depth)

    if max_depth is not None and depth >= max_depth:
        return evaluate_board(board, ai_player)

    moves = get_legal_moves(board)
    if is_maximizing:
        best = -math.inf
        for r, c in moves:
            child = make_move(board, r, c, current_player)
            val = minimax(
                child, depth + 1, False, ai_player, other_player(current_player), max_depth, stats
            )
            if val > best:
                best = val
        return best
    else:
        best = math.inf
        for r, c in moves:
            child = make_move(board, r, c, current_player)
            val = minimax(
                child, depth + 1, True, ai_player, other_player(current_player), max_depth, stats
            )
            if val < best:
                best = val
        return best

def alpha_beta(
    board, depth, alpha, beta, is_maximizing, ai_player, current_player, max_depth=None, stats=None
):

    if stats is not None:
        stats["nodes"] += 1

    winner = check_winner(board)
    if winner is not None:
        return _terminal_score(winner, ai_player, depth)

    if max_depth is not None and depth >= max_depth:
        return evaluate_board(board, ai_player)

    moves = get_legal_moves(board)
    if is_maximizing:
        best = -math.inf
        for idx, (r, c) in enumerate(moves):
            child = make_move(board, r, c, current_player)
            val = alpha_beta(
                child, depth + 1, alpha, beta, False, ai_player, other_player(current_player), max_depth, stats
            )
            if val > best:
                best = val
            if val > alpha:
                alpha = val
            if beta <= alpha:
                if stats is not None:
                    stats["pruned"] += len(moves) - idx - 1
                break
        return best
    else:
        best = math.inf
        for idx, (r, c) in enumerate(moves):
            child = make_move(board, r, c, current_player)
            val = alpha_beta(
                child, depth + 1, alpha, beta, True, ai_player, other_player(current_player), max_depth, stats
            )
            if val < best:
                best = val
            if val < beta:
                beta = val
            if beta <= alpha:
                if stats is not None:
                    stats["pruned"] += len(moves) - idx - 1
                break
        return best

def choose_ai_move(board, player=PLAYER_X, algorithm="alpha_beta", difficulty="hard", max_depth=None, rng=None):

    if difficulty == "easy":
        return random_move(board, player, rng=rng)

    size = len(board)
    if max_depth is None:
        if difficulty == "medium":
            max_depth = 2
        else:
            max_depth = None if size == 3 else 3

    moves = get_legal_moves(board)
    if not moves:
        return {"move": None, "score": 0, "nodes": 0, "pruned": 0, "time_ms": 0.0, "algorithm": algorithm}

    stats = {"nodes": 0, "pruned": 0}
    best_move = moves[0]
    best_score = -math.inf
    alpha = -math.inf
    beta = math.inf
    t0 = time.perf_counter()

    for idx, (r, c) in enumerate(moves):
        child = make_move(board, r, c, player)
        if algorithm == "minimax":
            val = minimax(child, 1, False, player, other_player(player), max_depth, stats)
        else:
            val = alpha_beta(child, 1, alpha, beta, False, player, other_player(player), max_depth, stats)
            if val > alpha:
                alpha = val
        if val > best_score:
            best_score = val
            best_move = (r, c)

    elapsed = (time.perf_counter() - t0) * 1000
    return {
        "move": best_move,
        "score": best_score,
        "nodes": stats["nodes"],
        "pruned": stats["pruned"],
        "time_ms": elapsed,
        "algorithm": "Minimax" if algorithm == "minimax" else "Alpha-Beta",
        "max_depth": max_depth,
    }

def build_tree_preview(board, player=PLAYER_X, max_depth=None, max_children=6):

    size = len(board)
    if max_depth is None:
        max_depth = None if size == 3 else 3

    moves = get_legal_moves(board)
    alpha = -math.inf
    beta = math.inf
    best_score = -math.inf
    best_move = None
    level1_nodes = []
    opp = other_player(player)

    for r, c in moves[:max_children]:
        child = make_move(board, r, c, player)
        winner = check_winner(child)
        l2_nodes = []

        if winner is not None:
            l1_val = _terminal_score(winner, player, 1)
        elif max_depth is not None and 1 >= max_depth:
            l1_val = evaluate_board(child, player)
        else:
            l1_val = math.inf
            local_beta = beta
            replies = get_legal_moves(child)
            pruned_here = False
            for idx, (rr, cc) in enumerate(replies[:max_children]):
                grandchild = make_move(child, rr, cc, opp)
                if pruned_here:
                    l2_nodes.append({"move": (rr, cc), "value": None, "pruned": True})
                    continue
                val = alpha_beta(
                    grandchild, 2, alpha, local_beta, True, player, player, max_depth, stats=None
                )
                l2_nodes.append({"move": (rr, cc), "value": val, "pruned": False})
                if val < l1_val:
                    l1_val = val
                if val < local_beta:
                    local_beta = val
                if local_beta <= alpha:
                    pruned_here = True

        if l1_val > best_score:
            best_score = l1_val
            best_move = (r, c)
        if l1_val > alpha:
            alpha = l1_val

        level1_nodes.append({"move": (r, c), "value": l1_val, "children": l2_nodes})

    return {
        "player": player,
        "best_move": best_move,
        "best_value": best_score if best_move is not None else 0,
        "children": level1_nodes,
        "truncated": len(moves) > max_children,
    }

def format_tree_preview(tree):

    lines = [
        f"Root (MAX = {tree['player']}) -> best move: {tree['best_move']} (value={tree['best_value']})"
    ]
    for node in tree["children"]:
        r, c = node["move"]
        lines.append(f"  ├─ Move ({r},{c}) [MIN node] -> value = {node['value']}")
        for child in node["children"]:
            rr, cc = child["move"]
            if child["pruned"]:
                lines.append(f"  │    └─ Reply ({rr},{cc}) -> [PRUNED]")
            else:
                lines.append(f"  │    └─ Reply ({rr},{cc}) -> value = {child['value']}")
    if tree["truncated"]:
        lines.append("  (Note: showing first branch candidates for readability)")
    return "\n".join(lines)
