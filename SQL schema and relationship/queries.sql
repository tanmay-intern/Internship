-- Day 02: Required SQL Queries

-- Query 1: Count businesses by city
SELECT city, COUNT(*) AS business_count
FROM business
GROUP BY city
ORDER BY city;


-- Query 2: Count businesses by industry
SELECT industry, COUNT(*) AS business_count
FROM business
GROUP BY industry
ORDER BY industry;


-- Query 3: Find businesses with a missing website
SELECT business_id, name, city
FROM business
WHERE website IS NULL;


-- Query 4: Count observations by source
SELECT source_name, COUNT(*) AS observation_count
FROM source_observation
GROUP BY source_name
ORDER BY source_name;


-- Query 5: Join businesses with their observations
SELECT
    b.business_id,
    b.name,
    b.city,
    o.source_name,
    o.observed_at
FROM business AS b
INNER JOIN source_observation AS o
    ON b.business_id = o.business_id
ORDER BY b.business_id, o.observation_id;