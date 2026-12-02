# 12. Forward Chaining: FOL-FC-ASK
# Starts from known facts, fires every rule whose premises are satisfied,
# adds the new facts, and repeats until the query is derived or nothing new appears.
#
# Sample input (the classic "Colonel West" crime example):
#   If x is American and x sells y to z and y is a weapon and z is hostile then x is a criminal
#   Nono owns M1
#   M1 is a missile
#   If x is a missile and Nono owns x then West sells x to Nono
#   All missiles are weapons
#   If x is an enemy of America then x is hostile
#   West is American
#   Nono is an enemy of America
#   (empty line)
# Queries to try:  Is West a criminal?    Who is a criminal?    What does Nono own?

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


counter = [0]


def variables_in(x, found=None):
    found = [] if found is None else found
    if is_variable(x):
        if x not in found:
            found.append(x)
    elif isinstance(x, tuple):
        for a in x:
            variables_in(a, found)
    return found


def standardize(premises, conclusion):
    """Give the rule's variables fresh names (x -> x_1) so different rules do not clash."""
    counter[0] += 1
    theta = {v: f"{v}_{counter[0]}" for v in variables_in((tuple(premises), conclusion))}
    return [subst(theta, p) for p in premises], subst(theta, conclusion)


def definite_clauses(kb):
    """FC and BC work only with definite clauses: positive facts and
       rules  p1 & p2 & ... => q  with a single positive conclusion."""
    rules = []
    for premises, conclusions in kb:
        if len(conclusions) != 1 or conclusions[0][0] or any(n for n, _ in premises):
            print("  (skipping, not a definite clause:", clause_str((premises, conclusions)), ")")
            continue
        rules.append(([a for _, a in premises], conclusions[0][1]))
    return rules


def match_premises(premises, facts, theta):
    """Yield every substitution that makes all premises match known facts."""
    if not premises:
        yield theta
        return
    first, rest = premises[0], premises[1:]
    for fact in facts:
        t = unify(first, fact, theta)
        if t is not None:
            yield from match_premises(rest, facts, t)


def fol_fc_ask(rules, query):
    facts = [c for p, c in rules if not p]
    rules = [(p, c) for p, c in rules if p]
    print("\nInitial facts:", ", ".join(term_str(f) for f in facts))
    for f in facts:
        t = unify(f, query, {})
        if t is not None:
            print("Query is already a known fact.")
            return t
    step = 0
    iteration = 0
    while True:
        iteration += 1
        print(f"\n--- Iteration {iteration} ---")
        new = []
        for r, (premises, conclusion) in enumerate(rules, 1):
            premises, conclusion = standardize(premises, conclusion)
            for theta in match_premises(premises, facts, {}):
                q = subst(theta, conclusion)
                if q in facts or q in new:
                    continue
                step += 1
                used = ", ".join(term_str(subst(theta, p)) for p in premises)
                print(f"Step {step}: Rule {r}: {used}  =>  {term_str(q)}")
                new.append(q)
                phi = unify(q, query, {})
                if phi is not None:
                    return phi
        if not new:
            print("No new facts can be inferred.")
            return None
        facts.extend(new)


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
    rules = definite_clauses(kb)
    print("\nRules and facts:")
    for i, (p, c) in enumerate(rules, 1):
        print(f"  {i}. " + (" & ".join(term_str(x) for x in p) + " => " if p else "") + term_str(c))
    while True:
        query = read_query()
        if query is None:
            break
        if query[0]:
            print("Forward chaining can only prove positive sentences.")
            continue
        counter[0] = 0
        theta = fol_fc_ask(rules, query[1])
        if theta is None:
            print("\nResult: query CANNOT be proved.")
        else:
            print("\nResult: PROVED", term_str(subst(theta, query[1])))
            for v in variables_in(query[1]):
                print(f"  {v} = {term_str(subst(theta, v))}")
