import logging
import json
from langchain_core.messages import HumanMessage
from .llm_factory import get_llm

logger = logging.getLogger("decision_node")

def run_decision_node(state: dict) -> dict:
    """Final Orchestrator — synthesizes all agent outputs into a structured decision."""
    logger.info("Decision Node started.")
    print("[Decision Node] Synthesizing all agent inputs...")
    llm = get_llm("orchestrator")
    
    prompt = f"""You are the final Orchestrator for the PurpleMerit War Room.
Synthesize the analysis from your team into a final structured decision.

===== PM Analysis =====
{state.get('pm_analysis', 'None')}

===== Data Analyst Analysis =====
{state.get('data_analysis', 'None')}

===== Marketing Analysis =====
{state.get('marketing_analysis', 'None')}

===== Risk Analysis =====
{state.get('risk_analysis', 'None')}

Based on the above, make a final decision: "Proceed", "Pause", or "Roll Back".
You must return your output ONLY as a valid JSON object matching this schema exactly:
{{
  "decision": "Proceed|Pause|Roll Back",
  "rationale": {{
    "key_drivers": ["reason 1 with metric references", "reason 2"],
    "feedback_summary": "short summary of user sentiment"
  }},
  "risk_register": [
    {{"risk": "risk description", "severity": "High|Medium|Low", "mitigation": "mitigation plan"}}
  ],
  "action_plan": [
    {{"action": "action description", "owner": "Engineering|Product|Marketing|Support|Legal", "timeline": "24h|48h"}}
  ],
  "communication_plan": {{
    "internal": "internal message guidance",
    "external": "external message guidance"
  }},
  "confidence_score": 0.85
}}

Return only the raw JSON. No markdown backticks, no comments."""

    response = llm.invoke([HumanMessage(content=prompt)])
    content = response.content.strip()
    
    # Cleanup markdown formatting if LLM wraps in code fences
    if content.startswith("```json"):
        content = content[7:]
    if content.startswith("```"):
        content = content[3:]
    if content.endswith("```"):
        content = content[:-3]
        
    try:
        parsed_json = json.loads(content.strip())
        logger.info("Decision Node completed successfully.")
        logger.info(f"Final Decision: {parsed_json.get('decision', 'UNKNOWN')}")
        logger.info(f"Confidence Score: {parsed_json.get('confidence_score', 'N/A')}")
        return parsed_json
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse JSON from orchestrator: {e}\nRaw output: {content}")
        return {"error": "Failed to parse JSON", "raw_output": content}
