import os
import time

def nim_sum(piles):
    res = 0
    for p in piles:
        res ^= p
    return res

def optimal_xor_move(piles, misere=False):

    if misere and sum(1 for p in piles if p > 1) <= 1:

        ones = sum(1 for p in piles if p == 1)
        big = [(i, p) for i, p in enumerate(piles) if p > 1]
        if big:
            idx, val = big[0]
            target = 0 if ones % 2 == 1 else 1
            return idx, val - target

    s = nim_sum(piles)
    if s == 0:
        for i, p in enumerate(piles):
            if p > 0:
                return i, 1
    for i, p in enumerate(piles):
        target = p ^ s
        if target < p:
            return i, p - target
    return None

def get_moves(piles):
    moves = []
    for i, p in enumerate(piles):
        for k in range(1, p + 1):
            moves.append((i, k))
    return moves

def apply_move(piles, move):
    nxt = list(piles)
    nxt[move[0]] -= move[1]
    return tuple(nxt)

def evaluate(piles, maximizing, misere):

    s = nim_sum(piles)

    good = (s != 0)
    if misere and all(p <= 1 for p in piles):
        good = (sum(piles) % 2 == 0)
    score = 10 if good else -10
    return score if maximizing else -score

def minimax_nim(piles, depth, max_depth, maximizing, misere=False, use_ab=False, alpha=-1e9, beta=1e9, memo=None, stats=None):
    if stats is None:
        stats = {"nodes": 0}
    stats["nodes"] += 1

    if sum(piles) == 0:

        if misere:
            val = 100 - depth if maximizing else -100 + depth
        else:
            val = -100 + depth if maximizing else 100 - depth
        return val, None

    if depth >= max_depth:
        return evaluate(piles, maximizing, misere), None

    key = (piles, maximizing, depth) if memo is not None and not use_ab else None
    if key is not None and key in memo:
        return memo[key]

    best_move = None
    if maximizing:
        best_val = -1e9
        for mv in get_moves(piles):
            val, _ = minimax_nim(apply_move(piles, mv), depth + 1, max_depth, False, misere, use_ab, alpha, beta, memo, stats)
            if val > best_val:
                best_val, best_move = val, mv
            if use_ab:
                alpha = max(alpha, best_val)
                if alpha >= beta:
                    break
    else:
        best_val = 1e9
        for mv in get_moves(piles):
            val, _ = minimax_nim(apply_move(piles, mv), depth + 1, max_depth, True, misere, use_ab, alpha, beta, memo, stats)
            if val < best_val:
                best_val, best_move = val, mv
            if use_ab:
                beta = min(beta, best_val)
                if alpha >= beta:
                    break

    if key is not None:
        memo[key] = (best_val, best_move)
    return best_val, best_move

def benchmark_nim(show_plot=True):
    import matplotlib.pyplot as plt

    configs = [(2, 3, 4), (3, 4, 5), (3, 5, 7), (4, 5, 6), (4, 6, 8)]
    labels = [str(c) for c in configs]
    mm_nodes, mm_memo_nodes, ab_nodes = [], [], []

    for c in configs:
        s1 = {"nodes": 0}
        minimax_nim(c, 0, 5, True, False, False, memo=None, stats=s1)
        s2 = {"nodes": 0}
        minimax_nim(c, 0, 5, True, False, False, memo={}, stats=s2)
        s3 = {"nodes": 0}
        minimax_nim(c, 0, 5, True, False, True, memo=None, stats=s3)
        mm_nodes.append(s1["nodes"])
        mm_memo_nodes.append(s2["nodes"])
        ab_nodes.append(s3["nodes"])

    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.plot(labels, mm_nodes, marker="o", label="Minimax")
    ax.plot(labels, mm_memo_nodes, marker="s", label="Minimax + Memoization")
    ax.plot(labels, ab_nodes, marker="^", label="Alpha-Beta")
    ax.set_title("Nim AI: Expanded Nodes Comparison")
    ax.set_xlabel("Pile Configuration")
    ax.set_ylabel("Expanded Nodes")
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend()
    plt.tight_layout()

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "nim_comparison.png")
    plt.savefig(out, dpi=140)
    if show_plot:
        plt.show()
    else:
        plt.close(fig)
    return out
