# 15. Resolution (function form)
# resolution(kb, query) returns (True/False, proof).  Only the clauses actually used
# in the refutation proof are printed at the end.
#
# Sample input:
#   If x is a man then x is mortal
#   Socrates is a man
#   If x is a dog then x is not a cat
#   Fido is a dog
#   John is not a man or John is happy
#   John is a man
#   (empty line)
# Queries to try:  Is Socrates mortal?   Who is mortal?   Is Fido a cat?   Fido is not a cat   Is John happy?
# The Colonel West example from programs 12/13 also works.

# ======================================================================
# English -> First-Order Logic translator (same block in programs 10-15)
#
#  Variables: x, y, z, u, v, w  (and who / what / someone / something)
#  Everything else becomes a constant: john -> John
#  "the mother of x" -> Mother(x)   (a function term)
#
#  Sentence forms understood:
#    John is a king                 -> King(John)
#    John is greedy                 -> Greedy(John)
#    Nono is an enemy of America    -> Enemy(Nono, America)
#    Nono owns M1                   -> Own(Nono, M1)
#    West sells x to y              -> Sell(West, x, y)
#    John is not evil / John doesn't own x     -> negated literal
#    If x is a king and x is greedy then x is evil   -> rule
#    x is evil if x is a king and x is greedy        -> rule
#    All kings are greedy / Every king is greedy     -> King(x) => Greedy(x)
#    Questions: Is John evil?  Who is evil?  What does Nono own?
#  You may also type logic directly:  Knows(John, x)   King(x) & Greedy(x) => Evil(x)
# ======================================================================
import re

ARTICLES = {"a", "an", "the"}
COPULAS = {"is", "are", "was", "were", "am"}
AUX = {"does", "do", "did"}
QUESTION_WORDS = {"who", "what", "whom", "which"}
VARIABLE_WORDS = {"x", "y", "z", "u", "v", "w", "someone", "something"} | QUESTION_WORDS
PREPOSITIONS = {"to", "of", "than", "with", "in", "at", "on", "from", "by", "for"}
QUANTIFIERS = {"all", "every", "each", "any"}
CONTRACTIONS = {"isn't": ["is"], "aren't": ["are"], "wasn't": ["was"], "weren't": ["were"],
                "doesn't": [], "don't": [], "didn't": [], "can't": [], "cannot": []}


def is_variable(t):
    return isinstance(t, str) and t[:1].islower()


def singular(word):
    if len(word) > 4 and word.endswith("ies"):
        return word[:-3] + "y"
    if word.endswith(("sses", "xes", "zes", "ches", "shes", "oes")):
        return word[:-2]
    if len(word) > 3 and word.endswith("s") and not word.endswith(("ss", "us", "is")):
        return word[:-1]
    return word


def camel(words):
    return "".join(w[:1].upper() + w[1:] for w in words)


def parse_term(tokens, i):
    while i < len(tokens) and tokens[i] in ARTICLES:
        i += 1
    if i >= len(tokens):
        raise ValueError("a name is missing")
    word = tokens[i]
    i += 1
    if word in VARIABLE_WORDS:
        return word, i
    if i < len(tokens) and tokens[i] == "of":          # the mother of x -> Mother(x)
        arg, i = parse_term(tokens, i + 1)
        return (camel([word]), arg), i
    return camel([word]), i


def english_atom(tokens):
    if tokens[0] in COPULAS:                                   # is john evil
        end = parse_term(tokens, 1)[1]
        tokens = tokens[1:end] + [tokens[0]] + tokens[end:]
    elif tokens[0] in QUESTION_WORDS and len(tokens) > 1 and tokens[1] in AUX:
        tokens = tokens[2:] + [tokens[0]]                      # what does nono own
    tokens = [t for t in tokens if t not in AUX]
    subj, i = parse_term(tokens, 0)
    if i >= len(tokens):
        raise ValueError("no verb found")
    if tokens[i] in COPULAS:
        plural = tokens[i] in ("are", "were")
        rest = [t for t in tokens[i + 1:]]
        while rest and rest[0] in ARTICLES:
            rest = rest[1:]
        if not rest:
            raise ValueError("nothing after 'is'")
        j = next((k for k, w in enumerate(rest) if w in PREPOSITIONS), len(rest))
        words = rest[:j]
        if plural:
            words = words[:-1] + [singular(words[-1])]
        pred = camel(words)
        if j < len(rest):
            obj, _ = parse_term(rest, j + 1)
            return (pred, subj, obj)
        return (pred, subj)
    verb = camel([singular(tokens[i])])
    i += 1
    args = [subj]
    if i < len(tokens) and tokens[i] not in PREPOSITIONS:
        obj, i = parse_term(tokens, i)
        args.append(obj)
    while i < len(tokens) and tokens[i] in PREPOSITIONS:
        obj, i = parse_term(tokens, i + 1)
        args.append(obj)
    return (verb,) + tuple(args)


def logic_term(tokens, i):
    name = tokens[i]
    i += 1
    if i < len(tokens) and tokens[i] == "(":
        args = []
        i += 1
        while tokens[i] != ")":
            a, i = logic_term(tokens, i)
            args.append(a)
            if tokens[i] == ",":
                i += 1
        return (name,) + tuple(args), i + 1
    return name, i


def parse_literal(text):
    """Returns (negated, atom)."""
    s = re.sub(r"[.!?]", "", text).strip()
    neg = False
    if "(" in s:                                          # logic syntax
        while s[:1] in ("~", "¬", "!"):
            neg, s = not neg, s[1:].strip()
        if s.lower().startswith("not "):
            neg, s = not neg, s[4:]
        tokens = re.findall(r"[A-Za-z0-9_]+|[(),]", s)
        return neg, logic_term(tokens, 0)[0]
    low = s.lower()
    for p in ("it is not the case that ", "it is not true that ", "it is false that "):
        if low.startswith(p):
            neg, low = True, low[len(p):]
    tokens = []
    for w in re.findall(r"[a-z0-9']+", low):
        if w in ("not", "never"):
            neg = not neg
        elif w in CONTRACTIONS:
            neg = not neg
            tokens += CONTRACTIONS[w]
        else:
            tokens.append(w)
    if not tokens:
        raise ValueError("empty sentence")
    return neg, english_atom(tokens)


def split_words(s, words):
    return [p for p in re.split(r"\s+(?:" + "|".join(words) + r")\s+", s, flags=re.I) if p.strip()]


def parse_sentence(text):
    """Returns a list of clauses. Each clause = (premises, conclusions):
       premises    = literals joined by AND on the left of =>
       conclusions = literals joined by OR on the right (a fact has no premises)."""
    s = re.sub(r"[.!?]", "", text).strip()
    low = s.lower()
    if "=>" in s:
        left, right = s.split("=>", 1)
        return [([parse_literal(p) for p in re.split(r"&|\^|∧|\band\b", left)],
                 [parse_literal(p) for p in re.split(r"\||∨|\bor\b", right)])]
    if low.startswith("if ") and " then " in low:
        k = low.index(" then ")
        return [([parse_literal(p) for p in split_words(s[3:k], ["and"])],
                 [parse_literal(p) for p in split_words(s[k + 6:], ["or"])])]
    if " if " in low:
        k = low.index(" if ")
        return [([parse_literal(p) for p in split_words(s[k + 4:], ["and"])],
                 [parse_literal(p) for p in split_words(s[:k], ["or"])])]
    words = low.split()
    if words and words[0] in QUANTIFIERS and len(words) > 2:
        k = next((i for i, w in enumerate(words) if w in COPULAS), 2)
        if k < 2:
            raise ValueError("could not find the noun after '" + words[0] + "'")
        np = words[1:k]
        if "of" in np[1:]:                       # every enemy of america
            j = np.index("of")
            obj, _ = parse_term(np, j + 1)
            cond = (camel(np[:j - 1] + [singular(np[j - 1])]), "x", obj)
        else:
            cond = (camel(np[:-1] + [singular(np[-1])]), "x")
        rest = "x " + " ".join(words[k:])
        return [([(False, cond)], [parse_literal(rest)])]
    if re.search(r"\s(or|\|)\s", s, flags=re.I):
        return [([], [parse_literal(p) for p in re.split(r"\s+or\s+|\|", s, flags=re.I)])]
    return [([], [parse_literal(p)]) for p in re.split(r"\s+and\s+|&", s, flags=re.I)]


def term_str(t):
    if isinstance(t, tuple):
        return t[0] + "(" + ", ".join(term_str(a) for a in t[1:]) + ")"
    return t


def lit_str(lit):
    return ("~" if lit[0] else "") + term_str(lit[1])


def clause_str(clause):
    premises, conclusions = clause
    right = " | ".join(lit_str(c) for c in conclusions)
    if not premises:
        return right
    return " & ".join(lit_str(p) for p in premises) + " => " + right


def read_kb():
    print("Enter facts and rules in English, one per line. Empty line to finish.")
    kb = []
    while True:
        line = input("KB> ").strip()
        if not line:
            return kb
        try:
            for c in parse_sentence(line):
                print("     =", clause_str(c))
                kb.append(c)
        except Exception as err:
            print("     Could not understand that, please rephrase.", err)


def read_query():
    while True:
        line = input("\nQuery (blank to quit): ").strip()
        if not line:
            return None
        try:
            lit = parse_literal(line)
            print("     =", lit_str(lit))
            return lit
        except Exception as err:
            print("     Could not understand that, please rephrase.", err)
# ======================================================================


def unify(x, y, theta):
    if theta is None:
        return None
    if x == y:
        return theta
    if is_variable(x):
        return unify_var(x, y, theta)
    if is_variable(y):
        return unify_var(y, x, theta)
    if isinstance(x, tuple) and isinstance(y, tuple) and len(x) == len(y):
        for a, b in zip(x, y):
            theta = unify(a, b, theta)
            if theta is None:
                return None
        return theta
    return None


def unify_var(var, x, theta):
    if var in theta:
        return unify(theta[var], x, theta)
    if is_variable(x) and x in theta:
        return unify(var, theta[x], theta)
    if occurs(var, x, theta):
        return None
    new = dict(theta)
    new[var] = x
    return new


def occurs(var, x, theta):
    if var == x:
        return True
    if is_variable(x) and x in theta:
        return occurs(var, theta[x], theta)
    if isinstance(x, tuple):
        return any(occurs(var, a, theta) for a in x)
    return False


def subst(theta, x):
    if is_variable(x):
        return subst(theta, theta[x]) if x in theta else x
    if isinstance(x, tuple):
        return tuple(subst(theta, a) for a in x)
    return x


def theta_str(theta):
    return "{" + ", ".join(f"{v}/{term_str(subst(theta, t))}" for v, t in theta.items()) + "}"


VAR_NAMES = ["x", "y", "z", "u", "v", "w"]


def variables_in(x, found=None):
    found = [] if found is None else found
    if is_variable(x):
        if x not in found:
            found.append(x)
    elif isinstance(x, tuple):
        for a in x:
            variables_in(a, found)
    return found


def replace_vars(theta, x):
    """One-pass variable renaming (unlike subst it does not chase chains)."""
    if is_variable(x):
        return theta.get(x, x)
    if isinstance(x, tuple):
        return tuple(replace_vars(theta, a) for a in x)
    return x


def to_cnf_clause(premises, conclusions):
    """p1 & p2 => q1 | q2   becomes   ~p1 | ~p2 | q1 | q2"""
    return [(not n, a) for n, a in premises] + list(conclusions)


def rename(clause, suffix):
    vs = variables_in(tuple(a for _, a in clause))
    theta = {v: v + suffix for v in vs}
    return [(n, replace_vars(theta, a)) for n, a in clause]


def tidy(clause):
    """Remove duplicate literals and rename variables to x, y, z ... for display."""
    out = []
    for lit in clause:
        if lit not in out:
            out.append(lit)
    vs = variables_in(tuple(a for _, a in out))
    names = VAR_NAMES + [f"x{i}" for i in range(1, 50)]
    theta = {v: names[i] for i, v in enumerate(vs)}
    return [(n, replace_vars(theta, a)) for n, a in out]


def key(clause):
    return tuple(sorted(lit_str(l) for l in tidy(clause)))


def show_clause(clause):
    if not clause:
        return "{}  (empty clause)"
    return " | ".join(lit_str(l) for l in clause)


def is_tautology(clause):
    return any((not n, a) in clause for n, a in clause)


def is_answer_only(clause):
    return all(a[0] == "Answer" for _, a in clause)


def resolvents(c1, c2):
    """All clauses obtained by resolving c1 with c2 on one pair of complementary literals."""
    c2 = rename(c2, "_r")
    result = []
    for i, (n1, a1) in enumerate(c1):
        for j, (n2, a2) in enumerate(c2):
            if n1 != n2:
                theta = unify(a1, a2, {})
                if theta is not None:
                    rest = c1[:i] + c1[i + 1:] + c2[:j] + c2[j + 1:]
                    new = tidy([(n, subst(theta, a)) for n, a in rest])
                    result.append((new, lit_str((n1, a1)), theta))
    return result


def build_clauses(kb, query):
    clauses = [tidy(to_cnf_clause(p, c)) for p, c in kb]
    origins = ["KB"] * len(clauses)
    neg, atom = query
    goal = [(not neg, atom)]                    # negate the query
    qvars = variables_in(atom)
    if qvars:
        goal.append((False, ("Answer",) + tuple(qvars)))   # answer literal to read off who/what
    clauses.append(tidy(goal))
    origins.append("Negated query")
    return clauses, origins


def resolution(kb, query, max_clauses=400):
    """Proof by refutation using the set-of-support strategy.
       Returns (entailed, clauses, parents, final_index)."""
    clauses, origins = build_clauses(kb, query)
    parents = {i: None for i in range(len(clauses))}
    seen = {key(c) for c in clauses}
    queue = [len(clauses) - 1]
    while queue and len(clauses) < max_clauses:
        i = queue.pop(0)
        for j in range(len(clauses)):
            if j == i:
                continue
            for new, lit, theta in resolvents(clauses[i], clauses[j]):
                if is_tautology(new) or key(new) in seen:
                    continue
                seen.add(key(new))
                clauses.append(new)
                parents[len(clauses) - 1] = (i, j, lit)
                queue.append(len(clauses) - 1)
                if is_answer_only(new):
                    return True, clauses, parents, len(clauses) - 1
    return False, clauses, parents, None


def print_proof(clauses, parents, final):
    used = set()

    def collect(k):
        if k in used:
            return
        used.add(k)
        if parents[k]:
            collect(parents[k][0])
            collect(parents[k][1])
    collect(final)
    print("\nProof:")
    for k in sorted(used):
        if parents[k] is None:
            print(f"  ({k + 1}) {show_clause(clauses[k])}")
        else:
            a, b, lit = parents[k]
            print(f"  ({k + 1}) {show_clause(clauses[k])}    from ({a + 1}) and ({b + 1}) on {lit}")


INPUT_HELP = """
INPUT FORMAT (plain English, one sentence per line, empty line to finish):
  Facts : John is a king | John is greedy | Nono owns M1 | Nono is an enemy of America
          West sells x to Nono | John is not evil | John doesn't own the car
  Rules : If x is a king and x is greedy then x is evil
          All kings are greedy   (same as: If x is a king then x is greedy)
  Use x, y, z as variables. Names (John, Nono, M1) are constants.
  Query : Is John evil?  |  Who is evil?  |  What does Nono own?
  Example KB:
      If x is a man then x is mortal
      Socrates is a man
      (empty line)
  Example query:  Is Socrates mortal?
"""


if __name__ == "__main__":
    print(INPUT_HELP)
    kb = read_kb()
    while True:
        query = read_query()
        if query is None:
            break
        entailed, clauses, parents, final = resolution(kb, query)
        if not entailed:
            print("Result: the query is NOT entailed by the KB.")
            continue
        print_proof(clauses, parents, final)
        if clauses[final]:
            values = dict(zip(variables_in(query[1]), clauses[final][0][1][1:]))
            print("\nResult: the KB ENTAILS", lit_str((query[0], replace_vars(values, query[1]))))
            for v, val in values.items():
                print(f"Answer: {v} = {term_str(val)}")
        else:
            print("\nResult: the KB ENTAILS", lit_str(query))
