import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "development-only-change-me")
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR / 'instance' / 'smartcity.db'}")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024
    UPLOAD_FOLDER = BASE_DIR / "uploads"
    REPORT_FOLDER = BASE_DIR / "reports" / "generated"
    SQOOP_BIN = os.getenv("SQOOP_BIN", "sqoop")
    HADOOP_BIN = os.getenv("HADOOP_BIN", "hadoop")
    HIVE_BIN = os.getenv("HIVE_BIN", "hive")
    HDFS_BASE = os.getenv("HDFS_BASE", "/user/hadoop/smartcity_data")
