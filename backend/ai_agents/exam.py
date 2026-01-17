from .graph import process_patient

sample = {
    "user_id": "test_user",
    "symptoms": "Chest pain and fatigue",
    "report_text": "Patient age 55, BP 150/90, glucose 200, cholesterol 260, BMI 35, report date 2025-01-10",
    "report_date": "2025-01-10"
}

result = process_patient(sample)

print("\nFINAL RESULT\n")
print(result["risk_level"])
print(result["care_plan"])
print(result["message"])
