"""Run the SQL files on the parsed postings and save the aggregated tables."""
from pathlib import Path

import duckdb
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parent.parent
SQL = ROOT / "sql"
TABLES = ["top_skills", "skill_pairs", "company_types", "locations", "must_vs_nice",
          "dashboard_postings", "dashboard_skills", "dashboard_pairs"]


def query(tables, name, params=None):
    """Run sql/<name>.sql against a dict of data frames."""
    con = duckdb.connect()
    for table, frame in tables.items():
        con.register(table, frame)
    return con.execute((SQL / f"{name}.sql").read_text(encoding="utf-8"), params or {}).df()


def group_small_cities(postings, minimum=5):
    sizes = postings["city"].value_counts()
    return postings["city"].where(postings["city"].map(sizes) >= minimum, "Other cities")


def analyze(postings, mentions, out_dir):
    postings = postings.assign(city_group=group_small_cities(postings))
    tables = {"postings": postings, "mentions": mentions}
    out_dir = Path(out_dir)
    out_dir.mkdir(exist_ok=True)
    results = {}
    for name in TABLES:
        results[name] = query(tables, name)
        results[name].to_csv(out_dir / f"{name}.csv", index=False)
    return results


def load_my_skills(path, known):
    mine = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or []
    unknown = [s for s in mine if s not in known]
    if unknown:
        raise ValueError(f"Not in skills.yaml: {', '.join(unknown)}")
    return mine


def find_gaps(skill_counts, posting_counts, mine):
    tables = {"skill_counts": skill_counts, "posting_counts": posting_counts}
    return query(tables, "gaps", {"mine": mine})


def to_frames(postings, skills, extract):
    """Split the parsed postings into a postings table and a skill mentions table."""
    mentions = [
        {"posting_id": p["posting_id"], "skill": skill, "category": category,
         "section": section, "sentence": sentence}
        for p in postings
        for skill, category, section, sentence in extract(p["sentences"], skills)
    ]
    frame = pd.DataFrame(postings).drop(columns="sentences")
    return frame, pd.DataFrame(mentions, columns=["posting_id", "skill", "category", "section", "sentence"])
