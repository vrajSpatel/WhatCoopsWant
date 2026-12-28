-- Share of postings that mention each skill, overall and inside each role group.
-- company_pct counts each employer once, so one bank with 28 ads cannot dominate.
WITH scoped AS (
    SELECT 'All roles' AS role_group, posting_id, company FROM postings
    UNION ALL
    SELECT role_group, posting_id, company FROM postings
),
totals AS (
    SELECT role_group, count(*) AS total, count(DISTINCT company) AS companies
    FROM scoped
    GROUP BY role_group
)
SELECT
    s.role_group,
    m.skill,
    m.category,
    count(*) AS postings,
    t.total AS total_postings,
    round(100.0 * count(*) / t.total, 1) AS pct,
    round(100.0 * count(DISTINCT s.company) / t.companies, 1) AS company_pct
FROM scoped s
JOIN mentions m USING (posting_id)
JOIN totals t USING (role_group)
GROUP BY s.role_group, m.skill, m.category, t.total, t.companies
ORDER BY s.role_group, postings DESC, m.skill
