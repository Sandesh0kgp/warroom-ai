import logging
import json
from langchain_core.messages import HumanMessage
from .llm_factory import get_llm
from tools.metric_tools import aggregate_metrics, detect_anomalies

logger = logging.getLogger("data_agent")

def run_data_agent(state: dict) -> dict:
    """Data Analyst Agent — analyses quantitative metrics, trends, anomalies, and confidence."""
    logger.info("Data Agent started.")
    llm = get_llm("data")
    
    data_str = json.dumps(state['metrics'])
    
    # Programmatically call tools
    agg_res = aggregate_metrics(data_str)
    anom_res = detect_anomalies(data_str)
    
    logger.info(f"Data Agent received aggregate_metrics output: {agg_res[:200]}...")
    logger.info(f"Data Agent received detect_anomalies output: {anom_res[:200]}...")
    
    # Dynamic console print based on tool output
    if "Spike" in anom_res or "Drop" in anom_res:
        print(f"[Data Agent] Anomalies detected in metrics!")
    else:
        print("[Data Agent] No major anomalies — metrics within expected range.")

    prompt = f"""You are the Data Analyst for PurpleMerit.
Here is the aggregated metrics tool output:
{agg_res}

Here are the detected anomalies from our anomaly detection tool:
{anom_res}

Analyze these quantitative metrics, trends, anomalies, and your confidence level in the data. 
Provide a data-driven outlook with specific numbers and percentage changes."""

    response = llm.invoke([HumanMessage(content=prompt)])
    logger.info("Data Agent completed.")
    return {"data_analysis": response.content}
