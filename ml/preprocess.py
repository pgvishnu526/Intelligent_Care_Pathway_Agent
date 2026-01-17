import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
import joblib
import os

def preprocess_data(heart_path, diabetes_path):
    # Load datasets
    heart_df = pd.read_csv(heart_path)
    diabetes_df = pd.read_csv(diabetes_path)

    # --- HEART DATA ---
    heart = heart_df[['age', 'trestbps', 'chol', 'fbs', 'num']].copy()
    heart.columns = ['age', 'bp', 'chol', 'glucose', 'heart_disease']
    heart['heart_disease'] = heart['heart_disease'].apply(lambda x: 1 if x > 0 else 0)

    heart['bmi'] = np.nan
    heart['diabetes'] = 0

    # --- DIABETES DATA ---
    diab = diabetes_df[['Age', 'BloodPressure', 'Glucose', 'BMI', 'Outcome']].copy()
    diab.columns = ['age', 'bp', 'glucose', 'bmi', 'diabetes']
    diab['chol'] = np.nan
    diab['heart_disease'] = 0

    # --- COMBINE ---
    df = pd.concat([heart, diab], ignore_index=True)

    # Fill missing values
    df['chol'] = df['chol'].fillna(df['chol'].mean())
    df['bmi'] = df['bmi'].fillna(df['bmi'].mean())

    # Features for ML
    features = ['age', 'bp', 'glucose', 'chol', 'bmi']

    # Normalize
    scaler = StandardScaler()
    df[features] = scaler.fit_transform(df[features])

    # Save scaler
    os.makedirs("../backend/models", exist_ok=True)
    joblib.dump(scaler, "../backend/models/scaler.pkl")

    return df

if __name__ == "__main__":
    df = preprocess_data("datasets/heart_disease_uci.csv", "datasets/diabetes.csv")
    df.to_csv("cleaned_data.csv", index=False)
    print("Preprocessing complete → cleaned_data.csv")
