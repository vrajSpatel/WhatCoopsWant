-- Only mentions that sit under a requirements or nice-to-have label count here.
SELECT
    skill,
    category,
    count(*) FILTER (section = 'must') AS must_have,
    count(*) FILTER (section = 'nice') AS nice_to_have,
    round(100.0 * count(*) FILTER (section = 'must')
          / count(*) FILTER (section IN ('must', 'nice')), 1) AS must_pct
FROM mentions
WHERE section IN ('must', 'nice')
GROUP BY skill, category
ORDER BY must_have + nice_to_have DESC, skill
