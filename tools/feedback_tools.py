import json
import logging
from collections import Counter

logger = logging.getLogger("feedback_tools")

def analyze_sentiment(feedback_str: str) -> str:
    """Calculates counts of positive, negative, and neutral feedback entries."""
    logger.info("Executing Tool: analyze_sentiment")
    try:
        feedback = json.loads(feedback_str)
        sentiments = [entry.get("sentiment", "unknown") for entry in feedback]
        counts = Counter(sentiments)
        
        total = len(feedback)
        logger.info(f"  Input: {total} feedback entries")
        
        result = {
            "total_entries": total,
            "positive": counts.get("positive", 0),
            "neutral": counts.get("neutral", 0),
            "negative": counts.get("negative", 0),
            "negative_percentage": f"{(counts.get('negative', 0) / total * 100) if total > 0 else 0:.1f}%"
        }
        logger.info(f"  Output: {result}")
        return json.dumps(result, indent=2)
    except Exception as e:
        logger.error(f"Error in analyze_sentiment: {e}")
        return json.dumps({"error": f"Error analyzing feedback: {str(e)}"})

def top_issues(feedback_str: str) -> str:
    """Extracts top negative feedback entries for qualitative overview."""
    logger.info("Executing Tool: top_issues")
    try:
        feedback = json.loads(feedback_str)
        negative_entries = [f"- {f['text']}" for f in feedback if f.get("sentiment") == "negative"]
        
        logger.info(f"  Input: {len(feedback)} entries, {len(negative_entries)} negative")
        
        top_5 = negative_entries[:5]
        result = f"Top reported negative issues ({len(negative_entries)} total):\n" + "\n".join(top_5)
        logger.info(f"  Output: Showing top {len(top_5)} of {len(negative_entries)} negative issues")
        return result
    except Exception as e:
        logger.error(f"Error in top_issues: {e}")
        return f"Error analyzing issues: {str(e)}"
