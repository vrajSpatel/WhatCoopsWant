from pathlib import Path

import pytest

from coops.extract import extract_skills, load_skills

SKILLS = load_skills(Path(__file__).parent.parent / "skills.yaml")


def found(text):
    return {row[0] for row in extract_skills([("other", text)], SKILLS)}


@pytest.mark.parametrize("text, skill", [
    ("JS and HTML", "JavaScript"),
    ("Postgres database", "PostgreSQL"),
    ("Python, Go, or Rust", "Go"),
    ("GoLang services", "Go"),
    ("SQL/Python/R", "R"),
    ("Python or R, Excel", "R"),
    ("C or C++", "C"),
    ("strong C++ skills", "C++"),
    ("C#/.NET", ".NET"),
    ("ReactJS", "React"),
    ("REST APIs", "APIs"),
    ("Clean, transform and validate data", "Data cleaning"),
])
def test_finds(text, skill):
    assert skill in found(text)


@pytest.mark.parametrize("text, skill", [
    ("Go to our website and apply", "Go"),
    ("We go above and beyond", "Go"),
    ("Our R&D team", "R"),
    ("Node.js", "JavaScript"),
    ("JavaScript", "Java"),
    ("You will excel in this role", "Excel"),
    ("React to incidents quickly".lower(), "React"),
    ("React Native apps", "React"),
    ("Spring 2027 term", "Spring"),
    ("C++ and C#", "C"),
    ("digital tools", "Git"),
])
def test_does_not_find(text, skill):
    assert skill not in found(text)


def test_counts_once_and_keeps_strongest_section():
    rows = extract_skills([("other", "We use SQL."), ("nice", "SQL a plus"), ("must", "SQL needed")], SKILLS)
    assert [r for r in rows if r[0] == "SQL"] == [("SQL", "languages", "must", "SQL needed")]
