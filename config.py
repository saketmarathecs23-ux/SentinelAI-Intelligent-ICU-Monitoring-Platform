"""
config.py

Global configuration constants for the ICU vitals data simulator MVP.

This file centralizes all static configuration parameters, making it easy to tune
and manage the simulator's behavior without altering the core logic. It includes
settings for data generation, API endpoints, and medical scenario definitions.

All values are intended to be human-readable and easily modifiable.
"""

# --- General Simulation Settings ---

# Data points generated per second (in Hertz).
# A higher rate provides more granular data but increases computational load.
SAMPLE_RATE_HZ = 1.0

# The default medical scenario to run when the simulator starts.
# This should match one of the keys in the SCENARIO_PRESETS dictionary.
DEFAULT_SCENARIO = "stable"


# --- API Endpoint Configuration ---

# Network host for the API server. "0.0.0.0" makes it accessible from any
# network interface, which is useful for containerized environments.
API_HOST = "0.0.0.0"

# Port for the API server.
API_PORT = 8000


# --- Medical & Vital Sign Definitions ---

# Defines the baseline "normal" physiological ranges for each vital sign.
# These values are used as the foundation for generating data in the "stable"
# scenario and are modified by other scenarios.
# Units:
# - Heart Rate (HR): beats per minute
# - Blood Pressure (BP): mmHg
# - SpO2: percentage
# - Respiratory Rate (RR): breaths per minute
# - Temperature (Temp): Celsius
VITAL_RANGES = {
    "hr": {"min": 60, "max": 100},
    "bp": {
        "systolic": {"min": 110, "max": 130},
        "diastolic": {"min": 70, "max": 85},
        "map": {"min": 80, "max": 100}, # Mean Arterial Pressure
    },
    "spo2": {"min": 95, "max": 100},
    "rr": {"min": 12, "max": 20},
    "temp": {"min": 36.5, "max": 37.5},
}

# Defines parameter modifiers for different medical scenarios.
# Each scenario adjusts the baseline vitals to simulate a specific clinical state.
# - 'bias': A value added to the baseline to shift the average.
# - 'noise': The amplitude of random fluctuations around the central value.
# - 'trend': A factor indicating the direction of change over time.
SCENARIO_PRESETS = {
    "stable": {
        "hr": {"bias": 0, "noise": 2},
        "bp_systolic": {"bias": 0, "noise": 5},
        "spo2": {"bias": 0, "noise": 0.5, "drop_prob": 0.01, "drop_amount": 2},
        "rr": {"bias": 0, "noise": 1},
        "temp": {"bias": 0, "noise": 0.1},
    },
    "tachycardia": {
        "hr": {"bias": 40, "noise": 5}, # Significantly elevated heart rate
        "bp_systolic": {"bias": -10, "noise": 8}, # Can sometimes drop
        "spo2": {"bias": -1, "noise": 1, "drop_prob": 0.05, "drop_amount": 3},
        "rr": {"bias": 5, "noise": 2}, # Often elevated
        "temp": {"bias": 0, "noise": 0.2},
    },
    "bradycardia": {
        "hr": {"bias": -30, "noise": 3}, # Significantly lowered heart rate
        "bp_systolic": {"bias": 0, "noise": 5},
        "spo2": {"bias": 0, "noise": 0.5, "drop_prob": 0.02, "drop_amount": 2},
        "rr": {"bias": -2, "noise": 1},
        "temp": {"bias": -0.2, "noise": 0.1},
    },
    "sepsis": {
        "hr": {"bias": 50, "noise": 10}, # High heart rate (tachycardia)
        "bp_systolic": {"bias": -25, "noise": 10, "trend": -0.1}, # Hypotensive trend
        "spo2": {"bias": -5, "noise": 2, "drop_prob": 0.1, "drop_amount": 5}, # Hypoxia
        "rr": {"bias": 10, "noise": 3}, # High respiratory rate (tachypnea)
        "temp": {"bias": 2, "noise": 0.5, "trend": 0.05}, # Fever (hyperthermia)
    },
    "hypotension": {
        "hr": {"bias": 15, "noise": 5}, # Compensatory tachycardia
        "bp_systolic": {"bias": -30, "noise": 10}, # Low blood pressure
        "spo2": {"bias": -2, "noise": 1, "drop_prob": 0.03, "drop_amount": 2},
        "rr": {"bias": 4, "noise": 2},
        "temp": {"bias": -0.5, "noise": 0.2}, # Can be associated with hypothermia
    },
}
