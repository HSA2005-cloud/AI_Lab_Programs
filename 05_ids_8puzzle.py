# 5. Iterative Deepening Search on 8-Puzzle
# Depth-Limited Search with limit 0, 1, 2, ... until the goal is found.
# Sample input:  1 2 3 4 0 6 7 5 8   (Enter for default goal)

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


def depth_limited_search(state, limit, path, on_path):
    if state == GOAL:
        return path
    if limit == 0:
        return "cutoff"
    cutoff = False
    for action, child in get_neighbors(state):
        if child in on_path:               # avoid cycles on the current path
            continue
        on_path.add(child)
        result = depth_limited_search(child, limit - 1, path + [action], on_path)
        on_path.remove(child)
        if result == "cutoff":
            cutoff = True
        elif result is not None:
            return result
    return "cutoff" if cutoff else None


def iterative_deepening_search(start, max_depth=31):
    for depth in range(max_depth + 1):
        print("Trying depth limit", depth)
        result = depth_limited_search(start, depth, [], {start})
        if result != "cutoff":
            return result
    return None


INPUT_HELP = """
INPUT FORMAT:
  Start state = 9 numbers separated by spaces, row by row, 0 = blank
      1 2 3
      4 _ 6     ->  type:  1 2 3 4 0 6 7 5 8
      7 5 8
  Goal state  = same format, or just press Enter for 1 2 3 4 5 6 7 8 0
"""


if __name__ == "__main__":
    print(INPUT_HELP)
    start = read_problem()
    if start:
        print_solution(start, iterative_deepening_search(start))
