# 18. Alpha-Beta Search (Minimax with alpha-beta pruning)
# alpha = best value MAX can guarantee so far, beta = best value MIN can guarantee.
# If alpha >= beta at a node, the remaining children are PRUNED (not explored).
#
# Sample input:  branching factor 2, depth 3, leaves: 3 5 6 9 1 2 0 -1, root MAX
#   -> value 5; leaf 9 and the subtree under N2-4 are pruned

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

import math

step = 0
pruned = []


def label(depth, index):
    return "Root" if depth == 0 else f"N{depth}-{index + 1}"


def leaves_under(depth, index, b, max_depth):
    span = b ** (max_depth - depth)
    return list(range(index * span, index * span + span))


def alphabeta(depth, index, alpha, beta, is_max, b, max_depth, leaves, indent=""):
    global step
    name = label(depth, index)
    if depth == max_depth:
        step += 1
        print(f"Step {step}: {indent}Leaf {name} = {leaves[index]}")
        return leaves[index]
    kind = "MAX" if is_max else "MIN"
    step += 1
    print(f"Step {step}: {indent}Visit {kind} {name}  (alpha={alpha}, beta={beta})")
    value = -math.inf if is_max else math.inf
    for i in range(b):
        child = index * b + i
        v = alphabeta(depth + 1, child, alpha, beta, not is_max, b, max_depth, leaves, indent + "   ")
        if is_max:
            value = max(value, v)
            alpha = max(alpha, value)
        else:
            value = min(value, v)
            beta = min(beta, value)
        step += 1
        print(f"Step {step}: {indent}{kind} {name}: value={value}, alpha={alpha}, beta={beta}")
        if alpha >= beta:
            for j in range(i + 1, b):
                cut = index * b + j
                skipped = [leaves[k] for k in leaves_under(depth + 1, cut, b, max_depth)]
                pruned.append((label(depth + 1, cut), skipped))
                step += 1
                print(f"Step {step}: {indent}   PRUNE {label(depth + 1, cut)} "
                      f"(alpha {alpha} >= beta {beta}), leaves skipped: {skipped}")
            break
    return value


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
    value = alphabeta(0, 0, -math.inf, math.inf, root_is_max, b, d, leaves)
    print("\nValue of the root =", value)
    total = sum(len(s) for _, s in pruned)
    print(f"Pruned branches: {len(pruned)}, leaves never evaluated: {total} of {len(leaves)}")
    for name, s in pruned:
        print(f"  {name}: {s}")
