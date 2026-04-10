import json
import logging

logger = logging.getLogger("metric_tools")

def aggregate_metrics(data_str: str) -> str:
    """Takes metrics JSON data as string, calculates averages, trends, and % changes vs baseline."""
    logger.info("Executing Tool: aggregate_metrics")
    try:
        data = json.loads(data_str)
        daily = data.get("daily_metrics", [])
        baseline = data.get("baseline_averages_pre_launch", {})
        
        if not daily:
            logger.warning("aggregate_metrics: No daily metrics found.")
            return json.dumps({"error": "No daily metrics found."})
            
        recent = daily[-1]
        logger.info(f"  Input: {len(daily)} days of data, latest date: {recent.get('date', 'N/A')}")
        
        # Calculate % changes compared to baseline
        changes = {}
        for key, pre_value in baseline.items():
            if key in recent:
                post_value = recent[key]
                if pre_value != 0:
                    delta = ((post_value - pre_value) / pre_value) * 100
                else:
                    delta = 0
                changes[key] = f"{delta:+.1f}%"
                
        result = {
            "latest_metrics": recent,
            "vs_baseline_changes": changes,
            "days_analyzed": len(daily)
        }
        logger.info(f"  Output: {len(changes)} metrics compared, {len(daily)} days analyzed")
        return json.dumps(result, indent=2)
    except Exception as e:
        logger.error(f"Error in aggregate_metrics: {e}")
        return json.dumps({"error": f"Error analyzing metrics: {str(e)}"})

def detect_anomalies(data_str: str) -> str:
    """Detects metric spikes (>50% increase) or drops (>50% decrease) compared to baseline using ratio thresholds."""
    logger.info("Executing Tool: detect_anomalies")
    try:
        data = json.loads(data_str)
        daily = data.get("daily_metrics", [])
        baseline = data.get("baseline_averages_pre_launch", {})
        
        if not daily:
            logger.warning("detect_anomalies: No daily metrics found.")
            return "No daily metrics found."
            
        recent = daily[-1]
        anomalies = []
        
        for key, post_value in recent.items():
            if key == "date": continue
            pre_value = baseline.get(key)
            if pre_value is not None and pre_value != 0:
                change_ratio = post_value / pre_value
                if change_ratio > 1.5:  # Over 50% spike
                    anomalies.append(f"Spike detected in {key}: {pre_value} -> {post_value} (+{(change_ratio-1)*100:.0f}%)")
                elif change_ratio < 0.5: # Over 50% drop
                    anomalies.append(f"Drop detected in {key}: {pre_value} -> {post_value} (-{(1-change_ratio)*100:.0f}%)")
                    
        if anomalies:
            result = "Anomalies detected:\n" + "\n".join(anomalies)
            logger.info(f"  Output: {len(anomalies)} anomalies found: {anomalies}")
        else:
            result = "No major anomalies detected."
            logger.info("  Output: No anomalies detected.")
        return result
    except Exception as e:
        logger.error(f"Error in detect_anomalies: {e}")
        return f"Error detecting anomalies: {str(e)}"
