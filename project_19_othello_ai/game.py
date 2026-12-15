EMPTY = 0
BLACK = 1
WHITE = -1

DIRECTIONS = [
    (-1, -1), (-1, 0), (-1, 1),
    (0, -1),           (0, 1),
    (1, -1),  (1, 0),  (1, 1),
]

BOARD_SIZE = 8

def create_initial_board():

    board = [[EMPTY for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
    board[3][3] = WHITE
    board[3][4] = BLACK
    board[4][3] = BLACK
    board[4][4] = WHITE
    return board

def copy_board(board):

    return [row[:] for row in board]

def in_bounds(r, c):
    return 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE

def get_flips(board, row, col, player):

    if not in_bounds(row, col) or board[row][col] != EMPTY:
        return []

    opponent = -player
    flips = []

    for dr, dc in DIRECTIONS:
        line = []
        r, c = row + dr, col + dc
        while in_bounds(r, c) and board[r][c] == opponent:
            line.append((r, c))
            r += dr
            c += dc
        if line and in_bounds(r, c) and board[r][c] == player:
            flips.extend(line)

    return flips

def get_valid_moves(board, player):

    moves = []
    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):
            if board[r][c] == EMPTY and get_flips(board, r, c, player):
                moves.append((r, c))
    return moves

def apply_move(board, row, col, player):

    flips = get_flips(board, row, col, player)
    if not flips:
        raise ValueError(f"Invalid move ({row}, {col}) for player {player}")
    new_board = copy_board(board)
    new_board[row][col] = player
    for r, c in flips:
        new_board[r][c] = player
    return new_board

def count_pieces(board):

    black = 0
    white = 0
    for row in board:
        for cell in row:
            if cell == BLACK:
                black += 1
            elif cell == WHITE:
                white += 1
    return black, white

def is_game_over(board):

    return not get_valid_moves(board, BLACK) and not get_valid_moves(board, WHITE)

def get_winner(board):

    black, white = count_pieces(board)
    if black > white:
        return BLACK
    if white > black:
        return WHITE
    return EMPTY

def player_name(player):
    if player == BLACK:
        return "Black (X)"
    if player == WHITE:
        return "White (O)"
    return "Draw"

def format_board(board, valid_moves=None):

    valid_set = set(valid_moves) if valid_moves else set()
    lines = ["    0 1 2 3 4 5 6 7", "  +-----------------+"]
    for r in range(BOARD_SIZE):
        row_chars = []
        for c in range(BOARD_SIZE):
            cell = board[r][c]
            if cell == BLACK:
                row_chars.append("X")
            elif cell == WHITE:
                row_chars.append("O")
            elif (r, c) in valid_set:
                row_chars.append("*")
            else:
                row_chars.append(".")
        lines.append(f"{r} | " + " ".join(row_chars) + " |")
    lines.append("  +-----------------+")
    black, white = count_pieces(board)
    lines.append(f"Score -> Black (X): {black} | White (O): {white}")
    return "\n".join(lines)
