# 6. Greedy Best-First Search (numbered steps)
# Always expands the node with the smallest heuristic h(n). Uses only h, not path cost.
#
# Sample input:
#   edges (blank line to finish):  S A 1 / S B 4 / A C 2 / A D 5 / B D 1 / C G 3 / D G 2
#   heuristics:                    S 7 / A 6 / B 2 / C 1 / D 1 / G 0
#   start: S   goal: G
import heapq


def num(x):
    x = float(x)
    return int(x) if x.is_integer() else x


def read_graph():
    graph = {}
    print("Enter edges as:  FROM TO COST   (e.g.  S A 1). Blank line to finish.")
    while True:
        line = input("edge> ").split()
        if not line:
            break
        if len(line) < 2:
            print("  Format: FROM TO COST")
            continue
        u, v = line[0], line[1]
        cost = num(line[2]) if len(line) > 2 else 1
        graph.setdefault(u, []).append((v, cost))
        graph.setdefault(v, []).append((u, cost))          # undirected
    return graph


def read_heuristics(graph):
    h = {}
    print("Enter heuristic value h(n) for each node:")
    for node in graph:
        while True:
            try:
                h[node] = num(input(f"h({node}) = "))
                break
            except ValueError:
                print("  Enter a number")
    return h


def greedy_best_first(graph, h, start, goal):
    frontier = [(h[start], start, [start], 0)]          # (h, node, path, cost)
    visited = set()
    step = 1
    while frontier:
        print(f"Step {step}: Frontier = {[(n, hv) for hv, n, _, _ in sorted(frontier)]}")
        hv, node, path, cost = heapq.heappop(frontier)
        if node in visited:
            print(f"         {node} already visited, skip")
            step += 1
            continue
        print(f"         Expand {node} (h = {hv})")
        if node == goal:
            print(f"\nGoal {goal} reached!")
            print("Path:", " -> ".join(path), "| Path cost:", cost)
            return path
        visited.add(node)
        for nbr, c in graph.get(node, []):
            if nbr not in visited:
                heapq.heappush(frontier, (h[nbr], nbr, path + [nbr], cost + c))
                print(f"         Add {nbr} (h = {h[nbr]})")
        step += 1
    print("Goal not reachable")
    return None


INPUT_HELP = """
INPUT FORMAT:
  Edges: one per line as  FROM TO COST   (graph is undirected), empty line to finish
      S A 1
      S B 4
      A C 2
      B D 1
      C G 3
      D G 2
  Heuristic: you will be asked h(n) for every node, e.g. h(S) = 7 ... h(G) = 0
  Start node: S      Goal node: G
"""


if __name__ == "__main__":
    print(INPUT_HELP)
    graph = read_graph()
    h = read_heuristics(graph)
    start = input("Start node: ").strip()
    goal = input("Goal node: ").strip()
    if start not in graph or goal not in graph:
        print("Start/goal must be nodes of the graph")
    else:
        greedy_best_first(graph, h, start, goal)
