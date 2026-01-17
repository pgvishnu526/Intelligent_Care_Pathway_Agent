"""
LangGraph Workflow Definition for Healthcare AI System
Orchestrates multi-agent flow with conditional routing.
"""
from langgraph.graph import StateGraph, END
from .states import PatientState
from .agents import (
    document_agent,
    medical_extractor_agent,
    report_freshness_agent,
    ml_risk_agent,
    care_planner_agent,
    notification_agent
)


def should_use_ml(state: PatientState) -> str:
    """
    Conditional routing: Skip ML if report is outdated.
    Returns next node name.
    """
    if state.get("is_outdated", True):
        # Report is old - skip ML, go directly to care planning
        return "care_planner"
    else:
        # Report is fresh - use ML predictions
        return "ml_risk"


def create_healthcare_graph():
    """
    Creates and compiles the LangGraph workflow.
    
    Flow:
    Document → Extractor → Freshness → [ML Risk] → Care Planner → Notification
                                           ↓
                                    (if outdated, skip ML)
    """
    # Initialize the graph with PatientState
    workflow = StateGraph(PatientState)
    
    # Add all agent nodes
    workflow.add_node("document", document_agent)
    workflow.add_node("extractor", medical_extractor_agent)
    workflow.add_node("freshness", report_freshness_agent)
    workflow.add_node("ml_risk", ml_risk_agent)
    workflow.add_node("care_planner", care_planner_agent)
    workflow.add_node("notification", notification_agent)
    
    # Define the flow edges
    workflow.add_edge("document", "extractor")
    workflow.add_edge("extractor", "freshness")
    
    # Conditional routing after freshness check
    workflow.add_conditional_edges(
        "freshness",
        should_use_ml,
        {
            "ml_risk": "ml_risk",      # If report is fresh
            "care_planner": "care_planner"  # If report is outdated
        }
    )
    
    # ML risk always goes to care planner
    workflow.add_edge("ml_risk", "care_planner")
    
    # Care planner goes to notification
    workflow.add_edge("care_planner", "notification")
    
    # Notification is the end
    workflow.add_edge("notification", END)
    
    # Set entry point
    workflow.set_entry_point("document")
    
    # Compile the graph
    app = workflow.compile()
    
    return app


# Create the compiled graph instance
app = create_healthcare_graph()


def process_patient(patient_data: dict) -> PatientState:
    """
    Main entry point for processing patient data.
    
    Args:
        patient_data: Dictionary with patient information
        
    Returns:
        Final PatientState after all agents have processed
    """
    # Initialize state with provided data
    initial_state: PatientState = {
        "user_id": patient_data.get("user_id", "unknown"),
        "symptoms": patient_data.get("symptoms"),
        "report_text": patient_data.get("report_text"),
        "report_date": patient_data.get("report_date"),
        "age": patient_data.get("age"),
        "bp": patient_data.get("bp"),
        "glucose": patient_data.get("glucose"),
        "chol": patient_data.get("chol"),
        "bmi": patient_data.get("bmi"),
        "diabetes_risk": None,
        "heart_disease_risk": None,
        "risk_level": None,
        "care_plan": None,
        "needs_hospital": None,
        "message": None,
        "is_outdated": None,
        "processing_errors": [],
        "agent_logs": []
    }
    
    # Run the graph
    result = app.invoke(initial_state)
    
    return result


def stream_patient_processing(patient_data: dict):
    """
    Stream processing updates for real-time monitoring.
    Yields state after each agent completes.
    """
    initial_state: PatientState = {
        "user_id": patient_data.get("user_id", "unknown"),
        "symptoms": patient_data.get("symptoms"),
        "report_text": patient_data.get("report_text"),
        "report_date": patient_data.get("report_date"),
        "age": patient_data.get("age"),
        "bp": patient_data.get("bp"),
        "glucose": patient_data.get("glucose"),
        "chol": patient_data.get("chol"),
        "bmi": patient_data.get("bmi"),
        "diabetes_risk": None,
        "heart_disease_risk": None,
        "risk_level": None,
        "care_plan": None,
        "needs_hospital": None,
        "message": None,
        "is_outdated": None,
        "processing_errors": [],
        "agent_logs": []
    }
    
    # Stream updates
    for state_update in app.stream(initial_state):
        yield state_update


# Export the main interface
__all__ = ["app", "process_patient", "stream_patient_processing"]