# 8. Hill Climbing (steepest ascent) for N-Queens, with random restarts
# State: board[col] = row of the queen in that column (one queen per column).
# h = number of pairs of queens attacking each other. Goal: h = 0.
# Sample input:  N = 8,  max restarts = 50
import random


def attacking_pairs(board):
    n = len(board)
    h = 0
    for i in range(n):
        for j in range(i + 1, n):
            if board[i] == board[j] or abs(board[i] - board[j]) == j - i:
                h += 1
    return h


def best_neighbor(board):
    """Move one queen within its column to the position giving the lowest h."""
    n = len(board)
    best, best_h = None, attacking_pairs(board)
    for col in range(n):
        for row in range(n):
            if row == board[col]:
                continue
            nb = board[:]
            nb[col] = row
            h = attacking_pairs(nb)
            if h < best_h:
                best, best_h = nb, h
    return best, best_h


def hill_climbing(n):
    board = [random.randrange(n) for _ in range(n)]
    h = attacking_pairs(board)
    print("  Start:", board, "h =", h)
    step = 1
    while True:
        nb, nh = best_neighbor(board)
        if nb is None:                 # no better neighbour -> local minimum / solution
            return board, h
        board, h = nb, nh
        print(f"  Step {step}: {board}  h = {h}")
        step += 1


def print_board(board):
    n = len(board)
    for r in range(n):
        print(" ".join("Q" if board[c] == r else "." for c in range(n)))


INPUT_HELP = """
INPUT FORMAT:
  N               = number of queens (4 or more), e.g. 8
  Max restarts    = whole number, e.g. 50
"""


if __name__ == "__main__":
    print(INPUT_HELP)
    n = int(input("Enter N (number of queens, >= 4): "))
    restarts = input("Maximum random restarts (e.g. 50): ").strip()
    restarts = int(restarts) if restarts.isdigit() else 50
    for attempt in range(1, restarts + 1):
        print(f"\nAttempt {attempt}:")
        board, h = hill_climbing(n)
        if h == 0:
            print("\nSolution found:", board)
            print_board(board)
            break
        print("  Stuck at local minimum, h =", h, "-> random restart")
    else:
        print("No solution found in", restarts, "restarts")
