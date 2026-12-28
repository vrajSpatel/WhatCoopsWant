SELECT
    p.role_group, p.company_type, p.city_group AS city,
    a.skill AS skill_a, b.skill AS skill_b, count(*) AS together
FROM postings p
JOIN mentions a USING (posting_id)
JOIN mentions b ON b.posting_id = p.posting_id AND a.skill < b.skill
WHERE a.category <> 'soft skills' AND b.category <> 'soft skills'
GROUP BY ALL
ORDER BY ALL
