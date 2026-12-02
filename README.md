# AI Lab Programs

Run any program with:   python3 <file>.py
Every program asks for its input; sample inputs are in the comment at the top of each file.
Each file is standalone (no imports between them).

| #  | File                          | Topic |
|----|-------------------------------|-------|
| 1  | 01_reflex_vacuum_agent.py     | Reflex vacuum agent, 4 rooms |
| 2  | 02_8puzzle_helpers.py         | 8-puzzle helpers (successors, heuristics, solvability) |
| 3  | 03_bfs_8puzzle.py             | BFS |
| 4  | 04_dfs_8puzzle.py             | DFS (depth limited) |
| 5  | 05_ids_8puzzle.py             | Iterative deepening |
| 6  | 06_greedy_best_first.py       | Greedy best-first, numbered steps (graph input) |
| 7  | 07_astar_8puzzle.py           | A* with Manhattan distance |
| 8  | 08_hill_climbing_nqueens.py   | Hill climbing N-Queens + random restart |
| 9  | 09_tt_entails.py              | TT-Entails, English sentences |
| 10 | 10_unification_steps.py       | Unification, step by step, English |
| 11 | 11_unification_function.py    | Unification function, English |
| 12 | 12_forward_chaining.py        | FOL-FC-ASK, English |
| 13 | 13_backward_chaining.py       | FOL-BC-ASK, English |
| 14 | 14_resolution_steps.py        | FOL resolution, every step printed, English |
| 15 | 15_resolution_function.py     | FOL resolution function + proof, English |
| 16 | 16_minimax_steps.py           | Minimax, numbered steps |
| 17 | 17_tictactoe_minimax.py       | Tic-tac-toe vs computer |
| 18 | 18_alpha_beta.py              | Alpha-beta pruning, shows pruned branches |

English input tips (programs 9-15):
- Variables are x, y, z (and who / what in questions).
- "John is a king", "John is greedy", "Nono owns M1", "West sells x to Nono",
  "Nono is an enemy of America", "John is not evil", "John doesn't own x"
- Rules: "If x is a king and x is greedy then x is evil", "All kings are greedy"
- Questions: "Is John evil?", "Who is evil?", "What does Nono own?"
- Every sentence you type is echoed in logic form so you can check it was understood.
