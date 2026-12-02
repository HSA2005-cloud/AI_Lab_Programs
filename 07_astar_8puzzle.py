# 7. A* Search on 8-Puzzle:  f(n) = g(n) + h(n),  h(n) = Manhattan distance
# Sample input:  8 1 3 4 0 2 7 6 5   (Enter for default goal)
import heapq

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


def manhattan(state):
    dist = 0
    for i, tile in enumerate(state):
        if tile:
            g = GOAL.index(tile)
            dist += abs(i // 3 - g // 3) + abs(i % 3 - g % 3)
    return dist


def astar(start):
    counter = 0                                        # tie-breaker for the heap
    frontier = [(manhattan(start), 0, counter, start, [])]   # (f, g, id, state, path)
    best_g = {start: 0}
    nodes = 0
    while frontier:
        f, g, _, state, path = heapq.heappop(frontier)
        nodes += 1
        if state == GOAL:
            print("Nodes expanded:", nodes)
            return path
        for action, child in get_neighbors(state):
            new_g = g + 1
            if child not in best_g or new_g < best_g[child]:
                best_g[child] = new_g
                counter += 1
                heapq.heappush(frontier, (new_g + manhattan(child), new_g, counter, child, path + [action]))
    return None


INPUT_HELP = """
INPUT FORMAT:
  Start state = 9 numbers separated by spaces, row by row, 0 = blank
      1 2 3
      4 _ 6     ->  type:  8 1 3 4 0 2 7 6 5
      7 5 8
  Goal state  = same format, or just press Enter for 1 2 3 4 5 6 7 8 0
"""


if __name__ == "__main__":
    print(INPUT_HELP)
    start = read_problem()
    if start:
        print("h(start) =", manhattan(start))
        print_solution(start, astar(start))
