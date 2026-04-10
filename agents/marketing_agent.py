import logging
import json
from langchain_core.messages import HumanMessage
from .llm_factory import get_llm
from tools.feedback_tools import analyze_sentiment, top_issues

logger = logging.getLogger("marketing_agent")

def run_marketing_agent(state: dict) -> dict:
    """Marketing/Comms Agent — assesses messaging, customer perception, and communication actions."""
    logger.info("Marketing Agent started.")
    llm = get_llm("marketing")
    
    feedback_str = json.dumps(state['feedback'])
    
    # Programmatically call tools
    sentiment_res = analyze_sentiment(feedback_str)
    issues_res = top_issues(feedback_str)
    
    logger.info(f"Marketing Agent received sentiment output: {sentiment_res[:200]}...")
    logger.info(f"Marketing Agent received top_issues output: {issues_res[:200]}...")
    
    # Dynamic console print based on actual tool output
    try:
        sentiment_data = json.loads(sentiment_res)
        neg_pct = sentiment_data.get("negative_percentage", "?")
        pos_count = sentiment_data.get("positive", 0)
        total = sentiment_data.get("total_entries", 0)
        pos_pct = f"{(pos_count / total * 100):.0f}%" if total > 0 else "?"
        print(f"[Marketing Agent] Sentiment: {neg_pct} negative, {pos_pct} positive")
    except Exception:
        print("[Marketing Agent] Analyzing customer sentiment...")

    prompt = f"""You are the Marketing/Comms Agent for PurpleMerit.
Here is the sentiment analysis tool output:
{sentiment_res}

Here are the top issues reported by users:
{issues_res}

Assess messaging, customer perception, and suggest a high-level communication stance (internal vs external).
Consider brand impact and provide specific messaging recommendations."""

    response = llm.invoke([HumanMessage(content=prompt)])
    logger.info("Marketing Agent completed.")
    return {"marketing_analysis": response.content}
