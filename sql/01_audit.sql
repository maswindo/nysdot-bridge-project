-- 1. Check row counts and duplicate BINs
SELECT COUNT(*) AS total_bridges,
       COUNT(DISTINCT bin) AS unique_bins
FROM bridges_raw;

-- 2. Check exact values in poor_status
SELECT poor_status, COUNT(*) AS n
FROM bridges_raw
GROUP BY poor_status
ORDER BY n DESC;

-- 3. Check exact values in owner
SELECT owner, COUNT(*) AS n
FROM bridges_raw
GROUP BY owner
ORDER BY n DESC;

-- 4. Check year range & bridge flag in AADT data
SELECT MIN(year) AS min_year,
       MAX(year) AS max_year,
       COUNT(*) AS total_rows
FROM aadt_raw;

SELECT bridge, COUNT(*) AS n
FROM aadt_raw
GROUP BY bridge
ORDER BY n DESC;

-- 5. Check county naming match between the two tables
SELECT COUNT(DISTINCT UPPER(TRIM(b.county))) AS bridge_counties,
       COUNT(DISTINCT UPPER(TRIM(a.county))) AS matched_counties
FROM bridges_raw b
LEFT JOIN aadt_raw a
  ON UPPER(TRIM(b.county)) = UPPER(TRIM(a.county));

-- 6. Check municipality naming match (quick preview of gaps)
SELECT UPPER(TRIM(b.county)) AS county,
       UPPER(TRIM(b.municipality)) AS bridge_muni
FROM bridges_raw b
LEFT JOIN (
    SELECT DISTINCT UPPER(TRIM(county)) AS county,
                    UPPER(TRIM(municipality)) AS municipality
    FROM aadt_raw
) a
  ON UPPER(TRIM(b.county)) = a.county
 AND UPPER(TRIM(b.municipality)) = a.municipality
WHERE a.municipality IS NULL
LIMIT 15;