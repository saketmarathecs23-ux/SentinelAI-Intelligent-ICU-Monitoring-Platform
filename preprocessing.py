"""
preprocessing.py

Consumes the raw data stream from the ingestion layer, applies a series of
preprocessing steps, and provides a cleaned, analysis-ready data stream.

This module sits between the `ingestion_layer` and downstream consumers like
feature extraction or alerting modules. Its purpose is to clean, normalize, and
structure the raw data to make it more reliable and easier to work with.

Key Preprocessing Steps:
- Clamping: Constrains data to physiologically plausible ranges.
- Forward-Fill: Handles short-term data gaps by carrying over the last known value.
- Smoothing: Applies a simple moving average (SMA) to reduce noise.
- Resampling: Aligns data to a consistent 1 Hz timeline.
- Flagging: Adds metadata about data quality (e.g., if a value was filled or clamped).
"""

import asyncio
import logging
from collections import deque
import pandas as pd

# Local import from the previous layer in the pipeline
from ingestion_layer import get_data_stream, start_ingestion_service

# --- Configuration ---

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - [%(name)s] - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
log = logging.getLogger(__name__)

# Define physiologically plausible ranges for clamping
PHYSIOLOGICAL_LIMITS = {
    "HR": {"min": 30, "max": 220},
    "BP_sys": {"min": 40, "max": 300},
    "BP_dia": {"min": 20, "max": 180},
    "SpO2": {"min": 50, "max": 100},
    "RR": {"min": 5, "max": 60},
    "Temp": {"min": 30.0, "max": 45.0},
}

# Window size for the Simple Moving Average (SMA) filter
SMA_WINDOW_SIZE = 5

# --- State Management ---

# Use deques to store recent values for SMA calculation. A deque is efficient
# for adding/removing items from both ends.
_sma_windows = {key: deque(maxlen=SMA_WINDOW_SIZE) for key in PHYSIOLOGICAL_LIMITS}

# Store the last known good value for each vital to handle forward-filling
_last_known_values = {}


def _preprocess_message(message: dict) -> dict:
    """
    Applies clamping, forward-filling, and smoothing to a single data message.
    """
    processed_message = message.copy()
    cleaning_flags = {}

    for vital, value in message.items():
        # Skip non-numeric or timestamp fields
        if vital not in PHYSIOLOGICAL_LIMITS or not isinstance(value, (int, float)):
            continue

        original_value = value

        # 1. Handle missing data (represented as None or 0)
        if value is None or value == 0:
            if vital in _last_known_values:
                value = _last_known_values[vital]
                cleaning_flags[f"{vital}_gap_filled"] = True
                log.debug(f"Filled gap for {vital} with last known value: {value}")
            else:
                # Cannot process further if no last known value exists
                continue

        # 2. Clamp to physiological limits
        limits = PHYSIOLOGICAL_LIMITS[vital]
        clamped_value = max(limits["min"], min(value, limits["max"]))
        if clamped_value != value:
            cleaning_flags[f"{vital}_outlier_clamped"] = True
            log.warning(f"Clamped outlier for {vital}. Original: {value}, Clamped: {clamped_value}")
            value = clamped_value

        # 3. Update and apply Simple Moving Average (SMA)
        window = _sma_windows[vital]
        window.append(value)
        sma_value = sum(window) / len(window)
        processed_message[vital] = round(sma_value, 2)

        # 4. Update the last known good value
        _last_known_values[vital] = value

    processed_message["cleaning_flags"] = cleaning_flags
    return processed_message

async def get_preprocessed_stream():
    """
    An async generator that yields cleaned, resampled, and analysis-ready data.
    
    This function consumes from the raw ingestion stream, buffers data over a
    1-second interval, and then processes the batch to produce a single,
    resampled data point.
    """
    log.info("Starting preprocessed stream. Waiting for raw data...")
    
    # Use pandas for robust resampling. We collect data into a list,
    # convert to a DataFrame, and resample to a 1-second frequency.
    data_buffer = []
    
    async for raw_message in get_data_stream():
        # Preprocess each message as it arrives
        processed_message = _preprocess_message(raw_message)
        
        # Add to buffer for resampling
        data_buffer.append(processed_message)
        
        # Check if the buffer spans more than a second to trigger resampling
        df = pd.DataFrame(data_buffer)
        df["timestamp"] = pd.to_datetime(df["timestamp"])
        df = df.set_index("timestamp")
        
        # Resample to 1-second intervals, taking the mean of any data in that second
        # and forward-filling any gaps that might appear.
        numeric_df = df.select_dtypes(include=["number"])
        resampled_df = numeric_df.resample("1s").mean().ffill()

        if not resampled_df.empty:
            # Yield each resampled row
            for timestamp, row in resampled_df.iterrows():
                # Convert row to dict and add back non-numeric fields
                output_message = row.to_dict()
                output_message["timestamp"] = timestamp.isoformat()
                # Carry over latest scenario and flags
                output_message["scenario"] = data_buffer[-1].get("scenario")
                output_message["cleaning_flags"] = data_buffer[-1].get("cleaning_flags", {})
                
                yield output_message
            
            # Clear the buffer after processing
            # Keep only the last data point to handle edge cases across seconds
            data_buffer = [data_buffer[-1]]

# --- Main execution for demonstration and testing ---

async def _demo():
    """
    A simple demonstration of the preprocessing pipeline.
    
    This demo starts the real ingestion service and then consumes data from the
    preprocessed stream, printing the cleaned output.
    """
    print("--- Preprocessing Layer Demonstration ---")
    
    # In a real application, this would be started by the main entry point.
    # For this demo, we start it here to ensure data is flowing.
    start_ingestion_service()
    
    print("\n--- Consuming data from the preprocessed stream --- (waiting for messages)")
    message_count = 0
    try:
        async with asyncio.timeout(30): # Run demo for 30 seconds
            async for processed_data in get_preprocessed_stream():
                print(f"Consumed Processed Data: {processed_data}")
                message_count += 1
                if message_count >= 5:
                    break
    except TimeoutError:
        print("\nDemo finished after 30 seconds.")
    finally:
        if message_count == 0:
            print("\nCould not consume any messages. Is the data generator running and ingestion_layer connected?")

if __name__ == "__main__":
    # This demo assumes the ingestion_layer can connect to a running WebSocket server.
    try:
        asyncio.run(_demo())
    except KeyboardInterrupt:
        print("\nDemonstration stopped by user.")
