import io, os, random, shutil
from datetime import datetime, timedelta
import pandas as pd
from flask import Flask, jsonify, render_template, request, send_file
from werkzeug.utils import secure_filename
from config import Config
from database import db
from database.models import CityData
from analysis.preprocessing import preprocess, FEATURES
from analysis.clustering import run_kmeans, elbow
from bigdata.sqoop_import import import_city_data
from bigdata.hdfs_manager import list_files, inspect as inspect_hdfs, create_directory
from bigdata.hive_queries import execute as hive_execute
from reports.report_generator import generate

app = Flask(__name__); app.config.from_object(Config); db.init_app(app)
for folder in (app.config['UPLOAD_FOLDER'], app.config['REPORT_FOLDER'], app.instance_path): os.makedirs(folder, exist_ok=True)

def frame(): return pd.DataFrame([r.to_dict() for r in CityData.query.order_by(CityData.id).all()])
def validate(data):
    required = ['city_name','area_name'] + FEATURES
    missing = [x for x in required if data.get(x) in (None, '')]
    if missing: raise ValueError('Required fields: ' + ', '.join(missing))
    item = {'city_name': str(data['city_name']).strip(), 'area_name': str(data['area_name']).strip()}
    if len(item['city_name']) > 100 or len(item['area_name']) > 100: raise ValueError('Names must be 100 characters or fewer.')
    for key in FEATURES:
        item[key] = float(data[key])
        if item[key] < 0: raise ValueError(f'{key} cannot be negative.')
    return item
def pipeline_health():
    mysql_ok = not app.config['SQLALCHEMY_DATABASE_URI'].startswith('sqlite')
    return {'mysql':{'ok': mysql_ok, 'message':'Connected to configured MySQL database.' if mysql_ok else 'Using SQLite development fallback; MySQL is not configured.'}, 'sqoop':{'ok':bool(shutil.which(app.config['SQOOP_BIN'])),'message':'Sqoop executable found.' if shutil.which(app.config['SQOOP_BIN']) else 'Sqoop executable not found.'}, 'hdfs':{'ok':bool(shutil.which(app.config['HADOOP_BIN'])),'message':'Hadoop executable found.' if shutil.which(app.config['HADOOP_BIN']) else 'Hadoop executable not found.'}, 'hive':{'ok':bool(shutil.which(app.config['HIVE_BIN'])),'message':'Hive executable found.' if shutil.which(app.config['HIVE_BIN']) else 'Hive executable not found.'}}
def stats():
    df=frame()
    if df.empty: return {'total_records':0,'total_areas':0,'avg_traffic':0,'avg_pollution':0,'avg_electricity':0,'clusters':app.config.get('LAST_CLUSTER_COUNT', 0)}
    return {'total_records':len(df),'total_areas':df[['city_name','area_name']].drop_duplicates().shape[0], 'avg_traffic':round(df.traffic_density.mean(),2),'avg_pollution':round(df.air_quality_index.mean(),2),'avg_electricity':round(df.electricity_consumption.mean(),2),'clusters':app.config.get('LAST_CLUSTER_COUNT', 0)}
def seed():
    if CityData.query.count(): return
    random.seed(42); cities=['Bengaluru','Pune','Hyderabad','Chennai','Delhi']; zones=['Central','North','South','East','West']
    profiles=[(82,165,840,1200,18000,95),(52,98,610,790,11200,62),(28,48,390,430,5200,30)]
    for i in range(100):
        p=profiles[i%3]; noise=lambda x: round(max(1, random.gauss(x,x*.12)),2)
        db.session.add(CityData(city_name=cities[i%5],area_name=f'{zones[i%5]} Zone {i//5+1}',traffic_density=noise(p[0]),air_quality_index=noise(p[1]),water_consumption=noise(p[2]),electricity_consumption=noise(p[3]),population_density=noise(p[4]),waste_generation=noise(p[5]),timestamp=datetime.utcnow()-timedelta(days=i)))
    db.session.commit()

@app.get('/')
def home(): return render_template('index.html')
@app.get('/api/stats')
def api_stats(): return jsonify(stats())
@app.get('/api/records')
def records(): return jsonify([r.to_dict() for r in CityData.query.order_by(CityData.id.desc()).all()])
@app.post('/api/records')
def add_record():
    try: item=validate(request.get_json() or request.form); record=CityData(**item); db.session.add(record); db.session.commit(); return jsonify(record.to_dict()),201
    except (ValueError, TypeError) as e: return jsonify(error=str(e)),400
@app.put('/api/records/<int:id>')
def update_record(id):
    record=CityData.query.get_or_404(id)
    try:
        for k,v in validate(request.get_json() or {}).items(): setattr(record,k,v)
        db.session.commit(); return jsonify(record.to_dict())
    except (ValueError, TypeError) as e: return jsonify(error=str(e)),400
@app.delete('/api/records/<int:id>')
def delete_record(id):
    record=CityData.query.get_or_404(id); db.session.delete(record); db.session.commit(); return '',204
@app.post('/api/upload')
def upload():
    file=request.files.get('file')
    if not file or not file.filename.endswith('.csv'): return jsonify(error='Upload a CSV file.'),400
    try:
        df=pd.read_csv(file); needed=['city_name','area_name']+FEATURES
        if not set(needed).issubset(df.columns): return jsonify(error='CSV is missing required columns.'),400
        df = df[needed].copy()
        if df[['city_name','area_name']].isna().any().any() or (df[['city_name','area_name']].astype(str).apply(lambda c: c.str.strip()).eq('')).any().any():
            return jsonify(error='City and area name are required for every CSV row.'),400
        for key in FEATURES: df[key] = pd.to_numeric(df[key], errors='coerce')
        added=0
        for _, row in df.iterrows():
            item={'city_name':str(row.city_name).strip(), 'area_name':str(row.area_name).strip()}
            item.update({key: (None if pd.isna(row[key]) else float(row[key])) for key in FEATURES})
            db.session.add(CityData(**item)); added+=1
        db.session.commit(); return jsonify(message=f'Imported {added} records. Missing measurements will be reported and handled during preprocessing.', added=added, missing_measurements=int(df[FEATURES].isna().sum().sum()))
    except Exception as e: db.session.rollback(); return jsonify(error=f'Import failed: {e}'),400
@app.get('/api/download')
def download():
    return send_file(io.BytesIO(frame().to_csv(index=False).encode()), mimetype='text/csv', as_attachment=True, download_name='smartcity_data.csv')
@app.get('/api/download/cleaned')
def cleaned_download():
    cleaned, _ = preprocess(frame())
    return send_file(io.BytesIO(cleaned.to_csv(index=False).encode()), mimetype='text/csv', as_attachment=True, download_name='smartcity_cleaned_data.csv')
@app.post('/api/preprocess')
def preprocessing():
    df=frame()
    if df.empty:return jsonify(error='No records available.'),400
    cleaned, summary=preprocess(df); return jsonify(summary=summary, original=df.head(100).to_dict('records'), cleaned=cleaned.head(100).to_dict('records'))
@app.post('/api/clustering')
def clustering():
    try:
        n=int((request.get_json() or {}).get('clusters',3));
        if n<2 or n>10: raise ValueError('Choose between 2 and 10 clusters.')
        cleaned, summary=preprocess(frame()); result, meta=run_kmeans(cleaned,n); app.config['LAST_CLUSTER_COUNT'] = n; meta['elbow']=elbow(cleaned); meta['preprocessing']=summary
        meta['assignments']=result[['id','city_name','area_name','cluster']].to_dict('records'); return jsonify(meta)
    except ValueError as e:return jsonify(error=str(e)),400
@app.get('/api/charts')
def charts():
    df=frame()
    return jsonify(labels=(df.city_name+' — '+df.area_name).tolist(), traffic=df.traffic_density.tolist(), pollution=df.air_quality_index.tolist(), electricity=df.electricity_consumption.tolist(), water=df.water_consumption.tolist(), population=df.population_density.tolist())
@app.get('/api/clustering/download')
def cluster_download():
    try:
        n=int(request.args.get('clusters', 3)); cleaned,_=preprocess(frame()); result,_=run_kmeans(cleaned,n)
        columns=['id','city_name','area_name']+FEATURES+['cluster']
        return send_file(io.BytesIO(result[columns].to_csv(index=False).encode()), mimetype='text/csv', as_attachment=True, download_name='smartcity_cluster_results.csv')
    except ValueError as exc: return jsonify(error=str(exc)),400
@app.get('/api/pipeline/status')
def pipeline_status():
    return jsonify(pipeline_health())
@app.post('/api/pipeline/sqoop')
def sqoop(): return jsonify(import_city_data(app.config, (request.get_json() or {}).get('mode','full')))
@app.get('/api/pipeline/hdfs')
def hdfs(): return jsonify(list_files(app.config))
@app.post('/api/pipeline/hdfs/directory')
def hdfs_directory(): return jsonify(create_directory(app.config))
@app.get('/api/pipeline/hdfs/inspect')
def hdfs_inspect():
    path = request.args.get('path', '')
    if not path.startswith(app.config['HDFS_BASE'] + '/') or '..' in path: return jsonify(error='Path must be a file below the configured HDFS base.'), 400
    return jsonify(inspect_hdfs(app.config, path))
@app.post('/api/pipeline/hive')
def hive(): return jsonify(hive_execute(app.config, (request.get_json() or {}).get('query','all')))
@app.get('/api/report')
def report():
    df=frame(); cleaned, summary=preprocess(df); _,meta=run_kmeans(cleaned,3); meta['elbow']=elbow(cleaned)
    path=app.config['REPORT_FOLDER']/'smart_city_report.pdf'; generate(path,stats(),summary,meta)
    return send_file(path,as_attachment=True,download_name='smart_city_clustering_report.pdf')
@app.cli.command('init-db')
def init_db():
    db.create_all(); seed(); print('Database initialized with 100 sample rows.')
if __name__=='__main__':
    with app.app_context(): db.create_all(); seed()
    app.run(debug=True)
