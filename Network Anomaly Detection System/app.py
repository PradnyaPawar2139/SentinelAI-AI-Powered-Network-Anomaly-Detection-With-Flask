from __future__ import annotations

import base64
import io
import json
from datetime import datetime
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from flask import Flask, Response, jsonify, render_template, request

from model import CLASSES, FEATURES, SAMPLE_PATH, predict_frame, train_model


BASE_DIR = Path(__file__).resolve().parent
app = Flask(__name__)
bundle = train_model()


def chart_for_results(results: pd.DataFrame) -> str:
    counts = results["prediction"].value_counts().reindex(CLASSES, fill_value=0)
    colors = ["#21c47b", "#ffb547", "#ff4d6d", "#b36bff", "#4ba3ff"]
    fig, ax = plt.subplots(figsize=(9, 3.5), facecolor="#08111f")
    ax.set_facecolor("#08111f")
    bars = ax.bar(counts.index, counts.values, color=colors, width=0.62)
    ax.tick_params(colors="#b8c6dc", labelsize=9)
    ax.spines[:].set_visible(False)
    ax.grid(axis="y", color="#263751", alpha=0.55, linewidth=0.8)
    ax.set_ylabel("Network events", color="#b8c6dc")
    ax.set_title("Traffic classification overview", color="white", loc="left", weight="bold")
    for bar, value in zip(bars, counts.values):
        ax.text(bar.get_x() + bar.get_width() / 2, value + max(counts.max() * 0.02, 0.2), str(value),
                ha="center", color="white", fontsize=9, weight="bold")
    fig.tight_layout()
    buffer = io.BytesIO()
    fig.savefig(buffer, format="png", dpi=145, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    return base64.b64encode(buffer.getvalue()).decode("ascii")


def dashboard_summary() -> dict:
    sample = pd.read_csv(SAMPLE_PATH)
    results = predict_frame(sample, bundle)
    anomalies = results[results["prediction"] != "Normal"]
    return {
        "total": len(results),
        "anomalies": len(anomalies),
        "normal": int((results["prediction"] == "Normal").sum()),
        "critical": int((results["severity"] == "Critical").sum()),
        "detection_rate": round(len(anomalies) / len(results) * 100, 1),
        "chart": chart_for_results(results),
        "recent": results.sort_values("anomaly_score", ascending=False).head(8).to_dict("records"),
    }


@app.route("/")
def index():
    return render_template(
        "index.html",
        summary=dashboard_summary(),
        metrics=bundle.metrics,
        features=FEATURES,
    )


@app.post("/api/predict")
def predict():
    payload = request.get_json(force=True)
    result = predict_frame(pd.DataFrame([payload]), bundle).iloc[0].to_dict()
    for key, value in list(result.items()):
        if hasattr(value, "item"):
            result[key] = value.item()
    return jsonify(result)


@app.post("/api/upload")
def upload():
    if "file" not in request.files:
        return jsonify({"error": "Please select a CSV file."}), 400
    try:
        frame = pd.read_csv(request.files["file"])
        if frame.empty:
            raise ValueError("The CSV file is empty.")
        results = predict_frame(frame, bundle)
        return jsonify(
            {
                "rows": len(results),
                "anomalies": int((results["prediction"] != "Normal").sum()),
                "critical": int((results["severity"] == "Critical").sum()),
                "chart": chart_for_results(results),
                "records": results.sort_values("anomaly_score", ascending=False).head(100).to_dict("records"),
            }
        )
    except Exception as exc:
        return jsonify({"error": str(exc)}), 400


@app.get("/api/sample")
def sample_download():
    return Response(
        SAMPLE_PATH.read_text(encoding="utf-8"),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=sample_network_traffic.csv"},
    )


@app.get("/api/health")
def health():
    return jsonify(
        {
            "status": "healthy",
            "model": "Random Forest",
            "accuracy": bundle.metrics["accuracy"],
            "timestamp": datetime.now().isoformat(),
        }
    )


@app.get("/api/metrics")
def metrics():
    return Response(json.dumps(bundle.metrics, indent=2), mimetype="application/json")


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=7863, debug=False)

