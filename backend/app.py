from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
from typing import Optional
import os
import shutil
import uuid
from datetime import datetime
from bson import ObjectId

# ------------------ SERVICES ------------------

from services.ml_service import predict_risk
from services.pdf_service import extract_text_from_pdf

# MongoDB
from database.mongodb import reports_collection, results_collection

# Auth routes
from routes.auth_routes import router as auth_router

# LangGraph
from ai_agents.graph import process_patient

# ------------------ APP ------------------

app = FastAPI(title="Intelligent Care Pathway Orchestration API")
app.include_router(auth_router)

# ------------------ ML ONLY ENDPOINT ------------------

class PatientData(BaseModel):
    age: float
    bp: float
    glucose: float
    chol: float
    bmi: float


@app.post("/predict_risk")
def predict(data: PatientData):
    return predict_risk(
        data.age,
        data.bp,
        data.glucose,
        data.chol,
        data.bmi
    )

# ------------------ CARE PATHWAY INPUT MODEL ------------------

class CarePathwayInput(BaseModel):
    user_id: Optional[str] = "anonymous"
    symptoms: Optional[str] = None
    report_text: Optional[str] = None
    report_date: Optional[str] = None

    age: Optional[float] = None
    bp: Optional[float] = None
    glucose: Optional[float] = None
    chol: Optional[float] = None
    bmi: Optional[float] = None


# ------------------ CARE PATHWAY (JSON INPUT) ------------------

@app.post("/run_care_pathway")
def run_care_pathway(data: CarePathwayInput):
    result = process_patient(data.dict())

    return {
        "risk_level": result.get("risk_level"),
        "needs_hospital": result.get("needs_hospital"),
        "diabetes_risk": result.get("diabetes_risk"),
        "heart_disease_risk": result.get("heart_disease_risk"),
        "care_plan": result.get("care_plan"),
        "message": result.get("message"),
        "agent_logs": result.get("agent_logs"),
        "errors": result.get("processing_errors"),
    }


# ------------------ CARE PATHWAY (PDF INPUT) ------------------

@app.post("/run_care_pathway_with_pdf")
async def run_care_pathway_with_pdf(
    file: UploadFile = File(...),
    user_id: str = "anonymous",
    symptoms: Optional[str] = None,
    age: Optional[float] = None,
    bp: Optional[float] = None,
    glucose: Optional[float] = None,
    chol: Optional[float] = None,
    bmi: Optional[float] = None
):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    os.makedirs("temp", exist_ok=True)
    temp_filename = f"{uuid.uuid4()}.pdf"
    file_path = os.path.join("temp", temp_filename)

    try:
        # Save PDF
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Extract text
        report_text = extract_text_from_pdf(file_path)

        if not report_text.strip():
            raise HTTPException(
                status_code=400,
                detail="No extractable text found. Upload a text-based or OCR-readable PDF."
            )

        patient_data = {
            "user_id": user_id,
            "symptoms": symptoms,
            "report_text": report_text,
            "age": age,
            "bp": bp,
            "glucose": glucose,
            "chol": chol,
            "bmi": bmi
        }

        result = process_patient(patient_data)

        # Handle user_id (valid ObjectId or "anonymous")
        user_obj_id = user_id
        if user_id != "anonymous":
            try:
                user_obj_id = ObjectId(user_id)
            except Exception:
                pass

        # ------------------ STORE REPORT ------------------
        report_doc = {
            "user_id": user_obj_id,
            "filename": file.filename,
            "report_text": report_text,
            "uploaded_at": datetime.utcnow()
        }
        reports_collection.insert_one(report_doc)

        # ------------------ STORE RESULT ------------------
        result_doc = {
            "user_id": user_obj_id,
            "risk_level": result.get("risk_level"),
            "needs_hospital": result.get("needs_hospital"),
            "diabetes_risk": result.get("diabetes_risk"),
            "heart_disease_risk": result.get("heart_disease_risk"),
            "care_plan": result.get("care_plan"),
            "created_at": datetime.utcnow()
        }
        results_collection.insert_one(result_doc)

        return {
            "risk_level": result.get("risk_level"),
            "needs_hospital": result.get("needs_hospital"),
            "diabetes_risk": result.get("diabetes_risk"),
            "heart_disease_risk": result.get("heart_disease_risk"),
            "care_plan": result.get("care_plan"),
            "message": result.get("message"),
            "agent_logs": result.get("agent_logs"),
            "errors": result.get("processing_errors"),
        }

    finally:
        # Always clean temp file
        if os.path.exists(file_path):
            os.remove(file_path)


# ------------------ ROOT ------------------

@app.get("/")
def root():
    return {"message": "AI Care Pathway API is running"}
