from datetime import datetime
from . import db

class CityData(db.Model):
    __tablename__ = "city_data"
    id = db.Column(db.Integer, primary_key=True)
    city_name = db.Column(db.String(100), nullable=False)
    area_name = db.Column(db.String(100), nullable=False)
    # Nullable at ingestion so the preprocessing workflow can measure and repair CSV gaps.
    traffic_density = db.Column(db.Float, nullable=True)
    air_quality_index = db.Column(db.Float, nullable=True)
    water_consumption = db.Column(db.Float, nullable=True)
    electricity_consumption = db.Column(db.Float, nullable=True)
    population_density = db.Column(db.Float, nullable=True)
    waste_generation = db.Column(db.Float, nullable=True)
    timestamp = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    def to_dict(self):
        return {"id": self.id, "city_name": self.city_name, "area_name": self.area_name,
                "traffic_density": self.traffic_density, "air_quality_index": self.air_quality_index,
                "water_consumption": self.water_consumption, "electricity_consumption": self.electricity_consumption,
                "population_density": self.population_density, "waste_generation": self.waste_generation,
                "timestamp": self.timestamp.isoformat()}
