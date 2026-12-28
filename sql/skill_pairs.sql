-- Technical skills that show up in the same posting.
-- Lift above 1 means the pair appears together more often than chance would give.
WITH technical AS (
    SELECT posting_id, skill FROM mentions WHERE category <> 'soft skills'
),
counts AS (
    SELECT skill, count(*) AS n FROM technical GROUP BY skill
),
pairs AS (
    SELECT a.skill AS skill_a, b.skill AS skill_b, count(*) AS together
    FROM technical a
    JOIN technical b ON a.posting_id = b.posting_id AND a.skill < b.skill
    GROUP BY a.skill, b.skill
)
SELECT
    skill_a,
    skill_b,
    together,
    round(together * (SELECT count(*) FROM postings) / (ca.n * cb.n), 2) AS lift
FROM pairs
JOIN counts ca ON ca.skill = skill_a
JOIN counts cb ON cb.skill = skill_b
WHERE together >= 5
ORDER BY together DESC, lift DESC, skill_a, skill_b
