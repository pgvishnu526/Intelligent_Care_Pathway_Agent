import pandas as pd
import joblib
from sklearn.metrics import classification_report

def evaluate():
    model = joblib.load("../backend/models/risk_model.pkl")
    X_test = pd.read_csv("X_test.csv")
    y_test = pd.read_csv("y_test.csv")

    y_pred = model.predict(X_test)

    print("\n--- Diabetes Prediction Report ---")
    print(classification_report(y_test["diabetes"], y_pred[:, 0]))

    print("\n--- Heart Disease Prediction Report ---")
    print(classification_report(y_test["heart_disease"], y_pred[:, 1]))

if __name__ == "__main__":
    evaluate()
