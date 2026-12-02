from .runner import run
QUERIES = {"all": "SELECT * FROM smartcity_hive.city_data LIMIT 100", "avg_traffic": "SELECT AVG(traffic_density) FROM smartcity_hive.city_data", "avg_pollution": "SELECT AVG(air_quality_index) FROM smartcity_hive.city_data", "max_energy": "SELECT area_name, MAX(electricity_consumption) FROM smartcity_hive.city_data GROUP BY area_name ORDER BY 2 DESC", "water_comparison": "SELECT area_name, AVG(water_consumption) FROM smartcity_hive.city_data GROUP BY area_name ORDER BY 2 DESC", "high_population": "SELECT * FROM smartcity_hive.city_data WHERE population_density > (SELECT AVG(population_density) FROM smartcity_hive.city_data)", "summary": "SELECT COUNT(*), AVG(traffic_density), AVG(air_quality_index), AVG(water_consumption), AVG(electricity_consumption), AVG(population_density), AVG(waste_generation) FROM smartcity_hive.city_data"}
def execute(config, key):
    if key not in QUERIES: return {"ok": False, "message": "Unknown approved Hive query.", "output": ""}
    binary = config.get("HIVE_BIN") if hasattr(config, "get") else config.HIVE_BIN
    return run([binary, "-S", "-e", QUERIES[key]])
