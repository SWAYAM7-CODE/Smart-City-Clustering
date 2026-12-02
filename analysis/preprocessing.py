"""Data quality checks and reproducible cleaning for smart-city measurements."""
import pandas as pd
from sklearn.preprocessing import StandardScaler

FEATURES = ["traffic_density", "air_quality_index", "water_consumption", "electricity_consumption", "population_density", "waste_generation"]

def preprocess(df):
    """Return a de-duplicated, median-imputed and IQR-capped copy plus audit data.

    IDs, timestamps and text columns deliberately never take part in capping/scaling.
    """
    original = df.copy()
    missing_before = {key: int(value) for key, value in original.isna().sum().items() if int(value)}
    duplicates = int(original.duplicated().sum())
    cleaned = original.drop_duplicates().copy()
    handled, outliers = {}, {}
    for col in FEATURES:
        source = pd.to_numeric(cleaned[col], errors="coerce")
        invalid = int((source < 0).sum())
        source = source.mask(source < 0)
        missing_count = int(source.isna().sum())
        median = source.median()
        if pd.isna(median):
            raise ValueError(f"{col} has no usable numeric values for preprocessing.")
        cleaned[col] = source.fillna(median)
        q1, q3 = cleaned[col].quantile([0.25, 0.75]); iqr = q3 - q1
        lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        mask = (cleaned[col] < lower) | (cleaned[col] > upper)
        detected = int(mask.sum())
        cleaned[col] = cleaned[col].clip(lower, upper)
        handled[col] = missing_count
        outliers[col] = {"detected": detected, "capped": detected, "lower_bound": round(float(lower), 3), "upper_bound": round(float(upper), 3), "invalid_negative_values": invalid}
    return cleaned, {
        "original_rows": len(original), "cleaned_rows": len(cleaned), "duplicates_detected": duplicates, "duplicates_removed": duplicates,
        "missing_values_detected": missing_before, "missing_values_handled": handled,
        "missing_total_detected": int(sum(missing_before.values())), "missing_total_handled": int(sum(handled.values())),
        "outlier_statistics": outliers, "outliers_detected": int(sum(item["detected"] for item in outliers.values())),
        "outliers_capped": int(sum(item["capped"] for item in outliers.values())), "features_standardized": len(FEATURES),
        "standardized_features": FEATURES,
        "data_quality": {"complete_rows_before": int(original.dropna().shape[0]), "complete_rows_after": int(cleaned.dropna().shape[0]), "duplicate_rate_percent": round((duplicates / len(original) * 100) if len(original) else 0, 2)},
        "outlier_treatment": "IQR capping (1.5 × IQR) applied only to measurement features.",
    }

def scaled_features(cleaned):
    return StandardScaler().fit_transform(cleaned[FEATURES])
