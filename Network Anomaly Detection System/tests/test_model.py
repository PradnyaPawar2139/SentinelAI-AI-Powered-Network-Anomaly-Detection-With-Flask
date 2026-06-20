import pandas as pd

from model import predict_frame, train_model


def test_model_accuracy_is_portfolio_ready():
    bundle = train_model()
    assert bundle.metrics["accuracy"] >= 0.90


def test_ddos_pattern_is_detected_as_anomaly():
    row = pd.DataFrame(
        [
            {
                "protocol": "TCP",
                "service": "HTTP",
                "duration": 2,
                "src_bytes": 500,
                "dst_bytes": 180,
                "packets": 700,
                "failed_logins": 0,
                "connection_rate": 280,
                "unique_ports": 3,
                "same_host_ratio": 0.96,
            }
        ]
    )
    result = predict_frame(row).iloc[0]
    assert result["prediction"] == "DDoS"
    assert result["anomaly_score"] > 0.70


def test_normal_pattern_is_safe():
    row = pd.DataFrame(
        [
            {
                "protocol": "TCP",
                "service": "HTTPS",
                "duration": 18,
                "src_bytes": 1700,
                "dst_bytes": 4400,
                "packets": 35,
                "failed_logins": 0,
                "connection_rate": 8,
                "unique_ports": 2,
                "same_host_ratio": 0.3,
            }
        ]
    )
    result = predict_frame(row).iloc[0]
    assert result["prediction"] == "Normal"

