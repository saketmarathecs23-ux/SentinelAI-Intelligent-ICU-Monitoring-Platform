"""
evaluation_engine.py

A lightweight evaluation module for academic-style performance metrics
of the ICU AI Clinical Decision Support System.

Computes simple metrics by comparing system outputs against expected
outcomes based on scenario labels.

No heavy statistical frameworks.
"""

import time
from collections import Counter

# Map scenarios to expected alert levels
# Based on clinical severity of each scenario
SCENARIO_EXPECTED_ALERTS = {
    "stable": "NORMAL",
    "tachycardia": "WARNING",
    "bradycardia": "WARNING",
    "hypertension": "WARNING",
    "hypotension": "CRITICAL",
    "sepsis": "CRITICAL",
    "respiratory_distress": "CRITICAL",
    "cardiac_arrest": "CRITICAL",
}

# Scenarios where anomalies are expected
ANOMALY_EXPECTED_SCENARIOS = {
    "sepsis", "hypotension", "respiratory_distress", "cardiac_arrest"
}


def _get_expected_alert(scenario: str) -> str:
    """Get expected alert level for a scenario."""
    return SCENARIO_EXPECTED_ALERTS.get(scenario, "NORMAL")


def _is_correct_alert(record: dict) -> bool:
    """Check if the alert matches expected level for the scenario."""
    scenario = record.get("scenario", "stable")
    expected = _get_expected_alert(scenario)
    actual = record.get("clinical_alert", {}).get("alert_level", "NORMAL")
    
    # Exact match or acceptable escalation
    if actual == expected:
        return True
    
    # WARNING instead of NORMAL is acceptable (cautious)
    if expected == "NORMAL" and actual == "WARNING":
        return True
    
    # CRITICAL instead of WARNING is acceptable (cautious)
    if expected == "WARNING" and actual == "CRITICAL":
        return True
    
    return False


def _is_false_positive(record: dict) -> bool:
    """Check if alert is a false positive (alert on stable patient)."""
    scenario = record.get("scenario", "stable")
    actual = record.get("clinical_alert", {}).get("alert_level", "NORMAL")
    
    # False positive: CRITICAL alert on a stable/normal scenario
    if scenario == "stable" and actual == "CRITICAL":
        return True
    
    return False


def _is_anomaly_detected(record: dict) -> bool:
    """Check if anomaly was detected."""
    return record.get("anomaly_detection", {}).get("is_anomaly", False)


def _should_have_anomaly(record: dict) -> bool:
    """Check if this scenario should trigger anomaly detection."""
    scenario = record.get("scenario", "stable")
    return scenario in ANOMALY_EXPECTED_SCENARIOS


def evaluate_system(simulated_runs: list) -> dict:
    """
    Evaluate system performance based on simulated patient data.

    Args:
        simulated_runs: List of processed patient records, each containing:
            - scenario: str (ground truth label)
            - clinical_alert: dict with "alert_level"
            - anomaly_detection: dict with "is_anomaly"
            - processing_time_ms: float (optional)

    Returns:
        dict: {
            "total_records": int,
            "alert_accuracy": str (percentage),
            "anomaly_detection_rate": str (percentage),
            "false_positive_rate": str (percentage),
            "average_response_latency_ms": float,
            "alert_distribution": dict,
            "scenario_distribution": dict
        }
    """
    if not simulated_runs:
        return {
            "total_records": 0,
            "alert_accuracy": "N/A",
            "anomaly_detection_rate": "N/A",
            "false_positive_rate": "N/A",
            "average_response_latency_ms": 0.0,
            "alert_distribution": {},
            "scenario_distribution": {},
        }
    
    total = len(simulated_runs)
    
    # Count correct alerts
    correct_alerts = sum(1 for r in simulated_runs if _is_correct_alert(r))
    
    # Count false positives
    false_positives = sum(1 for r in simulated_runs if _is_false_positive(r))
    
    # Count anomaly detection on records that should have anomalies
    anomaly_expected_records = [r for r in simulated_runs if _should_have_anomaly(r)]
    anomalies_detected = sum(1 for r in anomaly_expected_records if _is_anomaly_detected(r))
    
    # Calculate latencies
    latencies = [r.get("processing_time_ms", 0) for r in simulated_runs if r.get("processing_time_ms")]
    avg_latency = sum(latencies) / len(latencies) if latencies else 0.0
    
    # Count alert distribution
    alert_counts = Counter(
        r.get("clinical_alert", {}).get("alert_level", "UNKNOWN") 
        for r in simulated_runs
    )
    
    # Count scenario distribution
    scenario_counts = Counter(r.get("scenario", "unknown") for r in simulated_runs)
    
    # Calculate percentages
    alert_accuracy = (correct_alerts / total) * 100 if total > 0 else 0
    false_positive_rate = (false_positives / total) * 100 if total > 0 else 0
    anomaly_detection_rate = (
        (anomalies_detected / len(anomaly_expected_records)) * 100 
        if anomaly_expected_records else 100  # 100% if no anomalies expected
    )
    
    return {
        "total_records": total,
        "alert_accuracy": f"{alert_accuracy:.1f}%",
        "anomaly_detection_rate": f"{anomaly_detection_rate:.1f}%",
        "false_positive_rate": f"{false_positive_rate:.1f}%",
        "average_response_latency_ms": round(avg_latency, 2),
        "alert_distribution": dict(alert_counts),
        "scenario_distribution": dict(scenario_counts),
    }


def print_evaluation_report(metrics: dict) -> None:
    """Print a formatted evaluation report."""
    print("\n" + "=" * 50)
    print("   ICU AI CLINICAL DECISION SUPPORT SYSTEM")
    print("         PERFORMANCE EVALUATION REPORT")
    print("=" * 50)
    
    print(f"\nTotal Records Evaluated: {metrics['total_records']}")
    
    print("\n--- CORE METRICS ---")
    print(f"  Alert Accuracy:          {metrics['alert_accuracy']}")
    print(f"  Anomaly Detection Rate:  {metrics['anomaly_detection_rate']}")
    print(f"  False Positive Rate:     {metrics['false_positive_rate']}")
    print(f"  Avg Response Latency:    {metrics['average_response_latency_ms']} ms")
    
    print("\n--- ALERT DISTRIBUTION ---")
    for level, count in sorted(metrics.get("alert_distribution", {}).items()):
        pct = (count / metrics["total_records"]) * 100 if metrics["total_records"] > 0 else 0
        print(f"  {level:12} : {count:4} ({pct:.1f}%)")
    
    print("\n--- SCENARIO DISTRIBUTION ---")
    for scenario, count in sorted(metrics.get("scenario_distribution", {}).items()):
        pct = (count / metrics["total_records"]) * 100 if metrics["total_records"] > 0 else 0
        print(f"  {scenario:12} : {count:4} ({pct:.1f}%)")
    
    print("\n" + "=" * 50)
    print("        Evaluation Complete")
    print("=" * 50 + "\n")


# --- Quick self-test ---
if __name__ == "__main__":
    # Simulate some test records
    test_records = [
        {"scenario": "stable", "clinical_alert": {"alert_level": "NORMAL"}, "anomaly_detection": {"is_anomaly": False}},
        {"scenario": "stable", "clinical_alert": {"alert_level": "NORMAL"}, "anomaly_detection": {"is_anomaly": False}},
        {"scenario": "stable", "clinical_alert": {"alert_level": "WARNING"}, "anomaly_detection": {"is_anomaly": False}},
        {"scenario": "tachycardia", "clinical_alert": {"alert_level": "WARNING"}, "anomaly_detection": {"is_anomaly": False}},
        {"scenario": "sepsis", "clinical_alert": {"alert_level": "CRITICAL"}, "anomaly_detection": {"is_anomaly": True}},
        {"scenario": "sepsis", "clinical_alert": {"alert_level": "WARNING"}, "anomaly_detection": {"is_anomaly": False}},  # Incorrect
        {"scenario": "hypotension", "clinical_alert": {"alert_level": "CRITICAL"}, "anomaly_detection": {"is_anomaly": True}},
        {"scenario": "stable", "clinical_alert": {"alert_level": "CRITICAL"}, "anomaly_detection": {"is_anomaly": True}},  # False positive
    ]
    
    metrics = evaluate_system(test_records)
    print_evaluation_report(metrics)
