"""
risk_engine.py

A lightweight clinical risk scoring engine using the Modified Early Warning Score (MEWS).

This module provides a single, reusable function to calculate patient risk based on
vital signs. It is designed to be attached to patient records before LLM summarization.

No dependencies beyond Python stdlib.
"""

# Maximum MEWS score based on worst-case for each vital
# HR(3) + BP(3) + RR(3) + Temp(2) + SpO2(2) = 13
MAX_MEWS_SCORE = 13


def _score_heart_rate(hr: float) -> tuple[int, str | None]:
    """Score heart rate and return (points, risk_factor or None)."""
    if hr <= 40:
        return 2, "severe_bradycardia"
    elif hr <= 50:
        return 1, "bradycardia"
    elif hr <= 100:
        return 0, None
    elif hr <= 110:
        return 1, "mild_tachycardia"
    elif hr <= 129:
        return 2, "tachycardia"
    else:  # >= 130
        return 3, "severe_tachycardia"


def _score_systolic_bp(sbp: float) -> tuple[int, str | None]:
    """Score systolic blood pressure and return (points, risk_factor or None)."""
    if sbp <= 70:
        return 3, "severe_hypotension"
    elif sbp <= 80:
        return 2, "hypotension"
    elif sbp <= 100:
        return 1, "low_blood_pressure"
    elif sbp <= 199:
        return 0, None
    else:  # >= 200
        return 2, "hypertension"


def _score_respiratory_rate(rr: float) -> tuple[int, str | None]:
    """Score respiratory rate and return (points, risk_factor or None)."""
    if rr <= 8:
        return 2, "bradypnea"
    elif rr <= 14:
        return 0, None
    elif rr <= 20:
        return 1, "mild_tachypnea"
    elif rr <= 29:
        return 2, "tachypnea"
    else:  # >= 30
        return 3, "severe_tachypnea"


def _score_temperature(temp: float) -> tuple[int, str | None]:
    """Score temperature (Celsius) and return (points, risk_factor or None)."""
    if temp <= 35.0:
        return 2, "hypothermia"
    elif temp <= 38.4:
        return 0, None
    else:  # >= 38.5
        return 2, "fever"


def _score_oxygen_saturation(spo2: float) -> tuple[int, str | None]:
    """Score oxygen saturation and return (points, risk_factor or None)."""
    if spo2 >= 95:
        return 0, None
    elif spo2 >= 91:
        return 1, "mild_hypoxia"
    else:  # <= 90
        return 2, "hypoxia"


def _classify_risk_level(mews_score: int) -> str:
    """Classify overall risk level based on MEWS score."""
    if mews_score <= 2:
        return "LOW"
    elif mews_score <= 4:
        return "MEDIUM"
    else:
        return "HIGH"


def calculate_mews(vitals: dict) -> dict:
    """
    Calculate the Modified Early Warning Score (MEWS) from patient vitals.

    Args:
        vitals: Dictionary containing vital signs. Accepts multiple key formats:
            - heart_rate / HR
            - systolic_bp / BP_sys
            - respiratory_rate / RR
            - temperature / Temp
            - oxygen_saturation / SpO2

    Returns:
        dict: Risk assessment with keys:
            - mews_score: int (0-13)
            - risk_level: "LOW" | "MEDIUM" | "HIGH"
            - clinical_risk_score: float (0.0-1.0, normalized)
            - risk_factors: list of triggered abnormalities

    Example:
        >>> vitals = {"heart_rate": 125, "systolic_bp": 85, "respiratory_rate": 26,
        ...           "temperature": 39.1, "oxygen_saturation": 89}
        >>> result = calculate_mews(vitals)
        >>> result["risk_level"]
        'HIGH'
    """
    # Normalize key names (support both formats)
    hr = vitals.get("heart_rate") or vitals.get("HR", 80)
    sbp = vitals.get("systolic_bp") or vitals.get("BP_sys", 120)
    rr = vitals.get("respiratory_rate") or vitals.get("RR", 16)
    temp = vitals.get("temperature") or vitals.get("Temp", 37.0)
    spo2 = vitals.get("oxygen_saturation") or vitals.get("SpO2", 98)

    # Calculate individual scores
    scores = [
        _score_heart_rate(hr),
        _score_systolic_bp(sbp),
        _score_respiratory_rate(rr),
        _score_temperature(temp),
        _score_oxygen_saturation(spo2),
    ]

    # Aggregate
    mews_score = sum(s[0] for s in scores)
    risk_factors = [s[1] for s in scores if s[1] is not None]

    return {
        "mews_score": mews_score,
        "risk_level": _classify_risk_level(mews_score),
        "clinical_risk_score": round(mews_score / MAX_MEWS_SCORE, 3),
        "risk_factors": risk_factors,
    }


# --- Quick self-test ---
if __name__ == "__main__":
    # Test with critical patient
    test_vitals = {
        "heart_rate": 125,
        "systolic_bp": 85,
        "respiratory_rate": 26,
        "temperature": 39.1,
        "oxygen_saturation": 89,
    }
    result = calculate_mews(test_vitals)
    print(f"MEWS Result: {result}")

    # Test with stable patient
    stable_vitals = {"HR": 75, "BP_sys": 120, "RR": 14, "Temp": 37.0, "SpO2": 98}
    result2 = calculate_mews(stable_vitals)
    print(f"Stable Patient: {result2}")
