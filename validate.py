"""Measure the skill extractor against hand labels.

First run writes data/labels.csv with 20 random postings. Read the text column and type the
skills you see into the skills column, separated by semicolons (or "none"). Then run it again.
"""
from datetime import date
from pathlib import Path

import pandas as pd

from coops.extract import load_skills

ROOT = Path(__file__).resolve().parent
LABELS = ROOT / "data" / "labels.csv"


def score(labels, mentions, known):
    """Return (precision, recall, missed, wrong) over all labelled postings."""
    names = {name.lower(): name for name in known}
    right, missed, wrong = 0, [], []
    for row in labels.itertuples():
        typed = [s.strip() for s in row.skills.split(";") if s.strip()]
        typed = [] if [t.lower() for t in typed] == ["none"] else typed
        unknown = [t for t in typed if t.lower() not in names]
        if unknown:
            raise ValueError(f"{row.posting_id}: not in skills.yaml: {', '.join(unknown)}")
        expected = {names[t.lower()] for t in typed}
        found = set(mentions.loc[mentions["posting_id"] == row.posting_id, "skill"])
        right += len(expected & found)
        missed += sorted(expected - found)
        wrong += sorted(found - expected)
    precision = right / (right + len(wrong)) if right + len(wrong) else 0.0
    recall = right / (right + len(missed)) if right + len(missed) else 0.0
    return precision, recall, missed, wrong


def main():
    if not LABELS.exists():
        postings = pd.read_csv(ROOT / "data" / "postings.csv")
        sample = postings.sample(20, random_state=2027)[["posting_id", "company", "title", "body"]]
        sample.rename(columns={"body": "text"}).assign(skills="").to_csv(LABELS, index=False, encoding="utf-8-sig")
        print(f"Wrote {LABELS}. Fill in the skills column, then run this again.")
        return

    labels = pd.read_csv(LABELS, encoding="utf-8-sig", keep_default_na=False)
    labels = labels[labels["skills"].str.strip() != ""]
    if labels.empty:
        print(f"No labels yet. Fill in the skills column of {LABELS}.")
        return
    mentions = pd.read_csv(ROOT / "data" / "mentions.csv")
    precision, recall, missed, wrong = score(labels, mentions, load_skills(ROOT / "skills.yaml"))
    result = (f"Precision {precision:.1%}, recall {recall:.1%} on {len(labels)} hand-labelled postings. "
              f"Produced by `python validate.py` on {date.today()}.")
    print(result)
    print("Missed most:", pd.Series(missed, dtype=object).value_counts().head(10).to_dict())
    print("Wrongly found most:", pd.Series(wrong, dtype=object).value_counts().head(10).to_dict())

    metrics = ROOT / "METRICS.md"
    heading = "## Extractor accuracy"
    before = metrics.read_text(encoding="utf-8").partition(heading)[0]
    metrics.write_text(f"{before}{heading}\n\n{result}\n", encoding="utf-8")


if __name__ == "__main__":
    main()
