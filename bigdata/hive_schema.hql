CREATE DATABASE IF NOT EXISTS smartcity_hive;
USE smartcity_hive;
CREATE EXTERNAL TABLE IF NOT EXISTS city_data (
 id INT, city_name STRING, area_name STRING, traffic_density DOUBLE,
 air_quality_index DOUBLE, water_consumption DOUBLE, electricity_consumption DOUBLE,
 population_density DOUBLE, waste_generation DOUBLE, timestamp STRING
) ROW FORMAT DELIMITED FIELDS TERMINATED BY ',' STORED AS TEXTFILE
LOCATION '/user/hadoop/smartcity_data';
