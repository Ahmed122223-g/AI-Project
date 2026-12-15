import os
import re

FACT_PATTERN = re.compile(r"^([a-z_][a-z0-9_]*)\(\s*([a-z0-9_]+)(?:\s*,\s*([a-z0-9_]+))?\s*\)\.?$")

VALID_UNARY = {"male", "female"}
VALID_BINARY = {"father", "mother", "spouse"}

def parse_fact_line(line):

    cleaned = line.split("#", 1)[0].strip().lower()
    if not cleaned:
        return None
    match = FACT_PATTERN.match(cleaned)
    if not match:
        raise ValueError(f"Invalid fact syntax: {line!r}")
    pred, arg1, arg2 = match.groups()
    if arg2 is None:
        return (pred, arg1)
    return (pred, arg1, arg2)

def format_fact(fact):

    if len(fact) == 2:
        return f"{fact[0]}({fact[1]})"
    return f"{fact[0]}({fact[1]}, {fact[2]})"

class FamilyKB:

    def __init__(self, facts=None):
        self.facts = set()
        if facts:
            for f in facts:
                self.add_fact(f)

    def add_fact(self, fact):

        norm = tuple(str(x).strip().lower() for x in fact)
        if len(norm) == 2 and norm[0] not in VALID_UNARY:
            raise ValueError(f"Unsupported unary predicate: {norm[0]}")
        if len(norm) == 3 and norm[0] not in VALID_BINARY:
            raise ValueError(f"Unsupported binary predicate: {norm[0]}")
        if len(norm) not in (2, 3):
            raise ValueError(f"Invalid fact arity: {fact}")
        if norm in self.facts:
            return False
        self.facts.add(norm)
        return True

    def remove_fact(self, fact):

        norm = tuple(str(x).strip().lower() for x in fact)
        if norm in self.facts:
            self.facts.remove(norm)
            return True
        return False

    def load_from_file(self, file_path):

        if not os.path.isfile(file_path):
            raise FileNotFoundError(f"Facts file not found: {file_path}")
        count = 0
        with open(file_path, "r", encoding="utf-8") as f:
            for line_no, raw in enumerate(f, start=1):
                parsed = parse_fact_line(raw)
                if parsed is not None:
                    try:
                        if self.add_fact(parsed):
                            count += 1
                    except ValueError as exc:
                        raise ValueError(f"Line {line_no}: {exc}") from exc
        return count

    def save_to_file(self, file_path):

        with open(file_path, "w", encoding="utf-8") as f:
            f.write("# Saved Family Facts\n")
            for fact in sorted(self.facts):
                f.write(format_fact(fact) + "\n")

    def get_people(self):

        people = set()
        for fact in self.facts:
            people.update(fact[1:])
        return sorted(people)

    def sorted_facts(self):

        return sorted(self.facts)

def generate_synthetic_family(num_families=5):

    kb = FamilyKB()
    for i in range(num_families):
        gp = f"gp_{i}"
        gm = f"gm_{i}"
        p1 = f"p1_{i}"
        p2 = f"p2_{i}"
        s1 = f"s1_{i}"
        s2 = f"s2_{i}"
        c1 = f"c1_{i}"
        c2 = f"c2_{i}"
        for m in (gp, p1, p2, c1):
            kb.add_fact(("male", m))
        for fm in (gm, s1, s2, c2):
            kb.add_fact(("female", fm))
        kb.add_fact(("spouse", gp, gm))
        kb.add_fact(("father", gp, p1))
        kb.add_fact(("mother", gm, p1))
        kb.add_fact(("father", gp, p2))
        kb.add_fact(("mother", gm, p2))
        kb.add_fact(("spouse", p1, s1))
        kb.add_fact(("spouse", p2, s2))
        kb.add_fact(("father", p1, c1))
        kb.add_fact(("mother", s1, c1))
        kb.add_fact(("father", p2, c2))
        kb.add_fact(("mother", s2, c2))
    return kb
