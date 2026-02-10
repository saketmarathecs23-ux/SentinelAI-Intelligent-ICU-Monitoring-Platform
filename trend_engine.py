"""
trend_engine.py

A lightweight real-time trend analysis engine for ICU vital signs.

Maintains a rolling window of recent readings and detects trends
based on simple percentage change from the window average.

No external dependencies beyond Python stdlib.
"""

from collections import deque

# Rolling window size (last N readings)
WINDOW_SIZE = 10

# Thresholds for trend detection (percentage change)
DETERIORATING_THRESHOLD = 5.0   # >5% negative change = deteriorating
IMPROVING_THRESHOLD = 5.0       # >5% positive change = improving

# Feature keys and their "improvement" direction
# positive = higher is better, negative = lower is better
VITAL_DIRECTIONS = {
    "HR": "neutral",      # Normal range is best (not too high, not too low)
    "BP_sys": "neutral",  # Normal range is best
    "SpO2": "positive",   # Higher is better
    "RR": "neutral",      # Normal range is best
    "Temp": "neutral",    # Normal range is best
}

# Normal ranges for determining improvement direction
NORMAL_RANGES = {
    "HR": (60, 100),
    "BP_sys": (100, 140),
    "SpO2": (95, 100),
    "RR": (12, 20),
    "Temp": (36.5, 37.5),
}

# Rolling buffers for each vital
_vital_buffers = {key: deque(maxlen=WINDOW_SIZE) for key in VITAL_DIRECTIONS}


def _get_value(vitals: dict, key: str) -> float | None:
    """Extract a vital value from the dict."""
    val = vitals.get(key)
    if val is None or val == 0:
        return None
    return float(val)


def _compute_change(current: float, avg: float) -> float:
    """Compute percentage change from average to current."""
    if avg == 0:
        return 0.0
    return ((current - avg) / abs(avg)) * 100


def _is_moving_toward_normal(key: str, current: float, avg: float) -> bool:
    """Check if the value is moving toward the normal range."""
    low, high = NORMAL_RANGES[key]
    mid = (low + high) / 2
    
    # Moving toward midpoint = improving
    current_dist = abs(current - mid)
    avg_dist = abs(avg - mid)
    
    return current_dist < avg_dist


def _analyze_vital_trends(vitals: dict) -> dict:
    """Analyze each vital's trend and return summary."""
    trends = {}
    
    for key in VITAL_DIRECTIONS:
        val = _get_value(vitals, key)
        if val is None:
            continue
        
        # Add to buffer
        _vital_buffers[key].append(val)
        
        # Need at least 3 readings for trend
        if len(_vital_buffers[key]) < 3:
            continue
        
        # Compute average of buffer (excluding current)
        buffer_list = list(_vital_buffers[key])
        avg = sum(buffer_list[:-1]) / len(buffer_list[:-1])
        
        change = _compute_change(val, avg)
        moving_toward_normal = _is_moving_toward_normal(key, val, avg)
        
        trends[key] = {
            "current": val,
            "avg": round(avg, 2),
            "change_pct": round(change, 2),
            "improving": moving_toward_normal,
        }
    
    return trends


def _determine_overall_trend(vital_trends: dict) -> tuple[str, str, float]:
    """
    Determine overall trend status from individual vital trends.
    
    Returns:
        (status, reason, score)
    """
    if not vital_trends:
        return "STABLE", "Insufficient data for trend analysis", 0.0
    
    # Count improving vs deteriorating vitals
    improving_count = 0
    deteriorating_count = 0
    reasons = []
    total_change = 0.0
    
    for key, data in vital_trends.items():
        change = data["change_pct"]
        total_change += abs(change)
        
        # SpO2 special case: lower is always bad
        if key == "SpO2":
            if change < -DETERIORATING_THRESHOLD:
                deteriorating_count += 1
                reasons.append("oxygen saturation declining")
            elif change > IMPROVING_THRESHOLD and data["current"] < 98:
                improving_count += 1
                reasons.append("oxygen saturation recovering")
        else:
            # For other vitals, check if moving toward normal
            if abs(change) > DETERIORATING_THRESHOLD:
                if data["improving"]:
                    improving_count += 1
                    reasons.append(f"{key} normalizing")
                else:
                    deteriorating_count += 1
                    if key == "HR":
                        reasons.append("heart rate becoming abnormal")
                    elif key == "BP_sys":
                        reasons.append("blood pressure unstable")
                    elif key == "RR":
                        reasons.append("respiratory rate changing")
                    elif key == "Temp":
                        reasons.append("temperature fluctuating")
    
    # Compute normalized trend score (-1 to 1)
    # Positive = improving, Negative = deteriorating
    if len(vital_trends) > 0:
        avg_change = total_change / len(vital_trends)
        trend_score = (improving_count - deteriorating_count) / len(vital_trends)
    else:
        avg_change = 0
        trend_score = 0
    
    # Determine status
    if deteriorating_count > improving_count and deteriorating_count >= 2:
        status = "DETERIORATING"
        reason = reasons[0] if reasons else "Multiple vitals worsening"
    elif improving_count > deteriorating_count and improving_count >= 2:
        status = "IMPROVING"
        reason = reasons[0] if reasons else "Multiple vitals improving"
    elif avg_change < 3.0:
        status = "STABLE"
        reason = "Vitals stable with minimal variation"
    else:
        status = "STABLE"
        reason = "Vitals showing minor fluctuations"
    
    return status, reason, round(trend_score, 3)


def analyze_trend(vitals: dict) -> dict:
    """
    Analyze trends in patient vitals using a rolling window.

    Compares the current reading to the average of recent readings
    to detect improving, stable, or deteriorating patterns.

    Args:
        vitals: Dictionary with keys HR, BP_sys, SpO2, RR, Temp

    Returns:
        dict: {
            "trend_status": "IMPROVING" | "STABLE" | "DETERIORATING",
            "trend_reason": str,
            "trend_score": float (-1 to 1, positive = improving)
        }
    """
    # Analyze individual vital trends
    vital_trends = _analyze_vital_trends(vitals)
    
    # Determine overall trend
    status, reason, score = _determine_overall_trend(vital_trends)
    
    return {
        "trend_status": status,
        "trend_reason": reason,
        "trend_score": score,
    }


def reset_buffers():
    """Reset all rolling buffers. Useful for new patient sessions."""
    for key in _vital_buffers:
        _vital_buffers[key].clear()


# --- Quick self-test ---
if __name__ == "__main__":
    import random
    
    print("Testing trend analysis engine...")
    
    # Simulate stable vitals
    print("\n--- Stable patient ---")
    for i in range(8):
        stable_vitals = {
            "HR": 75 + random.uniform(-2, 2),
            "BP_sys": 120 + random.uniform(-3, 3),
            "SpO2": 98 + random.uniform(-0.5, 0.5),
            "RR": 16 + random.uniform(-1, 1),
            "Temp": 37.0 + random.uniform(-0.1, 0.1),
        }
        result = analyze_trend(stable_vitals)
        if i >= 3:
            print(f"Sample {i+1}: {result}")
    
    # Simulate deteriorating patient
    print("\n--- Deteriorating patient ---")
    reset_buffers()
    for i in range(8):
        # Gradual deterioration
        deteriorating_vitals = {
            "HR": 80 + i * 5,           # Increasing
            "BP_sys": 120 - i * 4,      # Decreasing
            "SpO2": 98 - i * 1.5,       # Dropping
            "RR": 16 + i * 2,           # Increasing
            "Temp": 37.0 + i * 0.2,     # Rising
        }
        result = analyze_trend(deteriorating_vitals)
        if i >= 3:
            print(f"Sample {i+1}: {result}")
