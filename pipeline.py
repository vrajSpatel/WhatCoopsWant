"""Copy, parse and analyze a folder of saved postings.

Usage: python pipeline.py "C:\\path\\to\\postings" ["C:\\another\\folder"]
"""
import argparse
from datetime import date
from pathlib import Path

from coops.analyze import analyze, to_frames
from coops.charts import save_charts
from coops.collect import collect
from coops.extract import extract_skills, load_skills
from coops.parse import parse_folder

ROOT = Path(__file__).resolve().parent
ACCURACY = "## Extractor accuracy"


def write_metrics(postings, results, skills, dropped, files):
    top = results["top_skills"]
    banks = results["company_types"]
    banks = banks[(banks["category"] != "soft skills") & (banks["postings"] >= 15)]
    banks = banks.sort_values("bank_ratio", ascending=False).head(5)
    pairs = results["skill_pairs"].head(5)
    found = top[top["role_group"] == "All roles"]["skill"].nunique()
    modes = postings["work_mode"].value_counts()
    lines = [
        "# Metrics", "",
        f"Produced by `python pipeline.py <folders>` on {date.today()}.", "",
        "| Metric | Value |", "|---|---|",
        f"| Files read | {files} |",
        f"| Unique postings analyzed | {len(postings)} |",
        f"| Companies | {postings['company'].nunique()} |",
        f"| Skills tracked in skills.yaml | {len(skills)} |",
        f"| Skills found at least once | {found} |",
        *(f"| Entries dropped: {reason} | {count} |" for reason, count in dropped.items()),
        *(f"| {kind} postings | {count} |" for kind, count in postings["company_type"].value_counts().items()),
        *(f"| Work mode: {mode} | {count} |" for mode, count in modes.items()),
        f"| Postings with a term length | {postings['term_months'].notna().sum()} |",
        f"| Postings with pay listed | {postings['pay_low'].notna().sum()} |",
        "", "## Top skills", "",
        "| Role group | Postings | Top five skills (share of postings) |", "|---|---|---|",
    ]
    for group in ["All roles", *sorted(set(top["role_group"]) - {"All roles"})]:
        rows = top[top["role_group"] == group]
        best = ", ".join(f"{r.skill} {r.pct}%" for r in rows.head(5).itertuples())
        lines.append(f"| {group} | {rows['total_postings'].iloc[0]} | {best} |")
    lines += ["", "## Skills banks ask for more than other employers", "",
              "Skills in at least 15 postings.", "", "| Skill | Banks | Ratio to all other employers |", "|---|---|---|"]
    lines += [f"| {r.skill} | {r.banks_pct}% | {r.bank_ratio}x |" for r in banks.itertuples()]
    lines += ["", "## Most common skill pairs", "", "| Pair | Postings | Lift |", "|---|---|---|"]
    lines += [f"| {r.skill_a} + {r.skill_b} | {r.together} | {r.lift} |" for r in pairs.itertuples()]
    # The accuracy section is written by validate.py, so carry it over.
    path = ROOT / "METRICS.md"
    old = path.read_text(encoding="utf-8") if path.exists() else ""
    accuracy = old.partition(ACCURACY)[2].strip() or (
        "Not measured yet. Fill in `data/labels.csv` and run `python validate.py`.")
    path.write_text("\n".join(lines) + f"\n\n{ACCURACY}\n\n{accuracy}\n", encoding="utf-8")


def run(sources):
    files = collect(sources, ROOT / "data" / "raw")
    if not files:
        raise SystemExit("No job_description files found in those folders.")
    skills = load_skills(ROOT / "skills.yaml")
    parsed, dropped = parse_folder(ROOT / "data" / "raw")
    postings, mentions = to_frames(parsed, skills, extract_skills)
    postings.to_csv(ROOT / "data" / "postings.csv", index=False)
    mentions.to_csv(ROOT / "data" / "mentions.csv", index=False)
    results = analyze(postings, mentions, ROOT / "results")
    save_charts(results, ROOT / "charts")
    write_metrics(postings, results, skills, dropped, len(files))
    print(f"{len(postings)} postings from {postings['company'].nunique()} companies. Dropped: {dropped}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folders", nargs="+")
    run(parser.parse_args().folders)
