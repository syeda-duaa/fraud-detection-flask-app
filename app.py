from flask import Flask, render_template, request
import pandas as pd
import numpy as np
import joblib

app = Flask(__name__)

# ---- Load model artifacts ----
artifacts = joblib.load("fraud_detection_model.joblib")

scaler = artifacts["scaler"]
iso_forest = artifacts["isolation_forest"]
risk_model = artifacts["risk_model"]
pca_features = artifacts["pca_features"]
flag_threshold = artifacts["flag_threshold"]
block_threshold = artifacts["block_threshold"]

# 1. Scaler wants raw features
scaler_features = scaler.feature_names_in_.tolist()
# 2. Risk Model wants everything + magnitude + anomaly_score
risk_features = risk_model.feature_names_in_.tolist()

@app.route("/", methods=["GET", "POST"])
def home():
    result = None

    if request.method == "POST":
        try:
            # --- STEP 1: Capture and Scale ---
            amount = float(request.form.get("amount", 0))
            hour = int(request.form.get("hour", 0))
            time_value = hour * 3600

            data = {col: 0.0 for col in scaler_features}
            if "Amount" in data: data["Amount"] = amount
            if "Time" in data: data["Time"] = time_value

            input_df = pd.DataFrame([data])[scaler_features]
            scaled_array = scaler.transform(input_df)
            df = pd.DataFrame(scaled_array, columns=scaler_features)

            # --- STEP 2: Calculate PCA Magnitude ---
            existing_pca = [f for f in pca_features if f in df.columns]
            df["pca_magnitude"] = np.sqrt(np.sum(df[existing_pca] ** 2, axis=1))

            # --- STEP 3: Calculate Anomaly Score ---
            # Note: Isolation Forest usually only needs the scaled features or specific ones. 
            # We align it to its specific fit-time features.
            iso_input_features = iso_forest.feature_names_in_.tolist()
            df["anomaly_score"] = -iso_forest.decision_function(df[iso_input_features])

            # --- STEP 4: Final Risk Prediction ---
            # Ensure the order is EXACTLY what the risk_model expects
            final_input = df[risk_features]
            risk_score = risk_model.predict_proba(final_input)[:, 1][0]

            # --- STEP 5: Logic ---
            if risk_score >= block_threshold:
                decision, risk_level = "🚫 Block Transaction", "high"
            elif risk_score >= flag_threshold:
                decision, risk_level = "⚠️ Flag Transaction", "medium"
            else:
                decision, risk_level = "✅ Approve Transaction", "low"

            result = {
                "score": round(float(risk_score), 4),
                "risk_level": risk_level,
                "decision": decision
            }

        except Exception as e:
            result = f"Error processing request: {str(e)}"

    return render_template("index.html", result=result)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
