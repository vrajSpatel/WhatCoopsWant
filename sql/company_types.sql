-- Skill share for banks, tech companies and everyone else, side by side.
WITH totals AS (
    SELECT company_type, count(*) AS total FROM postings GROUP BY company_type
),
counts AS (
    SELECT m.skill, m.category, p.company_type, count(*) AS n
    FROM mentions m JOIN postings p USING (posting_id)
    GROUP BY m.skill, m.category, p.company_type
),
wide AS (
    SELECT
        skill,
        category,
        sum(n) AS postings,
        coalesce(sum(n) FILTER (company_type = 'Banks'), 0) AS banks,
        coalesce(sum(n) FILTER (company_type = 'Tech companies'), 0) AS tech,
        coalesce(sum(n) FILTER (company_type = 'Everyone else'), 0) AS other
    FROM counts
    GROUP BY skill, category
),
sizes AS (
    SELECT
        sum(total) FILTER (company_type = 'Banks') AS banks,
        sum(total) FILTER (company_type = 'Tech companies') AS tech,
        sum(total) FILTER (company_type = 'Everyone else') AS other
    FROM totals
)
SELECT
    w.skill,
    w.category,
    w.postings,
    round(100.0 * w.banks / s.banks, 1) AS banks_pct,
    round(100.0 * w.tech / s.tech, 1) AS tech_pct,
    round(100.0 * w.other / s.other, 1) AS other_pct,
    -- Bank share divided by the share among all other employers.
    round((w.banks / s.banks) / nullif((w.tech + w.other) / (s.tech + s.other), 0), 2) AS bank_ratio
FROM wide w CROSS JOIN sizes s
ORDER BY w.postings DESC, w.skill
