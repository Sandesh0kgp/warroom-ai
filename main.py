import json
import logging
import os
import time
from graph.warroom_graph import build_graph

def setup_logging():
    """Configure logging to write detailed traces to output/trace.log."""
    os.makedirs("output", exist_ok=True)
    
    logger = logging.getLogger()
    logger.setLevel(logging.INFO)
    
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    
    # File Handler — captures everything for traceability
    fh = logging.FileHandler('output/trace.log', mode='w')
    fh.setLevel(logging.INFO)
    fh.setFormatter(formatter)
    logger.addHandler(fh)
    
    return logger

def main():
    logger = setup_logging()
    print("\n" + "="*60)
    print("  PurpleMerit War Room - Multi-Agent Decision System")
    print("="*60)
    print("[Orchestrator] Starting War Room...\n")
    logger.info("="*60)
    logger.info("Starting War Room AI Execution.")
    logger.info("="*60)
    
    # Load Mock Data
    try:
        with open('data/metrics.json', 'r') as f:
            metrics = json.load(f)
        with open('data/feedback.json', 'r') as f:
            feedback = json.load(f)
        with open('data/release_notes.md', 'r') as f:
            release_notes = f.read()
            
        logger.info("Successfully loaded mock data files.")
        logger.info(f"  Metrics: {len(metrics.get('daily_metrics', []))} days of time-series data")
        logger.info(f"  Feedback: {len(feedback)} user entries")
        logger.info(f"  Release notes: {len(release_notes)} chars")
    except Exception as e:
        logger.error(f"Failed to load data files: {e}")
        print(f"[ERROR] Failed to load data: {e}")
        return

    # Initialize State
    state = {
        "metrics": metrics,
        "feedback": feedback,
        "release_notes": release_notes
    }

    # Build and Run Graph
    logger.info("Compiling LangGraph StateGraph...")
    try:
        graph = build_graph()
        
        logger.info("Invoking Graph (parallel agent execution)...")
        start_time = time.time()
        final_state = graph.invoke(state)
        end_time = time.time()
        
        elapsed = end_time - start_time
        logger.info(f"Graph execution completed in {elapsed:.2f} seconds.")
        print(f"\n[Orchestrator] Graph completed in {elapsed:.1f}s")
    except Exception as e:
        logger.error(f"Execution failed during graph invocation: {e}")
        print(f"\n[ERROR] Execution failed: {e}")
        return

    # Extract structured output
    result_keys = ["decision", "rationale", "risk_register", "action_plan", "communication_plan", "confidence_score"]
    
    if "error" in final_state:
        final_output = final_state
    else:
        final_output = {key: final_state.get(key) for key in result_keys if key in final_state}
        
        if not final_output.get("decision"):
            logger.warning("Decision keys not found in top-level state, attempting fallback extraction.")

    # Save output
    try:
        with open('output/output.json', 'w') as f:
            json.dump(final_output, f, indent=2)
        logger.info("Saved final structured decision to output/output.json")
    except Exception as e:
        logger.error(f"Failed to save output.json: {e}")
        
    # Print final result to terminal
    decision = final_output.get('decision', 'UNKNOWN')
    confidence = final_output.get('confidence_score', 'N/A')
    print(f"\n{'='*60}")
    print(f"  [DECISION] -> {decision}")
    print(f"  [CONFIDENCE] -> {confidence}")
    print(f"{'='*60}")
    print("  [OK] Saved output to output/output.json")
    print("  [OK] Saved trace to output/trace.log")
    print(f"{'='*60}\n")

if __name__ == "__main__":
    main()
