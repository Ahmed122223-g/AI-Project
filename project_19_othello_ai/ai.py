import math
import time

from game import (
    BLACK,
    BOARD_SIZE,
    WHITE,
    apply_move,
    count_pieces,
    get_valid_moves,
    is_game_over,
)

POSITION_MATRIX = [
    [100, -20, 10,  5,  5, 10, -20, 100],
    [-20, -40, -2, -2, -2, -2, -40, -20],
    [ 10,  -2,  5,  1,  1,  5,  -2,  10],
    [  5,  -2,  1,  0,  0,  1,  -2,   5],
    [  5,  -2,  1,  0,  0,  1,  -2,   5],
    [ 10,  -2,  5,  1,  1,  5,  -2,  10],
    [-20, -40, -2, -2, -2, -2, -40, -20],
    [100, -20, 10,  5,  5, 10, -20, 100],
]

CORNERS = [(0, 0), (0, 7), (7, 0), (7, 7)]

HAND_TUNED_WEIGHTS = {
    "piece": 1.0,
    "corner": 25.0,
    "mobility": 10.0,
    "position": 1.5,
    "edge": 4.0,
}

def evaluate_board(board, player, weights=None):

    w = weights if weights is not None else HAND_TUNED_WEIGHTS
    opponent = -player

    if is_game_over(board):
        black, white = count_pieces(board)
        diff = (black - white) if player == BLACK else (white - black)
        if diff > 0:
            return 10000.0 + diff
        if diff < 0:
            return -10000.0 + diff
        return 0.0

    my_pieces = 0
    opp_pieces = 0
    pos_score = 0
    my_edges = 0
    opp_edges = 0

    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):
            cell = board[r][c]
            if cell == player:
                my_pieces += 1
                pos_score += POSITION_MATRIX[r][c]
                if r == 0 or r == 7 or c == 0 or c == 7:
                    my_edges += 1
            elif cell == opponent:
                opp_pieces += 1
                pos_score -= POSITION_MATRIX[r][c]
                if r == 0 or r == 7 or c == 0 or c == 7:
                    opp_edges += 1

    total_pieces = my_pieces + opp_pieces
    piece_diff = 100.0 * (my_pieces - opp_pieces) / total_pieces if total_pieces else 0.0

    my_corners = sum(1 for r, c in CORNERS if board[r][c] == player)
    opp_corners = sum(1 for r, c in CORNERS if board[r][c] == opponent)
    corner_diff = 25.0 * (my_corners - opp_corners)

    my_moves = len(get_valid_moves(board, player))
    opp_moves = len(get_valid_moves(board, opponent))
    total_moves = my_moves + opp_moves
    mobility_diff = 100.0 * (my_moves - opp_moves) / total_moves if total_moves else 0.0

    edge_diff = 10.0 * (my_edges - opp_edges)

    return (
        w.get("piece", 1.0) * piece_diff
        + w.get("corner", 25.0) * corner_diff
        + w.get("mobility", 10.0) * mobility_diff
        + w.get("position", 1.5) * pos_score
        + w.get("edge", 4.0) * edge_diff
    )

def minimax(board, depth, maximizing, root_player, current_player, weights, stats):

    stats["nodes"] += 1
    if depth == 0 or is_game_over(board):
        return evaluate_board(board, root_player, weights), None

    moves = get_valid_moves(board, current_player)
    if not moves:

        score, _ = minimax(
            board, depth - 1, not maximizing, root_player, -current_player, weights, stats
        )
        return score, None

    best_move = moves[0]
    if maximizing:
        best_score = -math.inf
        for move in moves:
            child = apply_move(board, move[0], move[1], current_player)
            score, _ = minimax(
                child, depth - 1, False, root_player, -current_player, weights, stats
            )
            if score > best_score:
                best_score = score
                best_move = move
        return best_score, best_move
    else:
        best_score = math.inf
        for move in moves:
            child = apply_move(board, move[0], move[1], current_player)
            score, _ = minimax(
                child, depth - 1, True, root_player, -current_player, weights, stats
            )
            if score < best_score:
                best_score = score
                best_move = move
        return best_score, best_move

def alpha_beta(board, depth, alpha, beta, maximizing, root_player, current_player, weights, stats):

    stats["nodes"] += 1
    if depth == 0 or is_game_over(board):
        return evaluate_board(board, root_player, weights), None

    moves = get_valid_moves(board, current_player)
    if not moves:
        score, _ = alpha_beta(
            board, depth - 1, alpha, beta, not maximizing, root_player, -current_player, weights, stats
        )
        return score, None

    moves.sort(key=lambda m: POSITION_MATRIX[m[0]][m[1]], reverse=True)

    best_move = moves[0]
    if maximizing:
        best_score = -math.inf
        for move in moves:
            child = apply_move(board, move[0], move[1], current_player)
            score, _ = alpha_beta(
                child, depth - 1, alpha, beta, False, root_player, -current_player, weights, stats
            )
            if score > best_score:
                best_score = score
                best_move = move
            if best_score > alpha:
                alpha = best_score
            if beta <= alpha:
                stats["cutoffs"] += 1
                break
        return best_score, best_move
    else:
        best_score = math.inf
        for move in moves:
            child = apply_move(board, move[0], move[1], current_player)
            score, _ = alpha_beta(
                child, depth - 1, alpha, beta, True, root_player, -current_player, weights, stats
            )
            if score < best_score:
                best_score = score
                best_move = move
            if best_score < beta:
                beta = best_score
            if beta <= alpha:
                stats["cutoffs"] += 1
                break
        return best_score, best_move

def choose_move(board, player, algorithm="alphabeta", depth=2, weights=None):

    stats = {"nodes": 0, "cutoffs": 0}
    start = time.perf_counter()

    if algorithm == "minimax":
        score, move = minimax(board, depth, True, player, player, weights, stats)
    else:
        score, move = alpha_beta(board, depth, -math.inf, math.inf, True, player, player, weights, stats)

    elapsed_ms = (time.perf_counter() - start) * 1000.0
    return {
        "move": move,
        "score": score,
        "nodes": stats["nodes"],
        "cutoffs": stats["cutoffs"],
        "time_ms": elapsed_ms,
    }

def play_game(black_weights, white_weights, depth=1, black_algo="alphabeta", white_algo="alphabeta", max_turns=64):

    from game import create_initial_board, get_winner

    board = create_initial_board()
    current = BLACK
    turns = 0
    black_nodes = 0
    white_nodes = 0

    while not is_game_over(board) and turns < max_turns:
        valid = get_valid_moves(board, current)
        if not valid:
            current = -current
            continue
        if current == BLACK:
            res = choose_move(board, current, black_algo, depth, black_weights)
            black_nodes += res["nodes"]
        else:
            res = choose_move(board, current, white_algo, depth, white_weights)
            white_nodes += res["nodes"]

        board = apply_move(board, res["move"][0], res["move"][1], current)
        current = -current
        turns += 1

    black_score, white_score = count_pieces(board)
    return {
        "winner": get_winner(board),
        "black_score": black_score,
        "white_score": white_score,
        "turns": turns,
        "black_nodes": black_nodes,
        "white_nodes": white_nodes,
        "board": board,
    }
