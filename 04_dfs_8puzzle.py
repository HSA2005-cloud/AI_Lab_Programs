# 4. Depth-First Search on 8-Puzzle (LIFO stack + depth limit so it does not run forever)
# Sample input:  1 2 3 4 0 6 7 5 8   (Enter for default goal)   depth limit: 20

# ---------- 8-puzzle helper functions (same as program 2) ----------
GOAL = (1, 2, 3, 4, 5, 6, 7, 8, 0)
MOVES = {"Up": -3, "Down": 3, "Left": -1, "Right": 1}


def read_state(prompt, default=None):
    while True:
        text = input(prompt).strip()
        if not text and default:
            return default
        nums = text.replace(",", " ").split()
        if sorted(nums) == list("012345678"):
            return tuple(int(n) for n in nums)
        print("  Enter the 9 numbers 0-8 once each, 0 = blank. Example: 1 2 3 4 0 6 7 5 8")


def inversions(state):
    t = [x for x in state if x != 0]
    return sum(1 for i in range(len(t)) for j in range(i + 1, len(t)) if t[i] > t[j])


def is_solvable(start, goal):
    return inversions(start) % 2 == inversions(goal) % 2


def get_neighbors(state):
    result = []
    b = state.index(0)
    row, col = divmod(b, 3)
    for action, d in MOVES.items():
        if (action == "Up" and row == 0) or (action == "Down" and row == 2) \
           or (action == "Left" and col == 0) or (action == "Right" and col == 2):
            continue
        s = list(state)
        s[b], s[b + d] = s[b + d], s[b]
        result.append((action, tuple(s)))
    return result


def print_state(state):
    for r in range(3):
        print(" ".join(str(x) if x else "_" for x in state[r * 3:r * 3 + 3]))
    print()


def print_solution(start, actions):
    if actions is None:
        print("No solution found")
        return
    print("Solution:", actions, "| Number of moves:", len(actions))
    s = start
    print_state(s)
    for a in actions:
        s = dict(get_neighbors(s))[a]
        print("->", a)
        print_state(s)


def read_problem():
    global GOAL
    start = read_state("Enter start state (9 numbers, 0 = blank): ")
    GOAL = read_state("Enter goal state (press Enter for 1 2 3 4 5 6 7 8 0): ", GOAL)
    print("\nStart:")
    print_state(start)
    print("Goal:")
    print_state(GOAL)
    if not is_solvable(start, GOAL):
        print("This puzzle is NOT solvable (inversion parity differs).")
        return None
    return start
# -------------------------------------------------------------------


def dfs(start, max_depth):
    stack = [(start, [])]                  # LIFO
    visited = {start: 0}
    nodes = 0
    while stack:
        state, path = stack.pop()
        nodes += 1
        if state == GOAL:
            print("Nodes expanded:", nodes)
            return path
        if len(path) >= max_depth:
            continue
        for action, child in get_neighbors(state):
            # skip if already seen at an equal or shallower depth
            if child not in visited or visited[child] > len(path) + 1:
                visited[child] = len(path) + 1
                stack.append((child, path + [action]))
    return None


INPUT_HELP = """
INPUT FORMAT:
  Start state = 9 numbers separated by spaces, row by row, 0 = blank
      1 2 3
      4 _ 6     ->  type:  1 2 3 4 0 6 7 5 8
      7 5 8
  Goal state  = same format, or just press Enter for 1 2 3 4 5 6 7 8 0
  Max depth   = a whole number, e.g. 20
"""


if __name__ == "__main__":
    print(INPUT_HELP)
    start = read_problem()
    if start:
        limit = input("Enter maximum depth (e.g. 20): ").strip()
        limit = int(limit) if limit.isdigit() else 20
        print_solution(start, dfs(start, limit))
        print("Note: DFS is not optimal - its path may be longer than BFS.")
