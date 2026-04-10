import json
import logging

logger = logging.getLogger("comparison_tools")

def compare_baseline(data_str: str) -> str:
    """Compares the pre-launch baseline with the latest day of metrics, flagging risk areas that exceed thresholds."""
    logger.info("Executing Tool: compare_baseline")
    try:
        data = json.loads(data_str)
        daily = data.get("daily_metrics", [])
        baseline = data.get("baseline_averages_pre_launch", {})
        
        if not daily:
            logger.warning("compare_baseline: No daily metrics available.")
            return "No daily metrics available for comparison."
            
        recent = daily[-1]
        logger.info(f"  Input: Comparing baseline to latest day ({recent.get('date', 'N/A')})")
        
        risk_areas = []
        for key, pre_value in baseline.items():
            if key in recent:
                post_value = recent[key]
                if pre_value != 0:
                    delta = ((post_value - pre_value) / pre_value) * 100
                else:
                    delta = 0
                
                # Risk criteria — negative metrics should not increase >20%
                if key in ["api_latency_p95_ms", "error_rate", "support_tickets", "churn_rate"] and delta > 20:
                    risk_areas.append(f"HIGH RISK: {key} increased by {delta:.1f}% ({pre_value} -> {post_value})")
                # Positive metrics should not decrease >10%
                elif key in ["activation_rate", "dau", "retention_d1"] and delta < -10:
                    risk_areas.append(f"HIGH RISK: {key} dropped by {abs(delta):.1f}% ({pre_value} -> {post_value})")

        result = "Cross-reference Baseline vs Latest Day:\n"
        if risk_areas:
            result += "\n".join(risk_areas)
            logger.info(f"  Output: {len(risk_areas)} HIGH RISK areas identified")
        else:
            result += "All metrics within normal risk tolerances compared to baseline."
            logger.info("  Output: All metrics within acceptable tolerances.")
        return result
    except Exception as e:
        logger.error(f"Error in compare_baseline: {e}")
        return f"Error comparing to baseline: {str(e)}"
