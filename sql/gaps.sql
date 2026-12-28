-- Most requested technical skills that are missing from skills_mine.yaml, for the filtered postings.
SELECT role_group, skill, category, sum(postings) AS postings,
       round(100.0 * sum(postings) / any_value(total), 1) AS pct
FROM skill_counts
JOIN (SELECT role_group, sum(postings) AS total FROM posting_counts GROUP BY role_group) USING (role_group)
WHERE NOT list_contains($mine, skill) AND category <> 'soft skills'
GROUP BY role_group, skill, category
ORDER BY role_group, postings DESC, skill
