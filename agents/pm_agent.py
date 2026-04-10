import logging
import json
from langchain_core.messages import HumanMessage
from .llm_factory import get_llm
from tools.metric_tools import aggregate_metrics

logger = logging.getLogger("pm_agent")

def run_pm_agent(state: dict) -> dict:
    """Product Manager Agent — defines success criteria, user impact, and go/no-go framing."""
    logger.info("PM Agent started.")
    llm = get_llm("pm")
    
    # Programmatically call tool — aggregate metrics for PM framing
    data_str = json.dumps(state['metrics'])
    agg_res = aggregate_metrics(data_str)
    logger.info(f"PM Agent received aggregate_metrics output: {agg_res[:200]}...")
    
    print("[PM Agent] Analyzing user impact & success criteria...")
    
    prompt = f"""You are the Product Manager (PM) for PurpleMerit's PurplePay Integration launch.

Here is the aggregated metrics summary from our tool:
{agg_res}

Here are the release notes:
{state['release_notes']}

Your task:
1. Define the key success criteria for this launch (activation rate, retention, error rate thresholds)
2. Summarize user impact based on the metric trends
3. Provide your preliminary go/no-go framing

Be concise and data-driven. Reference specific metrics in your analysis."""

    response = llm.invoke([HumanMessage(content=prompt)])
    logger.info("PM Agent completed.")
    return {"pm_analysis": response.content}
