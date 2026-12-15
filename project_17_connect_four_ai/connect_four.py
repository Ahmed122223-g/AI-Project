import os
import random
import time

ROWS = 6
COLS = 7
EMPTY = 0
PLAYER = 1
AI = 2
CENTER_ORDER = [3, 2, 4, 1, 5, 0, 6]

def create_board():
    return [[EMPTY for _ in range(COLS)] for _ in range(ROWS)]

def valid_cols(board, ordered=False):
    cols = CENTER_ORDER if ordered else list(range(COLS))
    return [c for c in cols if board[0][c] == EMPTY]

def drop_piece(board, col, piece):
    for r in range(ROWS - 1, -1, -1):
        if board[r][col] == EMPTY:
            board[r][col] = piece
            return r
    return -1

def check_win(board, piece):
    for r in range(ROWS):
        for c in range(COLS - 3):
            if all(board[r][c + i] == piece for i in range(4)):
                return True
    for r in range(ROWS - 3):
        for c in range(COLS):
            if all(board[r + i][c] == piece for i in range(4)):
                return True
    for r in range(ROWS - 3):
        for c in range(COLS - 3):
            if all(board[r + i][c + i] == piece for i in range(4)):
                return True
            if all(board[r + 3 - i][c + i] == piece for i in range(4)):
                return True
    return False

def score_window(w, piece):
    opp = PLAYER if piece == AI else AI
    c_p, c_o, c_e = w.count(piece), w.count(opp), w.count(EMPTY)
    if c_p == 4:
        return 1000
    if c_p == 3 and c_e == 1:
        return 10
    if c_p == 2 and c_e == 2:
        return 2
    if c_o == 3 and c_e == 1:
        return -12
    return 0

def evaluate_board(board, piece, mode="advanced"):
    score = 0
    if mode == "advanced":
        center_col = [board[r][COLS // 2] for r in range(ROWS)]
        score += center_col.count(piece) * 4

    for r in range(ROWS):
        for c in range(COLS - 3):
            score += score_window([board[r][c + i] for i in range(4)], piece)
    for r in range(ROWS - 3):
        for c in range(COLS):
            score += score_window([board[r + i][c] for i in range(4)], piece)
    for r in range(ROWS - 3):
        for c in range(COLS - 3):
            score += score_window([board[r + i][c + i] for i in range(4)], piece)
            score += score_window([board[r + 3 - i][c + i] for i in range(4)], piece)
    return score

def minimax_c4(board, depth, maximizing, use_ab=True, alpha=-1e9, beta=1e9, eval_mode="advanced", ordered=True, stats=None):
    if stats is None:
        stats = {"nodes": 0}
    stats["nodes"] += 1

    valid = valid_cols(board, ordered=ordered)
    if check_win(board, AI):
        return 100000 + depth, None
    if check_win(board, PLAYER):
        return -100000 - depth, None
    if not valid:
        return 0, None
    if depth == 0:
        return evaluate_board(board, AI, eval_mode), None

    best_col = valid[0]
    if maximizing:
        best_val = -1e9
        for col in valid:
            b2 = [row[:] for row in board]
            drop_piece(b2, col, AI)
            val, _ = minimax_c4(b2, depth - 1, False, use_ab, alpha, beta, eval_mode, ordered, stats)
            if val > best_val:
                best_val, best_col = val, col
            if use_ab:
                alpha = max(alpha, best_val)
                if alpha >= beta:
                    break
        return best_val, best_col

    best_val = 1e9
    for col in valid:
        b2 = [row[:] for row in board]
        drop_piece(b2, col, PLAYER)
        val, _ = minimax_c4(b2, depth - 1, True, use_ab, alpha, beta, eval_mode, ordered, stats)
        if val < best_val:
            best_val, best_col = val, col
        if use_ab:
            beta = min(beta, best_val)
            if alpha >= beta:
                break
    return best_val, best_col

def run_tournament(games=50):

    wins_adv, wins_simple, draws = 0, 0, 0
    for g in range(games):
        b = create_board()

        drop_piece(b, random.choice(valid_cols(b)), PLAYER if g % 2 == 0 else AI)
        turn = AI if g % 2 == 0 else PLAYER
        while valid_cols(b):
            if turn == AI:
                _, col = minimax_c4(b, 2, True, use_ab=True, eval_mode="advanced", ordered=True)
                drop_piece(b, col, AI)
                if check_win(b, AI):
                    wins_adv += 1
                    break
                turn = PLAYER
            else:
                _, col = minimax_c4(b, 2, False, use_ab=True, eval_mode="simple", ordered=False)
                drop_piece(b, col, PLAYER)
                if check_win(b, PLAYER):
                    wins_simple += 1
                    break
                turn = AI
        else:
            draws += 1
    return wins_adv, wins_simple, draws

def benchmark_c4(show_plot=True):
    import matplotlib.pyplot as plt

    depths = [1, 2, 3, 4]
    b = create_board()
    drop_piece(b, 3, PLAYER)
    drop_piece(b, 3, AI)
    mm_nodes, ab_no_ord, ab_ord = [], [], []

    for d in depths:
        s1, s2, s3 = {"nodes": 0}, {"nodes": 0}, {"nodes": 0}
        minimax_c4(b, d, True, use_ab=False, ordered=False, stats=s1)
        minimax_c4(b, d, True, use_ab=True, ordered=False, stats=s2)
        minimax_c4(b, d, True, use_ab=True, ordered=True, stats=s3)
        mm_nodes.append(s1["nodes"])
        ab_no_ord.append(s2["nodes"])
        ab_ord.append(s3["nodes"])

    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.plot(depths, mm_nodes, marker="o", label="Minimax")
    ax.plot(depths, ab_no_ord, marker="s", label="Alpha-Beta (Left-to-Right)")
    ax.plot(depths, ab_ord, marker="^", label="Alpha-Beta (Center-First)")
    ax.set_title("Connect-Four: Expanded Nodes vs Search Depth")
    ax.set_xlabel("Depth Limit")
    ax.set_ylabel("Expanded Nodes")
    ax.set_xticks(depths)
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend()
    plt.tight_layout()

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "connect4_chart.png")
    plt.savefig(out, dpi=140)
    if show_plot:
        plt.show()
    else:
        plt.close(fig)
    return out
