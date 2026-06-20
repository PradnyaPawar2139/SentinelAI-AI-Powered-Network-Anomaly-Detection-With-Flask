# SentinelAI - Network Anomaly Detection System

SentinelAI is a portfolio-ready cybersecurity and machine-learning project that identifies unusual network behavior and classifies it as Normal, DDoS, Port Scan, Brute Force, or Data Exfiltration.

## Highlights

- Random Forest classification pipeline with preprocessing
- Interactive single-connection threat analysis
- CSV batch scanner with automatic data normalization
- Threat severity, confidence, and anomaly score
- Dashboard visualizations and high-risk event ranking
- Downloadable sample network traffic dataset
- REST endpoints for prediction, metrics, sample data, and health checks
- Automated tests for model quality and representative traffic patterns

## Run in VS Code

Open the project folder, then run:

```powershell
python -m pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:7863`.

## CSV columns

`protocol, service, duration, src_bytes, dst_bytes, packets, failed_logins, connection_rate, unique_ports, same_host_ratio`

The included sample file is available at `data/sample_network_traffic.csv`.

## Architecture

```text
User / CSV
    |
Flask Web Application
    |
Validation and Feature Normalization
    |
Scikit-learn Pipeline
    |-- StandardScaler for numeric features
    |-- OneHotEncoder for categorical features
    `-- RandomForestClassifier
    |
Threat Type + Confidence + Severity + Dashboard
```

## Responsible-use note

This project is a decision-support prototype built with synthetic representative traffic. In production, alerts should be validated using firewall, endpoint, authentication, and packet-capture evidence.

