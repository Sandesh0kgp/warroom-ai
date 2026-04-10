import logging
from typing import TypedDict, List, Dict, Any
from langgraph.graph import StateGraph, START, END

from agents.pm_agent import run_pm_agent
from agents.data_agent import run_data_agent
from agents.marketing_agent import run_marketing_agent
from agents.risk_agent import run_risk_agent
from agents.decision_node import run_decision_node

logger = logging.getLogger("graph")

class WarRoomState(TypedDict):
    # Inputs
    metrics: dict
    feedback: list
    release_notes: str

    # Agent outputs
    pm_analysis: str
    data_analysis: str
    marketing_analysis: str
    risk_analysis: str

    # Final outputs
    decision: str
    rationale: dict
    risk_register: list
    action_plan: list
    communication_plan: dict
    confidence_score: float

def build_graph():
    logger.info("Building LangGraph representation.")
    workflow = StateGraph(WarRoomState)
    
    # Add nodes
    workflow.add_node("pm", run_pm_agent)
    workflow.add_node("data", run_data_agent)
    workflow.add_node("marketing", run_marketing_agent)
    workflow.add_node("risk", run_risk_agent)
    workflow.add_node("decision", run_decision_node)
    
    # Define edges
    # We run the 4 agents in parallel
    workflow.add_edge(START, "pm")
    workflow.add_edge(START, "data")
    workflow.add_edge(START, "marketing")
    workflow.add_edge(START, "risk")
    
    # Wait for all 4 to finish before decision
    workflow.add_edge("pm", "decision")
    workflow.add_edge("data", "decision")
    workflow.add_edge("marketing", "decision")
    workflow.add_edge("risk", "decision")
    
    workflow.add_edge("decision", END)
    
    return workflow.compile()
