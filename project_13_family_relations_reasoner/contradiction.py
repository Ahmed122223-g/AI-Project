from facts_kb import format_fact

def _negate(literal):

    return (not literal[0], literal[1])

def _format_literal(lit):
    sign = "" if lit[0] else "¬"
    return f"{sign}{format_fact(lit[1])}"

def _format_clause(clause):
    if not clause:
        return "□ (EMPTY CLAUSE / CONTRADICTION)"
    return " ∨ ".join(_format_literal(lit) for lit in sorted(clause, key=lambda x: (x[1], not x[0])))

def build_cnf_clauses(base_facts, inferred_facts=None):

    clauses = []
    all_facts = set(base_facts) | (set(inferred_facts) if inferred_facts else set())

    for f in all_facts:
        clauses.append(frozenset([(True, f)]))

    people = set()
    for f in all_facts:
        people.update(f[1:])

    for p in people:
        clauses.append(frozenset([(False, ("male", p)), (False, ("female", p))]))

    for p in people:
        for pred in ("father", "mother", "spouse", "parent", "ancestor"):
            if (pred, p, p) in all_facts:
                clauses.append(frozenset([(False, (pred, p, p))]))

    for f in all_facts:
        if f[0] == "father":
            x = f[1]
            clauses.append(frozenset([(False, f), (False, ("female", x))]))
        elif f[0] == "mother":
            x = f[1]
            clauses.append(frozenset([(False, f), (False, ("male", x))]))

    ancestors = [(f[1], f[2]) for f in all_facts if f[0] == "ancestor" and f[1] != f[2]]
    anc_set = set(ancestors)
    for a, b in ancestors:
        if (b, a) in anc_set and a < b:
            clauses.append(frozenset([(False, ("ancestor", a, b)), (False, ("ancestor", b, a))]))

    for f in all_facts:
        if f[0] == "married":
            x, y = f[1], f[2]
            if ("parent", x, y) in all_facts:
                clauses.append(frozenset([(False, f), (False, ("parent", x, y))]))

    unique = []
    seen = set()
    for c in clauses:
        if c not in seen:
            seen.add(c)
            unique.append(c)
    return unique

def resolve_pair(ci, cj):

    resolvents = []
    for li in ci:
        neg_li = _negate(li)
        if neg_li in cj:
            new_clause = (ci - {li}) | (cj - {neg_li})

            is_tautology = any(_negate(lit) in new_clause for lit in new_clause)
            if not is_tautology:
                resolvents.append(new_clause)
    return resolvents

def detect_contradictions(base_facts, inferred_facts=None, max_steps=1500):

    clauses = build_cnf_clauses(base_facts, inferred_facts)
    clause_set = set(clauses)
    trace = []
    contradictions = []

    units = [c for c in clauses if len(c) == 1]
    constraints = [c for c in clauses if len(c) >= 1 and any(not lit[0] for lit in c)]

    steps = 0
    for c in constraints:
        current = c
        applied = []
        for u in units:
            if steps >= max_steps:
                break
            res_list = resolve_pair(current, u)
            if res_list:
                steps += 1
                next_c = res_list[0]
                applied.append(
                    f"Resolve [{_format_clause(current)}] with [{_format_clause(u)}]  =>  {_format_clause(next_c)}"
                )
                current = next_c
                if not current:
                    reason = f"Contradiction from constraint: {_format_clause(c)}"
                    if reason not in contradictions:
                        contradictions.append(reason)
                        trace.extend(applied)
                    break

    _ = len(clause_set)
    return {
        "consistent": len(contradictions) == 0,
        "contradictions": contradictions,
        "trace": trace,
        "checked_clauses": len(clauses),
    }
