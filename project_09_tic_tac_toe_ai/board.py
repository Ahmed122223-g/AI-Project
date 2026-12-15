EMPTY = " "
PLAYER_X = "X"
PLAYER_O = "O"

def create_board(size=3):

    return [[EMPTY for _ in range(size)] for _ in range(size)]

def copy_board(board):

    return [row[:] for row in board]

def other_player(player):

    return PLAYER_O if player == PLAYER_X else PLAYER_X

def get_legal_moves(board):

    size = len(board)
    moves = []
    for r in range(size):
        for c in range(size):
            if board[r][c] == EMPTY:
                moves.append((r, c))
    return moves

def make_move(board, row, col, player):

    new_board = copy_board(board)
    new_board[row][col] = player
    return new_board

def get_all_lines(board):

    size = len(board)
    lines = []

    for r in range(size):
        lines.append(board[r][:])

    for c in range(size):
        lines.append([board[r][c] for r in range(size)])

    lines.append([board[i][i] for i in range(size)])
    lines.append([board[i][size - 1 - i] for i in range(size)])
    return lines

def check_winner(board):

    size = len(board)
    for line in get_all_lines(board):
        if line[0] != EMPTY and all(cell == line[0] for cell in line):
            return line[0]

    if not get_legal_moves(board):
        return "Draw"
    return None

def evaluate_board(board, ai_player=PLAYER_X):

    winner = check_winner(board)
    if winner == ai_player:
        return 1000
    if winner == other_player(ai_player):
        return -1000
    if winner == "Draw":
        return 0

    opp = other_player(ai_player)
    size = len(board)
    score = 0

    for line in get_all_lines(board):
        ai_count = line.count(ai_player)
        opp_count = line.count(opp)

        if ai_count > 0 and opp_count == 0:
            score += 10 ** (ai_count - 1)
        elif opp_count > 0 and ai_count == 0:
            score -= 10 ** (opp_count - 1)

    center_bonus = 2
    if size % 2 == 1:
        mid = size // 2
        if board[mid][mid] == ai_player:
            score += center_bonus
        elif board[mid][mid] == opp:
            score -= center_bonus
    else:
        for r in (size // 2 - 1, size // 2):
            for c in (size // 2 - 1, size // 2):
                if board[r][c] == ai_player:
                    score += 1
                elif board[r][c] == opp:
                    score -= 1

    return score

def format_board(board):

    size = len(board)
    sep = "+" + "+".join(["---"] * size) + "+"
    lines = [sep]
    for r in range(size):
        row_text = "| " + " | ".join(board[r][c] for c in range(size)) + " |"
        lines.append(row_text)
        lines.append(sep)
    return "\n".join(lines)
