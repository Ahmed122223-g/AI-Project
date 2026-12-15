import itertools
import os
import re
import time

TOKEN_RE = re.compile(r"\s*(<=>|<->|=>|->|\(|\)|~|!|&|\||\bNOT\b|\bAND\b|\bOR\b|\bIMPLIES\b|\bIFF\b|[A-Za-z][A-Za-z0-9_]*)")

def tokenize(text):
    tokens, pos = [], 0
    while pos < len(text):
        if text[pos].isspace():
            pos += 1
            continue
        m = TOKEN_RE.match(text, pos)
        if not m:
            raise ValueError(f"Bad syntax near: {text[pos:pos+10]}")
        t = m.group(1)
        u = t.upper()
        if u in ("NOT", "!", "~"):
            tokens.append("NOT")
        elif u in ("AND", "&"):
            tokens.append("AND")
        elif u in ("OR", "|"):
            tokens.append("OR")
        elif u in ("IMPLIES", "=>", "->"):
            tokens.append("IMPLIES")
        elif u in ("IFF", "<=>", "<->"):
            tokens.append("IFF")
        else:
            tokens.append(t)
        pos = m.end()
    return tokens

class Parser:
    def __init__(self, toks):
        self.toks, self.i = toks, 0

    def peek(self):
        return self.toks[self.i] if self.i < len(self.toks) else None

    def pop(self):
        t = self.peek()
        self.i += 1
        return t

    def parse(self):
        e = self.p_iff()
        if self.peek() is not None:
            raise ValueError(f"Unexpected: {self.peek()}")
        return e

    def p_iff(self):
        l = self.p_imp()
        while self.peek() == "IFF":
            self.pop()
            l = ("IFF", l, self.p_imp())
        return l

    def p_imp(self):
        l = self.p_or()
        if self.peek() == "IMPLIES":
            self.pop()
            return ("IMPLIES", l, self.p_imp())
        return l

    def p_or(self):
        l = self.p_and()
        while self.peek() == "OR":
            self.pop()
            l = ("OR", l, self.p_and())
        return l

    def p_and(self):
        l = self.p_not()
        while self.peek() == "AND":
            self.pop()
            l = ("AND", l, self.p_not())
        return l

    def p_not(self):
        if self.peek() == "NOT":
            self.pop()
            return ("NOT", self.p_not())
        return self.p_atom()

    def p_atom(self):
        t = self.peek()
        if t == "(":
            self.pop()
            e = self.p_iff()
            self.pop()
            return e
        self.pop()
        return ("VAR", t)

def get_vars(e):
    if e[0] == "VAR":
        return [e[1]]
    if e[0] == "NOT":
        return get_vars(e[1])
    return sorted(set(get_vars(e[1]) + get_vars(e[2])))

def eval_e(e, m):
    op = e[0]
    if op == "VAR":
        return m[e[1]]
    if op == "NOT":
        return not eval_e(e[1], m)
    l, r = eval_e(e[1], m), eval_e(e[2], m)
    if op == "AND":
        return l and r
    if op == "OR":
        return l or r
    if op == "IMPLIES":
        return (not l) or r
    return l == r

def to_cnf(e):
    def elim_iff(x):
        if x[0] in ("VAR",):
            return x
        if x[0] == "NOT":
            return ("NOT", elim_iff(x[1]))
        l, r = elim_iff(x[1]), elim_iff(x[2])
        return ("AND", ("IMPLIES", l, r), ("IMPLIES", r, l)) if x[0] == "IFF" else (x[0], l, r)

    def elim_imp(x):
        if x[0] == "VAR":
            return x
        if x[0] == "NOT":
            return ("NOT", elim_imp(x[1]))
        l, r = elim_imp(x[1]), elim_imp(x[2])
        return ("OR", ("NOT", l), r) if x[0] == "IMPLIES" else (x[0], l, r)

    def nnf(x):
        if x[0] == "VAR":
            return x
        if x[0] == "NOT":
            s = x[1]
            if s[0] == "VAR":
                return x
            if s[0] == "NOT":
                return nnf(s[1])
            if s[0] == "AND":
                return ("OR", nnf(("NOT", s[1])), nnf(("NOT", s[2])))
            return ("AND", nnf(("NOT", s[1])), nnf(("NOT", s[2])))
        return (x[0], nnf(x[1]), nnf(x[2]))

    def dist(x):
        if x[0] in ("VAR", "NOT"):
            return x
        l, r = dist(x[1]), dist(x[2])
        if x[0] == "OR":
            if l[0] == "AND":
                return ("AND", dist(("OR", l[1], r)), dist(("OR", l[2], r)))
            if r[0] == "AND":
                return ("AND", dist(("OR", l, r[1])), dist(("OR", l, r[2])))
        return (x[0], l, r)

    return dist(nnf(elim_imp(elim_iff(e))))

def clauses_from_cnf(e):
    if e[0] == "AND":
        return clauses_from_cnf(e[1]) + clauses_from_cnf(e[2])

    def lits(x):
        if x[0] == "OR":
            return lits(x[1]) + lits(x[2])
        return [f"~{x[1][1]}"] if x[0] == "NOT" else [x[1]]

    s = frozenset(lits(e))
    return [s]

def resolution_entails(kb_texts, query_text):
    t0 = time.perf_counter()
    clauses = set()
    for txt in kb_texts:
        clauses.update(clauses_from_cnf(to_cnf(Parser(tokenize(txt)).parse())))
    clauses.update(clauses_from_cnf(to_cnf(Parser(tokenize(f"NOT ({query_text})")).parse())))
    steps = []
    clist = list(clauses)
    while True:
        new = set()
        for i in range(len(clist)):
            for j in range(i + 1, len(clist)):
                for lit in clist[i]:
                    comp = lit[1:] if lit.startswith("~") else "~" + lit
                    if comp in clist[j]:
                        res = (clist[i] - {lit}) | (clist[j] - {comp})
                        if not res:
                            steps.append(f"Resolved {set(clist[i])} & {set(clist[j])} -> EMPTY")
                            return True, steps, (time.perf_counter() - t0) * 1000
                        if res not in clauses and res not in new:
                            new.add(res)
                            steps.append(f"Resolved {set(clist[i])} & {set(clist[j])} -> {set(res)}")
        if not new or len(clauses) > 600:
            return False, steps, (time.perf_counter() - t0) * 1000
        clauses.update(new)
        clist = list(clauses)

def solve_puzzle_tt(kb_texts):
    t0 = time.perf_counter()
    exprs = [Parser(tokenize(s)).parse() for s in kb_texts]
    vars_list = sorted({v for e in exprs for v in get_vars(e)})
    models = []
    for vals in itertools.product([False, True], repeat=len(vars_list)):
        m = dict(zip(vars_list, vals))
        if all(eval_e(e, m) for e in exprs):
            models.append(m)
    return models, (time.perf_counter() - t0) * 1000

PUZZLES = {
    "1. A says 'I am both a Knight and a Knave'": ["A <=> (A AND ~A)"],
    "2. A says 'B is a knave', B says 'We are same kind'": ["A <=> ~B", "B <=> (A <=> B)"],
    "3. A says 'We are both knaves'": ["A <=> (~A AND ~B)"],
    "4. A says 'B is a knight', B says 'A is a knave'": ["A <=> B", "B <=> ~A"],
    "5. A says 'At least one of us is a knave'": ["A <=> (~A OR ~B)"],
    "6. A says 'B is a knight', B says 'We are different'": ["A <=> B", "B <=> (A <=> ~B)"],
    "7. Three people: A says 'B is knave', B says 'C is knave', C says 'A and B are knaves'": [
        "A <=> ~B", "B <=> ~C", "C <=> (~A AND ~B)"
    ],
    "8. Three people: A says 'All of us are knaves', B says 'Exactly one of us is knight'": [
        "A <=> (~A AND ~B AND ~C)",
        "B <=> ((A AND ~B AND ~C) OR (~A AND B AND ~C) OR (~A AND ~B AND C))",
    ],
    "9. A says 'If I am a knight, then B is a knight'": ["A <=> (A => B)", "B <=> ~A"],
    "10. Who Lives Where (Ali/Omar in Cairo/Alex)": [
        "Ali_Cairo <=> ~Ali_Alex",
        "Omar_Cairo <=> ~Omar_Alex",
        "Ali_Cairo <=> ~Omar_Cairo",
        "Ali_Cairo",
    ],
}

def benchmark_puzzles(show_plot=True):
    import matplotlib.pyplot as plt

    names = [f"P{i}" for i in range(1, 11)]
    tt_times, res_times = [], []
    for kb in PUZZLES.values():
        models, tt_ms = solve_puzzle_tt(kb)
        tt_times.append(tt_ms)
        q_var = sorted(models[0].keys())[0] if models else "A"
        if models and not models[0][q_var]:
            q_var = "~" + q_var
        _, _, r_ms = resolution_entails(kb, q_var)
        res_times.append(r_ms)

    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(names, tt_times, marker="o", label="Truth Table")
    ax.plot(names, res_times, marker="s", label="Resolution")
    ax.set_title("Knights & Knaves: Truth Table vs Resolution Time")
    ax.set_ylabel("Time (ms)")
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend()
    plt.tight_layout()

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "puzzles_chart.png")
    plt.savefig(out, dpi=140)
    if show_plot:
        plt.show()
    else:
        plt.close(fig)
    return out
