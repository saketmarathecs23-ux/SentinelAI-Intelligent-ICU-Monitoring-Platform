"""
alert_engine.py

A lightweight intelligent alert prioritization engine for ICU monitoring.

Combines risk assessment, anomaly detection, and trend analysis to generate
prioritized clinical alerts.

No external dependencies.
"""


def generate_alert(vitals: dict) -> dict:
    """
    Generate a prioritized clinical alert based on all analysis engines.

    Decision Logic:
        CRITICAL if:
            - risk_level == "HIGH"
            - OR anomaly detected AND trend is DETERIORATING

        WARNING if:
            - risk_level == "MEDIUM"
            - OR trend is DETERIORATING

        Otherwise: NORMAL

    Args:
        vitals: Dictionary containing:
            - risk_assessment: dict with "risk_level", "mews_score"
            - anomaly_detection: dict with "is_anomaly"
            - trend_analysis: dict with "trend_status"

    Returns:
        dict: {
            "alert_level": "NORMAL" | "WARNING" | "CRITICAL",
            "alert_reason": str,
            "priority_score": float (0.0-1.0, higher = more urgent)
        }
    """
    # Extract analysis results with safe defaults
    risk = vitals.get("risk_assessment", {})
    anomaly = vitals.get("anomaly_detection", {})
    trend = vitals.get("trend_analysis", {})

    risk_level = risk.get("risk_level", "LOW")
    mews_score = risk.get("mews_score", 0)
    risk_factors = risk.get("risk_factors", [])

    is_anomaly = anomaly.get("is_anomaly", False)
    anomaly_score = anomaly.get("anomaly_score", 0.0)

    trend_status = trend.get("trend_status", "STABLE")
    trend_reason = trend.get("trend_reason", "")

    # --- Decision Logic ---

    alert_level = "NORMAL"
    reasons = []
    priority_score = 0.0

    # CRITICAL conditions
    if risk_level == "HIGH":
        alert_level = "CRITICAL"
        reasons.append(f"High risk (MEWS={mews_score})")
        priority_score = 0.9

    elif is_anomaly and trend_status == "DETERIORATING":
        alert_level = "CRITICAL"
        reasons.append("Anomaly detected with deteriorating trend")
        priority_score = 0.85

    # WARNING conditions
    elif risk_level == "MEDIUM":
        alert_level = "WARNING"
        reasons.append(f"Moderate risk (MEWS={mews_score})")
        priority_score = 0.5

    elif trend_status == "DETERIORATING":
        alert_level = "WARNING"
        reasons.append(trend_reason or "Patient condition deteriorating")
        priority_score = 0.4

    elif is_anomaly:
        alert_level = "WARNING"
        reasons.append("Unusual vital pattern detected")
        priority_score = 0.35

    # NORMAL
    else:
        if trend_status == "IMPROVING":
            reasons.append("Patient stable and improving")
            priority_score = 0.1
        else:
            reasons.append("Vitals within acceptable range")
            priority_score = 0.0

    # Add risk factors to reason if present
    if risk_factors and alert_level != "NORMAL":
        reasons.append(f"Factors: {', '.join(risk_factors[:2])}")

    return {
        "alert_level": alert_level,
        "alert_reason": "; ".join(reasons),
        "priority_score": round(priority_score, 2),
    }


# --- Quick self-test ---
if __name__ == "__main__":
    print("Testing alert engine...\n")

    # Test 1: Critical - High risk
    test1 = {
        "risk_assessment": {"risk_level": "HIGH", "mews_score": 7, "risk_factors": ["tachycardia", "hypotension"]},
        "anomaly_detection": {"is_anomaly": False},
        "trend_analysis": {"trend_status": "STABLE"},
    }
    print(f"High risk patient: {generate_alert(test1)}")

    # Test 2: Critical - Anomaly + Deteriorating
    test2 = {
        "risk_assessment": {"risk_level": "LOW", "mews_score": 2, "risk_factors": []},
        "anomaly_detection": {"is_anomaly": True},
        "trend_analysis": {"trend_status": "DETERIORATING", "trend_reason": "oxygen saturation declining"},
    }
    print(f"Anomaly + deteriorating: {generate_alert(test2)}")

    # Test 3: Warning - Medium risk
    test3 = {
        "risk_assessment": {"risk_level": "MEDIUM", "mews_score": 4, "risk_factors": ["mild_tachycardia"]},
        "anomaly_detection": {"is_anomaly": False},
        "trend_analysis": {"trend_status": "STABLE"},
    }
    print(f"Medium risk: {generate_alert(test3)}")

    # Test 4: Warning - Deteriorating only
    test4 = {
        "risk_assessment": {"risk_level": "LOW", "mews_score": 1, "risk_factors": []},
        "anomaly_detection": {"is_anomaly": False},
        "trend_analysis": {"trend_status": "DETERIORATING", "trend_reason": "heart rate becoming abnormal"},
    }
    print(f"Deteriorating trend: {generate_alert(test4)}")

    # Test 5: Normal - Stable patient
    test5 = {
        "risk_assessment": {"risk_level": "LOW", "mews_score": 0, "risk_factors": []},
        "anomaly_detection": {"is_anomaly": False},
        "trend_analysis": {"trend_status": "STABLE"},
    }
    print(f"Stable patient: {generate_alert(test5)}")

    # Test 6: Normal - Improving
    test6 = {
        "risk_assessment": {"risk_level": "LOW", "mews_score": 0, "risk_factors": []},
        "anomaly_detection": {"is_anomaly": False},
        "trend_analysis": {"trend_status": "IMPROVING"},
    }
    print(f"Improving patient: {generate_alert(test6)}")
