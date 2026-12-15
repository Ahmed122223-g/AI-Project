import os
import random
import time

from sklearn.metrics import accuracy_score, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier

WIN_LINES = [
    (0, 1, 2), (3, 4, 5), (6, 7, 8),
    (0, 3, 6), (1, 4, 7), (2, 5, 8),
    (0, 4, 8), (2, 4, 6),
]

def check_winner(board):
    for a, b, c in WIN_LINES:
        if board[a] != 0 and board[a] == board[b] == board[c]:
            return board[a]
    return None

def is_full(board):
    return 0 not in board

def minimax_ttt(board, player, use_ab=True, alpha=-2, beta=2, stats=None):
    if stats is None:
        stats = {"nodes": 0}
    stats["nodes"] += 1

    w = check_winner(board)
    if w == 1:
        return 1, None
    if w == -1:
        return -1, None
    if is_full(board):
        return 0, None

    moves = [i for i, v in enumerate(board) if v == 0]
    best_mv = moves[0]

    if player == 1:
        best = -2
        for m in moves:
            b2 = list(board)
            b2[m] = 1
            val, _ = minimax_ttt(tuple(b2), -1, use_ab, alpha, beta, stats)
            if val > best:
                best, best_mv = val, m
            if use_ab:
                alpha = max(alpha, best)
                if alpha >= beta:
                    break
        return best, best_mv

    best = 2
    for m in moves:
        b2 = list(board)
        b2[m] = -1
        val, _ = minimax_ttt(tuple(b2), 1, use_ab, alpha, beta, stats)
        if val < best:
            best, best_mv = val, m
        if use_ab:
            beta = min(beta, best)
            if alpha >= beta:
                break
    return best, best_mv

def generate_dataset():

    X_data, y_data = [], []
    seen = set()

    def dfs(board, player):
        if board in seen or check_winner(board) is not None or is_full(board):
            return
        seen.add(board)
        if player == 1:
            _, best_mv = minimax_ttt(board, 1, use_ab=True)
            X_data.append(list(board))
            y_data.append(best_mv)
        for i in range(9):
            if board[i] == 0:
                b2 = list(board)
                b2[i] = player
                dfs(tuple(b2), -player)

    dfs((0,) * 9, 1)
    return X_data, y_data

def play_game(agent_x, agent_o):
    board = [0] * 9
    turn = 1
    while check_winner(board) is None and 0 in board:
        mv = agent_x(board) if turn == 1 else agent_o(board)
        if board[mv] != 0:
            mv = random.choice([i for i, v in enumerate(board) if v == 0])
        board[mv] = turn
        turn = -turn
    w = check_winner(board)
    return w if w is not None else 0

def run_experiments(show_plot=True):
    import matplotlib.pyplot as plt

    X, y = generate_dataset()
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, random_state=42)

    ks = [1, 3, 5, 7, 11, 15]
    tr_accs, te_accs = [], []
    for k in ks:
        clf = KNeighborsClassifier(n_neighbors=k)
        clf.fit(X_tr, y_tr)
        tr_accs.append(accuracy_score(y_tr, clf.predict(X_tr)) * 100)
        te_accs.append(accuracy_score(y_te, clf.predict(X_te)) * 100)

    best_k = ks[te_accs.index(max(te_accs))]
    best_clf = KNeighborsClassifier(n_neighbors=best_k).fit(X_tr, y_tr)
    cm = confusion_matrix(y_te, best_clf.predict(X_te))

    fracs = [0.2, 0.4, 0.6, 0.8, 1.0]
    size_accs = []
    for fr in fracs:
        n_sub = max(10, int(len(X_tr) * fr))
        c = KNeighborsClassifier(n_neighbors=best_k).fit(X_tr[:n_sub], y_tr[:n_sub])
        size_accs.append(accuracy_score(y_te, c.predict(X_te)) * 100)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.2))
    ax1.plot(ks, tr_accs, marker="o", label="Train Acc")
    ax1.plot(ks, te_accs, marker="s", label="Test Acc")
    ax1.set_title("KNN Overfitting vs Underfitting")
    ax1.set_xlabel("K")
    ax1.set_ylabel("Accuracy (%)")
    ax1.legend()
    ax1.grid(True, linestyle="--", alpha=0.5)

    ax2.plot([int(len(X_tr) * f) for f in fracs], size_accs, marker="o", color="#2ECC71")
    ax2.set_title("Learning Curve (Accuracy vs Training Size)")
    ax2.set_xlabel("Training Samples")
    ax2.set_ylabel("Test Accuracy (%)")
    ax2.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ttt_learning_charts.png")
    plt.savefig(out, dpi=140)
    if show_plot:
        plt.show()
    else:
        plt.close(fig)

    def knn_agent(b):
        return int(best_clf.predict([b])[0])

    def rand_agent(b):
        return random.choice([i for i, v in enumerate(b) if v == 0])

    def mm_agent(b):
        return minimax_ttt(tuple(b), 1, True)[1]

    knn_wins = sum(1 for _ in range(50) if play_game(knn_agent, rand_agent) == 1)
    mm_wins = sum(1 for _ in range(20) if play_game(mm_agent, rand_agent) == 1)

    return {
        "dataset_size": len(X),
        "best_k": best_k,
        "best_test_acc": max(te_accs),
        "cm": cm,
        "knn_vs_random_50": knn_wins,
        "mm_vs_random_20": mm_wins,
        "chart": out,
        "clf": best_clf,
    }
