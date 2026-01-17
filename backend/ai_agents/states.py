"""
LangGraph State Definition for Healthcare AI System
"""
from typing import TypedDict, Optional
from datetime import datetime


class PatientState(TypedDict):
    """
    State object that flows through the LangGraph agents.
    Each agent reads from and writes to this state.
    """
    # User identification
    user_id: str
    
    # Input data
    symptoms: Optional[str]
    report_text: Optional[str]
    report_date: Optional[str]  # ISO format date string
    
    # Extracted/Manual vitals
    age: Optional[float]
    bp: Optional[str]  # e.g., "120/80"
    glucose: Optional[float]
    chol: Optional[float]
    bmi: Optional[float]
    
    # ML predictions
    diabetes_risk: Optional[float]
    heart_disease_risk: Optional[float]
    
    # Care planning outputs
    risk_level: Optional[str]  # "low", "medium", "high"
    care_plan: Optional[str]
    needs_hospital: Optional[bool]
    message: Optional[str]
    
    # Report validation
    is_outdated: Optional[bool]
    
    # Metadata for tracking
    processing_errors: Optional[list]
    agent_logs: Optional[list]