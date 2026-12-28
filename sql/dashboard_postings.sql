SELECT role_group, company_type, city_group AS city, count(*) AS postings
FROM postings
GROUP BY ALL
ORDER BY ALL
