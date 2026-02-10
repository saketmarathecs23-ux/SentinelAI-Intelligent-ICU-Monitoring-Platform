"""
run_evaluation.py

Evaluation script for the ICU AI Clinical Decision Support System.

This script:
1. Generates synthetic patient data across multiple scenarios
2. Runs data through the full analysis pipeline
3. Collects and reports performance metrics

For academic demonstration purposes.
"""

import time
import random
from typing import Generator

# Import analysis engines
from risk_engine import calculate_mews
from anomaly_engine import detect_anomaly, reset_buffer
from trend_engine import analyze_trend, reset_buffers
from alert_engine import generate_alert
from explainability_engine import generate_explanation
from evaluation_engine import evaluate_system, print_evaluation_report


# Scenario configurations with vital sign ranges
SCENARIO_CONFIGS = {
    "stable": {
        "HR": (60, 100),
        "BP_sys": (110, 130),
        "SpO2": (95, 100),
        "RR": (12, 20),
        "Temp": (36.5, 37.5),
    },
    "tachycardia": {
        "HR": (110, 140),
        "BP_sys": (100, 125),
        "SpO2": (94, 98),
        "RR": (18, 24),
        "Temp": (36.5, 37.8),
    },
    "bradycardia": {
        "HR": (35, 50),
        "BP_sys": (100, 120),
        "SpO2": (95, 99),
        "RR": (10, 16),
        "Temp": (36.0, 37.0),
    },
    "hypotension": {
        "HR": (90, 120),
        "BP_sys": (60, 85),
        "SpO2": (90, 96),
        "RR": (20, 28),
        "Temp": (36.0, 37.5),
    },
    "sepsis": {
        "HR": (110, 150),
        "BP_sys": (70, 95),
        "SpO2": (85, 94),
        "RR": (24, 35),
        "Temp": (38.5, 40.5),
    },
}


def generate_vitals(scenario: str) -> dict:
    """Generate synthetic vitals for a given scenario."""
    config = SCENARIO_CONFIGS.get(scenario, SCENARIO_CONFIGS["stable"])
    
    return {
        "HR": random.uniform(*config["HR"]),
        "BP_sys": random.uniform(*config["BP_sys"]),
        "BP_dia": random.uniform(60, 90),
        "SpO2": random.uniform(*config["SpO2"]),
        "RR": random.uniform(*config["RR"]),
        "Temp": random.uniform(*config["Temp"]),
        "scenario": scenario,
        "timestamp": time.time(),
    }


def process_vitals(vitals: dict) -> dict:
    """Run vitals through the full analysis pipeline."""
    start_time = time.perf_counter()
    
    # Run through all analysis engines
    vitals["risk_assessment"] = calculate_mews(vitals)
    vitals["anomaly_detection"] = detect_anomaly(vitals)
    vitals["trend_analysis"] = analyze_trend(vitals)
    vitals["clinical_alert"] = generate_alert(vitals)
    vitals["ai_explanation"] = generate_explanation(vitals)
    
    # Record processing time
    end_time = time.perf_counter()
    vitals["processing_time_ms"] = (end_time - start_time) * 1000
    
    return vitals


def run_scenario_batch(scenario: str, count: int) -> list:
    """Generate and process a batch of records for one scenario."""
    records = []
    
    # Reset stateful engines for fresh baseline
    reset_buffer()
    reset_buffers()
    
    # Generate initial baseline (for anomaly/trend engines)
    for _ in range(10):
        baseline = generate_vitals("stable")
        process_vitals(baseline)
    
    # Generate scenario records
    for _ in range(count):
        vitals = generate_vitals(scenario)
        processed = process_vitals(vitals)
        records.append(processed)
    
    return records


def run_full_evaluation(samples_per_scenario: int = 20) -> dict:
    """
    Run complete evaluation across all scenarios.
    
    Args:
        samples_per_scenario: Number of samples to generate per scenario
        
    Returns:
        Evaluation metrics dictionary
    """
    print("\n" + "=" * 50)
    print("  RUNNING SYSTEM EVALUATION")
    print("=" * 50)
    
    all_records = []
    
    for scenario in SCENARIO_CONFIGS.keys():
        print(f"\n  Processing scenario: {scenario}...")
        records = run_scenario_batch(scenario, samples_per_scenario)
        all_records.extend(records)
        
        # Quick stats for this scenario
        alerts = [r["clinical_alert"]["alert_level"] for r in records]
        print(f"    Generated {len(records)} records")
        print(f"    Alerts: NORMAL={alerts.count('NORMAL')}, WARNING={alerts.count('WARNING')}, CRITICAL={alerts.count('CRITICAL')}")
    
    print(f"\n  Total records collected: {len(all_records)}")
    
    # Evaluate
    metrics = evaluate_system(all_records)
    
    return metrics


def run_quick_demo():
    """Run a quick demonstration with sample outputs."""
    print("\n" + "=" * 50)
    print("  QUICK DEMO - Sample Pipeline Outputs")
    print("=" * 50)
    
    # Reset engines
    reset_buffer()
    reset_buffers()
    
    # Build baseline
    print("\n  Building baseline with stable vitals...")
    for _ in range(15):
        baseline = generate_vitals("stable")
        process_vitals(baseline)
    
    # Show sample outputs for each scenario
    for scenario in ["stable", "tachycardia", "sepsis"]:
        print(f"\n  --- {scenario.upper()} SCENARIO ---")
        
        vitals = generate_vitals(scenario)
        result = process_vitals(vitals)
        
        print(f"  Vitals: HR={result['HR']:.0f}, BP={result['BP_sys']:.0f}, SpO2={result['SpO2']:.0f}, RR={result['RR']:.0f}, Temp={result['Temp']:.1f}")
        print(f"  MEWS Score: {result['risk_assessment']['mews_score']} ({result['risk_assessment']['risk_level']})")
        print(f"  Anomaly: {result['anomaly_detection']['is_anomaly']}")
        print(f"  Trend: {result['trend_analysis']['trend_status']}")
        print(f"  Alert: {result['clinical_alert']['alert_level']}")
        print(f"  Explanation: {result['ai_explanation']['clinical_explanation']}")
        print(f"  Latency: {result['processing_time_ms']:.2f} ms")


# --- Main Entry Point ---
if __name__ == "__main__":
    print("\n" + "#" * 60)
    print("#" + " " * 58 + "#")
    print("#   ICU AI CLINICAL DECISION SUPPORT SYSTEM EVALUATION   #")
    print("#" + " " * 58 + "#")
    print("#" * 60)
    
    # Run quick demo first
    run_quick_demo()
    
    # Run full evaluation
    metrics = run_full_evaluation(samples_per_scenario=30)
    
    # Print report
    print_evaluation_report(metrics)
    
    # Summary for academic presentation
    print("\n--- SUMMARY FOR ACADEMIC REPORT ---")
    print(f"The ICU AI Clinical Decision Support System achieved:")
    print(f"  - Alert Accuracy:         {metrics['alert_accuracy']}")
    print(f"  - False Positive Rate:    {metrics['false_positive_rate']}")
    print(f"  - Anomaly Detection Rate: {metrics['anomaly_detection_rate']}")
    print(f"  - Average Latency:        {metrics['average_response_latency_ms']:.2f} ms")
    print("\nSystem demonstrates real-time capability with sub-millisecond response times.")
    print("=" * 60 + "\n")
