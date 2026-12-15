import itertools
import re
import time

TOKEN_RE = re.compile(
    r"\s*(<=>|<->|=>|->|\(|\)|~|!|&|\||\bNOT\b|\bAND\b|\bOR\b|\bIMPLIES\b|\bIFF\b|[A-Za-z][A-Za-z0-9_,]*)"
)

def tokenize(text):
    tokens = []
    pos = 0
    while pos < len(text):
        if text[pos].isspace():
            pos += 1
            continue
        m = TOKEN_RE.match(text, pos)
        if not m:
            raise ValueError(f"Unexpected character near: '{text[pos:pos+12]}'")
        tok = m.group(1)
        upper = tok.upper()
        if upper in ("NOT", "!", "~"):
            tokens.append("NOT")
        elif upper in ("AND", "&"):
            tokens.append("AND")
        elif upper in ("OR", "|"):
            tokens.append("OR")
        elif upper in ("IMPLIES", "=>", "->"):
            tokens.append("IMPLIES")
        elif upper in ("IFF", "<=>", "<->"):
            tokens.append("IFF")
        else:
            tokens.append(tok)
        pos = m.end()
    return tokens

class Parser:

    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def peek(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def consume(self, expected=None):
        tok = self.peek()
        if expected and tok != expected:
            raise ValueError(f"Expected '{expected}' but got '{tok}'")
        self.pos += 1
        return tok

    def parse(self):
        if not self.tokens:
            raise ValueError("Empty logical sentence.")
        expr = self.parse_iff()
        if self.peek() is not None:
            raise ValueError(f"Unexpected token: '{self.peek()}'")
        return expr

    def parse_iff(self):
        left = self.parse_implies()
        while self.peek() == "IFF":
            self.consume("IFF")
            right = self.parse_implies()
            left = ("IFF", left, right)
        return left

    def parse_implies(self):
        left = self.parse_or()
        if self.peek() == "IMPLIES":
            self.consume("IMPLIES")
            right = self.parse_implies()
            return ("IMPLIES", left, right)
        return left

    def parse_or(self):
        left = self.parse_and()
        while self.peek() == "OR":
            self.consume("OR")
            right = self.parse_and()
            left = ("OR", left, right)
        return left

    def parse_and(self):
        left = self.parse_not()
        while self.peek() == "AND":
            self.consume("AND")
            right = self.parse_not()
            left = ("AND", left, right)
        return left

    def parse_not(self):
        if self.peek() == "NOT":
            self.consume("NOT")
            return ("NOT", self.parse_not())
        return self.parse_atom()

    def parse_atom(self):
        tok = self.peek()
        if tok == "(":
            self.consume("(")
            expr = self.parse_iff()
            self.consume(")")
            return expr
        if tok is None or tok in ("AND", "OR", "IMPLIES", "IFF", ")"):
            raise ValueError(f"Expected variable or '(' but got '{tok}'")
        self.consume()
        return ("VAR", tok)

def parse_sentence(text):
    return Parser(tokenize(text)).parse()

def get_variables(expr):

    op = expr[0]
    if op == "VAR":
        return [expr[1]]
    if op == "NOT":
        return get_variables(expr[1])
    return sorted(set(get_variables(expr[1]) + get_variables(expr[2])))

def eval_expr(expr, model):

    op = expr[0]
    if op == "VAR":
        return model[expr[1]]
    if op == "NOT":
        return not eval_expr(expr[1], model)
    left = eval_expr(expr[1], model)
    right = eval_expr(expr[2], model)
    if op == "AND":
        return left and right
    if op == "OR":
        return left or right
    if op == "IMPLIES":
        return (not left) or right
    if op == "IFF":
        return left == right
    raise ValueError(f"Unknown op: {op}")

def expr_to_str(expr):
    op = expr[0]
    if op == "VAR":
        return expr[1]
    if op == "NOT":
        inner = expr[1]
        if inner[0] in ("VAR", "NOT"):
            return f"~{expr_to_str(inner)}"
        return f"~({expr_to_str(inner)})"
    sym = {"AND": " & ", "OR": " | ", "IMPLIES": " => ", "IFF": " <=> "}[op]
    return f"({expr_to_str(expr[1])}{sym}{expr_to_str(expr[2])})"

def build_truth_table(expr, extra_vars=None):
    vars_list = sorted(set(get_variables(expr) + (extra_vars or [])))
    rows = []
    true_count = 0
    for values in itertools.product([False, True], repeat=len(vars_list)):
        model = dict(zip(vars_list, values))
        val = eval_expr(expr, model)
        if val:
            true_count += 1
        rows.append((model, val))

    if true_count == len(rows):
        status = "Valid (Tautology)"
    elif true_count > 0:
        status = "Satisfiable"
    else:
        status = "Unsatisfiable (Contradiction)"
    return vars_list, rows, status

def combine_and(exprs):
    res = exprs[0]
    for e in exprs[1:]:
        res = ("AND", res, e)
    return res

def check_entailment_tt(kb_texts, query_text):

    t0 = time.perf_counter()
    kb_exprs = [parse_sentence(s) for s in kb_texts if s.strip()]
    query_expr = parse_sentence(query_text)
    kb_expr = combine_and(kb_exprs)

    vars_list = sorted(set(get_variables(kb_expr) + get_variables(query_expr)))
    rows = []
    entails = True
    kb_true_rows = 0

    for values in itertools.product([False, True], repeat=len(vars_list)):
        model = dict(zip(vars_list, values))
        kb_val = eval_expr(kb_expr, model)
        q_val = eval_expr(query_expr, model)
        if kb_val:
            kb_true_rows += 1
            if not q_val:
                entails = False
        rows.append((model, kb_val, q_val))

    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    return {
        "entails": entails,
        "vars": vars_list,
        "rows": rows,
        "kb_true_rows": kb_true_rows,
        "time_ms": elapsed_ms,
    }

def check_equivalence(text1, text2):
    e1 = parse_sentence(text1)
    e2 = parse_sentence(text2)
    vars_list = sorted(set(get_variables(e1) + get_variables(e2)))
    for values in itertools.product([False, True], repeat=len(vars_list)):
        model = dict(zip(vars_list, values))
        if eval_expr(e1, model) != eval_expr(e2, model):
            return False, model
    return True, None

def eliminate_iff(expr):
    op = expr[0]
    if op == "VAR":
        return expr
    if op == "NOT":
        return ("NOT", eliminate_iff(expr[1]))
    l, r = eliminate_iff(expr[1]), eliminate_iff(expr[2])
    if op == "IFF":
        return ("AND", ("IMPLIES", l, r), ("IMPLIES", r, l))
    return (op, l, r)

def eliminate_implies(expr):
    op = expr[0]
    if op == "VAR":
        return expr
    if op == "NOT":
        return ("NOT", eliminate_implies(expr[1]))
    l, r = eliminate_implies(expr[1]), eliminate_implies(expr[2])
    if op == "IMPLIES":
        return ("OR", ("NOT", l), r)
    return (op, l, r)

def move_not_inward(expr):
    op = expr[0]
    if op == "VAR":
        return expr
    if op == "NOT":
        sub = expr[1]
        if sub[0] == "VAR":
            return expr
        if sub[0] == "NOT":
            return move_not_inward(sub[1])
        if sub[0] == "AND":
            return ("OR", move_not_inward(("NOT", sub[1])), move_not_inward(("NOT", sub[2])))
        if sub[0] == "OR":
            return ("AND", move_not_inward(("NOT", sub[1])), move_not_inward(("NOT", sub[2])))
    return (op, move_not_inward(expr[1]), move_not_inward(expr[2]))

def distribute_or(expr):
    op = expr[0]
    if op in ("VAR", "NOT"):
        return expr
    l = distribute_or(expr[1])
    r = distribute_or(expr[2])
    if op == "OR":
        if l[0] == "AND":
            return ("AND", distribute_or(("OR", l[1], r)), distribute_or(("OR", l[2], r)))
        if r[0] == "AND":
            return ("AND", distribute_or(("OR", l, r[1])), distribute_or(("OR", l, r[2])))
    return (op, l, r)

def to_cnf_steps(text):

    e0 = parse_sentence(text)
    e1 = eliminate_iff(e0)
    e2 = eliminate_implies(e1)
    e3 = move_not_inward(e2)
    e4 = distribute_or(e3)
    steps = [
        ("Original", expr_to_str(e0)),
        ("1. Eliminate <=>", expr_to_str(e1)),
        ("2. Eliminate =>", expr_to_str(e2)),
        ("3. De Morgan / Move ~ inward", expr_to_str(e3)),
        ("4. Distribute OR over AND (CNF)", expr_to_str(e4)),
    ]
    return e4, steps

def extract_clauses(cnf_expr):

    if cnf_expr[0] == "AND":
        return extract_clauses(cnf_expr[1]) + extract_clauses(cnf_expr[2])

    def get_lits(e):
        if e[0] == "OR":
            return get_lits(e[1]) + get_lits(e[2])
        if e[0] == "NOT":
            return [f"~{e[1][1]}"]
        return [e[1]]

    lits = set(get_lits(cnf_expr))

    for lit in lits:
        neg = lit[1:] if lit.startswith("~") else "~" + lit
        if neg in lits:
            return []
    return [frozenset(lits)]

def negate_literal(lit):
    return lit[1:] if lit.startswith("~") else "~" + lit

def resolve_pair(ci, cj):
    resolvents = []
    for lit in ci:
        comp = negate_literal(lit)
        if comp in cj:
            new_clause = (ci - {lit}) | (cj - {comp})

            if any(negate_literal(x) in new_clause for x in new_clause):
                continue
            resolvents.append(frozenset(new_clause))
    return resolvents

def format_clause(c):
    if not c:
        return "{} (EMPTY)"
    return "{" + ", ".join(sorted(c)) + "}"

def check_entailment_resolution(kb_texts, query_text, max_clauses=1500):

    t0 = time.perf_counter()
    clauses = set()
    for s in kb_texts:
        if not s.strip():
            continue
        cnf, _ = to_cnf_steps(s)
        clauses.update(extract_clauses(cnf))

    neg_query_cnf, _ = to_cnf_steps(f"NOT ({query_text})")
    clauses.update(extract_clauses(neg_query_cnf))

    proof_steps = []
    clause_list = list(clauses)
    new = set()

    while True:
        n = len(clause_list)
        for i in range(n):
            for j in range(i + 1, n):
                resolvents = resolve_pair(clause_list[i], clause_list[j])
                for r in resolvents:
                    if len(r) == 0:
                        proof_steps.append(
                            f"Resolve {format_clause(clause_list[i])} and {format_clause(clause_list[j])} -> EMPTY CLAUSE"
                        )
                        elapsed_ms = (time.perf_counter() - t0) * 1000.0
                        return {"entails": True, "steps": proof_steps, "time_ms": elapsed_ms}
                    if r not in clauses and r not in new:
                        new.add(r)
                        proof_steps.append(
                            f"Resolve {format_clause(clause_list[i])} and {format_clause(clause_list[j])} -> {format_clause(r)}"
                        )
        if not new or len(clauses) + len(new) > max_clauses:
            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            return {"entails": False, "steps": proof_steps, "time_ms": elapsed_ms}

        clauses.update(new)
        clause_list = list(clauses)
        new.clear()

WUMPUS_KB = [
    "~P1_1",
    "B1_1 <=> (P1_2 OR P2_1)",
    "B2_1 <=> (P1_1 OR P2_2 OR P3_1)",
    "~B1_1",
    "B2_1",
]
WUMPUS_QUERY = "~P1_2"
