"""
Lab 1: Knowledge Representation Using Python
--------------------------------------------
Demonstrates core Knowledge Representation (KR) techniques:
  1. Propositional / Relational Facts (Subject, Predicate, Object triples)
  2. Semantic Network with inheritance (is_a traversal)
  3. Frames (slot-filler representation with default values & inheritance)
  4. Production Rules (IF-THEN) with a Forward-Chaining Inference Engine
"""

from typing import Dict, List, Set, Tuple, Callable


# ---------------------------------------------------------------------------
# 1. Relational Facts (Triples)
# ---------------------------------------------------------------------------
Fact = Tuple[str, str, str]  # (subject, predicate, object)


class SemanticNetwork:
    """Directed labeled graph representing concepts and relationships."""

    def __init__(self) -> None:
        self.edges: Dict[str, List[Tuple[str, str]]] = {}

    def add_relation(self, subject: str, predicate: str, obj: str) -> None:
        self.edges.setdefault(subject, [])
        if (predicate, obj) not in self.edges[subject]:
            self.edges[subject].append((predicate, obj))

    def get_direct_relations(self, subject: str) -> List[Tuple[str, str]]:
        return self.edges.get(subject, [])

    def get_all_relations(self, subject: str, _visited: Set[str] | None = None) -> List[Tuple[str, str, str]]:
        """Retrieve direct and inherited relations via 'is_a' links."""
        if _visited is None:
            _visited = set()
        if subject in _visited:
            return []
        _visited.add(subject)

        results: List[Tuple[str, str, str]] = []
        for predicate, obj in self.edges.get(subject, []):
            results.append((subject, predicate, obj))
            if predicate == "is_a":
                for _, inh_pred, inh_obj in self.get_all_relations(obj, _visited):
                    results.append((subject, f"{inh_pred} (inherited from {obj})", inh_obj))
        return results

    def is_a(self, subject: str, target: str) -> bool:
        """Check whether `subject` is a (direct or indirect) subtype of `target`."""
        visited: Set[str] = set()
        stack = [subject]
        while stack:
            node = stack.pop()
            if node in visited:
                continue
            visited.add(node)
            for predicate, obj in self.edges.get(node, []):
                if predicate == "is_a":
                    if obj == target:
                        return True
                    stack.append(obj)
        return False


# ---------------------------------------------------------------------------
# 2. Frames (Slot-Filler Representation with Inheritance)
# ---------------------------------------------------------------------------
class Frame:
    """Represents a structured knowledge entity with named slots and inheritance."""

    def __init__(self, name: str, parent: "Frame | None" = None, **slots) -> None:
        self.name = name
        self.parent = parent
        self.slots: Dict[str, object] = slots

    def get(self, slot: str, default=None):
        """Look up a slot locally, falling back to parent frames."""
        if slot in self.slots:
            return self.slots[slot]
        if self.parent is not None:
            return self.parent.get(slot, default)
        return default

    def all_slots(self) -> Dict[str, object]:
        merged = self.parent.all_slots() if self.parent else {}
        merged.update(self.slots)
        return merged

    def __repr__(self) -> str:
        return f"Frame(name={self.name!r}, slots={self.all_slots()})"


# ---------------------------------------------------------------------------
# 3. Rule-Based System with Forward Chaining
# ---------------------------------------------------------------------------
class KnowledgeBase:
    """Stores relational facts and applies IF-THEN rules via forward chaining."""

    def __init__(self) -> None:
        self.facts: Set[Fact] = set()
        self.rules: List[Tuple[str, Callable[[Set[Fact]], List[Fact]]]] = []

    def add_fact(self, subject: str, predicate: str, obj: str) -> bool:
        fact = (subject, predicate, obj)
        if fact not in self.facts:
            self.facts.add(fact)
            return True
        return False

    def add_rule(self, name: str, rule_fn: Callable[[Set[Fact]], List[Fact]]) -> None:
        self.rules.append((name, rule_fn))

    def forward_chain(self) -> List[Tuple[str, Fact]]:
        """Repeatedly fire rules until no new facts can be inferred."""
        inferred: List[Tuple[str, Fact]] = []
        changed = True
        while changed:
            changed = False
            for rule_name, rule_fn in self.rules:
                for new_fact in rule_fn(self.facts):
                    if new_fact not in self.facts:
                        self.facts.add(new_fact)
                        inferred.append((rule_name, new_fact))
                        changed = True
        return inferred

    def query(self, subject: str | None = None, predicate: str | None = None, obj: str | None = None) -> List[Fact]:
        return sorted(
            f for f in self.facts
            if (subject is None or f[0] == subject)
            and (predicate is None or f[1] == predicate)
            and (obj is None or f[2] == obj)
        )


def demo() -> None:
    print("=" * 60)
    print("LAB 1: KNOWLEDGE REPRESENTATION USING PYTHON")
    print("=" * 60)

    # --- Semantic Network Demo ---
    print("\n[1] Semantic Network Representation")
    net = SemanticNetwork()
    net.add_relation("Bird", "can", "fly")
    net.add_relation("Bird", "has", "feathers")
    net.add_relation("Penguin", "is_a", "Bird")
    net.add_relation("Penguin", "lives_in", "Antarctica")
    net.add_relation("Sparrow", "is_a", "Bird")

    print("  Is Sparrow a Bird?", net.is_a("Sparrow", "Bird"))
    print("  All relations for Sparrow:")
    for subj, pred, obj in net.get_all_relations("Sparrow"):
        print(f"    - {subj} --[{pred}]--> {obj}")

    # --- Frame Demo ---
    print("\n[2] Frame-Based Representation")
    course_frame = Frame(
        "Course",
        institution="University",
        credits=3,
        grading="Letter Grade",
    )
    ai_course = Frame(
        "AI_101",
        parent=course_frame,
        title="Introduction to AI",
        credits=4,  # overrides default
        instructor="Dr. Rao",
    )
    print(f"  Frame: {ai_course.name}")
    for k, v in ai_course.all_slots().items():
        print(f"    {k}: {v}")

    # --- Forward-Chaining Rule Engine Demo ---
    print("\n[3] Production Rules & Forward Chaining")
    kb = KnowledgeBase()
    kb.add_fact("Alice", "enrolled_in", "Python_101")
    kb.add_fact("Python_101", "prerequisite_for", "ML_201")
    kb.add_fact("Alice", "passed", "Python_101")
    kb.add_fact("ML_201", "prerequisite_for", "DL_301")

    # Rule 1: If student passed X and X is a prerequisite for Y, student is eligible for Y
    def rule_eligibility(facts: Set[Fact]) -> List[Fact]:
        new_facts: List[Fact] = []
        passed = [(s, o) for s, p, o in facts if p == "passed"]
        prereqs = [(s, o) for s, p, o in facts if p == "prerequisite_for"]
        for student, course in passed:
            for pre, target in prereqs:
                if course == pre:
                    new_facts.append((student, "eligible_for", target))
        return new_facts

    # Rule 2: If student is eligible for a course, recommend it
    def rule_recommend(facts: Set[Fact]) -> List[Fact]:
        return [
            (s, "recommended", o)
            for s, p, o in facts
            if p == "eligible_for"
        ]

    kb.add_rule("EligibilityRule", rule_eligibility)
    kb.add_rule("RecommendationRule", rule_recommend)

    derived = kb.forward_chain()
    print("  Newly inferred facts:")
    for rule_name, fact in derived:
        print(f"    [{rule_name}] {fact[0]} --[{fact[1]}]--> {fact[2]}")

    print("\n  Query: What is recommended for Alice?")
    for s, p, o in kb.query(subject="Alice", predicate="recommended"):
        print(f"    - {s} -> {o}")


if __name__ == "__main__":
    demo()
