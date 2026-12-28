# What Co-ops Want

**Which skills do Canadian co-op and internship postings really ask for?**

While applying for Summer 2027 co-ops I saved hundreds of job postings. This project reads them, finds the skills in each one, and shows what employers ask for by role, company type and city. It also compares the results with my own skills to show what I should learn next.

## What I found

From 245 postings at 107 companies:

1. **Python leads by a wide margin.** It appears in 47% of postings. SQL is the next technical skill at 22%.
2. **Banks want SQL about twice as often as other employers** (37% of their postings). Tech companies ask for LLM skills three times as often as banks (22% against 7%).
3. **Cloud is mostly a bonus.** Of the postings that label AWS as required or optional, 72% call it optional. For Python it is only 13%.

![Top 25 skills](charts/top_skills.png)

![Skills that appear together](charts/skill_network.png)

The full write-up is in [docs/findings.md](docs/findings.md). Every number is listed in [METRICS.md](METRICS.md).

## In plain words

Picture reading 245 job ads with a highlighter and marking every skill. Then you count the marks, and note which skills keep turning up in the same ad. That is what this program does, in under a minute and the same way every time.

A student can use it to decide what to learn next. A career advisor can use it to see how a bank's ads differ from a startup's.

## Run it

You need Windows and Python 3.11 or newer. Everything is free and runs on your own computer.

Double-click **`run.bat`**. The first run sets things up, then the dashboard opens in your browser. It has filters for role, company type and city, and three tabs: top skills, skills that go together, and my gaps.

To see your own gaps, edit `skills_mine.yaml`.

## Use your own postings

Save each posting as `job_description.txt` in folders like `Software/Company Name/`, then run:

```
run.bat "C:\path\to\postings"
```

This copies the files, analyzes them, refreshes the charts and opens the dashboard. Your original files are never changed. Saving the chart images needs Google Chrome.

A file can start with `Company:`, `Title:`, `Link:`, `Id:` and `Location:` lines. Lists of banks and tech companies are in `companies.yaml`.

## How the skill search works

Each posting is cleaned first, which removes benefits sections, legal text and duplicates. `skills.yaml` lists 218 skills with their other names, so "JS" and "JavaScript" count as one. Words with two meanings, such as Go, R and Excel, have stricter rules. A skill counts once per posting, and the sentence it came from is kept so I can check it. Section labels such as "Requirements" and "Nice to have" decide whether a skill is required or optional.

## Project layout

| Path | What it does |
|---|---|
| `pipeline.py` | Runs every step from raw files to charts |
| `coops/` | Copying, parsing, skill search, analysis and charts |
| `sql/` | The DuckDB queries behind each result |
| `skills.yaml` | The skill dictionary |
| `dashboard.py` | The Streamlit dashboard |
| `validate.py` | Compares the skill search with hand labels |
| `tests/` | Run with `.venv\Scripts\python -m pytest` |

The posting texts stay on my computer. This repo holds only code, totals and charts.

## Limits

I picked these postings myself, so they lean toward tech and data roles. Many were saved as short notes, which means some skills are missed. I have not measured the accuracy of the skill search against hand labels yet.

## Next

- Hand-label 20 postings and report precision and recall
- Save full posting texts so fewer skills are missed
- Repeat this for the Fall and Winter terms and compare
