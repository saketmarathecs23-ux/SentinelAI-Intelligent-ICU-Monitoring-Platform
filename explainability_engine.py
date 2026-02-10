"""
explainability_engine.py

A lightweight Explainable AI (XAI) layer that generates human-readable
clinical reasoning for ICU alerts.

Combines signals from risk assessment, anomaly detection, trend analysis,
and alert prioritization into clear, clinician-friendly explanations.

No external dependencies. No heavy XAI libraries.
"""


def _count_agreement_signals(vitals: dict) -> tuple[int, list[str]]:
    """
    Count how many signals agree on patient status.
    
    Returns:
        (count, list of signal descriptions)
    """
    signals = []
    
    # Check risk assessment
    risk = vitals.get("risk_assessment", {})
    risk_level = risk.get("risk_level", "LOW")
    mews = risk.get("mews_score", 0)
    risk_factors = risk.get("risk_factors", [])
    
    if risk_level == "HIGH":
        signals.append(f"high MEWS score ({mews})")
    elif risk_level == "MEDIUM":
        signals.append(f"elevated MEWS score ({mews})")
    
    # Check anomaly detection
    anomaly = vitals.get("anomaly_detection", {})
    is_anomaly = anomaly.get("is_anomaly", False)
    anomaly_reason = anomaly.get("anomaly_reason", "")
    
    if is_anomaly:
        signals.append("unusual vital pattern detected")
    
    # Check trend analysis
    trend = vitals.get("trend_analysis", {})
    trend_status = trend.get("trend_status", "STABLE")
    trend_reason = trend.get("trend_reason", "")
    
    if trend_status == "DETERIORATING":
        signals.append("deteriorating trend")
    elif trend_status == "IMPROVING":
        signals.append("improving trend")
    
    return len(signals), signals


def _get_vital_concerns(vitals: dict) -> list[str]:
    """Extract specific vital sign concerns from risk factors."""
    risk = vitals.get("risk_assessment", {})
    risk_factors = risk.get("risk_factors", [])
    
    concern_map = {
        "tachycardia": "elevated heart rate",
        "severe_tachycardia": "dangerously high heart rate",
        "mild_tachycardia": "slightly elevated heart rate",
        "bradycardia": "low heart rate",
        "severe_bradycardia": "dangerously low heart rate",
        "hypotension": "low blood pressure",
        "severe_hypotension": "critically low blood pressure",
        "low_blood_pressure": "borderline low blood pressure",
        "hypertension": "high blood pressure",
        "hypoxia": "low oxygen saturation",
        "mild_hypoxia": "slightly reduced oxygen",
        "tachypnea": "rapid breathing",
        "severe_tachypnea": "dangerously rapid breathing",
        "mild_tachypnea": "slightly elevated respiratory rate",
        "bradypnea": "slow breathing",
        "fever": "elevated temperature",
        "hypothermia": "low body temperature",
    }
    
    concerns = []
    for factor in risk_factors[:3]:  # Limit to top 3
        if factor in concern_map:
            concerns.append(concern_map[factor])
        else:
            concerns.append(factor.replace("_", " "))
    
    return concerns


def _determine_confidence(signal_count: int, alert_level: str) -> str:
    """
    Determine confidence hint based on signal agreement.
    
    HIGH: Multiple signals agree (2+) or CRITICAL alert
    MODERATE: One strong signal or WARNING alert
    LOW: Precautionary or uncertain
    """
    if alert_level == "CRITICAL" and signal_count >= 2:
        return "HIGH"
    elif alert_level == "CRITICAL" or signal_count >= 2:
        return "MODERATE"
    elif alert_level == "WARNING":
        return "MODERATE"
    else:
        return "LOW"


def generate_explanation(vitals: dict) -> dict:
    """
    Generate a human-readable clinical explanation for the alert.

    Combines all analysis signals into a clear, clinician-friendly
    explanation that can be quickly understood by medical staff.

    Args:
        vitals: Dictionary containing:
            - risk_assessment
            - anomaly_detection
            - trend_analysis
            - clinical_alert

    Returns:
        dict: {
            "clinical_explanation": str (1-2 sentences),
            "confidence_hint": "LOW" | "MODERATE" | "HIGH"
        }
    """
    # Get alert level
    alert = vitals.get("clinical_alert", {})
    alert_level = alert.get("alert_level", "NORMAL")
    
    # Count agreeing signals
    signal_count, signals = _count_agreement_signals(vitals)
    
    # Get specific vital concerns
    concerns = _get_vital_concerns(vitals)
    
    # Get trend info
    trend = vitals.get("trend_analysis", {})
    trend_status = trend.get("trend_status", "STABLE")
    trend_reason = trend.get("trend_reason", "")
    
    # Build explanation based on alert level
    if alert_level == "CRITICAL":
        if signal_count >= 2:
            explanation = f"Patient flagged as CRITICAL due to {', '.join(signals)}."
        elif concerns:
            explanation = f"CRITICAL alert: {concerns[0]} detected with multiple warning indicators."
        else:
            explanation = "CRITICAL alert triggered by multiple concerning vital signs."
        
        if concerns and signal_count < 2:
            explanation += f" Key concerns: {', '.join(concerns[:2])}."
    
    elif alert_level == "WARNING":
        if trend_status == "DETERIORATING":
            if concerns:
                explanation = f"WARNING: {concerns[0]} with {trend_reason.lower()}."
            else:
                explanation = f"WARNING triggered due to {trend_reason.lower()}."
        elif concerns:
            explanation = f"Monitoring advised: {concerns[0]} detected."
            if len(concerns) > 1:
                explanation += f" Also noted: {concerns[1]}."
        else:
            explanation = "Patient showing signs that warrant close monitoring."
    
    else:  # NORMAL
        if trend_status == "IMPROVING":
            explanation = "Vitals stable and improving. No immediate concerns."
        else:
            explanation = "All vitals within acceptable range. No anomalies detected."
    
    # Determine confidence
    confidence = _determine_confidence(signal_count, alert_level)
    
    return {
        "clinical_explanation": explanation,
        "confidence_hint": confidence,
    }


# --- Quick self-test ---
if __name__ == "__main__":
    print("Testing explainability engine...\n")

    # Test 1: Critical - Multiple signals
    test1 = {
        "risk_assessment": {"risk_level": "HIGH", "mews_score": 7, "risk_factors": ["tachycardia", "hypotension"]},
        "anomaly_detection": {"is_anomaly": True, "anomaly_reason": "unusual pattern"},
        "trend_analysis": {"trend_status": "DETERIORATING", "trend_reason": "heart rate rising"},
        "clinical_alert": {"alert_level": "CRITICAL"},
    }
    print(f"Critical (multi-signal):\n{generate_explanation(test1)}\n")

    # Test 2: Critical - Single strong signal
    test2 = {
        "risk_assessment": {"risk_level": "HIGH", "mews_score": 6, "risk_factors": ["severe_hypotension", "hypoxia"]},
        "anomaly_detection": {"is_anomaly": False},
        "trend_analysis": {"trend_status": "STABLE"},
        "clinical_alert": {"alert_level": "CRITICAL"},
    }
    print(f"Critical (single signal):\n{generate_explanation(test2)}\n")

    # Test 3: Warning - Deteriorating
    test3 = {
        "risk_assessment": {"risk_level": "LOW", "mews_score": 2, "risk_factors": ["mild_tachycardia"]},
        "anomaly_detection": {"is_anomaly": False},
        "trend_analysis": {"trend_status": "DETERIORATING", "trend_reason": "blood pressure unstable"},
        "clinical_alert": {"alert_level": "WARNING"},
    }
    print(f"Warning (deteriorating):\n{generate_explanation(test3)}\n")

    # Test 4: Warning - Medium risk
    test4 = {
        "risk_assessment": {"risk_level": "MEDIUM", "mews_score": 4, "risk_factors": ["tachypnea", "fever"]},
        "anomaly_detection": {"is_anomaly": False},
        "trend_analysis": {"trend_status": "STABLE"},
        "clinical_alert": {"alert_level": "WARNING"},
    }
    print(f"Warning (medium risk):\n{generate_explanation(test4)}\n")

    # Test 5: Normal - Stable
    test5 = {
        "risk_assessment": {"risk_level": "LOW", "mews_score": 0, "risk_factors": []},
        "anomaly_detection": {"is_anomaly": False},
        "trend_analysis": {"trend_status": "STABLE"},
        "clinical_alert": {"alert_level": "NORMAL"},
    }
    print(f"Normal (stable):\n{generate_explanation(test5)}\n")

    # Test 6: Normal - Improving
    test6 = {
        "risk_assessment": {"risk_level": "LOW", "mews_score": 1, "risk_factors": []},
        "anomaly_detection": {"is_anomaly": False},
        "trend_analysis": {"trend_status": "IMPROVING", "trend_reason": "HR normalizing"},
        "clinical_alert": {"alert_level": "NORMAL"},
    }
    print(f"Normal (improving):\n{generate_explanation(test6)}")
