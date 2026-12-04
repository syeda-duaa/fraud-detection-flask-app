# Fraud Detection Web App

A Flask front end for the fraud model: enter a transaction, get a risk score and an approve / flag / block decision.

<p>
  <a href="https://syeda-duaa-evanta-cloud-run.hf.space"><img alt="Live app" src="https://img.shields.io/badge/live%20app-hugging%20face%20spaces-0f766e?style=flat-square&logo=huggingface&logoColor=white"></a>
  <img alt="Python" src="https://img.shields.io/badge/Python-3.10-3776AB?style=flat-square&logo=python&logoColor=white">
  <img alt="Flask" src="https://img.shields.io/badge/Flask-000000?style=flat-square&logo=flask&logoColor=white">
  <img alt="scikit-learn" src="https://img.shields.io/badge/scikit--learn-F7931E?style=flat-square&logo=scikitlearn&logoColor=white">
  <img alt="Docker" src="https://img.shields.io/badge/Docker-2496ED?style=flat-square&logo=docker&logoColor=white">
  <a href="https://github.com/syeda-duaa/fraud-detection-flask-app/blob/main/LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-green?style=flat-square"></a>
</p>

> **Note on the demo:** the Space sleeps on free-tier infrastructure. If the link shows a "building" screen, it is waking — give it a few seconds and reload. The Space is also named `evanta-cloud-run`, a leftover from the hosting experiment; the app inside it is this one.

## How a request is scored

```mermaid
sequenceDiagram
  participant U as User form
  participant A as Flask app
  participant S as Scaler
  participant I as Isolation Forest
  participant R as Risk model

  U->>A: amount, hour
  A->>A: expand to full feature vector
  A->>S: raw features
  S-->>A: scaled values
  A->>A: compute PCA magnitude
  A->>I: scaled features
  I-->>A: anomaly score
  A->>R: features + magnitude + anomaly
  R-->>A: probability
  A-->>U: score, risk level, decision
```

## The four steps

```mermaid
flowchart TD
  A[Form input: amount, hour] --> B[STEP 1<br/>Scale using fitted scaler]
  B --> C[STEP 2<br/>PCA magnitude<br/>sqrt of sum of squared PCA components]
  C --> D[STEP 3<br/>Anomaly score<br/>negative isolation-forest decision function]
  D --> E[STEP 4<br/>Risk model predict_proba]
  E --> F{Compare to thresholds}
  F -->|score >= block| G[Block]
  F -->|score >= flag| H[Flag]
  F -->|below flag| I[Approve]

  style F fill:#0f766e,color:#fff
  style G fill:#9a3412,color:#fff
```

Two thresholds are baked into the saved artifact (`flag_threshold`, `block_threshold`), so the decision boundary is a property of the model bundle rather than a magic number in the route handler.

The isolation forest contributes an **unsupervised** signal: it flags transactions that look unlike the training distribution, which is a different question from "does this look like known fraud". Combining the two is why the artifact holds three models rather than one.

## Run it

```bash
git clone https://github.com/syeda-duaa/fraud-detection-flask-app.git
cd fraud-detection-flask-app
pip install -r requirements.txt
python app.py
# http://127.0.0.1:10000
```

Or with Docker:

```bash
docker build -t fraud-flask .
docker run -p 10000:10000 fraud-flask
```

## Notes

- **The model bundle is committed** (`fraud_detection_model.joblib`, ~858 KB) so the app runs without a training step. That is fine for a demo and wrong for production — a model should be pulled from a registry, not from git.
- **The scaler drives the schema.** `scaler.feature_names_in_` decides which columns exist, and the risk model's `feature_names_in_` decides their order. Getting that order wrong silently degrades predictions rather than raising, which is why the code is explicit about it.
- **This is the demo front end**, not the full training pipeline. Training, evaluation, cost sensitivity and SHAP live in [fraud-detection](https://github.com/syeda-duaa/fraud-detection).

## Structure

```
fraud-detection-flask-app/
├── app.py                        # Flask route, feature assembly, decision logic
├── fraud_detection_model.joblib  # scaler + isolation forest + risk model + thresholds
├── templates/index.html
├── static/style.css
├── Dockerfile
└── requirements.txt
```

## Author

[Syeda Dua Bukhari](https://github.com/syeda-duaa) — [portfolio](https://syeda-duaa.github.io) · [LinkedIn](https://www.linkedin.com/in/syeda-duaa-bukhari-783911352/)
