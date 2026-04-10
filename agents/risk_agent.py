import logging
import json
from langchain_core.messages import HumanMessage
from .llm_factory import get_llm
from tools.comparison_tools import compare_baseline

logger = logging.getLogger("risk_agent")

def run_risk_agent(state: dict) -> dict:
    """Risk/Critic Agent — challenges assumptions, highlights risks, and requests additional evidence."""
    logger.info("Risk Agent started.")
    llm = get_llm("risk")
    
    data_str = json.dumps(state['metrics'])
    
    # Programmatically call tool
    comparison_res = compare_baseline(data_str)
    
    logger.info(f"Risk Agent received compare_baseline output: {comparison_res[:200]}...")
    
    # Dynamic console print based on actual tool output
    risk_count = comparison_res.count("HIGH RISK")
    if risk_count > 0:
        print(f"[Risk Agent] WARNING: {risk_count} HIGH RISK areas identified from baseline comparison!")
    else:
        print("[Risk Agent] Metrics within acceptable risk tolerances.")

    prompt = f"""You are the Risk/Critic Agent for PurpleMerit.
Your job is to challenge assumptions and highlight risks. Here is the baseline comparison from our tool:
{comparison_res}

Also consider the release notes and known risks:
{state['release_notes']}

Please:
1. Highlight the top critical risks with severity ratings
2. Challenge any optimistic assumptions
3. Request additional evidence where data is insufficient
4. Outline potential mitigations if the situation worsens"""

    response = llm.invoke([HumanMessage(content=prompt)])
    logger.info("Risk Agent completed.")
    return {"risk_analysis": response.content}
