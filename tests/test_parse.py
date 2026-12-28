import pytest

from coops.collect import collect
from coops.parse import (clean_body, company_type, find_location, find_pay, find_term, find_work_mode,
                         parse_folder, split_postings, tidy_company)

TWO_POSTINGS = """Company: Acme Canada
Combined postings: two roles, one resume covers both.

==== Posting 1 ====
Data Intern
Link: https://example.com/1
Id: acme-data
Toronto (hybrid). Build reports for the finance team with SQL and Excel every week.

==== Posting 2 (closed) ====
Title: Web Intern
Link: https://example.com/2
Id: acme-web
Status on Dec 13, 2026: Not currently accepting applications.
Montreal. Build web pages with the product team using JavaScript and React.
"""


def test_split_postings_reads_each_posting():
    first, second = split_postings(TWO_POSTINGS)
    assert first[0]["title"] == "Data Intern"
    assert first[0]["company"] == "Acme Canada"
    assert first[0]["id"] == "acme-data"
    assert second[0]["title"] == "Web Intern"
    assert second[1].startswith("Montreal.")


def test_parse_folder_drops_duplicates_and_empty_postings(tmp_path):
    for folder in ("Software", "Data"):
        path = tmp_path / "jobs" / folder / "Acme_auto" / "job_description.txt"
        path.parent.mkdir(parents=True)
        path.write_text(TWO_POSTINGS + "\n==== Posting 3 ====\nEmpty\nLink: x\nId: acme-empty\n")
    collect([tmp_path / "jobs"], tmp_path / "raw")
    postings, dropped = parse_folder(tmp_path / "raw")
    assert {p["posting_id"] for p in postings} == {"acme-data", "acme-web"}
    assert dropped == {"no description": 2, "duplicate": 2, "outside Canada": 0}
    assert postings[0]["company"] == "Acme"
    assert postings[0]["work_mode"] == "Hybrid"


def test_boilerplate_is_removed():
    body = "About Us\nWe love Java.\nRequirements\n- Python\nBenefits\n- Free Excel training"
    text = " ".join(s for _, s in clean_body(body))
    assert "Python" in text
    assert "Java" not in text and "Excel" not in text


def test_sections_from_headings_and_inline_labels():
    assert ("must", "Python") in clean_body("Requirements\n- Python\nNice to have\n- Rust")
    assert ("nice", "Rust") in clean_body("Requirements\n- Python\nNice to have\n- Rust")
    assert clean_body("Fix bugs. Asks: SQL. Nice: Tableau.") == [
        ("other", "Fix bugs."), ("must", "Asks: SQL."), ("nice", "Nice: Tableau.")]


def test_only_the_optional_part_of_a_list_is_nice():
    parts = clean_body("Asks: Python, SQL, Rust a plus.")
    assert ("nice", ", Rust a plus") in parts
    assert ("must", "Asks: Python, SQL.") in parts


@pytest.mark.parametrize("text, expected", [
    ("Toronto, ON", ("Toronto", "ON")),
    ("Montréal", ("Montreal", "QC")),
    ("Toronto or Calgary", ("Multiple cities", "Multiple")),
    ("somewhere", ("Not stated", "Not stated")),
])
def test_location(text, expected):
    assert find_location(text) == expected


def test_work_mode():
    assert find_work_mode("Hybrid, 3 days") == "Hybrid"
    assert find_work_mode("on-site") == "On-site"
    assert find_work_mode("Remote (Canada)") == "Remote"
    assert find_work_mode("remote sensing data") == "Not stated"


@pytest.mark.parametrize("text, months", [
    ("8 Months", 8), ("4-8 months", 4), ("May 3 to August 13, 2027", 4),
    ("May to December 2027", 8), ("16-week program", 4),
    ("under 12 months of work experience", None), ("no dates here", None),
])
def test_term(text, months):
    assert find_term(text) == months


@pytest.mark.parametrize("text, pay", [
    ("$27.00 - $29.00 / hr", (27, 29, "hour")),
    ("CA$57,886 to 89,294 a year", (57886, 89294, "year")),
    ("raised $100 million", (None, None, None)),
])
def test_pay(text, pay):
    assert find_pay(text) == pay


def test_company_names_and_types():
    assert tidy_company("RBC Wealth Management (Royal Bank of Canada)", {"RBC": ["RBC"]}) == "RBC"
    assert tidy_company("Deloitte Canada", {}) == "Deloitte"
    assert tidy_company("National Bank of Canada", {}) == "National Bank of Canada"
    assert company_type("RBC", {"Banks": ["RBC"]}) == "Banks"
    assert company_type("Acme", {"Banks": ["RBC"]}) == "Everyone else"
