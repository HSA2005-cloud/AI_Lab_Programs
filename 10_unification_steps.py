# 10. Unification Algorithm (step form)
# Finds the Most General Unifier (MGU) of two sentences, printing every step.
#
# Sample input (English):
#   Sentence 1: John knows x
#   Sentence 2: y knows the mother of y
#   -> MGU = {y/John, x/Mother(John)}
# More pairs to try:
#   "John knows Jane"  &  "x knows Elizabeth"   -> fails (Jane vs Elizabeth)
#   "x knows the mother of x" & "John knows x"  -> fails (variable x used in both: rename)
# Logic syntax also works:  Knows(John, x)   and   Knows(y, Mother(y))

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

step = 0


def show(msg):
    global step
    step += 1
    print(f"Step {step}: {msg}")


def unify(x, y, theta):
    if theta is None:
        show("theta is FAILURE -> return FAILURE")
        return None
    show(f"UNIFY({term_str(x)}, {term_str(y)})   theta = {theta_str(theta)}")
    if x == y:
        show(f"  {term_str(x)} and {term_str(y)} are identical -> return theta")
        return theta
    if is_variable(x):
        show(f"  {x} is a variable -> UNIFY-VAR")
        return unify_var(x, y, theta)
    if is_variable(y):
        show(f"  {y} is a variable -> UNIFY-VAR")
        return unify_var(y, x, theta)
    if isinstance(x, tuple) and isinstance(y, tuple):
        if x[0] != y[0] or len(x) != len(y):
            show(f"  Different predicate/function or number of arguments "
                 f"({x[0]}/{len(x)-1} vs {y[0]}/{len(y)-1}) -> FAILURE")
            return None
        show(f"  Both are compound '{x[0]}' -> unify arguments one by one")
        for a, b in zip(x[1:], y[1:]):
            theta = unify(a, b, theta)
            if theta is None:
                return None
        return theta
    show(f"  {term_str(x)} cannot match {term_str(y)} -> FAILURE")
    return None


def unify_var(var, x, theta):
    if var in theta:
        show(f"  {var} already bound to {term_str(theta[var])} -> unify that with {term_str(x)}")
        return unify(theta[var], x, theta)
    if is_variable(x) and x in theta:
        show(f"  {x} already bound to {term_str(theta[x])} -> unify {var} with that")
        return unify(var, theta[x], theta)
    if occurs(var, x, theta):
        show(f"  OCCUR CHECK: {var} appears inside {term_str(x)} -> FAILURE")
        return None
    new = dict(theta)
    new[var] = x
    show(f"  Add {var}/{term_str(x)}  -> theta = {theta_str(new)}")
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


INPUT_HELP = """
INPUT FORMAT: two sentences in English (or logic), one per prompt
  Use x, y, z as variables; names are constants; "the mother of y" -> Mother(y)
  Example:
      Sentence 1:  John knows x               ->  Know(John, x)
      Sentence 2:  y knows the mother of y    ->  Know(y, Mother(y))
  Logic form also works:  Knows(John, x)   and   Knows(y, Mother(y))
"""


if __name__ == "__main__":
    print(INPUT_HELP)
    while True:
        s1 = input("\nSentence 1 (blank to quit): ").strip()
        if not s1:
            break
        s2 = input("Sentence 2: ").strip()
        try:
            n1, a1 = parse_literal(s1)
            n2, a2 = parse_literal(s2)
        except Exception as err:
            print("Could not understand:", err)
            continue
        print("\nS1 =", term_str(a1))
        print("S2 =", term_str(a2), "\n")
        step = 0
        theta = unify(a1, a2, {})
        if theta is None:
            print("\nResult: the sentences CANNOT be unified.")
        else:
            print("\nMGU =", theta_str(theta))
            print("Unified sentence:", term_str(subst(theta, a1)))
