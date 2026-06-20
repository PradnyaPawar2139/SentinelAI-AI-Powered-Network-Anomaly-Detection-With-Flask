from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
ARTIFACT_DIR = BASE_DIR / "artifacts"
DATASET_PATH = DATA_DIR / "network_traffic.csv"
SAMPLE_PATH = DATA_DIR / "sample_network_traffic.csv"
MODEL_PATH = ARTIFACT_DIR / "network_anomaly_model.joblib"
METRICS_PATH = ARTIFACT_DIR / "metrics.joblib"

NUMERIC_FEATURES = [
    "duration",
    "src_bytes",
    "dst_bytes",
    "packets",
    "failed_logins",
    "connection_rate",
    "unique_ports",
    "same_host_ratio",
]
CATEGORICAL_FEATURES = ["protocol", "service"]
FEATURES = CATEGORICAL_FEATURES + NUMERIC_FEATURES
CLASSES = ["Normal", "Brute Force", "DDoS", "Data Exfiltration", "Port Scan"]


@dataclass
class ModelBundle:
    pipeline: Pipeline
    metrics: dict[str, Any]


def _bounded(rng: np.random.Generator, mean: float, sd: float, low: float, high: float) -> float:
    return float(np.clip(rng.normal(mean, sd), low, high))


def _sample_for_label(rng: np.random.Generator, label: str) -> dict[str, Any]:
    if label == "Normal":
        protocol = rng.choice(["TCP", "UDP", "ICMP"], p=[0.66, 0.29, 0.05])
        service = rng.choice(["HTTP", "HTTPS", "DNS", "SSH", "Other"], p=[0.30, 0.34, 0.20, 0.06, 0.10])
        return {
            "protocol": protocol,
            "service": service,
            "duration": _bounded(rng, 18, 15, 0.1, 120),
            "src_bytes": int(_bounded(rng, 1800, 1500, 30, 9000)),
            "dst_bytes": int(_bounded(rng, 4200, 3300, 20, 18000)),
            "packets": int(_bounded(rng, 32, 18, 2, 120)),
            "failed_logins": int(rng.choice([0, 0, 0, 0, 1])),
            "connection_rate": _bounded(rng, 10, 6, 0.2, 35),
            "unique_ports": int(_bounded(rng, 2, 1, 1, 7)),
            "same_host_ratio": _bounded(rng, 0.34, 0.17, 0.02, 0.78),
            "label": label,
        }
    if label == "DDoS":
        return {
            "protocol": rng.choice(["TCP", "UDP", "ICMP"], p=[0.48, 0.42, 0.10]),
            "service": rng.choice(["HTTP", "HTTPS", "DNS", "Other"], p=[0.38, 0.27, 0.20, 0.15]),
            "duration": _bounded(rng, 4, 4, 0.05, 25),
            "src_bytes": int(_bounded(rng, 750, 650, 20, 4000)),
            "dst_bytes": int(_bounded(rng, 420, 380, 10, 2400)),
            "packets": int(_bounded(rng, 510, 170, 180, 1200)),
            "failed_logins": int(rng.choice([0, 0, 0, 1])),
            "connection_rate": _bounded(rng, 220, 75, 80, 500),
            "unique_ports": int(_bounded(rng, 4, 3, 1, 18)),
            "same_host_ratio": _bounded(rng, 0.91, 0.06, 0.68, 1.0),
            "label": label,
        }
    if label == "Port Scan":
        return {
            "protocol": rng.choice(["TCP", "UDP"], p=[0.84, 0.16]),
            "service": rng.choice(["Other", "SSH", "HTTP", "DNS"], p=[0.52, 0.22, 0.16, 0.10]),
            "duration": _bounded(rng, 7, 6, 0.1, 35),
            "src_bytes": int(_bounded(rng, 430, 260, 20, 1800)),
            "dst_bytes": int(_bounded(rng, 180, 160, 0, 900)),
            "packets": int(_bounded(rng, 105, 45, 25, 300)),
            "failed_logins": int(rng.choice([0, 0, 1])),
            "connection_rate": _bounded(rng, 72, 28, 25, 180),
            "unique_ports": int(_bounded(rng, 48, 18, 16, 100)),
            "same_host_ratio": _bounded(rng, 0.20, 0.12, 0.01, 0.52),
            "label": label,
        }
    if label == "Brute Force":
        return {
            "protocol": "TCP",
            "service": rng.choice(["SSH", "HTTPS", "Other"], p=[0.68, 0.23, 0.09]),
            "duration": _bounded(rng, 75, 40, 8, 220),
            "src_bytes": int(_bounded(rng, 2100, 1200, 200, 7200)),
            "dst_bytes": int(_bounded(rng, 900, 650, 40, 4200)),
            "packets": int(_bounded(rng, 145, 60, 35, 360)),
            "failed_logins": int(_bounded(rng, 14, 6, 5, 35)),
            "connection_rate": _bounded(rng, 42, 18, 12, 110),
            "unique_ports": int(_bounded(rng, 2, 1, 1, 6)),
            "same_host_ratio": _bounded(rng, 0.82, 0.10, 0.48, 1.0),
            "label": label,
        }
    return {
        "protocol": rng.choice(["TCP", "UDP"], p=[0.78, 0.22]),
        "service": rng.choice(["HTTPS", "Other", "HTTP", "DNS"], p=[0.42, 0.34, 0.18, 0.06]),
        "duration": _bounded(rng, 150, 70, 25, 420),
        "src_bytes": int(_bounded(rng, 85000, 35000, 25000, 210000)),
        "dst_bytes": int(_bounded(rng, 3200, 2500, 100, 15000)),
        "packets": int(_bounded(rng, 340, 130, 90, 800)),
        "failed_logins": int(rng.choice([0, 0, 0, 1])),
        "connection_rate": _bounded(rng, 20, 10, 3, 60),
        "unique_ports": int(_bounded(rng, 4, 2, 1, 12)),
        "same_host_ratio": _bounded(rng, 0.76, 0.13, 0.36, 1.0),
        "label": "Data Exfiltration",
    }


def generate_dataset(rows: int = 5000, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    labels = rng.choice(CLASSES, size=rows, p=[0.55, 0.11, 0.13, 0.09, 0.12])
    frame = pd.DataFrame([_sample_for_label(rng, label) for label in labels])
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    frame.to_csv(DATASET_PATH, index=False)
    frame.sample(min(80, len(frame)), random_state=seed).to_csv(SAMPLE_PATH, index=False)
    return frame


def train_model(force: bool = False) -> ModelBundle:
    if MODEL_PATH.exists() and METRICS_PATH.exists() and not force:
        return ModelBundle(joblib.load(MODEL_PATH), joblib.load(METRICS_PATH))

    frame = generate_dataset()
    X = frame[FEATURES]
    y = frame["label"]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.22, random_state=42, stratify=y
    )
    preprocessing = ColumnTransformer(
        [
            ("numeric", StandardScaler(), NUMERIC_FEATURES),
            ("categorical", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL_FEATURES),
        ]
    )
    pipeline = Pipeline(
        [
            ("preprocessing", preprocessing),
            (
                "classifier",
                RandomForestClassifier(
                    n_estimators=220,
                    max_depth=15,
                    min_samples_leaf=2,
                    class_weight="balanced",
                    random_state=42,
                    n_jobs=1,
                ),
            ),
        ]
    )
    pipeline.fit(X_train, y_train)
    predictions = pipeline.predict(X_test)
    probabilities = pipeline.predict_proba(X_test)
    metrics = {
        "accuracy": float(accuracy_score(y_test, predictions)),
        "classification_report": classification_report(y_test, predictions, output_dict=True),
        "confusion_matrix": confusion_matrix(y_test, predictions, labels=CLASSES).tolist(),
        "classes": CLASSES,
        "test_rows": int(len(y_test)),
        "average_confidence": float(np.max(probabilities, axis=1).mean()),
    }
    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipeline, MODEL_PATH)
    joblib.dump(metrics, METRICS_PATH)
    return ModelBundle(pipeline, metrics)


def normalize_frame(frame: pd.DataFrame) -> pd.DataFrame:
    normalized = frame.copy()
    defaults = {
        "protocol": "TCP",
        "service": "Other",
        "duration": 1,
        "src_bytes": 0,
        "dst_bytes": 0,
        "packets": 1,
        "failed_logins": 0,
        "connection_rate": 1,
        "unique_ports": 1,
        "same_host_ratio": 0.5,
    }
    for column, default in defaults.items():
        if column not in normalized:
            normalized[column] = default
    normalized["protocol"] = normalized["protocol"].astype(str).str.upper()
    normalized["service"] = normalized["service"].astype(str).str.upper()
    for column in NUMERIC_FEATURES:
        normalized[column] = pd.to_numeric(normalized[column], errors="coerce").fillna(defaults[column])
    return normalized[FEATURES]


def predict_frame(frame: pd.DataFrame, bundle: ModelBundle | None = None) -> pd.DataFrame:
    bundle = bundle or train_model()
    clean = normalize_frame(frame)
    predictions = bundle.pipeline.predict(clean)
    probabilities = bundle.pipeline.predict_proba(clean)
    classes = list(bundle.pipeline.named_steps["classifier"].classes_)
    result = frame.copy().reset_index(drop=True)
    result["prediction"] = predictions
    result["confidence"] = np.max(probabilities, axis=1)
    result["anomaly_score"] = 1 - probabilities[:, classes.index("Normal")]
    result["severity"] = [
        "Safe"
        if label == "Normal"
        else "Critical"
        if score >= 0.88
        else "High"
        if score >= 0.70
        else "Medium"
        for label, score in zip(predictions, result["anomaly_score"])
    ]
    return result


if __name__ == "__main__":
    trained = train_model(force=True)
    print(f"Model trained. Accuracy: {trained.metrics['accuracy']:.3%}")
