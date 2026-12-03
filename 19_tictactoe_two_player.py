"""Normal two-player Tic Tac Toe game played from the terminal."""


def print_board(board):
    print()
    for i in range(3):
        print(" " + " | ".join(board[i * 3:i * 3 + 3]))
        if i < 2:
            print("---+---+---")
    print()


def check_winner(board):
    lines = [
        (0, 1, 2), (3, 4, 5), (6, 7, 8),
        (0, 3, 6), (1, 4, 7), (2, 5, 8),
        (0, 4, 8), (2, 4, 6),
    ]
    for a, b, c in lines:
        if board[a] == board[b] == board[c] and board[a] in ("X", "O"):
            return board[a]
    return None


def get_move(board, player):
    while True:
        choice = input(f"Player {player}, choose a position (1-9): ").strip()
        if not choice.isdigit() or not 1 <= int(choice) <= 9:
            print("Invalid input. Enter a number from 1 to 9.")
            continue
        pos = int(choice) - 1
        if board[pos] in ("X", "O"):
            print("That position is already taken. Try again.")
            continue
        return pos


def play():
    board = [str(i) for i in range(1, 10)]
    player = "X"
    print("Welcome to Tic Tac Toe! Positions are numbered 1-9.")
    for _ in range(9):
        print_board(board)
        board[get_move(board, player)] = player
        winner = check_winner(board)
        if winner:
            print_board(board)
            print(f"Player {winner} wins!")
            return
        player = "O" if player == "X" else "X"
    print_board(board)
    print("It's a draw!")


if __name__ == "__main__":
    play()
