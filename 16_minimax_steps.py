# 16. Minimax Algorithm (numbered steps)
# MAX picks the child with the highest value, MIN the lowest; leaves are given.
#
# Sample input:  branching factor 2, depth 3, leaves: 3 5 6 9 1 2 0 -1, root MAX
#   -> minimax value of the root = 5

# ---------- read a game tree from the user ----------
def read_tree():
    b = int(input("Branching factor (children per node, e.g. 2): "))
    d = int(input("Depth of the tree (levels below the root, e.g. 3): "))
    n = b ** d
    while True:
        vals = input(f"Enter the {n} leaf values separated by spaces: ").replace(",", " ").split()
        try:
            vals = [int(v) if v.lstrip("-").isdigit() else float(v) for v in vals]
        except ValueError:
            print("  Numbers only")
            continue
        if len(vals) == n:
            break
        print(f"  You entered {len(vals)} values, need exactly {n}")
    first = input("Is the root MAX or MIN? (Enter = MAX): ").strip().upper() or "MAX"
    return b, d, vals, first != "MIN"

# ----------------------------------------------------

step = 0


def label(depth, index, b):
    if depth == 0:
        return "Root"
    return f"N{depth}-{index + 1}"


def minimax(depth, index, is_max, b, max_depth, leaves, indent=""):
    global step
    name = label(depth, index, b)
    if depth == max_depth:
        value = leaves[index]
        step += 1
        print(f"Step {step}: {indent}Leaf {name} = {value}")
        return value
    kind = "MAX" if is_max else "MIN"
    step += 1
    print(f"Step {step}: {indent}Visit {kind} node {name}")
    values = []
    for i in range(b):
        child = index * b + i
        values.append(minimax(depth + 1, child, not is_max, b, max_depth, leaves, indent + "   "))
    value = max(values) if is_max else min(values)
    step += 1
    print(f"Step {step}: {indent}{kind} node {name}: {kind.lower()}{values} = {value}")
    return value


def best_move(b, max_depth, leaves, is_max):
    """Which child of the root should the root player choose?"""
    child_values = []
    global step
    for i in range(b):
        child_values.append(minimax(1, i, not is_max, b, max_depth, leaves, "   "))
    best = (max if is_max else min)(range(b), key=lambda i: child_values[i])
    return child_values, best


INPUT_HELP = """
INPUT FORMAT:
  Branching factor = children per node, e.g. 2
  Depth            = levels below the root, e.g. 3
  Leaf values      = (branching ^ depth) numbers separated by spaces, left to right
                     e.g. for 2 and 3 -> 8 values:  3 5 6 9 1 2 0 -1
  Root             = MAX or MIN (press Enter for MAX)
"""


if __name__ == "__main__":
    print(INPUT_HELP)
    b, d, leaves, root_is_max = read_tree()
    print()
    if d == 0:
        print("Root is a leaf, value =", leaves[0])
    else:
        step = 0
        print(f"Step 1: Visit {'MAX' if root_is_max else 'MIN'} node Root")
        step = 1
        values, best = best_move(b, d, leaves, root_is_max)
        root_value = values[best]
        step += 1
        print(f"Step {step}: Root: {'max' if root_is_max else 'min'}{values} = {root_value}")
        print("\nMinimax value of the root =", root_value)
        print(f"Best move for the root: go to child N1-{best + 1}")
