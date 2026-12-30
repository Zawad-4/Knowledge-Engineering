"""
Lab 3: Knowledge-Based Course Recommendation System
---------------------------------------------------
A rule-based and constraint-based expert system that recommends courses
based on a student's completed courses, interests, skill level, career goal,
and maximum credit load—complete with an explanation facility.

Run normally for an automated demo:
    python lab3_course_recommendation.py

Run with --interactive to enter your own student profile:
    python lab3_course_recommendation.py --interactive
"""

import sys
from dataclasses import dataclass, field
from typing import List, Set, Tuple


@dataclass(frozen=True)
class Course:
    code: str
    title: str
    domain: str
    level: str  # "beginner", "intermediate", "advanced"
    credits: int
    prerequisites: Tuple[str, ...] = ()
    career_paths: Tuple[str, ...] = ()


@dataclass
class StudentProfile:
    name: str
    completed_courses: Set[str] = field(default_factory=set)
    interests: Set[str] = field(default_factory=set)
    skill_level: str = "beginner"
    career_goal: str = ""
    max_credits: int = 12


LEVEL_ORDER = {"beginner": 1, "intermediate": 2, "advanced": 3}

# Knowledge Base: Course Catalog
COURSE_CATALOG: List[Course] = [
    Course("CS101", "Programming Fundamentals (Python)", "programming", "beginner", 3, (), ("Software Engineer", "Data Scientist")),
    Course("CS102", "Data Structures & Algorithms", "programming", "intermediate", 4, ("CS101",), ("Software Engineer", "AI Engineer")),
    Course("DS101", "Introduction to Data Science", "data science", "beginner", 3, ("CS101",), ("Data Scientist", "Data Analyst")),
    Course("AI201", "Knowledge Engineering & Expert Systems", "ai", "intermediate", 3, ("CS101",), ("AI Engineer", "Knowledge Engineer")),
    Course("ML201", "Machine Learning", "ai", "intermediate", 4, ("CS101", "DS101"), ("ML Engineer", "Data Scientist", "AI Engineer")),
    Course("DL301", "Deep Learning & Neural Networks", "ai", "advanced", 4, ("ML201",), ("ML Engineer", "AI Engineer")),
    Course("DB201", "Database Management Systems", "data science", "intermediate", 3, ("CS101",), ("Data Analyst", "Software Engineer")),
    Course("WEB101", "Web Development Foundations", "web", "beginner", 3, (), ("Web Developer", "Software Engineer")),
    Course("SEC201", "Cybersecurity Essentials", "security", "intermediate", 3, ("CS101",), ("Security Analyst",)),
]


def recommend_courses(
    student: StudentProfile,
    catalog: List[Course] = COURSE_CATALOG,
) -> Tuple[List[Tuple[Course, int, List[str]]], List[Tuple[Course, str]]]:
    """
    Inference engine that filters and ranks courses with explanations.
    Returns: (recommended_list, skipped_with_reason_list)
    """
    scored: List[Tuple[Course, int, List[str]]] = []
    skipped: List[Tuple[Course, str]] = []
    student_lvl = LEVEL_ORDER.get(student.skill_level.lower(), 1)

    for course in catalog:
        # Rule 1: Do not recommend already completed courses
        if course.code in student.completed_courses:
            skipped.append((course, "Already completed"))
            continue

        # Rule 2: All prerequisites must be satisfied
        missing = [p for p in course.prerequisites if p not in student.completed_courses]
        if missing:
            skipped.append((course, f"Missing prerequisites: {', '.join(missing)}"))
            continue

        # Rule 3: Score by interest, career goal, and level match
        score = 0
        reasons: List[str] = []

        if course.domain.lower() in {i.lower() for i in student.interests}:
            score += 3
            reasons.append(f"matches interest '{course.domain}'")

        if student.career_goal and any(
            student.career_goal.lower() == cp.lower() for cp in course.career_paths
        ):
            score += 3
            reasons.append(f"aligns with career goal '{student.career_goal}'")

        course_lvl = LEVEL_ORDER.get(course.level.lower(), 1)
        if course_lvl == student_lvl:
            score += 2
            reasons.append(f"matches your '{course.level}' skill level")
        elif course_lvl == student_lvl + 1:
            score += 1
            reasons.append(f"good step up to '{course.level}' level")

        if score > 0:
            scored.append((course, score, reasons))
        else:
            skipped.append((course, "Low relevance to current profile"))

    # Rank highest score first, then fewer credits
    scored.sort(key=lambda item: (-item[1], item[0].credits, item[0].code))

    # Rule 4: Enforce maximum credit-load constraint
    recommended: List[Tuple[Course, int, List[str]]] = []
    total_credits = 0
    for course, score, reasons in scored:
        if total_credits + course.credits <= student.max_credits:
            recommended.append((course, score, reasons))
            total_credits += course.credits
        else:
            skipped.append((course, f"Exceeds max credit limit ({student.max_credits})"))

    return recommended, skipped


def print_recommendations(student: StudentProfile) -> None:
    print(f"\nStudent: {student.name}")
    print(f"  Completed: {sorted(student.completed_courses) or 'None'}")
    print(f"  Interests: {sorted(student.interests)}")
    print(f"  Level: {student.skill_level} | Goal: {student.career_goal} | Max Credits: {student.max_credits}")

    recommended, _ = recommend_courses(student)
    total_credits = sum(c.credits for c, _, _ in recommended)
    print(f"\n  Recommended Courses ({len(recommended)}, {total_credits} credits):")
    if not recommended:
        print("    No matching courses found.")
    for course, score, reasons in recommended:
        print(f"    - [{course.code}] {course.title} ({course.credits} cr, score={score})")
        print(f"        Why: {'; '.join(reasons)}")


def interactive_mode() -> None:
    print("\n--- Interactive Course Recommendation ---")
    name = input("Student name: ").strip() or "Student"
    completed = {c.strip().upper() for c in input("Completed course codes (comma-separated, e.g. CS101): ").split(",") if c.strip()}
    interests = {i.strip().lower() for i in input("Interests (e.g. ai, data science, programming, web, security): ").split(",") if i.strip()}
    level = input("Skill level (beginner/intermediate/advanced): ").strip().lower() or "beginner"
    goal = input("Career goal (e.g. AI Engineer, Data Scientist, Software Engineer): ").strip()
    try:
        max_credits = int(input("Max credits (default 12): ").strip() or "12")
    except ValueError:
        max_credits = 12

    student = StudentProfile(
        name=name,
        completed_courses=completed,
        interests=interests,
        skill_level=level,
        career_goal=goal,
        max_credits=max_credits,
    )
    print_recommendations(student)


def demo() -> None:
    print("=" * 60)
    print("LAB 3: KNOWLEDGE-BASED COURSE RECOMMENDATION SYSTEM")
    print("=" * 60)

    profiles = [
        StudentProfile(
            name="Aarav",
            completed_courses={"CS101", "DS101"},
            interests={"ai", "data science"},
            skill_level="intermediate",
            career_goal="AI Engineer",
            max_credits=10,
        ),
        StudentProfile(
            name="Diya",
            completed_courses=set(),
            interests={"programming", "web"},
            skill_level="beginner",
            career_goal="Software Engineer",
            max_credits=9,
        ),
    ]

    for profile in profiles:
        print_recommendations(profile)


if __name__ == "__main__":
    if "--interactive" in sys.argv:
        interactive_mode()
    else:
        demo()
