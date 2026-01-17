"""
LangGraph Agents for Intelligent Care Pathway Orchestration Agent
Production-grade, medically safe, ML + LLM hybrid agent system
"""

import os
from datetime import datetime
from typing import Dict
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser


from .states import PatientState
from services.ml_service import predict_risk

# Load environment variables
load_dotenv()

# ----------------- LLM Loader -----------------
def get_llm():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("❌ GEMINI_API_KEY not found in .env")

    return ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        temperature=0.8,
        max_tokens=4096,
        google_api_key=api_key
    )

# ----------------- Agent 1: Document Agent -----------------
def document_agent(state: PatientState) -> PatientState:
    state.setdefault("agent_logs", []).append({
        "agent": "document_agent",
        "time": datetime.now().isoformat(),
        "action": "Document received"
    })
    return state


# ----------------- Agent 2: Medical Extractor -----------------
class MedicalExtraction(BaseModel):
    age: float
    bp: str
    glucose: float
    chol: float
    bmi: float
    report_date: str


def medical_extractor_agent(state: PatientState) -> PatientState:
    report_text = state.get("report_text")

    if not report_text:
        state.setdefault("agent_logs", []).append({
            "agent": "medical_extractor_agent",
            "action": "Using manual inputs only"
        })
        return state

    llm = get_llm()
    parser = PydanticOutputParser(pydantic_object=MedicalExtraction)

    prompt = ChatPromptTemplate.from_messages([
        ("system", """
Extract medical data from the report.
If missing, use safe defaults.
{format_instructions}
"""),
        ("user", "{text}")
    ])

    chain = prompt | llm | parser
    result = chain.invoke({
        "text": report_text,
        "format_instructions": parser.get_format_instructions()
    })

    # Function to safe convert
    def to_float(val):
        try:
            return float(val)
        except:
            return None

    # Merge with state (manual overrides)
    for field in ["age", "bp", "glucose", "chol", "bmi", "report_date"]:
        if state.get(field) is None:
            raw_val = getattr(result, field)
            
            # Special handling for numeric fields
            if field in ["age", "glucose", "chol", "bmi"]:
                state[field] = to_float(raw_val)
            else:
                state[field] = raw_val

    # Convert BP "120/80" → 120
    if isinstance(state.get("bp"), str) and "/" in state["bp"]:
        try:
            state["bp"] = float(state["bp"].split("/")[0])
        except:
            state["bp"] = 120.0
    elif state.get("bp"): # Try to convert if it's just a number string
         state["bp"] = to_float(state["bp"]) or 120.0

    state.setdefault("agent_logs", []).append({
        "agent": "medical_extractor_agent",
        "action": "Medical data extracted"
    })

    return state


# ----------------- Agent 3: Freshness Checker -----------------
from dateutil import parser

# ... (rest of imports)

# ----------------- Agent 3: Freshness Checker -----------------
def report_freshness_agent(state: PatientState) -> PatientState:
    try:
        # Robust parsing for formats like "January 17, 2026", "2026-01-17", etc.
        date = parser.parse(state.get("report_date"))
        months = (datetime.now() - date).days / 30
        state["is_outdated"] = months > 12
    except:
        # Only flag if date is genuinely unparseable or missing
        state["is_outdated"] = True

    state.setdefault("agent_logs", []).append({
        "agent": "report_freshness_agent",
        "is_outdated": state["is_outdated"],
        "parsed_date": str(date) if 'date' in locals() else "Failed"
    })
    return state


# ----------------- Agent 4: ML Risk Agent -----------------
def ml_risk_agent(state: PatientState) -> PatientState:

    # Skip ML if outdated
    if state.get("is_outdated"):
        state.setdefault("agent_logs", []).append({
            "agent": "ml_risk_agent",
            "action": "Skipped (outdated report)"
        })
        return state

    required = ["age", "bp", "glucose", "chol", "bmi"]
    if any(state.get(x) is None for x in required):
        return state

    result = predict_risk(
        state["age"],
        state["bp"],
        state["glucose"],
        state["chol"],
        state["bmi"]
    )

    state["diabetes_risk"] = result["diabetes_risk"]
    state["heart_disease_risk"] = result["heart_disease_risk"]

    state.setdefault("agent_logs", []).append({
        "agent": "ml_risk_agent",
        "predictions": result
    })

    return state


# ----------------- Agent 5: Care Planner -----------------
class CarePlan(BaseModel):
    risk_level: str
    needs_hospital: bool
    care_plan: str


def care_planner_agent(state: PatientState) -> PatientState:
    # ----------------- Check for Outdated Report -----------------
    if state.get("is_outdated"):
        state["risk_level"] = "Undetermined (Outdated Report)"
        state["needs_hospital"] = True
        state["care_plan"] = """⚠️ **REPORT OUTDATED**

Your medical report is more than 1 year old. Health conditions change over time, so this data may not reflect your current status.

**Action Required:**
* Please visit a doctor or diagnostic lab to get a fresh test report.
* Upload a recent report (less than 12 months old) for an accurate analysis.

*This system prevents generating medical advice on outdated data for your safety.*"""
        
        state.setdefault("agent_logs", []).append({
            "agent": "care_planner_agent",
            "action": "Blocked: Report is outdated"
        })
        return state

    llm = get_llm()
    parser = PydanticOutputParser(pydantic_object=CarePlan)

    context = f"""
Age: {state.get('age')}
BP: {state.get('bp')}
Glucose: {state.get('glucose')}
Cholesterol: {state.get('chol')}
BMI: {state.get('bmi')}
Diabetes Risk: {state.get('diabetes_risk')}
Heart Risk: {state.get('heart_disease_risk')}
Report outdated: {state.get('is_outdated')}
Symptoms: {state.get('symptoms')}
"""

    prompt = ChatPromptTemplate.from_messages([
        ("system", """
You are a compassionate, friendly, and reassuring medical assistant AI.
Your goal is to explain health risks to a NON-MEDICAL user in simple, plain English.

GUIDELINES:
1. Tone: Calm, supportive, not alarming. Use emojis for readability.
2. Structure:
   - **Risk Assessment**: Simple explanation of user's current status.
   - **What This Means**: Explain why they might be at risk (e.g., "High blood pressure puts stress on your heart").
   - **📅 7-Day Health Plan**: A concrete, day-by-day plan covering:
     * Diet (foods to eat/avoid)
     * Activity (light exercises)
     * Lifestyle (stress, sleep)
     * Monitoring (vitals to check)
   - **Disclaimer**: MUST end with "⚠️ This is not medical advice. Always consult a doctor."

3. Formatting:
   - Use Markdown lists and bold text.
   - Do NOT use complex medical jargon (e.g., instead of "hypertension", say "high blood pressure").
   - If the user is "High Risk", be urgent but kind (e.g., "It is very important to see a doctor soon").

{format_instructions}
"""),
        ("user", """
Patient Data:
{context}

Generate a user-friendly care plan now.
""")
    ])

    chain = prompt | llm | parser
    result = chain.invoke({
        "context": context,
        "format_instructions": parser.get_format_instructions()
    })

    state["risk_level"] = result.risk_level
    state["needs_hospital"] = result.needs_hospital
    state["care_plan"] = result.care_plan

    return state


# ----------------- Agent 6: Notification -----------------
def notification_agent(state: PatientState) -> PatientState:
    if state.get("needs_hospital"):
        state["message"] = "⚠️ High health risk detected. Please visit a hospital immediately.\n\n" + state["care_plan"]
    else:
        state["message"] = "✅ Health stable.\n\n" + state["care_plan"]

    return state
