SELECT
    city,
    province,
    count(*) AS postings,
    count(*) FILTER (work_mode = 'Hybrid') AS hybrid,
    count(*) FILTER (work_mode = 'On-site') AS on_site,
    count(*) FILTER (work_mode = 'Remote') AS remote,
    count(*) FILTER (work_mode = 'Not stated') AS not_stated
FROM postings
GROUP BY city, province
ORDER BY postings DESC, city
