import joblib
import numpy as np
import os

# Load model & scaler once (on server start)
MODEL_PATH = os.path.join(os.path.dirname(__file__), "../models/risk_model.pkl")
SCALER_PATH = os.path.join(os.path.dirname(__file__), "../models/scaler.pkl")

model = joblib.load(MODEL_PATH)
scaler = joblib.load(SCALER_PATH)

def predict_risk(age, bp, glucose, chol, bmi):
    """
    Takes raw medical values and returns disease risk probabilities
    """
    # Arrange input
    X = np.array([[age, bp, glucose, chol, bmi]])

    # Scale input
    X_scaled = scaler.transform(X)

    # Predict probabilities
    probs = model.predict_proba(X_scaled)

    diabetes_risk = probs[0][0][1]   # probability of diabetes
    heart_risk = probs[1][0][1]      # probability of heart disease

    return {
        "diabetes_risk": round(float(diabetes_risk), 3),
        "heart_disease_risk": round(float(heart_risk), 3)
    }
