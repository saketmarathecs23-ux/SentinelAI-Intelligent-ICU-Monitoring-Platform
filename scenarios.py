"""
scenarios.py

Defines the data structures for medical scenarios used in the vitals simulator.

This module builds on the baseline vital ranges from `config.py` to create
detailed, medically plausible parameter sets for various patient conditions.
Each scenario dictates the mean, range, trend, and event probabilities for each
vital sign, allowing the simulator to generate realistic and varied data streams.

This file contains only data definitions and should not include any executable
logic.
"""

from config import VITAL_RANGES

# A helper to calculate a baseline mean from the config ranges.
def _calculate_mean(vital_key, sub_key=None):
    """Calculates the mean of a vital's min/max range."""
    if sub_key:
        return (VITAL_RANGES[vital_key][sub_key]["min"] + VITAL_RANGES[vital_key][sub_key]["max"]) / 2
    return (VITAL_RANGES[vital_key]["min"] + VITAL_RANGES[vital_key]["max"]) / 2

# Defines the detailed parameter sets for each medical scenario.
# - mean: The central value around which the vital sign will fluctuate.
# - range: The min/max deviation from the mean, defining the normal fluctuation band.
# - trend: The general direction of the vital sign over time ("increasing", "decreasing", "stable").
# - event_probabilities: The likelihood of sudden, significant changes.
SCENARIOS = {
    "stable": {
        "hr": {
            "mean": _calculate_mean("hr"),
            "range": {"min": -5, "max": 5},
            "trend": "stable",
            "event_probabilities": {"spike": 0.001, "drop": 0.001},
        },
        "bp_systolic": {
            "mean": _calculate_mean("bp", "systolic"),
            "range": {"min": -10, "max": 10},
            "trend": "stable",
            "event_probabilities": {},
        },
        "bp_diastolic": {
            "mean": _calculate_mean("bp", "diastolic"),
            "range": {"min": -8, "max": 8},
            "trend": "stable",
            "event_probabilities": {},
        },
        "spo2": {
            "mean": 98,
            "range": {"min": -2, "max": 2},
            "trend": "stable",
            "event_probabilities": {"sudden_drop": 0.005},
        },
        "rr": {
            "mean": _calculate_mean("rr"),
            "range": {"min": -2, "max": 2},
            "trend": "stable",
            "event_probabilities": {},
        },
        "temp": {
            "mean": _calculate_mean("temp"),
            "range": {"min": -0.2, "max": 0.2},
            "trend": "stable",
            "event_probabilities": {},
        },
    },
    "tachycardia": {
        "hr": {
            "mean": 120,
            "range": {"min": -10, "max": 10},
            "trend": "stable",
            "event_probabilities": {"spike": 0.01, "drop": 0.002},
        },
        # Other vitals are mostly stable but can show minor compensatory changes.
        "bp_systolic": {"mean": 115, "range": {"min": -10, "max": 10}, "trend": "stable"},
        "bp_diastolic": {"mean": 75, "range": {"min": -8, "max": 8}, "trend": "stable"},
        "spo2": {"mean": 97, "range": {"min": -2, "max": 2}, "trend": "stable"},
        "rr": {"mean": 20, "range": {"min": -3, "max": 3}, "trend": "stable"},
        "temp": {"mean": 37.0, "range": {"min": -0.2, "max": 0.2}, "trend": "stable"},
    },
    "bradycardia": {
        "hr": {
            "mean": 45,
            "range": {"min": -5, "max": 5},
            "trend": "stable",
            "event_probabilities": {"spike": 0.002, "drop": 0.01},
        },
        "bp_systolic": {"mean": 110, "range": {"min": -10, "max": 10}, "trend": "stable"},
        "bp_diastolic": {"mean": 70, "range": {"min": -8, "max": 8}, "trend": "stable"},
        "spo2": {"mean": 98, "range": {"min": -2, "max": 2}, "trend": "stable"},
        "rr": {"mean": 14, "range": {"min": -2, "max": 2}, "trend": "stable"},
        "temp": {"mean": 36.8, "range": {"min": -0.2, "max": 0.2}, "trend": "stable"},
    },
    "hypertension": {
        "hr": {"mean": 90, "range": {"min": -8, "max": 8}, "trend": "stable"},
        "bp_systolic": {
            "mean": 160,
            "range": {"min": -15, "max": 15},
            "trend": "increasing",
            "event_probabilities": {"spike": 0.01},
        },
        "bp_diastolic": {
            "mean": 100,
            "range": {"min": -10, "max": 10},
            "trend": "increasing",
        },
        "spo2": {"mean": 96, "range": {"min": -2, "max": 2}, "trend": "stable"},
        "rr": {"mean": 18, "range": {"min": -2, "max": 2}, "trend": "stable"},
        "temp": {"mean": 37.0, "range": {"min": -0.2, "max": 0.2}, "trend": "stable"},
    },
    "hypotension": {
        "hr": {"mean": 110, "range": {"min": -10, "max": 10}, "trend": "increasing"}, # Compensatory
        "bp_systolic": {
            "mean": 85,
            "range": {"min": -8, "max": 8},
            "trend": "decreasing",
            "event_probabilities": {"drop": 0.01},
        },
        "bp_diastolic": {
            "mean": 55,
            "range": {"min": -5, "max": 5},
            "trend": "decreasing",
        },
        "spo2": {"mean": 95, "range": {"min": -3, "max": 3}, "trend": "stable"},
        "rr": {"mean": 22, "range": {"min": -3, "max": 3}, "trend": "stable"},
        "temp": {"mean": 36.5, "range": {"min": -0.3, "max": 0.3}, "trend": "stable"},
    },
    "hypoxemia": {
        "hr": {"mean": 105, "range": {"min": -10, "max": 10}, "trend": "increasing"},
        "bp_systolic": {"mean": 130, "range": {"min": -10, "max": 10}, "trend": "stable"},
        "bp_diastolic": {"mean": 80, "range": {"min": -8, "max": 8}, "trend": "stable"},
        "spo2": {
            "mean": 88,
            "range": {"min": -4, "max": 4},
            "trend": "decreasing",
            "event_probabilities": {"sudden_drop": 0.02},
        },
        "rr": {"mean": 28, "range": {"min": -4, "max": 4}, "trend": "increasing"},
        "temp": {"mean": 37.0, "range": {"min": -0.2, "max": 0.2}, "trend": "stable"},
    },
    "sepsis": {
        "hr": {"mean": 130, "range": {"min": -15, "max": 15}, "trend": "increasing"},
        "bp_systolic": {"mean": 90, "range": {"min": -10, "max": 10}, "trend": "decreasing"},
        "bp_diastolic": {"mean": 60, "range": {"min": -8, "max": 8}, "trend": "decreasing"},
        "spo2": {"mean": 92, "range": {"min": -5, "max": 5}, "trend": "decreasing", "event_probabilities": {"sudden_drop": 0.03}},
        "rr": {"mean": 30, "range": {"min": -5, "max": 5}, "trend": "increasing"},
        "temp": {"mean": 39.5, "range": {"min": -1, "max": 1}, "trend": "increasing"},
    },
    "arrhythmia": {
        "hr": {
            "mean": 80, # Baseline can be normal
            "range": {"min": -25, "max": 25}, # Wide, unpredictable swings
            "trend": "stable",
            "event_probabilities": {"spike": 0.05, "drop": 0.05, "irregular_beat": 0.15},
        },
        "bp_systolic": {"mean": 120, "range": {"min": -15, "max": 15}, "trend": "stable"},
        "bp_diastolic": {"mean": 75, "range": {"min": -10, "max": 10}, "trend": "stable"},
        "spo2": {"mean": 97, "range": {"min": -2, "max": 2}, "trend": "stable"},
        "rr": {"mean": 16, "range": {"min": -2, "max": 2}, "trend": "stable"},
        "temp": {"mean": 37.0, "range": {"min": -0.2, "max": 0.2}, "trend": "stable"},
    },
    "post_op_recovery": {
        "hr": {"mean": 85, "range": {"min": -10, "max": 10}, "trend": "decreasing"}, # Gradually returning to baseline
        "bp_systolic": {"mean": 130, "range": {"min": -10, "max": 10}, "trend": "decreasing"},
        "bp_diastolic": {"mean": 80, "range": {"min": -8, "max": 8}, "trend": "decreasing"},
        "spo2": {"mean": 99, "range": {"min": -1, "max": 1}, "trend": "stable"},
        "rr": {"mean": 18, "range": {"min": -3, "max": 3}, "trend": "decreasing"},
        "temp": {"mean": 36.2, "range": {"min": -0.3, "max": 0.3}, "trend": "increasing"}, # Warming up post-op
    },
}
