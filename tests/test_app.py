import io, os, tempfile, unittest
from pathlib import Path

tmp = tempfile.NamedTemporaryFile(suffix='.db', delete=False); tmp.close()
os.environ['DATABASE_URL'] = 'sqlite:///' + tmp.name
from app import app, db, seed

class SmartCityTests(unittest.TestCase):
    def setUp(self):
        app.config.update(TESTING=True)
        with app.app_context():
            db.drop_all(); db.create_all(); seed()
        self.client = app.test_client()
    def test_seed_and_stats(self):
        response = self.client.get('/api/stats')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()['total_records'], 100)
    def test_record_crud_and_validation(self):
        payload={'city_name':'Test City','area_name':'Lab Area','traffic_density':20,'air_quality_index':50,'water_consumption':300,'electricity_consumption':450,'population_density':1200,'waste_generation':18}
        created=self.client.post('/api/records',json=payload); self.assertEqual(created.status_code,201)
        record_id=created.get_json()['id']; self.assertEqual(self.client.put(f'/api/records/{record_id}',json=payload).status_code,200)
        self.assertEqual(self.client.delete(f'/api/records/{record_id}').status_code,204)
        payload['traffic_density']=-1; self.assertEqual(self.client.post('/api/records',json=payload).status_code,400)
    def test_preprocessing_clustering_and_pdf(self):
        processed=self.client.post('/api/preprocess'); self.assertEqual(processed.status_code,200)
        self.assertIn('outlier_statistics', processed.get_json()['summary'])
        clustered=self.client.post('/api/clustering',json={'clusters':3}); self.assertEqual(clustered.status_code,200)
        body=clustered.get_json(); self.assertEqual(len(body['centroids']),3); self.assertEqual(len(body['insights']),3)
        self.assertEqual(self.client.get('/api/download/cleaned').status_code,200)
        self.assertEqual(self.client.get('/api/clustering/download?clusters=3').status_code,200)
        self.assertEqual(self.client.get('/api/report').status_code,200)
    def test_csv_upload_validation_and_pipeline_status(self):
        data={'file': (io.BytesIO(b'city_name,area_name,traffic_density,air_quality_index,water_consumption,electricity_consumption,population_density,waste_generation\nDemo,North,,50,100,200,300,10\n'), 'import.csv')}
        response=self.client.post('/api/upload', data=data, content_type='multipart/form-data')
        self.assertEqual(response.status_code, 200); self.assertEqual(response.get_json()['missing_measurements'], 1)
        self.assertEqual(self.client.get('/api/pipeline/status').status_code, 200)
        self.assertEqual(self.client.get('/api/pipeline/hdfs').status_code, 200)
        self.assertEqual(self.client.post('/api/pipeline/hive', json={'query':'summary'}).status_code, 200)

if __name__ == '__main__': unittest.main()
