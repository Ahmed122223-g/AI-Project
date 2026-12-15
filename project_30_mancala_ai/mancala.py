import os
import random
import time

def initial_board():
    return [4, 4, 4, 4, 4, 4, 0, 4, 4, 4, 4, 4, 4, 0]

def valid_moves(board, player, ordered=False):
    pits = range(0, 6) if player == 0 else range(7, 13)
    mvs = [p for p in pits if board[p] > 0]
    if ordered:
        store = 6 if player == 0 else 13

        mvs.sort(key=lambda p: (p + board[p]) % 14 == store, reverse=True)
    return mvs

def apply_move(board, pit, player):
    b = board[:]
    seeds = b[pit]
    b[pit] = 0
    idx = pit
    opp_store = 13 if player == 0 else 6
    own_store = 6 if player == 0 else 13

    while seeds > 0:
        idx = (idx + 1) % 14
        if idx == opp_store:
            continue
        b[idx] += 1
        seeds -= 1

    extra_turn = (idx == own_store)

    own_range = range(0, 6) if player == 0 else range(7, 13)
    if not extra_turn and idx in own_range and b[idx] == 1:
        opp_idx = 12 - idx
        if b[opp_idx] > 0:
            b[own_store] += b[opp_idx] + 1
            b[opp_idx] = 0
            b[idx] = 0

    if sum(b[0:6]) == 0 or sum(b[7:13]) == 0:
        b[6] += sum(b[0:6])
        b[13] += sum(b[7:13])
        for i in list(range(0, 6)) + list(range(7, 13)):
            b[i] = 0
    return b, extra_turn

def is_terminal(board):
    return sum(board[0:6]) == 0 and sum(board[7:13]) == 0

def evaluate(board, weights=(1.0, 0.3)):
    w_store, w_side = weights
    return w_store * (board[6] - board[13]) + w_side * (sum(board[0:6]) - sum(board[7:13]))

def minimax_kalah(board, depth, player, use_ab=True, alpha=-1e9, beta=1e9, ordered=True, weights=(1.0, 0.3), stats=None):
    if stats is None:
        stats = {"nodes": 0}
    stats["nodes"] += 1

    if depth == 0 or is_terminal(board):
        return evaluate(board, weights), None

    moves = valid_moves(board, player, ordered=ordered)
    if not moves:
        return evaluate(board, weights), None

    best_mv = moves[0]
    if player == 0:
        best_v = -1e9
        for mv in moves:
            b2, extra = apply_move(board, mv, 0)
            nxt_p = 0 if extra else 1
            val, _ = minimax_kalah(b2, depth - 1, nxt_p, use_ab, alpha, beta, ordered, weights, stats)
            if val > best_v:
                best_v, best_mv = val, mv
            if use_ab:
                alpha = max(alpha, best_v)
                if alpha >= beta:
                    break
        return best_v, best_mv

    best_v = 1e9
    for mv in moves:
        b2, extra = apply_move(board, mv, 1)
        nxt_p = 1 if extra else 0
        val, _ = minimax_kalah(b2, depth - 1, nxt_p, use_ab, alpha, beta, ordered, weights, stats)
        if val < best_v:
            best_v, best_mv = val, mv
        if use_ab:
            beta = min(beta, best_v)
            if alpha >= beta:
                break
    return best_v, best_mv

def iterative_deepening_kalah(board, player, time_budget_s=0.15, weights=(1.0, 0.3)):
    deadline = time.perf_counter() + time_budget_s
    best_mv = valid_moves(board, player)[0]
    reached = 0
    for d in range(1, 9):
        if time.perf_counter() >= deadline:
            break
        _, mv = minimax_kalah(board, d, player, use_ab=True, ordered=True, weights=weights)
        if mv is not None:
            best_mv = mv
            reached = d
    return best_mv, reached

def play_match(w0, w1, depth=3):
    b = initial_board()
    p = 0
    while not is_terminal(b):
        w = w0 if p == 0 else w1
        _, mv = minimax_kalah(b, depth, p, use_ab=True, ordered=True, weights=w)
        if mv is None:
            break
        b, extra = apply_move(b, mv, p)
        if not extra:
            p = 1 - p
    return 0 if b[6] > b[13] else (1 if b[13] > b[6] else -1)

def evolve_weights_ga():
    pop = [(1.0, random.uniform(0.0, 1.0)) for _ in range(6)]
    for _ in range(4):
        scores = []
        for w in pop:
            wins = sum(1 for opp in pop if opp != w and play_match(w, opp, depth=2) == 0)
            scores.append((wins, w))
        scores.sort(reverse=True)
        pop = [scores[0][1], scores[1][1]] + [
            (1.0, max(0.0, (scores[0][1][1] + scores[1][1][1]) / 2 + random.uniform(-0.2, 0.2))) for _ in range(4)
        ]
    return pop[0]

def benchmark_mancala(show_plot=True):
    import matplotlib.pyplot as plt

    depths = [2, 3, 4]
    b = initial_board()
    mm, ab_no, ab_ord = [], [], []
    for d in depths:
        s1, s2, s3 = {"nodes": 0}, {"nodes": 0}, {"nodes": 0}
        minimax_kalah(b, d, 0, use_ab=False, ordered=False, stats=s1)
        minimax_kalah(b, d, 0, use_ab=True, ordered=False, stats=s2)
        minimax_kalah(b, d, 0, use_ab=True, ordered=True, stats=s3)
        mm.append(s1["nodes"])
        ab_no.append(s2["nodes"])
        ab_ord.append(s3["nodes"])

    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    ax.plot(depths, mm, marker="o", label="Minimax")
    ax.plot(depths, ab_no, marker="s", label="Alpha-Beta")
    ax.plot(depths, ab_ord, marker="^", label="Alpha-Beta (Move Ordering)")
    ax.set_title("Mancala (Kalah) AI: Nodes vs Search Depth")
    ax.set_xlabel("Depth")
    ax.set_ylabel("Expanded Nodes")
    ax.set_xticks(depths)
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend()
    plt.tight_layout()

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mancala_chart.png")
    plt.savefig(out, dpi=140)
    if show_plot:
        plt.show()
    else:
        plt.close(fig)
    return out
