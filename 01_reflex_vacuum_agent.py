# 1. Simple Reflex Vacuum Agent - 4 rooms (A, B, C, D in a row)
# Condition-action rules:
#   if the current room is Dirty -> Suck
#   else move Right (A->B->C->D); at D turn back Left
# Sample input:  status: D C D D   start room: A

ROOMS = ["A", "B", "C", "D"]


def reflex_vacuum_agent(percept, direction):
    location, status = percept
    if status == "Dirty":
        return "Suck"
    i = ROOMS.index(location)
    if i == len(ROOMS) - 1:
        return "Left"
    if i == 0:
        return "Right"
    return "Right" if direction == 1 else "Left"


def run(env, location):
    direction = 1
    step = 1
    print("\nInitial:", env, "| Agent at", location)
    while "Dirty" in env.values():
        percept = (location, env[location])
        action = reflex_vacuum_agent(percept, direction)
        if action == "Suck":
            env[location] = "Clean"
        elif action == "Right":
            direction = 1
            location = ROOMS[ROOMS.index(location) + 1]
        else:
            direction = -1
            location = ROOMS[ROOMS.index(location) - 1]
        print(f"Step {step}: Percept={percept}  Action={action:5}  Env={env}")
        step += 1
    print("All rooms clean in", step - 1, "steps")


INPUT_HELP = """
INPUT FORMAT:
  For each room A, B, C, D type  D (Dirty) or C (Clean)
  Then type the starting room: A, B, C or D
  Example:  A=D  B=C  C=D  D=D   start=A
"""


if __name__ == "__main__":
    print(INPUT_HELP)
    env = {}
    for room in ROOMS:
        while True:
            s = input(f"Status of room {room} (D = Dirty, C = Clean): ").strip().upper()
            if s in ("D", "C", "DIRTY", "CLEAN"):
                env[room] = "Dirty" if s.startswith("D") else "Clean"
                break
            print("  Type D or C")
    start = ""
    while start not in ROOMS:
        start = input("Starting room of the agent (A/B/C/D): ").strip().upper()
    run(env, start)
