import os
from .runner import run

def import_city_data(config, mode="full"):
    url = os.getenv("SQOOP_JDBC_URL") or os.getenv("DATABASE_URL")
    user, password = os.getenv("SQOOP_USER"), os.getenv("SQOOP_PASSWORD")
    if not all([url, user, password]):
        return {"ok": False, "message": "Set SQOOP_JDBC_URL, SQOOP_USER and SQOOP_PASSWORD in environment variables.", "output": ""}
    get = config.get if hasattr(config, "get") else lambda key: getattr(config, key)
    cmd = [get("SQOOP_BIN"), "import", "--connect", url, "--username", user, "--password", password, "--table", "city_data", "--target-dir", get("HDFS_BASE"), "--num-mappers", "1"]
    if mode == "selected": cmd += ["--columns", "id,city_name,area_name,traffic_density,air_quality_index,water_consumption,electricity_consumption,population_density,waste_generation,timestamp"]
    if mode == "incremental": cmd += ["--incremental", "append", "--check-column", "id", "--last-value", os.getenv("SQOOP_LAST_VALUE", "0")]
    return run(cmd)
