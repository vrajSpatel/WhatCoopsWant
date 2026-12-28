SELECT p.role_group, p.company_type, p.city_group AS city, m.skill, m.category, count(*) AS postings
FROM postings p JOIN mentions m USING (posting_id)
GROUP BY ALL
ORDER BY ALL
