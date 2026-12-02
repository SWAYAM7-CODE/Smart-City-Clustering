# Smart City Clustering Analysis on Apache Sqoop

An end-to-end academic platform that manages urban operational data, transfers MySQL data through Apache Sqoop into HDFS, queries it with Hive, cleans it, runs K-Means, visualizes findings, and generates a PDF report.

## Architecture

`MySQL → Sqoop → HDFS → Hive → Pandas preprocessing → Scikit-learn K-Means → Flask / Chart.js → PDF`

Sqoop only moves structured MySQL data into HDFS. It does not perform clustering. K-Means runs in the Python analytics module after data retrieval/export.

## What runs locally

The web app, dataset CRUD, CSV upload/download, preprocessing, K-Means, elbow curve, interactive charts, PDF report, and automated tests run locally with Python dependencies installed. MySQL is the production database option. SQLite is intentionally used only as a no-credential development fallback and is prominently reported on the pipeline page.

Sqoop, Hadoop/HDFS, and Hive are real command integrations: no success is fabricated. Their cards show unavailable until the corresponding executables are installed and on `PATH`; command output is returned exactly as executed.

## Prerequisites

- Python 3.10+ (a project virtual environment is supported)
- Optional production stack: Java, MySQL 8, Hadoop/HDFS, Sqoop with MySQL JDBC driver, and Hive

## Installation and local run

```powershell
py -m venv .venv  # omit if .venv already exists
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
flask --app app init-db
flask --app app run --debug
```

Open `http://127.0.0.1:5000`. `init-db` generates 100 realistic records. The same requirement is also met by `database/sample_data.sql` for a MySQL 8 setup.

## MySQL configuration

1. Create the database and schema with `mysql -u root -p < database/schema.sql`.
2. Optionally insert sample data with `mysql -u root -p smartcity_db < database/sample_data.sql` (run `schema.sql` first if your shell does not support `SOURCE`).
3. Copy `.env.example` values into your shell environment; never commit credentials:

```powershell
$env:DATABASE_URL='mysql+pymysql://USER:PASSWORD@localhost:3306/smartcity_db'
```

Flask-SQLAlchemy uses parameterized ORM queries, and the API validates numeric ranges and names. Uploaded files must be CSV files under 5 MB with the required columns.

## Big Data configuration

Set executable names/paths (`SQOOP_BIN`, `HADOOP_BIN`, `HIVE_BIN`) and credentials (`SQOOP_JDBC_URL`, `SQOOP_USER`, `SQOOP_PASSWORD`) as environment variables. No credentials are included in commands, source, or frontend.

Typical commands, equivalent to dashboard actions:

```bash
hadoop fs -mkdir -p /user/hadoop/smartcity_data
sqoop import --connect "$SQOOP_JDBC_URL" --username "$SQOOP_USER" --password "$SQOOP_PASSWORD" --table city_data --target-dir /user/hadoop/smartcity_data --num-mappers 1
hadoop fs -ls /user/hadoop/smartcity_data
hive -f bigdata/hive_schema.hql
```

The dashboard supports complete, selected-column, and append-mode incremental Sqoop imports. Incremental mode needs `SQOOP_LAST_VALUE`. Hive has allowlisted analytical queries in `bigdata/hive_queries.py`; it never accepts arbitrary shell text from the browser.

## Demonstration workflow

1. Run the Flask application and open `http://127.0.0.1:5000`.
2. Import a CSV or work with the seeded records; export the original dataset from Dataset Management.
3. Run Data Preprocessing, inspect feature-level missing/outlier statistics, then export the cleaned dataset.
4. Choose a cluster count and run K-Means. Compare elbow and silhouette curves, scatter plot, distributions, centroids, and the dynamically generated cluster recommendations. Export assignments when needed.
5. In Big Data Pipeline, refresh availability. Only when MySQL, Sqoop, Hadoop and Hive are installed/configured should you run the corresponding HDFS, Sqoop, and Hive actions; their output includes real command exit codes.
6. Download the PDF report after the analysis to capture the current metrics and interpretations.

## Clustering

The model standardizes traffic density, AQI, water/electricity consumption, population density, and waste generation. The app detects missing measurements, removes exact duplicate records, replaces invalid or missing measurements with each feature's observed median, and caps IQR outliers. IDs, timestamps and categorical fields are excluded from these transformations. It computes K-Means on cleaned data, returns actual feature-average centroids, cluster assignments and CSV exports, evaluates configurable K with elbow inertia and silhouette curves, and provides PCA scatter, size-distribution, and feature comparison charts. Urban-stress levels and recommendations are derived from observed cluster averages—not hard-coded labels.

## Tests

```powershell
python -m unittest discover -s tests -v
```

The tests cover seeded data, CRUD validation, CSV import with a real missing measurement, preprocessing, clustering, cleaned/cluster exports, PDF output, and the pipeline-status route.

## Project map

- `app.py` — Flask API, CRUD/upload/download, report endpoint
- `database/` — SQL schema, MySQL sample seed, ORM model
- `bigdata/` — safe Sqoop/HDFS/Hive command adapters and Hive DDL
- `analysis/` — cleaning, standardization, K-Means, evaluation
- `reports/` — PDF generator
- `templates/`, `static/` — responsive dashboard and Chart.js UI

## Troubleshooting

- **Python launcher opens Microsoft Store:** install Python from python.org and ensure it is added to PATH.
- **Pipeline says unavailable:** install the named component and add its `bin` directory to PATH, then refresh status.
- **Sqoop rejects connection:** check JDBC driver availability, database host, and only environment-supplied credentials.
- **Hive sees no data:** confirm `hadoop fs -ls /user/hadoop/smartcity_data`, field delimiter, and external-table location.
- **MySQL connection fails:** validate `DATABASE_URL`, MySQL service state, user permissions, and PyMySQL installation.
