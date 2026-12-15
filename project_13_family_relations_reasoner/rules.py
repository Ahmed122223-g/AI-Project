import time
from facts_kb import format_fact

HORN_RULES = [

    {
        "name": "spouse_sym",
        "head": ("married", "?x", "?y"),
        "body": [("spouse", "?x", "?y")],
        "distinct": [("?x", "?y")],
    },
    {
        "name": "spouse_sym_rev",
        "head": ("married", "?y", "?x"),
        "body": [("spouse", "?x", "?y")],
        "distinct": [("?x", "?y")],
    },

    {
        "name": "parent_from_father",
        "head": ("parent", "?x", "?y"),
        "body": [("father", "?x", "?y")],
        "distinct": [],
    },
    {
        "name": "parent_from_mother",
        "head": ("parent", "?x", "?y"),
        "body": [("mother", "?x", "?y")],
        "distinct": [],
    },

    {
        "name": "sibling_rule",
        "head": ("sibling", "?x", "?y"),
        "body": [("parent", "?p", "?x"), ("parent", "?p", "?y")],
        "distinct": [("?x", "?y")],
    },
    {
        "name": "brother_rule",
        "head": ("brother", "?x", "?y"),
        "body": [("sibling", "?x", "?y"), ("male", "?x")],
        "distinct": [("?x", "?y")],
    },
    {
        "name": "sister_rule",
        "head": ("sister", "?x", "?y"),
        "body": [("sibling", "?x", "?y"), ("female", "?x")],
        "distinct": [("?x", "?y")],
    },

    {
        "name": "grandfather_rule",
        "head": ("grandfather", "?x", "?z"),
        "body": [("father", "?x", "?y"), ("parent", "?y", "?z")],
        "distinct": [("?x", "?z")],
    },
    {
        "name": "grandmother_rule",
        "head": ("grandmother", "?x", "?z"),
        "body": [("mother", "?x", "?y"), ("parent", "?y", "?z")],
        "distinct": [("?x", "?z")],
    },

    {
        "name": "great_grandfather_rule",
        "head": ("great_grandfather", "?x", "?w"),
        "body": [("father", "?x", "?y"), ("parent", "?y", "?z"), ("parent", "?z", "?w")],
        "distinct": [("?x", "?w")],
    },

    {
        "name": "paternal_uncle_rule",
        "head": ("paternal_uncle", "?x", "?z"),
        "body": [("brother", "?x", "?f"), ("father", "?f", "?z")],
        "distinct": [("?x", "?z")],
    },
    {
        "name": "maternal_uncle_rule",
        "head": ("maternal_uncle", "?x", "?z"),
        "body": [("brother", "?x", "?m"), ("mother", "?m", "?z")],
        "distinct": [("?x", "?z")],
    },
    {
        "name": "paternal_aunt_rule",
        "head": ("paternal_aunt", "?x", "?z"),
        "body": [("sister", "?x", "?f"), ("father", "?f", "?z")],
        "distinct": [("?x", "?z")],
    },
    {
        "name": "maternal_aunt_rule",
        "head": ("maternal_aunt", "?x", "?z"),
        "body": [("sister", "?x", "?m"), ("mother", "?m", "?z")],
        "distinct": [("?x", "?z")],
    },

    {
        "name": "cousin_rule",
        "head": ("cousin", "?x", "?y"),
        "body": [("parent", "?p1", "?x"), ("parent", "?p2", "?y"), ("sibling", "?p1", "?p2")],
        "distinct": [("?x", "?y"), ("?p1", "?p2")],
    },

    {
        "name": "father_in_law_rule",
        "head": ("father_in_law", "?x", "?z"),
        "body": [("father", "?x", "?y"), ("married", "?y", "?z")],
        "distinct": [("?x", "?z")],
    },
    {
        "name": "mother_in_law_rule",
        "head": ("mother_in_law", "?x", "?z"),
        "body": [("mother", "?x", "?y"), ("married", "?y", "?z")],
        "distinct": [("?x", "?z")],
    },
    {
        "name": "brother_in_law_via_spouse",
        "head": ("brother_in_law", "?x", "?z"),
        "body": [("brother", "?x", "?y"), ("married", "?y", "?z")],
        "distinct": [("?x", "?z")],
    },
    {
        "name": "brother_in_law_via_sibling",
        "head": ("brother_in_law", "?x", "?z"),
        "body": [("married", "?x", "?y"), ("sibling", "?y", "?z"), ("male", "?x")],
        "distinct": [("?x", "?z")],
    },
    {
        "name": "sister_in_law_via_spouse",
        "head": ("sister_in_law", "?x", "?z"),
        "body": [("sister", "?x", "?y"), ("married", "?y", "?z")],
        "distinct": [("?x", "?z")],
    },
    {
        "name": "sister_in_law_via_sibling",
        "head": ("sister_in_law", "?x", "?z"),
        "body": [("married", "?x", "?y"), ("sibling", "?y", "?z"), ("female", "?x")],
        "distinct": [("?x", "?z")],
    },

    {
        "name": "in_law_from_fil",
        "head": ("in_law", "?x", "?y"),
        "body": [("father_in_law", "?x", "?y")],
        "distinct": [("?x", "?y")],
    },
    {
        "name": "in_law_from_mil",
        "head": ("in_law", "?x", "?y"),
        "body": [("mother_in_law", "?x", "?y")],
        "distinct": [("?x", "?y")],
    },
    {
        "name": "in_law_from_bil",
        "head": ("in_law", "?x", "?y"),
        "body": [("brother_in_law", "?x", "?y")],
        "distinct": [("?x", "?y")],
    },
    {
        "name": "in_law_from_sil",
        "head": ("in_law", "?x", "?y"),
        "body": [("sister_in_law", "?x", "?y")],
        "distinct": [("?x", "?y")],
    },

    {
        "name": "ancestor_base",
        "head": ("ancestor", "?x", "?y"),
        "body": [("parent", "?x", "?y")],
        "distinct": [("?x", "?y")],
    },
    {
        "name": "ancestor_step",
        "head": ("ancestor", "?x", "?z"),
        "body": [("parent", "?x", "?y"), ("ancestor", "?y", "?z")],
        "distinct": [("?x", "?z")],
    },
]

QUERYABLE_RELATIONS = [
    "parent", "grandfather", "grandmother", "great_grandfather",
    "sibling", "brother", "sister",
    "paternal_uncle", "maternal_uncle", "paternal_aunt", "maternal_aunt",
    "cousin", "father_in_law", "mother_in_law", "brother_in_law",
    "sister_in_law", "in_law", "ancestor", "married",
]

def _is_var(token):
    return isinstance(token, str) and token.startswith("?")

def _substitute(atom, subst):
    return tuple(subst.get(tok, tok) for tok in atom)

def _match_atom(pattern, fact, subst):

    if len(pattern) != len(fact) or pattern[0] != fact[0]:
        return None
    new_subst = dict(subst)
    for p_tok, f_tok in zip(pattern[1:], fact[1:]):
        if _is_var(p_tok):
            if p_tok in new_subst:
                if new_subst[p_tok] != f_tok:
                    return None
            else:
                new_subst[p_tok] = f_tok
        elif p_tok != f_tok:
            return None
    return new_subst

def _match_body(body, facts_by_pred, subst, distinct_pairs):

    if not body:
        for v1, v2 in distinct_pairs:
            a = subst.get(v1, v1)
            b = subst.get(v2, v2)
            if a == b:
                return
        yield subst
        return

    first, rest = body[0], body[1:]
    candidates = facts_by_pred.get(first[0], ())
    for fact in candidates:
        next_subst = _match_atom(first, fact, subst)
        if next_subst is not None:
            yield from _match_body(rest, facts_by_pred, next_subst, distinct_pairs)

def forward_chaining(base_facts, rules=None):

    t0 = time.perf_counter()
    active_rules = rules if rules is not None else HORN_RULES

    known = set(base_facts)
    proofs = {f: ("BASE_FACT", []) for f in base_facts}
    facts_by_pred = {}
    for f in known:
        facts_by_pred.setdefault(f[0], []).append(f)

    iterations = 0
    changed = True
    while changed:
        changed = False
        iterations += 1
        newly_added = []
        for rule in active_rules:
            for subst in _match_body(rule["body"], facts_by_pred, {}, rule["distinct"]):
                head_fact = _substitute(rule["head"], subst)
                if head_fact not in known:
                    known.add(head_fact)
                    premises = [_substitute(atom, subst) for atom in rule["body"]]
                    proofs[head_fact] = (rule["name"], premises)
                    newly_added.append(head_fact)
                    changed = True
        for f in newly_added:
            facts_by_pred.setdefault(f[0], []).append(f)

    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    return {
        "facts": known,
        "inferred_count": len(known) - len(base_facts),
        "proofs": proofs,
        "iterations": iterations,
        "time_ms": elapsed_ms,
    }

def explain_proof_chain(fact, proofs, indent=0, seen=None):

    if seen is None:
        seen = set()
    prefix = "  " * indent
    if fact not in proofs:
        return [f"{prefix}? {format_fact(fact)} (not proven)"]
    rule_name, premises = proofs[fact]
    if rule_name == "BASE_FACT":
        return [f"{prefix}• {format_fact(fact)}  [BASE FACT]"]
    if fact in seen:
        return [f"{prefix}↺ {format_fact(fact)}  [{rule_name}]"]
    seen = seen | {fact}
    lines = [f"{prefix}✓ {format_fact(fact)}  ← rule: {rule_name}"]
    for p in premises:
        lines.extend(explain_proof_chain(p, proofs, indent + 1, seen))
    return lines

def backward_chaining(base_facts, goal, rules=None, max_depth=8):

    t0 = time.perf_counter()
    active_rules = rules if rules is not None else HORN_RULES

    facts_set = set(base_facts)
    facts_by_pred = {}
    for f in facts_set:
        facts_by_pred.setdefault(f[0], []).append(f)

    rules_by_head = {}
    for r in active_rules:
        rules_by_head.setdefault(r["head"][0], []).append(r)

    stats = {"visited": 0}

    def prove(subgoal, depth, active_stack):
        stats["visited"] += 1
        if subgoal in facts_set:
            return (True, [("BASE_FACT", subgoal, [])])
        if depth > max_depth or subgoal in active_stack:
            return (False, [])

        new_stack = active_stack | {subgoal}
        for rule in rules_by_head.get(subgoal[0], []):
            init_subst = _match_atom(rule["head"], subgoal, {})
            if init_subst is None:
                continue
            body_result = prove_body(rule["body"], init_subst, rule["distinct"], depth + 1, new_stack)
            if body_result is not None:
                proof_node = (rule["name"], subgoal, body_result)
                return (True, [proof_node])
        return (False, [])

    def prove_body(body, subst, distinct_pairs, depth, active_stack):
        if not body:
            for v1, v2 in distinct_pairs:
                a = subst.get(v1, v1)
                b = subst.get(v2, v2)
                if a == b:
                    return None
            return []

        first, rest = body[0], body[1:]
        instantiated = _substitute(first, subst)
        has_vars = any(_is_var(tok) for tok in instantiated[1:])

        if not has_vars:
            ok, tree = prove(instantiated, depth, active_stack)
            if not ok:
                return None
            rest_trees = prove_body(rest, subst, distinct_pairs, depth, active_stack)
            if rest_trees is None:
                return None
            return tree + rest_trees

        candidates = list(facts_by_pred.get(first[0], []))
        for fact in candidates:
            next_subst = _match_atom(instantiated, fact, subst)
            if next_subst is None:
                continue
            rest_trees = prove_body(rest, next_subst, distinct_pairs, depth, active_stack)
            if rest_trees is not None:
                return [("BASE_FACT", fact, [])] + rest_trees

        if depth <= max_depth:
            for rule in rules_by_head.get(first[0], []):

                rename = {}
                for tok in list(rule["head"][1:]) + [t for b in rule["body"] for t in b[1:]]:
                    if _is_var(tok) and tok not in rename:
                        rename[tok] = f"{tok}_d{depth}_{stats['visited']}"
                renamed_head = _substitute(rule["head"], rename)
                renamed_body = [_substitute(b, rename) for b in rule["body"]]
                renamed_distinct = [(rename.get(a, a), rename.get(b, b)) for a, b in rule["distinct"]]

                merged = dict(subst)
                ok_unify = True
                for g_tok, h_tok in zip(instantiated[1:], renamed_head[1:]):
                    if _is_var(g_tok) and _is_var(h_tok):
                        merged[g_tok] = h_tok
                    elif _is_var(g_tok):
                        merged[g_tok] = h_tok
                    elif _is_var(h_tok):
                        merged[h_tok] = g_tok
                    elif g_tok != h_tok:
                        ok_unify = False
                        break
                if not ok_unify:
                    continue

                combined_body = renamed_body + rest
                combined_distinct = renamed_distinct + list(distinct_pairs)
                sub_trees = prove_body(combined_body, merged, combined_distinct, depth + 1, active_stack)
                if sub_trees is not None:
                    bound_head = _resolve_subst(renamed_head, merged)
                    return [(rule["name"], bound_head, sub_trees[:len(renamed_body)])] + sub_trees[len(renamed_body):]
        return None

    def _resolve_subst(atom, subst):
        out = [atom[0]]
        for tok in atom[1:]:
            cur = tok
            guard = 0
            while _is_var(cur) and cur in subst and guard < 10:
                cur = subst[cur]
                guard += 1
            out.append(cur)
        return tuple(out)

    def _format_tree(nodes, indent=0):
        lines = []
        prefix = "  " * indent
        for rname, fact, children in nodes:
            if rname == "BASE_FACT":
                lines.append(f"{prefix}• {format_fact(fact)}  [BASE FACT]")
            else:
                lines.append(f"{prefix}✓ {format_fact(fact)}  ← rule: {rname}")
                lines.extend(_format_tree(children, indent + 1))
        return lines

    proven, tree = prove(goal, 0, frozenset())
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    chain = _format_tree(tree) if proven else [f"✗ Could not prove {format_fact(goal)}"]
    return {
        "proven": proven,
        "chain": chain,
        "visited_goals": stats["visited"],
        "time_ms": elapsed_ms,
    }
