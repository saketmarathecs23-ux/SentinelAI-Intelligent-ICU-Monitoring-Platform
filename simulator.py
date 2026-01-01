"""
simulator.py

Core logic for the ICU vitals data simulator.

This module defines the `VitalSimulator` class, which is responsible for
generating time-series data for various physiological parameters based on
pre-defined medical scenarios. It handles state management, dynamic scenario
switching, and the application of noise, trends, and random events to create
medically plausible data streams.

This file is designed to be import-safe and contains no service or API logic.
"""

import time
import random
import typing
from datetime import datetime, timezone

# Configuration and scenario imports
from config import SAMPLE_RATE_HZ, DEFAULT_SCENARIO, VITAL_RANGES
from scenarios import SCENARIOS

# --- Robust Value Clamping with Fallbacks ---

# Fallback ranges for when a vital is not found in VITAL_RANGES config.
# These are conservative, wide ranges to prevent crashes.
FALLBACK_RANGES = {
    "hr": {"min": 30, "max": 220},
    "bp_systolic": {"min": 40, "max": 300},
    "bp_diastolic": {"min": 20, "max": 180},
    "spo2": {"min": 50, "max": 100},
    "rr": {"min": 5, "max": 60},
    "temp": {"min": 30.0, "max": 45.0},
}

def _find_vital_range(vital_key: str, sub_key: typing.Optional[str] = None) -> typing.Optional[dict]:
    """
    Tries to find the min/max range for a vital sign in VITAL_RANGES.
    It attempts multiple key formats and synonyms to be robust.
    
    Args:
        vital_key (str): The primary key for the vital (e.g., 'hr', 'bp_systolic').
        sub_key (str, optional): The secondary key, if any (e.g., 'systolic').

    Returns:
        A dictionary {'min': value, 'max': value} or None if not found.
    """
    # Define synonyms and possible key variations
    key_map = {
        "hr": ["hr", "HR", "heart_rate"],
        "bp_systolic": ["bp", "BP", "blood_pressure"],
        "bp_diastolic": ["bp", "BP", "blood_pressure"],
        "spo2": ["spo2", "SpO2", "oxygen_saturation"],
        "rr": ["rr", "RR", "respiratory_rate"],
        "temp": ["temp", "Temp", "temperature"],
    }
    
    sub_key_map = {
        "bp_systolic": ["systolic", "sys", "BP_sys"],
        "bp_diastolic": ["diastolic", "dia", "BP_dia"],
    }

    possible_keys = key_map.get(vital_key, [vital_key])
    possible_sub_keys = sub_key_map.get(vital_key, [sub_key] if sub_key else [])

    for v_key in possible_keys:
        if v_key in VITAL_RANGES:
            if not possible_sub_keys:
                return VITAL_RANGES[v_key]
            
            # This is for nested keys like BP
            for s_key in possible_sub_keys:
                if s_key in VITAL_RANGES[v_key]:
                    return VITAL_RANGES[v_key][s_key]
    return None

class VitalSimulator:
    """Generates synthetic vital signs based on a selected medical scenario."""

    def __init__(
        self,
        scenario: str = DEFAULT_SCENARIO,
        sample_rate: float = SAMPLE_RATE_HZ,
        random_seed: typing.Optional[int] = None,
    ):
        """
        Initializes the simulator with a given scenario and sample rate.

        Args:
            scenario (str): The name of the initial scenario.
            sample_rate (float): The number of data points to generate per second.
            random_seed (int, optional): A seed for the random number generator for reproducibility.
        """
        if random_seed is not None:
            random.seed(random_seed)

        self.sample_rate = sample_rate
        self._current_vitals = {}
        self.set_scenario(scenario)

    def set_scenario(self, scenario_name: str):
        """
        Switches the simulator to a new medical scenario.

        Args:
            scenario_name (str): The name of the scenario to switch to.

        Raises:
            ValueError: If the scenario_name is not found in SCENARIOS.
        """
        if scenario_name not in SCENARIOS:
            raise ValueError(f"Scenario '{scenario_name}' not found. Available: {list(SCENARIOS.keys())}")
        self.scenario_name = scenario_name
        self.scenario_params = SCENARIOS[scenario_name]
        self._initialize_vitals()
        print(f"Simulator switched to scenario: {scenario_name}")

    def _initialize_vitals(self):
        """Initializes or resets the vitals to the mean of the current scenario."""
        self._current_vitals = {
            "HR": self.scenario_params["hr"]["mean"],
            "BP_sys": self.scenario_params["bp_systolic"]["mean"],
            "BP_dia": self.scenario_params["bp_diastolic"]["mean"],
            "SpO2": self.scenario_params["spo2"]["mean"],
            "RR": self.scenario_params["rr"]["mean"],
            "Temp": self.scenario_params["temp"]["mean"],
        }

    def _apply_trend_and_noise(self, vital_name: str, vital_key: str, sub_key: typing.Optional[str] = None):
        """Applies trend and random noise to a vital sign."""
        params = self.scenario_params[vital_key]
        current_value = self._current_vitals[vital_name]

        # 1. Apply Trend
        trend = params.get("trend", "stable")
        if trend == "increasing":
            current_value += 0.1 * random.random()
        elif trend == "decreasing":
            current_value -= 0.1 * random.random()

        # 2. Apply Noise
        noise_range = params["range"]
        noise = random.uniform(noise_range["min"], noise_range["max"]) * 0.2 # Dampen noise for per-tick change
        new_value = current_value + noise

        # 3. Clamp to plausible medical ranges
        return self._clamp_value(new_value, vital_key, sub_key)

    def _check_for_events(self, vital_name: str, vital_key: str, current_value: float) -> float:
        """Checks for and applies random, discrete events to a vital sign."""
        params = self.scenario_params[vital_key]
        event_probs = params.get("event_probabilities", {})
        
        for event, probability in event_probs.items():
            if random.random() < probability / self.sample_rate: # Scale probability by sample rate
                if event == "sudden_drop":
                    return current_value - random.uniform(3, 8)
                if event == "spike":
                    return current_value + random.uniform(10, 20)
                if event == "irregular_beat": # Simulate a brief flutter
                    return current_value + random.choice([-15, 15])
        return current_value

    @staticmethod
    def _clamp_value(value: float, vital_key: str, sub_key: typing.Optional[str] = None) -> typing.Union[int, float]:
        """
        Ensures a value stays within medically plausible bounds and has the correct type.

        It first tries to find the official range from VITAL_RANGES using a fuzzy lookup.
        If no range is found, it uses a conservative hardcoded fallback range.
        Finally, it casts the value to the correct Python native type (int or float).

        Args:
            value (float): The raw vital sign value to clamp.
            vital_key (str): The key for the vital (e.g., 'hr', 'bp_systolic').
            sub_key (str, optional): The sub-key for nested vitals like BP.

        Returns:
            The clamped value as a JSON-serializable int or float.
        """
        min_val, max_val = None, None
        
        # 1. Find range using robust lookup
        found_range = _find_vital_range(vital_key, sub_key)
        
        if found_range:
            min_val, max_val = found_range.get("min"), found_range.get("max")
        
        # 2. If not found, use conservative fallback
        if min_val is None or max_val is None:
            fallback = FALLBACK_RANGES.get(vital_key, {})
            min_val = fallback.get("min", 0)
            max_val = fallback.get("max", 100)

        # 3. Clamp the value
        clamped_value = max(min_val, min(value, max_val))

        # 4. Ensure correct native Python type for JSON serialization
        if vital_key == "temp":
            return float(round(clamped_value, 2))
        else:
            return int(clamped_value)

    def generate_snapshot(self) -> dict:
        """
        Generates a single, comprehensive snapshot of all vital signs.

        Returns:
            dict: A dictionary containing the current timestamp, scenario, and all vital signs.
        """
        # Generate next values for each vital
        self._current_vitals["HR"] = self._apply_trend_and_noise("HR", "hr")
        self._current_vitals["BP_sys"] = self._apply_trend_and_noise("BP_sys", "bp_systolic", "systolic")
        self._current_vitals["BP_dia"] = self._apply_trend_and_noise("BP_dia", "bp_diastolic", "diastolic")
        self._current_vitals["SpO2"] = self._apply_trend_and_noise("SpO2", "spo2")
        self._current_vitals["RR"] = self._apply_trend_and_noise("RR", "rr")
        self._current_vitals["Temp"] = self._apply_trend_and_noise("Temp", "temp")

        # Apply discrete events
        self._current_vitals["HR"] = self._check_for_events("HR", "hr", self._current_vitals["HR"])
        self._current_vitals["SpO2"] = self._check_for_events("SpO2", "spo2", self._current_vitals["SpO2"])

        # Ensure diastolic is not higher than systolic
        if self._current_vitals["BP_dia"] >= self._current_vitals["BP_sys"]:
            self._current_vitals["BP_dia"] = self._current_vitals["BP_sys"] - random.uniform(10, 20)

        # Calculate Mean Arterial Pressure (MAP)
        map_val = (2 * self._current_vitals["BP_dia"] + self._current_vitals["BP_sys"]) / 3

        # Format and return the final snapshot
        return {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "scenario": self.scenario_name,
            "HR": int(self._current_vitals["HR"]),
            "BP_sys": int(self._current_vitals["BP_sys"]),
            "BP_dia": int(self._current_vitals["BP_dia"]),
            "MAP": int(map_val),
            "SpO2": int(self._current_vitals["SpO2"]),
            "RR": int(self._current_vitals["RR"]),
            "Temp": round(self._current_vitals["Temp"], 2),
        }

    def generate_stream(self, duration: float) -> typing.List[dict]:
        """
        Generates a list of vital sign snapshots over a specified duration.

        Args:
            duration (float): The total duration in seconds to generate data for.

        Returns:
            list[dict]: A list of vital sign snapshots.
        """
        snapshots = []
        num_samples = int(duration * self.sample_rate)
        for _ in range(num_samples):
            snapshots.append(self.generate_snapshot())
            time.sleep(1 / self.sample_rate)
        return snapshots

    def continuous_stream(self) -> typing.Generator[dict, None, None]:
        """
        Yields vital sign snapshots indefinitely in real-time.

        Yields:
            Generator[dict, None, None]: A generator producing a new snapshot at each interval.
        """
        while True:
            yield self.generate_snapshot()
            time.sleep(1 / self.sample_rate)

# --- Main execution for testing and demonstration ---
if __name__ == "__main__":
    print("--- Vital Simulator Demonstration ---")
    
    # Initialize with default scenario ('stable')
    simulator = VitalSimulator(random_seed=42)
    
    print("\n--- Generating 5 snapshots for 'stable' scenario ---")
    for i in range(5):
        snapshot = simulator.generate_snapshot()
        print(f"Snapshot {i+1}: {snapshot}")
        time.sleep(0.5)

    # Switch scenario and demonstrate
    print("\n--- Switching to 'sepsis' scenario ---")
    simulator.set_scenario("sepsis")

    print("\n--- Generating 5 snapshots for 'sepsis' scenario ---")
    for i in range(5):
        snapshot = simulator.generate_snapshot()
        print(f"Snapshot {i+1}: {snapshot}")
        time.sleep(0.5)

    print("\n--- Demonstration Complete ---")