# What Canadian co-op postings ask for

I saved these postings while applying for Summer 2027 co-ops. After removing duplicates there are 245 of them, from 107 companies. Every number here comes from [METRICS.md](../METRICS.md) or the tables in [results](../results).

## The short version for students

- **Learn Python first.** 47% of all postings mention it, and 54% of companies do. When a posting labels Python as required or optional, it is required 87% of the time.
- **For data roles, SQL comes before Python.** 58% of data analytics postings ask for SQL, 46% for Excel and 42% each for Power BI and Python.
- **Cloud and CI/CD are usually a bonus.** AWS is a nice-to-have in 18 of the 25 postings that label it, and CI/CD in 12 of 13. They help you stand out, but don't hold off applying because you lack them.

## Top skills

![Top 25 skills](../charts/top_skills.png)

After Python (47%) come communication (29%), SQL (22%), automation (19%) and teamwork (18%). Communication ranks above every technical skill except Python.

## By role

![Skills by role group](../charts/role_groups.png)

Data engineering postings nearly always want Python and SQL (9 of 10 each). Software postings spread out more: Python 51%, Java 35%, APIs 32%, Git 30%. IT support is a different world, led by technical support, Microsoft 365 and Windows.

## Skills that travel together

![Skill network](../charts/skill_network.png)

Python and SQL are the most common technical pair, together in 45 postings. The strongest links form small bundles: Excel with PowerPoint, SQL with Tableau and Power BI, and Git with APIs and AWS. Learning one bundle well fits more postings than picking up single tools at random.

## Banks, tech companies and everyone else

![Company types](../charts/company_types.png)

Banks mention SQL in 37% of postings, about twice the rate of all other employers. Tech companies lean the other way, with LLMs in 22% of postings against 7% at banks. RBC and BMO wrote 46 of the 60 bank postings, so this is mostly a picture of those two.

## Cities and hybrid work

![Cities](../charts/locations.png)

Toronto has 95 of the 245 postings, followed by Montreal (25), Vancouver (17) and Markham (16). Two thirds of the postings never say where the work happens. Of the 82 that do, 49 are hybrid, 26 on-site and 7 remote.

## Must-have or nice-to-have

![Must-have and nice-to-have](../charts/must_vs_nice.png)

Languages tend to be required: Python 87% and SQL 75% of the time they are labelled. Cloud and delivery tools tend to be optional. Many postings don't label a skill either way, and those are left out of this chart.

## What to keep in mind

- These are postings I chose to save, mostly tech and data roles. They are not a random sample of the co-op market.
- Many were saved as short notes instead of the full ad, with a median of about 430 characters. Skills the notes left out are missed, so the real percentages are probably higher.
- Large employers post many similar ads. The `company_pct` column in `results/top_skills.csv` counts each company once as a check.
- Some role groups are small. Data engineering has 10 postings and security has 9.
