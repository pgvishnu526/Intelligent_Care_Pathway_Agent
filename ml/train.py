import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.multioutput import MultiOutputClassifier
from sklearn.model_selection import train_test_split
import joblib
import os

def train_model(data_path):
    df = pd.read_csv(data_path)

    X = df[['age', 'bp', 'glucose', 'chol', 'bmi']]
    y = df[['diabetes', 'heart_disease']]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    base_model = RandomForestClassifier(n_estimators=200, max_depth=6)
    model = MultiOutputClassifier(base_model)
    model.fit(X_train, y_train)

    os.makedirs("../backend/models", exist_ok=True)
    joblib.dump(model, "../backend/models/risk_model.pkl")

    X_test.to_csv("X_test.csv", index=False)
    y_test.to_csv("y_test.csv", index=False)

    print("Model trained and saved → risk_model.pkl")

if __name__ == "__main__":
    train_model("cleaned_data.csv")
