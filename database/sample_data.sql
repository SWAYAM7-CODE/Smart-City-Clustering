SOURCE schema.sql;
-- MySQL 8+: creates 100 varied, reproducible seed observations.
WITH RECURSIVE n AS (SELECT 1 AS i UNION ALL SELECT i + 1 FROM n WHERE i < 100)
INSERT INTO city_data (city_name, area_name, traffic_density, air_quality_index, water_consumption, electricity_consumption, population_density, waste_generation, timestamp)
SELECT ELT(1 + (i % 5), 'Bengaluru','Pune','Hyderabad','Chennai','Delhi'),
       CONCAT(ELT(1 + (i % 5), 'Central','North','South','East','West'), ' Zone ', CEIL(i / 5)),
       CASE i % 3 WHEN 0 THEN 80 + (i % 14) WHEN 1 THEN 48 + (i % 12) ELSE 25 + (i % 10) END,
       CASE i % 3 WHEN 0 THEN 160 + (i % 24) WHEN 1 THEN 92 + (i % 16) ELSE 42 + (i % 12) END,
       CASE i % 3 WHEN 0 THEN 820 + (i % 90) WHEN 1 THEN 590 + (i % 70) ELSE 360 + (i % 55) END,
       CASE i % 3 WHEN 0 THEN 1180 + (i % 120) WHEN 1 THEN 760 + (i % 95) ELSE 410 + (i % 70) END,
       CASE i % 3 WHEN 0 THEN 17500 + (i % 1200) WHEN 1 THEN 10500 + (i % 950) ELSE 4800 + (i % 600) END,
       CASE i % 3 WHEN 0 THEN 90 + (i % 15) WHEN 1 THEN 56 + (i % 12) ELSE 27 + (i % 8) END,
       DATE_SUB(NOW(), INTERVAL i DAY) FROM n;
