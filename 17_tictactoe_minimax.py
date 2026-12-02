# 17. Tic-Tac-Toe using Minimax (you vs the computer - the computer never loses)
# Board positions:
#    1 | 2 | 3
#   ---+---+---
#    4 | 5 | 6
#   ---+---+---
#    7 | 8 | 9
# Scores: computer win = +10 - depth, human win = depth - 10, draw = 0
# (depth makes the computer prefer quicker wins and slower losses)

WINS = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]


def print_board(b):
    print()
    for r in range(3):
        print(" " + " | ".join(b[r * 3 + c] if b[r * 3 + c] != " " else str(r * 3 + c + 1) for c in range(3)))
        if r < 2:
            print("---+---+---")
    print()


def winner(b):
    for x, y, z in WINS:
        if b[x] != " " and b[x] == b[y] == b[z]:
            return b[x]
    return None


def full(b):
    return " " not in b


def minimax(b, depth, is_max, ai, human):
    w = winner(b)
    if w == ai:
        return 10 - depth
    if w == human:
        return depth - 10
    if full(b):
        return 0
    if is_max:                          # computer's turn: maximise
        best = -1000
        for i in range(9):
            if b[i] == " ":
                b[i] = ai
                best = max(best, minimax(b, depth + 1, False, ai, human))
                b[i] = " "
        return best
    best = 1000                         # human's turn: minimise
    for i in range(9):
        if b[i] == " ":
            b[i] = human
            best = min(best, minimax(b, depth + 1, True, ai, human))
            b[i] = " "
    return best


def best_move(b, ai, human):
    best_score, move = -1000, None
    scores = {}
    for i in range(9):
        if b[i] == " ":
            b[i] = ai
            score = minimax(b, 0, False, ai, human)
            b[i] = " "
            scores[i + 1] = score
            if score > best_score:
                best_score, move = score, i
    print("Minimax scores for each free square:", scores)
    return move


def human_move(b):
    while True:
        m = input("Your move (1-9): ").strip()
        if m.isdigit() and 1 <= int(m) <= 9 and b[int(m) - 1] == " ":
            return int(m) - 1
        print("  Invalid - choose an empty square 1-9")


INPUT_HELP = """
INPUT FORMAT:
  Choose X or O, then y/n to go first.
  Moves: type a number 1-9 for the square:
       1 | 2 | 3
       4 | 5 | 6
       7 | 8 | 9
"""


if __name__ == "__main__":
    print(INPUT_HELP)
    human = ""
    while human not in ("X", "O"):
        human = input("Do you want to be X or O? ").strip().upper()
    ai = "O" if human == "X" else "X"
    first = input("Do you want to go first? (y/n): ").strip().lower().startswith("y")
    board = [" "] * 9
    turn = "human" if first else "ai"
    print_board(board)
    while not winner(board) and not full(board):
        if turn == "human":
            board[human_move(board)] = human
            turn = "ai"
        else:
            m = best_move(board, ai, human)
            board[m] = ai
            print(f"Computer ({ai}) plays {m + 1}")
            turn = "human"
        print_board(board)
    w = winner(board)
    if w == human:
        print("You win!")
    elif w == ai:
        print("Computer wins!")
    else:
        print("It's a draw!")
