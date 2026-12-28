import pandas as pd
import pytest

from coops.analyze import analyze, find_gaps, load_my_skills
from validate import score

POSTINGS = pd.DataFrame([
    ("a", "RBC", "Banks", "Data", "Toronto", "ON", "Hybrid"),
    ("b", "RBC", "Banks", "Data", "Toronto", "ON", "Remote"),
    ("c", "Lyft", "Tech companies", "Software", "Montreal", "QC", "Hybrid"),
    ("d", "Acme", "Everyone else", "Software", "Montreal", "QC", "Not stated"),
], columns=["posting_id", "company", "company_type", "role_group", "city", "province", "work_mode"])
MENTIONS = pd.DataFrame([
    ("a", "SQL", "data", "must"), ("b", "SQL", "data", "nice"), ("c", "SQL", "data", "other"),
    ("a", "Python", "languages", "must"),
], columns=["posting_id", "skill", "category", "section"])


@pytest.fixture
def results(tmp_path):
    return analyze(POSTINGS, MENTIONS, tmp_path / "results")


def test_top_skills_share_by_posting_and_company(results):
    top = results["top_skills"].set_index(["role_group", "skill"])
    assert top.loc[("All roles", "SQL"), "pct"] == 75.0
    assert top.loc[("All roles", "SQL"), "company_pct"] == pytest.approx(66.7)
    assert top.loc[("Data", "Python"), "pct"] == 50.0


def test_bank_ratio(results):
    sql = results["company_types"].set_index("skill").loc["SQL"]
    assert sql["banks_pct"] == 100.0
    assert sql["bank_ratio"] == 2.0


def test_must_vs_nice_ignores_unlabelled_mentions(results):
    sql = results["must_vs_nice"].set_index("skill").loc["SQL"]
    assert (sql["must_have"], sql["nice_to_have"]) == (1, 1)


def test_gaps_leave_out_my_skills(results):
    gaps = find_gaps(results["dashboard_skills"], results["dashboard_postings"], ["Python"])
    assert set(gaps["skill"]) == {"SQL"}
    assert gaps.set_index("role_group").loc["Software", "pct"] == 50.0


def test_unknown_skill_name_is_reported(tmp_path):
    path = tmp_path / "mine.yaml"
    path.write_text("- Pyton\n")
    with pytest.raises(ValueError, match="Pyton"):
        load_my_skills(path, {"Python"})


def test_score():
    labels = pd.DataFrame({"posting_id": ["a", "d"], "skills": ["sql; Java", "none"]})
    precision, recall, missed, wrong = score(labels, MENTIONS, ["SQL", "Python", "Java"])
    assert (precision, recall, missed, wrong) == (0.5, 0.5, ["Java"], ["Python"])
