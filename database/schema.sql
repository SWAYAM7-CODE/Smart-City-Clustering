CREATE DATABASE IF NOT EXISTS smartcity_db;
USE smartcity_db;
CREATE TABLE IF NOT EXISTS city_data (
 id INT AUTO_INCREMENT PRIMARY KEY,
 city_name VARCHAR(100) NOT NULL,
 area_name VARCHAR(100) NOT NULL,
 traffic_density DECIMAL(10,2) NULL,
 air_quality_index DECIMAL(10,2) NULL,
 water_consumption DECIMAL(12,2) NULL,
 electricity_consumption DECIMAL(12,2) NULL,
 population_density DECIMAL(12,2) NULL,
 waste_generation DECIMAL(12,2) NULL,
 timestamp DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);
