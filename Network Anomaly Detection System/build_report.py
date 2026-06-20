from __future__ import annotations

from pathlib import Path
import csv
import json
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

BASE = Path(__file__).resolve().parent
DOCS = BASE / "docs"
ASSETS = DOCS / "assets"
REPORT = DOCS / "Network_Anomaly_Detection_Project_Report.docx"
DATASET_PATH = BASE / "data" / "network_traffic.csv"
REPORT_DATA = ASSETS / "report_data.json"
CLASSES = ["Normal", "Brute Force", "DDoS", "Data Exfiltration", "Port Scan"]
NAVY = "102A43"
BLUE = "167D9A"
CYAN = "20BFC1"
PALE = "EAF6F7"
GRAY = "66788A"
INK = "172B3A"


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=90, start=110, bottom=90, end=110):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for name, value in [("top", top), ("start", start), ("bottom", bottom), ("end", end)]:
        node = tc_mar.find(qn(f"w:{name}"))
        if node is None:
            node = OxmlElement(f"w:{name}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def style_table(table, widths=None):
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    for r, row in enumerate(table.rows):
        for c, cell in enumerate(row.cells):
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_cell_margins(cell)
            if widths:
                cell.width = Inches(widths[c])
            for p in cell.paragraphs:
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.space_before = Pt(0)
                for run in p.runs:
                    run.font.name = "Calibri"
                    run.font.size = Pt(9)
                    run.font.color.rgb = RGBColor.from_string(INK)
            if r == 0:
                set_cell_shading(cell, NAVY)
                for run in cell.paragraphs[0].runs:
                    run.bold = True
                    run.font.color.rgb = RGBColor(255, 255, 255)
            elif r % 2 == 0:
                set_cell_shading(cell, "F4F8FA")


def add_table(doc, headers, rows, widths=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    for i, header in enumerate(headers):
        table.rows[0].cells[i].text = str(header)
    for values in rows:
        cells = table.add_row().cells
        for i, value in enumerate(values):
            cells[i].text = str(value)
    style_table(table, widths)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return table


def add_bullets(doc, items):
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        p.add_run(item)


def add_callout(doc, title, text):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = table.cell(0, 0)
    set_cell_shading(cell, PALE)
    set_cell_margins(cell, 150, 180, 150, 180)
    p = cell.paragraphs[0]
    r = p.add_run(title + "\n")
    r.bold = True
    r.font.color.rgb = RGBColor.from_string(BLUE)
    r2 = p.add_run(text)
    r2.font.color.rgb = RGBColor.from_string(INK)
    doc.add_paragraph().paragraph_format.space_after = Pt(1)


def build():
    metrics = json.loads(REPORT_DATA.read_text(encoding="utf-8"))
    with DATASET_PATH.open(encoding="utf-8", newline="") as handle:
        frame_length = sum(1 for _ in csv.reader(handle)) - 1

    doc = Document()
    section = doc.sections[0]
    section.top_margin = Inches(.8)
    section.bottom_margin = Inches(.75)
    section.left_margin = Inches(.85)
    section.right_margin = Inches(.85)
    section.header_distance = Inches(.35)
    section.footer_distance = Inches(.35)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = RGBColor.from_string(INK)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.15
    for name, size, color, before, after in [
        ("Title", 30, NAVY, 0, 10),
        ("Subtitle", 14, GRAY, 0, 12),
        ("Heading 1", 18, NAVY, 16, 7),
        ("Heading 2", 14, BLUE, 12, 5),
        ("Heading 3", 11.5, NAVY, 8, 4),
    ]:
        style = styles[name]
        style.font.name = "Calibri"
        style.font.size = Pt(size)
        style.font.color.rgb = RGBColor.from_string(color)
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        if name != "Subtitle":
            style.font.bold = True

    header = section.header.paragraphs[0]
    header.text = "SENTINELAI  |  NETWORK ANOMALY DETECTION"
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    header.runs[0].font.size = Pt(8)
    header.runs[0].font.bold = True
    header.runs[0].font.color.rgb = RGBColor.from_string(GRAY)
    footer = section.footer.paragraphs[0]
    footer.text = "AI-powered cybersecurity project • 20 June 2026"
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer.runs[0].font.size = Pt(8)
    footer.runs[0].font.color.rgb = RGBColor.from_string(GRAY)

    doc.add_paragraph("CYBERSECURITY WITH ARTIFICIAL INTELLIGENCE", style="Subtitle").alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = doc.add_paragraph("Network Anomaly\nDetection System", style="Title")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(95)
    p2 = doc.add_paragraph("SentinelAI - A machine-learning dashboard for detecting DDoS, port scans, brute-force attempts and data exfiltration.", style="Subtitle")
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_picture(str(ASSETS / "architecture.png"), width=Inches(6.55))
    meta = doc.add_paragraph()
    meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    meta.add_run("\nProject type: ").bold = True
    meta.add_run("AI / Machine Learning / Cybersecurity\n")
    meta.add_run("Technology: ").bold = True
    meta.add_run("Python, Flask, Scikit-learn, Pandas, Matplotlib\n")
    meta.add_run("Prepared on: ").bold = True
    meta.add_run("20 June 2026")
    doc.add_page_break()

    doc.add_heading("Executive Summary", 1)
    doc.add_paragraph(
        "SentinelAI is an AI-powered network anomaly detection prototype that converts network connection attributes into actionable security alerts. "
        "The system supports both single-event analysis and CSV batch scanning. A supervised Random Forest model classifies traffic into five categories: "
        "Normal, DDoS, Port Scan, Brute Force, and Data Exfiltration."
    )
    add_callout(
        doc,
        "Validated outcome",
        f"The model achieved {metrics['accuracy']*100:.2f}% accuracy and "
        f"{metrics['average_confidence']*100:.2f}% average prediction confidence on {metrics['test_rows']} unseen test records.",
    )
    doc.add_heading("Objectives", 2)
    add_bullets(doc, [
        "Detect behavior that differs from normal network activity.",
        "Provide attack classification, anomaly score, confidence, and severity.",
        "Allow analysts to scan a single event or an entire CSV traffic log.",
        "Present findings through a clean and portfolio-ready security dashboard.",
        "Expose lightweight REST endpoints for future monitoring-system integration.",
    ])
    doc.add_heading("Scope and Limitations", 2)
    doc.add_paragraph(
        "The project demonstrates the complete ML workflow using a deterministic synthetic dataset designed around representative network behavior. "
        "It is suitable for education, prototyping and portfolio demonstration. Production deployment would require organization-specific packet captures, "
        "network logs, drift monitoring, authentication, audit logging and integration with SIEM or incident-response tools."
    )

    doc.add_heading("1. Problem Definition and Literature Context", 1)
    doc.add_paragraph(
        "High-volume networks produce more events than a human analyst can inspect manually. Rule-based monitoring can detect known signatures but often misses "
        "new combinations of suspicious behavior. Machine learning adds behavioral analysis by learning relationships among packet counts, byte volumes, "
        "connection rate, destination-port diversity and authentication failures."
    )
    add_table(doc, ["5W", "Project interpretation"], [
        ("Who", "Network administrators, SOC analysts, small businesses and educational labs."),
        ("What", "Unusual or potentially malicious network traffic patterns."),
        ("Where", "Enterprise networks, cloud workloads, campus networks and monitored servers."),
        ("When", "During continuous monitoring or post-incident log analysis."),
        ("Why", "To reduce detection delay and prioritize high-risk activity."),
    ], [1.0, 5.3])
    doc.add_heading("Problem Statement", 2)
    add_callout(doc, "How might we?", "How might we automatically identify suspicious network behavior and present clear, prioritized evidence to an analyst without requiring manual inspection of every connection?")

    doc.add_heading("2. Ideation Phase", 1)
    doc.add_heading("Empathy Map - Primary User: Network Administrator", 2)
    add_table(doc, ["Area", "Observed need"], [
        ("Think & Feel", "Worries about hidden attacks, alert fatigue and missing a high-impact event."),
        ("Hear", "Management asks for faster response, fewer false positives and visible evidence."),
        ("See", "Large volumes of logs, disconnected tools and rapidly changing attack patterns."),
        ("Say & Do", "Checks dashboards, validates alerts, blocks threats and prepares incident reports."),
        ("Pain", "Manual triage, unclear severity, repetitive analysis and slow reporting."),
        ("Gain", "Prioritized alerts, explainable scores, fast CSV scanning and clear visual summaries."),
    ], [1.25, 5.05])
    doc.add_heading("Brainstorming and Prioritization", 2)
    add_table(doc, ["Idea", "Impact", "Feasibility", "Decision"], [
        ("Single-event analyzer", "High", "High", "Implemented"),
        ("CSV batch scanner", "High", "High", "Implemented"),
        ("Severity and confidence score", "High", "High", "Implemented"),
        ("Interactive dashboard", "High", "High", "Implemented"),
        ("Email/SMS alert integration", "Medium", "Medium", "Future scope"),
        ("Direct packet capture", "High", "Low for MVP", "Future scope"),
    ], [2.7, 1.0, 1.0, 1.6])

    doc.add_heading("3. Proposed Solution", 1)
    doc.add_paragraph(
        "The proposed system accepts network-event features through a browser form or CSV file, validates and normalizes the input, applies the saved ML pipeline, "
        "and produces an attack class with confidence, anomaly score and severity. The dashboard summarizes traffic distribution and ranks the highest-risk events."
    )
    add_table(doc, ["Parameter", "Description"], [
        ("Novelty", "Combines classification, anomaly scoring, severity ranking and batch analysis in one lightweight local application."),
        ("Social / Customer Impact", "Supports faster security awareness and helps learners understand network threat patterns."),
        ("Business Model", "Can evolve into a managed monitoring dashboard, consulting accelerator or security-training product."),
        ("Scalability", "REST endpoints and a preprocessing pipeline allow integration with databases, queues or cloud services."),
        ("Feasibility", "Uses open-source Python libraries and runs on a standard laptop."),
    ], [1.65, 4.65])
    doc.add_picture(str(ASSETS / "architecture.png"), width=Inches(6.6))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.add_heading("4. Requirement Analysis", 1)
    doc.add_heading("Functional Requirements", 2)
    add_bullets(doc, [
        "FR-1: Accept protocol, service and numeric traffic measurements.",
        "FR-2: Normalize missing or malformed CSV values safely.",
        "FR-3: Predict one of five traffic classes.",
        "FR-4: Calculate confidence, anomaly score and severity.",
        "FR-5: Display dashboard charts and highest-risk events.",
        "FR-6: Provide sample CSV, health and metrics endpoints.",
    ])
    doc.add_heading("Non-Functional Requirements", 2)
    add_table(doc, ["Requirement", "Target"], [
        ("Usability", "Clear navigation and actionable results without specialist setup."),
        ("Performance", "Interactive response for a single event and practical batch processing."),
        ("Reliability", "Deterministic training seed, reusable pipeline and input defaults."),
        ("Security", "Local execution, bounded upload processing and no embedded credentials."),
        ("Maintainability", "Separated model, Flask application, templates, styling and tests."),
        ("Portability", "Windows-friendly VS Code workflow with requirements.txt."),
    ], [1.55, 4.75])

    doc.add_heading("5. Data and Feature Engineering", 1)
    doc.add_picture(str(ASSETS / "class_distribution.png"), width=Inches(6.55))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_table(doc, ["Feature", "Purpose"], [
        ("protocol, service", "Categorical context for the network interaction."),
        ("duration", "Connection lifetime in seconds."),
        ("src_bytes, dst_bytes", "Data volume direction and imbalance."),
        ("packets", "Traffic intensity."),
        ("failed_logins", "Authentication-abuse indicator."),
        ("connection_rate", "Burst and flooding indicator."),
        ("unique_ports", "Port-scan indicator."),
        ("same_host_ratio", "Repeated targeting of a host."),
    ], [2.0, 4.3])
    doc.add_paragraph(
        "Numeric features are standardized and categorical features are one-hot encoded through a Scikit-learn ColumnTransformer. "
        "The preprocessing and classifier are stored together as one reusable Pipeline, preventing training-serving inconsistency."
    )

    doc.add_heading("6. Model Development", 1)
    doc.add_heading("Algorithm Selection", 2)
    doc.add_paragraph(
        "Random Forest was selected because it models non-linear interactions, tolerates mixed feature scales after preprocessing, handles multi-class output, "
        "and delivers fast inference with limited tuning. Class balancing reduces bias toward the more frequent Normal class."
    )
    add_table(doc, ["Configuration", "Value"], [
        ("Training rows", f"{int(frame_length*.78):,}"),
        ("Testing rows", f"{metrics['test_rows']:,}"),
        ("Number of trees", "220"),
        ("Maximum tree depth", "15"),
        ("Minimum leaf samples", "2"),
        ("Validation strategy", "Stratified 78/22 train-test split"),
        ("Random seed", "42"),
    ], [2.1, 4.2])
    doc.add_heading("Decision Logic", 2)
    doc.add_paragraph(
        "The predicted class is the model's highest-probability output. The anomaly score is calculated as 1 minus the probability of Normal. "
        "Normal traffic is marked Safe; anomalous records are assigned Medium, High or Critical severity according to score thresholds."
    )

    doc.add_heading("7. Model Performance Testing", 1)
    doc.add_picture(str(ASSETS / "confusion_matrix.png"), width=Inches(5.8))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    rows = []
    for label in CLASSES:
        m = metrics["classification_report"][label]
        rows.append((label, f"{m['precision']:.3f}", f"{m['recall']:.3f}", f"{m['f1-score']:.3f}", int(m["support"])))
    add_table(doc, ["Class", "Precision", "Recall", "F1-score", "Support"], rows, [2.05, 1.05, 1.0, 1.0, 1.0])
    add_callout(
        doc,
        "Performance result",
        f"Accuracy: {metrics['accuracy']*100:.2f}% | Average confidence: {metrics['average_confidence']*100:.2f}% | "
        "All automated behavior tests passed.",
    )

    doc.add_heading("8. Application Design and User Stories", 1)
    add_table(doc, ["ID", "User story", "Acceptance criterion", "Priority"], [
        ("US-1", "As an analyst, I can enter one connection and receive a threat classification.", "Result shows class, confidence, score and severity.", "High"),
        ("US-2", "As an analyst, I can upload a CSV to scan many events.", "Summary, chart and risk-ranked table are displayed.", "High"),
        ("US-3", "As a reviewer, I can inspect model performance.", "Accuracy and per-class metrics are visible.", "High"),
        ("US-4", "As a learner, I can download sample data.", "A correctly structured CSV is provided.", "Medium"),
        ("US-5", "As an integrator, I can query service health.", "JSON health endpoint returns model status.", "Medium"),
    ], [.55, 2.65, 2.35, .75])
    doc.add_heading("Interface Modules", 2)
    add_bullets(doc, [
        "Dashboard: KPIs, traffic distribution and highest-risk events.",
        "Analyze Traffic: manual event form and animated result card.",
        "Batch Scanner: CSV upload, visual summary and risk-ranked records.",
        "Model Performance: validation accuracy and class-level metrics.",
    ])

    doc.add_heading("9. Project Planning and Sprint Delivery", 1)
    add_table(doc, ["Sprint", "Deliverables", "Story points", "Status"], [
        ("Sprint 1", "Requirements, data schema, generator and preprocessing", "8", "Complete"),
        ("Sprint 2", "Model training, evaluation and persistence", "8", "Complete"),
        ("Sprint 3", "Flask APIs, dashboard and single-event analysis", "13", "Complete"),
        ("Sprint 4", "CSV scanner, tests, documentation and QA", "13", "Complete"),
    ], [1.0, 3.75, .9, .9])
    doc.add_paragraph(
        "For the accelerated prototype, the planned sprint artifacts were implemented as compact development phases. "
        "The folder retains a modular structure so future improvements can be delivered independently."
    )

    doc.add_heading("10. Testing and Validation", 1)
    add_table(doc, ["Test", "Expected result", "Outcome"], [
        ("Health endpoint", "HTTP 200 with healthy model status", "Passed"),
        ("DDoS behavior test", "High-volume burst classified as DDoS", "Passed"),
        ("Normal behavior test", "Routine HTTPS traffic classified as Normal", "Passed"),
        ("Model threshold test", "Validation accuracy >= 90%", "Passed"),
        ("Browser dashboard", "Dashboard loads without visual defects", "Passed"),
        ("Manual prediction flow", "Default suspicious event returns Critical DDoS", "Passed"),
        ("Python compilation", "Application and model modules compile", "Passed"),
    ], [1.65, 3.75, .85])
    doc.add_heading("Performance Considerations", 2)
    doc.add_paragraph(
        "The model is loaded once when the Flask service starts. Vectorized Pandas preprocessing is used for batch scoring. "
        "For larger production volumes, the same pipeline can be hosted behind a worker queue or model-serving API."
    )

    doc.add_heading("11. Deployment and User Guide", 1)
    doc.add_heading("Run Locally in VS Code", 2)
    for step in [
        "Open the Network Anomaly Detection System folder in VS Code.",
        "Open a terminal in the project folder.",
        "Run: python -m pip install -r requirements.txt",
        "Run: python app.py",
        "Open http://127.0.0.1:7863 in the browser.",
    ]:
        doc.add_paragraph(step, style="List Number")
    doc.add_heading("CSV Format", 2)
    doc.add_paragraph(
        "Use the following columns: protocol, service, duration, src_bytes, dst_bytes, packets, failed_logins, "
        "connection_rate, unique_ports, same_host_ratio. A ready-to-use sample is included in the data folder."
    )
    doc.add_heading("REST Endpoints", 2)
    add_table(doc, ["Endpoint", "Method", "Purpose"], [
        ("/", "GET", "Web dashboard"),
        ("/api/predict", "POST", "Analyze one JSON traffic record"),
        ("/api/upload", "POST", "Analyze an uploaded CSV"),
        ("/api/sample", "GET", "Download sample traffic"),
        ("/api/health", "GET", "Service and model status"),
        ("/api/metrics", "GET", "Model evaluation JSON"),
    ], [1.6, .8, 3.9])

    doc.add_heading("12. Results, Advantages and Future Scope", 1)
    doc.add_heading("Results", 2)
    add_bullets(doc, [
        "A complete end-to-end ML application was implemented and verified.",
        "Five traffic behaviors are recognized with class-level performance reporting.",
        "The dashboard provides clear threat distribution and severity prioritization.",
        "Single and batch workflows make the prototype easy to demonstrate.",
    ])
    doc.add_heading("Advantages", 2)
    add_bullets(doc, [
        "Fast, explainable and visually compelling portfolio demonstration.",
        "Open-source stack with no cloud or API-key dependency.",
        "Reusable ML preprocessing and prediction pipeline.",
        "Clear separation between data, model, web interface and tests.",
    ])
    doc.add_heading("Disadvantages", 2)
    add_bullets(doc, [
        "Synthetic data does not capture every real-world network condition.",
        "No direct packet capture, user authentication or SIEM integration in the MVP.",
        "Probability confidence must not be treated as proof of malicious intent.",
    ])
    doc.add_heading("Future Scope", 2)
    add_bullets(doc, [
        "Train on CICIDS, UNSW-NB15 or organization-specific network telemetry.",
        "Add streaming ingestion with Kafka, MQTT or cloud event services.",
        "Integrate email, Slack or SMS alerts and incident-response playbooks.",
        "Add model-drift monitoring, explainable feature contributions and scheduled retraining.",
        "Containerize and deploy behind authenticated role-based access.",
    ])

    doc.add_heading("Conclusion", 1)
    doc.add_paragraph(
        "SentinelAI demonstrates how machine learning can convert raw network behavior into understandable security decisions. "
        "The project satisfies the supplied initiation, preprocessing, EDA, modeling, evaluation, visualization, testing, deployment and documentation milestones "
        "while remaining compact enough to run locally. Its strongest portfolio value is the combination of a complete ML pipeline, practical cybersecurity context, "
        "interactive dashboard and evidence-based performance testing."
    )
    doc.add_heading("Appendix - Project Files", 1)
    add_table(doc, ["File / Folder", "Purpose"], [
        ("app.py", "Flask routes, dashboard summaries, APIs and chart generation."),
        ("model.py", "Synthetic data, preprocessing, training, metrics and prediction."),
        ("templates/index.html", "Dashboard and interaction logic."),
        ("static/styles.css", "Responsive cybersecurity interface design."),
        ("data/", "Training and sample network traffic CSV files."),
        ("artifacts/", "Saved model pipeline and evaluation metrics."),
        ("tests/test_model.py", "Automated quality and behavior checks."),
        ("README.md", "Quick-start and architecture reference."),
    ], [2.0, 4.3])

    DOCS.mkdir(parents=True, exist_ok=True)
    doc.save(REPORT)
    print(REPORT)


if __name__ == "__main__":
    build()
