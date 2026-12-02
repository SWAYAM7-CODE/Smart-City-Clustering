from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score
from .preprocessing import FEATURES, scaled_features

def insight(cluster, row, overall):
    stress_features = ["air_quality_index", "traffic_density", "population_density", "electricity_consumption", "waste_generation"]
    ratios = [float(row[name] / overall[name]) if overall[name] else 1 for name in stress_features]
    stress_index = sum(ratios) / len(ratios)
    level = "high" if stress_index >= 1.05 else "low" if stress_index <= .95 else "moderate"
    actions = []
    action_map = {"air_quality_index": "prioritize emission monitoring and cleaner transport", "traffic_density": "improve public transport and signal coordination", "electricity_consumption": "deploy demand management and energy-efficiency audits", "waste_generation": "expand segregation, collection, and recovery capacity", "population_density": "target services and green space in dense neighbourhoods"}
    for feature in stress_features:
        if row[feature] >= overall[feature]: actions.append(action_map[feature])
    return {"cluster": int(cluster), "urban_stress": level, "stress_index": round(stress_index, 3), "above_average": [name.replace("_", " ") for name in stress_features if row[name] >= overall[name]], "below_average": [name.replace("_", " ") for name in stress_features if row[name] < overall[name]], "recommendations": actions or ["maintain performance and share operating practices with higher-stress areas"]}

def run_kmeans(cleaned, n_clusters):
    if len(cleaned) < n_clusters: raise ValueError("Cluster count cannot exceed cleaned record count.")
    values = scaled_features(cleaned)
    model = KMeans(n_clusters=n_clusters, random_state=42, n_init=10).fit(values)
    result = cleaned.copy(); result["cluster"] = model.labels_
    centers = result.groupby("cluster")[FEATURES].mean().round(2)
    overall = cleaned[FEATURES].mean()
    silhouette = float(silhouette_score(values, model.labels_)) if 1 < n_clusters < len(cleaned) else None
    coordinates = PCA(n_components=2, random_state=42).fit_transform(values)
    result["pca_x"], result["pca_y"] = coordinates[:, 0], coordinates[:, 1]
    return result, {"inertia": round(float(model.inertia_), 3), "silhouette_score": round(silhouette, 3) if silhouette is not None else None,
                    "centroids": centers.reset_index().to_dict("records"),
                    "cluster_sizes": [{"cluster": int(k), "count": int(v)} for k, v in result["cluster"].value_counts().sort_index().items()],
                    "insights": [insight(cluster, row, overall) for cluster, row in centers.iterrows()],
                    "feature_comparison": centers.reset_index().to_dict("records"),
                    "scatter": result[["id", "city_name", "area_name", "cluster", "pca_x", "pca_y"]].round(4).to_dict("records")}

def elbow(cleaned, max_k=8):
    values = scaled_features(cleaned); upper = min(max_k, len(cleaned)-1)
    points=[]
    for k in range(2, upper+1):
        model=KMeans(n_clusters=k, random_state=42, n_init=10).fit(values)
        points.append({"k": k, "inertia": round(float(model.inertia_), 3), "silhouette": round(float(silhouette_score(values, model.labels_)), 3)})
    return points
