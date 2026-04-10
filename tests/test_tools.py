import json
import pytest
from tools.metric_tools import aggregate_metrics, detect_anomalies
from tools.feedback_tools import analyze_sentiment, top_issues
from tools.comparison_tools import compare_baseline


# ── Fixtures ──────────────────────────────────────────────────

@pytest.fixture
def sample_metrics():
    """Normal metrics — no anomalies expected."""
    return json.dumps({
        "baseline_averages_pre_launch": {"dau": 1000, "error_rate": 0.01},
        "daily_metrics": [{"date": "2026-04-01", "dau": 1200, "error_rate": 0.012}]
    })

@pytest.fixture
def anomalous_metrics():
    """Metrics with clear spikes — anomalies expected."""
    return json.dumps({
        "baseline_averages_pre_launch": {
            "dau": 1000,
            "error_rate": 0.01,
            "support_tickets": 100,
            "api_latency_p95_ms": 200
        },
        "daily_metrics": [{
            "date": "2026-04-07",
            "dau": 800,
            "error_rate": 0.08,       # 8x spike → anomaly
            "support_tickets": 900,    # 9x spike → anomaly
            "api_latency_p95_ms": 850  # 4.25x spike → anomaly
        }]
    })

@pytest.fixture
def empty_metrics():
    """Edge case — empty daily metrics."""
    return json.dumps({
        "baseline_averages_pre_launch": {"dau": 1000},
        "daily_metrics": []
    })

@pytest.fixture
def sample_feedback():
    return json.dumps([
        {"sentiment": "positive", "text": "Good"},
        {"sentiment": "negative", "text": "Bad"},
        {"sentiment": "neutral", "text": "Okay"}
    ])

@pytest.fixture
def empty_feedback():
    return json.dumps([])

@pytest.fixture
def all_negative_feedback():
    return json.dumps([
        {"sentiment": "negative", "text": "Terrible"},
        {"sentiment": "negative", "text": "Awful"},
        {"sentiment": "negative", "text": "Broken"}
    ])


# ── aggregate_metrics tests ──────────────────────────────────

def test_aggregate_metrics_happy_path(sample_metrics):
    res = aggregate_metrics(sample_metrics)
    parsed = json.loads(res)
    assert "latest_metrics" in parsed
    assert "vs_baseline_changes" in parsed
    assert parsed["days_analyzed"] == 1

def test_aggregate_metrics_empty(empty_metrics):
    res = aggregate_metrics(empty_metrics)
    parsed = json.loads(res)
    assert "error" in parsed


# ── detect_anomalies tests ───────────────────────────────────

def test_detect_anomalies_no_spikes(sample_metrics):
    res = detect_anomalies(sample_metrics)
    assert "No major anomalies detected" in res

def test_detect_anomalies_with_spikes(anomalous_metrics):
    res = detect_anomalies(anomalous_metrics)
    assert "Spike detected" in res
    assert "error_rate" in res
    assert "support_tickets" in res

def test_detect_anomalies_empty(empty_metrics):
    res = detect_anomalies(empty_metrics)
    assert "No daily metrics found" in res


# ── analyze_sentiment tests ──────────────────────────────────

def test_analyze_sentiment_mixed(sample_feedback):
    res = analyze_sentiment(sample_feedback)
    parsed = json.loads(res)
    assert parsed["positive"] == 1
    assert parsed["negative"] == 1
    assert parsed["neutral"] == 1
    assert parsed["total_entries"] == 3

def test_analyze_sentiment_empty(empty_feedback):
    res = analyze_sentiment(empty_feedback)
    parsed = json.loads(res)
    assert parsed["total_entries"] == 0

def test_analyze_sentiment_all_negative(all_negative_feedback):
    res = analyze_sentiment(all_negative_feedback)
    parsed = json.loads(res)
    assert parsed["negative"] == 3
    assert parsed["positive"] == 0
    assert parsed["negative_percentage"] == "100.0%"


# ── top_issues tests ─────────────────────────────────────────

def test_top_issues_filters_negative(sample_feedback):
    res = top_issues(sample_feedback)
    assert "Bad" in res
    assert "Good" not in res

def test_top_issues_empty(empty_feedback):
    res = top_issues(empty_feedback)
    assert "0 total" in res


# ── compare_baseline tests ───────────────────────────────────

def test_compare_baseline_no_risks(sample_metrics):
    res = compare_baseline(sample_metrics)
    assert "HIGH RISK" not in res

def test_compare_baseline_with_risks(anomalous_metrics):
    res = compare_baseline(anomalous_metrics)
    assert "HIGH RISK" in res
    assert "error_rate" in res
    assert "support_tickets" in res

def test_compare_baseline_empty(empty_metrics):
    res = compare_baseline(empty_metrics)
    assert "No daily metrics available" in res
