-- Query 1: Inspect the 3 duplicate BINs (data-quality anomaly)
SELECT bin, county, municipality, owner, year_built_or_replaced, poor_status
FROM bridges_raw
WHERE bin IN (
    SELECT bin FROM bridges_raw GROUP BY bin HAVING COUNT(*) > 1
)
ORDER BY bin;

-- Query 2: Bridge Summary by Region & Clean Owner Group
SELECT
    region,
    CASE
        WHEN owner IN ('NYSDOT', 'State - Other', 'NYS Dept of Environmental Conservation')
             OR owner LIKE '%Park%Commission%'
             OR owner LIKE '%Parks and Recreation%'
             OR owner LIKE '%Park Authority%' THEN 'State'
        WHEN owner IN ('County', 'Town', 'City', 'Village') THEN 'Local'
        WHEN owner LIKE '%Authority%'
             OR owner LIKE '%Commission%'
             OR owner LIKE '%MTA%'
             OR owner LIKE '%TBTA%' THEN 'Authority'
        ELSE 'Other'
    END AS owner_group,
    COUNT(*) AS total_bridges,
    SUM(CASE WHEN UPPER(TRIM(poor_status)) = 'Y' THEN 1 ELSE 0 END) AS poor_bridges,
    ROUND(100.0 * SUM(CASE WHEN UPPER(TRIM(poor_status)) = 'Y' THEN 1 ELSE 0 END)
          / NULLIF(COUNT(*), 0), 2) AS pct_poor,
    ROUND(AVG(CASE WHEN year_built_or_replaced BETWEEN 1850 AND 2026
                   THEN 2026 - year_built_or_replaced END), 1) AS avg_age_yrs
FROM bridges_raw
GROUP BY 1, 2
ORDER BY region, total_bridges DESC;

-- Query 3: County-Level Risk Exposure & 2010-2019 AADT Growth (commas stripped!)
WITH bridge_county AS (
    SELECT
        region,
        UPPER(TRIM(county)) AS county_key,
        COUNT(*) AS total_bridges,
        SUM(CASE WHEN UPPER(TRIM(poor_status)) = 'Y' THEN 1 ELSE 0 END) AS poor_bridges,
        SUM(CASE WHEN owner IN ('County', 'Town', 'City', 'Village')
                  AND UPPER(TRIM(poor_status)) = 'Y' THEN 1 ELSE 0 END) AS local_poor_bridges,
        ROUND(AVG(CASE WHEN year_built_or_replaced BETWEEN 1850 AND 2026
                       THEN 2026 - year_built_or_replaced END), 1) AS avg_bridge_age
    FROM bridges_raw
    GROUP BY 1, 2
),
aadt_clean AS (
    SELECT
        CAST(year AS INTEGER) AS year,
        station_id,
        UPPER(TRIM(county)) AS county_key,
        UPPER(TRIM(bridge)) AS bridge_flag,
        CAST(REPLACE([count], ',', '') AS REAL) AS aadt_val
    FROM aadt_raw
    WHERE [count] IS NOT NULL
),
aadt_county AS (
    SELECT
        county_key,
        AVG(CASE WHEN year >= 2015 AND bridge_flag = 'Y' AND aadt_val > 0
                 THEN aadt_val END) AS avg_bridge_seg_aadt_2015_2019,
        AVG(CASE WHEN year = 2010 AND aadt_val > 0 THEN aadt_val END) AS avg_aadt_2010,
        AVG(CASE WHEN year = 2019 AND aadt_val > 0 THEN aadt_val END) AS avg_aadt_2019,
        COUNT(DISTINCT station_id) AS count_stations
    FROM aadt_clean
    GROUP BY 1
)
SELECT
    b.region,
    b.county_key AS county,
    b.total_bridges,
    b.poor_bridges,
    b.local_poor_bridges,
    ROUND(100.0 * b.poor_bridges / NULLIF(b.total_bridges, 0), 2) AS pct_poor,
    b.avg_bridge_age,
    ROUND(a.avg_bridge_seg_aadt_2015_2019, 0) AS avg_bridge_seg_aadt,
    ROUND(a.avg_aadt_2010, 0) AS avg_aadt_2010,
    ROUND(a.avg_aadt_2019, 0) AS avg_aadt_2019,
    ROUND(100.0 * (a.avg_aadt_2019 - a.avg_aadt_2010) / NULLIF(a.avg_aadt_2010, 0), 2)
        AS pct_aadt_change_2010_2019,
    a.count_stations,
    ROUND((b.poor_bridges * COALESCE(a.avg_bridge_seg_aadt_2015_2019, 0)) / 1000.0, 1)
        AS daily_risk_exposure_idx
FROM bridge_county b
LEFT JOIN aadt_county a ON b.county_key = a.county_key
ORDER BY daily_risk_exposure_idx DESC;

-- Query 4: Municipality-Level Risk Ranking (suffixes stripped + commas stripped!)
WITH bridge_muni AS (
    SELECT
        region,
        UPPER(TRIM(county)) AS county_key,
        TRIM(REPLACE(REPLACE(REPLACE(UPPER(TRIM(municipality)), '(CITY)', ''), '(TOWN)', ''), '(VILLAGE)', '')) AS muni_key,
        COUNT(*) AS total_bridges,
        SUM(CASE WHEN UPPER(TRIM(poor_status)) = 'Y' THEN 1 ELSE 0 END) AS poor_bridges,
        ROUND(AVG(CASE WHEN year_built_or_replaced BETWEEN 1850 AND 2026
                       THEN 2026 - year_built_or_replaced END), 1) AS avg_age_yrs
    FROM bridges_raw
    GROUP BY 1, 2, 3
),
aadt_muni AS (
    SELECT
        UPPER(TRIM(county)) AS county_key,
        UPPER(TRIM(municipality)) AS muni_key,
        AVG(CAST(REPLACE([count], ',', '') AS REAL)) AS avg_bridge_seg_aadt,
        COUNT(DISTINCT station_id) AS bridge_stations
    FROM aadt_raw
    WHERE CAST(year AS INTEGER) >= 2015
      AND UPPER(TRIM(bridge)) = 'Y'
      AND CAST(REPLACE([count], ',', '') AS REAL) > 0
    GROUP BY 1, 2
),
scored AS (
    SELECT
        b.region,
        b.county_key AS county,
        b.muni_key AS municipality,
        b.total_bridges,
        b.poor_bridges,
        ROUND(100.0 * b.poor_bridges / NULLIF(b.total_bridges, 0), 2) AS pct_poor,
        b.avg_age_yrs,
        ROUND(a.avg_bridge_seg_aadt, 0) AS avg_bridge_seg_aadt,
        COALESCE(a.bridge_stations, 0) AS bridge_stations,
        ROUND((b.poor_bridges * COALESCE(a.avg_bridge_seg_aadt, 0)) / 1000.0, 1)
            AS daily_risk_exposure_idx
    FROM bridge_muni b
    LEFT JOIN aadt_muni a
      ON b.county_key = a.county_key
     AND b.muni_key   = a.muni_key
)
SELECT *,
       RANK() OVER (PARTITION BY region ORDER BY daily_risk_exposure_idx DESC) AS region_rank
FROM scored
ORDER BY daily_risk_exposure_idx DESC;

-- Query 5: Annual Traffic Trend (2010-2019) by Route Type (commas stripped!)
SELECT
    CAST(year AS INTEGER) AS year,
    COALESCE(NULLIF(TRIM(signing), ''), 'Local') AS route_type,
    COUNT(*) AS station_records,
    ROUND(AVG(CAST(REPLACE([count], ',', '') AS REAL)), 0) AS avg_aadt,
    ROUND(SUM(CAST(REPLACE([count], ',', '') AS REAL) * COALESCE(CAST(length AS REAL), 0)), 0) AS est_daily_vmt
FROM aadt_raw
WHERE CAST(REPLACE([count], ',', '') AS REAL) > 0
GROUP BY 1, 2
ORDER BY 1, 2;