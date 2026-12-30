"""
Lab 2: Knowledge Acquisition Through Python
-------------------------------------------
Demonstrates acquiring structured knowledge (facts and IF-THEN rules),
validating entries against duplicates, and persisting the knowledge base
to a JSON file (`knowledge_base.json`).

Run normally for an automated demo:
    python lab2_knowledge_acquisition.py

Run with --interactive to manually enter knowledge from the terminal:
    python lab2_knowledge_acquisition.py --interactive
"""

import json
import sys
from pathlib import Path
from typing import Dict, List


KB_FILE = Path(__file__).parent / "knowledge_base.json"


def create_empty_kb() -> Dict:
    return {"facts": [], "rules": []}


def load_kb(path: Path = KB_FILE) -> Dict:
    if path.exists():
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)
    return create_empty_kb()


def save_kb(kb: Dict, path: Path = KB_FILE) -> None:
    with path.open("w", encoding="utf-8") as f:
        json.dump(kb, f, indent=2)


def add_fact(kb: Dict, subject: str, predicate: str, obj: str) -> bool:
    """Validate and add a fact triple if it is not already present."""
    subject, predicate, obj = subject.strip(), predicate.strip(), obj.strip()
    if not (subject and predicate and obj):
        raise ValueError("Subject, predicate, and object must be non-empty.")

    entry = {"subject": subject, "predicate": predicate, "object": obj}
    if entry in kb["facts"]:
        return False
    kb["facts"].append(entry)
    return True


def add_rule(kb: Dict, name: str, conditions: List[str], conclusion: str) -> bool:
    """Validate and add an IF-THEN production rule."""
    name = name.strip()
    conclusion = conclusion.strip()
    cleaned_conditions = [c.strip() for c in conditions if c.strip()]
    if not (name and cleaned_conditions and conclusion):
        raise ValueError("Rule name, conditions, and conclusion must be non-empty.")

    if any(r["name"].lower() == name.lower() for r in kb["rules"]):
        return False

    kb["rules"].append({
        "name": name,
        "if": cleaned_conditions,
        "then": conclusion,
    })
    return True


def display_kb(kb: Dict) -> None:
    print(f"\n  Facts ({len(kb['facts'])}):")
    for idx, fact in enumerate(kb["facts"], start=1):
        print(f"    {idx}. {fact['subject']} --[{fact['predicate']}]--> {fact['object']}")

    print(f"\n  Rules ({len(kb['rules'])}):")
    for idx, rule in enumerate(kb["rules"], start=1):
        conds = " AND ".join(rule["if"])
        print(f"    {idx}. [{rule['name']}] IF {conds} THEN {rule['then']}")


def interactive_mode(kb: Dict) -> None:
    print("\n--- Interactive Knowledge Acquisition Mode ---")
    while True:
        print("\nOptions: [1] Add Fact  [2] Add Rule  [3] View KB  [4] Save & Exit")
        choice = input("Select option: ").strip()
        if choice == "1":
            s = input("  Subject: ")
            p = input("  Predicate: ")
            o = input("  Object: ")
            try:
                added = add_fact(kb, s, p, o)
                print("  Fact added." if added else "  Duplicate fact ignored.")
            except ValueError as err:
                print(f"  Invalid input: {err}")
        elif choice == "2":
            name = input("  Rule name: ")
            conds = input("  Conditions (comma-separated): ").split(",")
            conclusion = input("  Conclusion: ")
            try:
                added = add_rule(kb, name, conds, conclusion)
                print("  Rule added." if added else "  Rule with that name already exists.")
            except ValueError as err:
                print(f"  Invalid input: {err}")
        elif choice == "3":
            display_kb(kb)
        elif choice == "4":
            save_kb(kb)
            print(f"  Saved knowledge base to {KB_FILE}")
            break
        else:
            print("  Invalid choice. Please enter 1, 2, 3, or 4.")


def demo() -> None:
    print("=" * 60)
    print("LAB 2: KNOWLEDGE ACQUISITION THROUGH PYTHON")
    print("=" * 60)

    kb = load_kb()

    # Acquire structured domain facts
    sample_facts = [
        ("Knowledge Engineering", "uses", "Knowledge Representation"),
        ("Knowledge Engineering", "uses", "Knowledge Acquisition"),
        ("Expert System", "consists_of", "Knowledge Base"),
        ("Expert System", "consists_of", "Inference Engine"),
        ("Python", "supports", "Rule-Based Systems"),
    ]
    new_fact_count = sum(add_fact(kb, s, p, o) for s, p, o in sample_facts)

    # Acquire IF-THEN production rules
    sample_rules = [
        ("R1_SystemDiagnosis", ["has_knowledge_base", "has_inference_engine"], "is_expert_system"),
        ("R2_CourseReady", ["completed_prerequisites", "matches_interest"], "recommend_course"),
    ]
    new_rule_count = sum(add_rule(kb, n, c, t) for n, c, t in sample_rules)

    save_kb(kb)

    print(f"\n  Acquired {new_fact_count} new fact(s) and {new_rule_count} new rule(s).")
    print(f"  Knowledge base persisted to: {KB_FILE}")
    display_kb(kb)


if __name__ == "__main__":
    if "--interactive" in sys.argv:
        current_kb = load_kb()
        interactive_mode(current_kb)
    else:
        demo()
