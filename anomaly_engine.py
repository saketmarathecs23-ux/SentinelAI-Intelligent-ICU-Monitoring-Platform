"""
anomaly_engine.py

A lightweight real-time anomaly detection engine using Isolation Forest.

This module maintains a rolling buffer of recent vitals and uses sklearn's
IsolationForest to detect unusual patterns in the data stream.

Designed for streaming data - no batch training required.
"""

from collections import deque
import numpy as np

# Lazy import sklearn to avoid startup cost if not used
_model = None
_is_sklearn_available = None

# Rolling buffer for recent vitals (last 100 samples)
BUFFER_SIZE = 100
_vitals_buffer = deque(maxlen=BUFFER_SIZE)

# Refit model every N samples to avoid overhead
REFIT_INTERVAL = 20
_sample_count = 0

# Minimum samples before we can detect anomalies
MIN_SAMPLES_FOR_DETECTION = 30

# Feature keys to extract from vitals
FEATURE_KEYS = ["HR", "BP_sys", "SpO2", "RR", "Temp"]


def _check_sklearn():
    """Check if sklearn is available."""
    global _is_sklearn_available
    if _is_sklearn_available is None:
        try:
            from sklearn.ensemble import IsolationForest
            _is_sklearn_available = True
        except ImportError:
            _is_sklearn_available = False
    return _is_sklearn_available


def _get_model():
    """Get or create the IsolationForest model."""
    global _model
    if _model is None:
        from sklearn.ensemble import IsolationForest
        _model = IsolationForest(
            n_estimators=50,        # Lightweight: fewer trees
            contamination=0.1,      # Expect ~10% anomalies
            random_state=42,
            n_jobs=1,               # Single thread for real-time
        )
    return _model


def _extract_features(vitals: dict) -> list:
    """Extract feature vector from vitals dict."""
    features = []
    for key in FEATURE_KEYS:
        val = vitals.get(key, 0)
        # Handle None or missing values with sensible defaults
        if val is None or val == 0:
            defaults = {"HR": 80, "BP_sys": 120, "SpO2": 98, "RR": 16, "Temp": 37.0}
            val = defaults.get(key, 0)
        features.append(float(val))
    return features


def _identify_anomaly_reason(vitals: dict, features: list) -> str:
    """Generate a simple explanation for why this is an anomaly."""
    # Check each vital against typical ranges
    reasons = []
    
    hr = vitals.get("HR", 80)
    if hr < 50 or hr > 110:
        reasons.append("unusual heart rate")
    
    bp = vitals.get("BP_sys", 120)
    if bp < 90 or bp > 160:
        reasons.append("abnormal blood pressure")
    
    spo2 = vitals.get("SpO2", 98)
    if spo2 < 94:
        reasons.append("low oxygen saturation")
    
    rr = vitals.get("RR", 16)
    if rr < 10 or rr > 24:
        reasons.append("abnormal respiratory rate")
    
    temp = vitals.get("Temp", 37.0)
    if temp < 36.0 or temp > 38.0:
        reasons.append("abnormal temperature")
    
    if len(reasons) >= 2:
        return "Multiple vitals deviating from baseline"
    elif reasons:
        return reasons[0].capitalize()
    else:
        return "Unusual vital pattern detected"


def detect_anomaly(vitals: dict) -> dict:
    """
    Detect anomalies in patient vitals using Isolation Forest.

    The model is trained on a rolling buffer of recent samples,
    making it adaptive to patient-specific baselines.

    Args:
        vitals: Dictionary with keys HR, BP_sys, SpO2, RR, Temp

    Returns:
        dict: {
            "is_anomaly": bool,
            "anomaly_score": float (-1 to 1, lower = more anomalous),
            "anomaly_reason": str
        }
    """
    global _sample_count
    
    # Check sklearn availability
    if not _check_sklearn():
        return {
            "is_anomaly": False,
            "anomaly_score": 0.0,
            "anomaly_reason": "sklearn not available",
        }
    
    # Extract features from vitals
    features = _extract_features(vitals)
    
    # Add to rolling buffer
    _vitals_buffer.append(features)
    _sample_count += 1
    
    # Not enough samples yet - can't detect anomalies
    if len(_vitals_buffer) < MIN_SAMPLES_FOR_DETECTION:
        return {
            "is_anomaly": False,
            "anomaly_score": 0.0,
            "anomaly_reason": f"Collecting baseline ({len(_vitals_buffer)}/{MIN_SAMPLES_FOR_DETECTION})",
        }
    
    # Get model and refit periodically
    model = _get_model()
    
    if _sample_count % REFIT_INTERVAL == 0 or _sample_count == MIN_SAMPLES_FOR_DETECTION:
        # Fit on the buffer
        X = np.array(list(_vitals_buffer))
        model.fit(X)
    
    # Predict on current sample
    X_current = np.array([features])
    
    try:
        # score_samples returns negative values for anomalies
        # More negative = more anomalous
        score = model.score_samples(X_current)[0]
        
        # predict returns -1 for anomaly, 1 for normal
        prediction = model.predict(X_current)[0]
        
        is_anomaly = bool(prediction == -1)
        
        # Normalize score to 0-1 range (higher = more anomalous)
        # Typical scores range from -0.5 to 0.5
        normalized_score = float(max(0.0, min(1.0, -score)))
        
        return {
            "is_anomaly": is_anomaly,
            "anomaly_score": round(normalized_score, 3),
            "anomaly_reason": _identify_anomaly_reason(vitals, features) if is_anomaly else "Normal",
        }
        
    except Exception as e:
        # Model not fitted yet or other issue
        return {
            "is_anomaly": False,
            "anomaly_score": 0.0,
            "anomaly_reason": f"Detection error: {str(e)[:50]}",
        }


def reset_buffer():
    """Reset the rolling buffer and model. Useful for new patient sessions."""
    global _vitals_buffer, _sample_count, _model
    _vitals_buffer.clear()
    _sample_count = 0
    _model = None


# --- Quick self-test ---
if __name__ == "__main__":
    import random
    
    print("Testing anomaly detection engine...")
    
    # Simulate normal vitals stream
    for i in range(35):
        normal_vitals = {
            "HR": random.uniform(70, 90),
            "BP_sys": random.uniform(110, 130),
            "SpO2": random.uniform(96, 99),
            "RR": random.uniform(14, 18),
            "Temp": random.uniform(36.5, 37.2),
        }
        result = detect_anomaly(normal_vitals)
        if i >= MIN_SAMPLES_FOR_DETECTION - 1:
            print(f"Sample {i+1}: Score={result['anomaly_score']:.3f}, Anomaly={result['is_anomaly']}")
    
    # Inject anomaly
    print("\n--- Injecting anomalous vitals ---")
    anomaly_vitals = {
        "HR": 145,      # Very high
        "BP_sys": 75,   # Low
        "SpO2": 88,     # Low
        "RR": 32,       # High
        "Temp": 39.5,   # Fever
    }
    result = detect_anomaly(anomaly_vitals)
    print(f"Anomaly test: {result}")
