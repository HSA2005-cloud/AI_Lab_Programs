# 9. Truth-Table Enumeration: TT-ENTAILS(KB, alpha)
# KB entails alpha if alpha is true in EVERY model where KB is true.
#
# Input is plain English. Understood forms:
#   "if <A> then <B>"         ->  A => B
#   "<A> if and only if <B>"  ->  A <=> B
#   "<A> and <B>", "<A> or <B>", "either <A> or <B>"
#   negation: "not ...", "it is not the case that ...", "... is not ...",
#             "... isn't ...", "... does not ...", "... doesn't ..."
#
# Sample input (knowledge base, blank line to finish):
#   If it is raining then the ground is wet
#   If the sprinkler is on then the ground is wet
#   It is raining or the sprinkler is on
#   (blank line)
# Query:  The ground is wet         -> KB entails query: True
# Query:  It is raining             -> False
import re
from itertools import product

CONTRACTIONS = {"isn't": ["is"], "aren't": ["are"], "wasn't": ["was"], "weren't": ["were"],
                "doesn't": [], "don't": [], "didn't": [], "can't": [], "cannot": [], "won't": ["will"]}
FILLER = {"a", "an", "the", "does", "do", "did"}

symbols = {}          # canonical key -> letter (P, Q, R ...)
meanings = {}         # letter -> English text


def canonical(words):
    """Key used to match the same statement written slightly differently."""
    out = []
    for w in words:
        if w in FILLER:
            continue
        if len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
            w = w[:-1]                      # likes -> like, so "does not like" matches "likes"
        out.append(w)
    return " ".join(out)


def atom(text):
    words = re.findall(r"[a-z0-9']+", text.lower())
    neg = False
    kept = []
    for w in words:
        if w in ("not", "never", "no"):
            neg = not neg
        elif w in CONTRACTIONS:
            neg = not neg
            kept += CONTRACTIONS[w]
        else:
            kept.append(w)
    if not kept:
        raise ValueError("empty statement")
    key = canonical(kept)
    if key not in symbols:
        letter = chr(ord("P") + len(symbols)) if len(symbols) < 11 else f"P{len(symbols)}"
        symbols[key] = letter
        meanings[letter] = " ".join(kept)
    expr = symbols[key]
    return ("not", expr) if neg else expr


def parse(text):
    s = re.sub(r"[.!?]", "", text).strip()
    low = s.lower()
    for p in ("it is true that ",):
        if low.startswith(p):
            return parse(s[len(p):])
    for p in ("it is not the case that ", "it is not true that ", "it is false that ", "not "):
        if low.startswith(p):
            return ("not", parse(s[len(p):]))
    if low.startswith("if ") and " then " in low:
        k = low.index(" then ")
        return ("=>", parse(s[3:k]), parse(s[k + 6:]))
    if " if and only if " in low:
        k = low.index(" if and only if ")
        return ("<=>", parse(s[:k]), parse(s[k + 16:]))
    if " only if " in low:                      # A only if B  ==  A => B
        k = low.index(" only if ")
        return ("=>", parse(s[:k]), parse(s[k + 9:]))
    if " if " in low:                           # B if A  ==  A => B
        k = low.index(" if ")
        return ("=>", parse(s[k + 4:]), parse(s[:k]))
    if low.startswith("either "):
        return parse(s[7:])
    if " or " in low:
        parts = re.split(r"\s+or\s+", s, flags=re.I)
        return ("or",) + tuple(parse(p) for p in parts)
    if " and " in low:
        parts = re.split(r"\s+and\s+", s, flags=re.I)
        return ("and",) + tuple(parse(p) for p in parts)
    return atom(s)


def to_str(e):
    if isinstance(e, str):
        return e
    if e[0] == "not":
        return "~" + to_str(e[1])
    sym = {"and": " & ", "or": " | ", "=>": " => ", "<=>": " <=> "}[e[0]]
    return "(" + sym.join(to_str(x) for x in e[1:]) + ")"


def pl_true(e, model):
    if isinstance(e, str):
        return model[e]
    op = e[0]
    if op == "not":
        return not pl_true(e[1], model)
    if op == "and":
        return all(pl_true(x, model) for x in e[1:])
    if op == "or":
        return any(pl_true(x, model) for x in e[1:])
    if op == "=>":
        return (not pl_true(e[1], model)) or pl_true(e[2], model)
    if op == "<=>":
        return pl_true(e[1], model) == pl_true(e[2], model)


def tt_entails(kb, alpha):
    syms = sorted(set(symbols.values()))
    return tt_check_all(kb, alpha, syms, {})


def tt_check_all(kb, alpha, syms, model):
    if not syms:
        if pl_true(kb, model):
            return pl_true(alpha, model)
        return True                     # KB false here -> this model does not matter
    p, rest = syms[0], syms[1:]
    return (tt_check_all(kb, alpha, rest, {**model, p: True}) and
            tt_check_all(kb, alpha, rest, {**model, p: False}))


def print_truth_table(kb, alpha):
    syms = sorted(set(symbols.values()))
    print("\n" + " ".join(f"{s:^5}" for s in syms) + " |  KB   | Query")
    print("-" * (6 * len(syms) + 16))
    for values in product([True, False], repeat=len(syms)):
        model = dict(zip(syms, values))
        k, a = pl_true(kb, model), pl_true(alpha, model)
        mark = "  <-- KB true" if k else ""
        print(" ".join(f"{str(v)[0]:^5}" for v in values) + f" | {str(k)[0]:^5} | {str(a)[0]:^5}{mark}")


INPUT_HELP = """
INPUT FORMAT (plain English, one sentence per line, empty line to finish):
  If it is raining then the ground is wet      ->  P => Q
  It is raining or the sprinkler is on         ->  P | R
  It is raining and it is cold                 ->  P & S
  The ground is not wet / It is not raining    ->  ~Q / ~P
  A if and only if B                           ->  A <=> B
  Write the same statement the same way each time so it gets the same symbol.
  Example KB:
      If it is raining then the ground is wet
      If the sprinkler is on then the ground is wet
      It is raining or the sprinkler is on
      (empty line)
  Example query:  The ground is wet
"""


if __name__ == "__main__":
    print(INPUT_HELP)
    print("Enter the knowledge base in English, one sentence per line.")
    print("Press Enter on an empty line to finish.")
    sentences = []
    while True:
        line = input("KB> ").strip()
        if not line:
            break
        try:
            e = parse(line)
            sentences.append(e)
            print("     =", to_str(e))
        except ValueError as err:
            print("     Could not understand:", err)
    if not sentences:
        print("Knowledge base is empty.")
        raise SystemExit
    kb = ("and",) + tuple(sentences) if len(sentences) > 1 else sentences[0]

    while True:
        q = input("\nQuery (blank to quit): ").strip()
        if not q:
            break
        alpha = parse(q)
        print("Symbols:")
        for letter, text in meanings.items():
            print(f"  {letter} = {text}")
        print("KB    =", to_str(kb))
        print("Query =", to_str(alpha))
        print_truth_table(kb, alpha)
        result = tt_entails(kb, alpha)
        print("\nTT-ENTAILS(KB, query) =", result)
        print("The knowledge base", "ENTAILS" if result else "does NOT entail", "the query.")
