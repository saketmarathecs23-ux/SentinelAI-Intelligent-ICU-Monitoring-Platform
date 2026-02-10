"""
main.py

Main entry point for running the full ICU data processing pipeline.

This script orchestrates the entire MVP pipeline:
1. Starts the `data_stream_generator` WebSocket server.
2. Starts the `ingestion_layer` to connect to the generator and buffer data.
3. Starts the `preprocessing` layer to consume, clean, and analyze the data.
4. Prints the final, preprocessed data to the console.

This setup demonstrates the end-to-end flow of data from generation to consumption.
"""

import asyncio
import logging

# --- Project Imports ---

# 1. The data source: a simple WebSocket server that generates vitals data.
from data_stream_generator import start_generator_server

# 2. The ingestion layer: connects to the generator and puts data in a queue.
from ingestion_layer import start_ingestion_service

# 3. The preprocessing layer: consumes from the queue, cleans data, and yields it.
from preprocessing import get_preprocessed_stream

# 4. Risk scoring engine: calculates MEWS score for clinical risk assessment.
from risk_engine import calculate_mews

# 5. Anomaly detection engine: detects unusual vital patterns using Isolation Forest.
from anomaly_engine import detect_anomaly

# 6. Trend analysis engine: tracks vital sign trends over time.
from trend_engine import analyze_trend

# 7. Alert prioritization engine: generates prioritized clinical alerts.
from alert_engine import generate_alert

# 8. Explainability engine: generates human-readable clinical reasoning.
from explainability_engine import generate_explanation

# --- Configuration ---

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - [%(name)s] - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
log = logging.getLogger(__name__)

# --- Main Application Logic ---

async def main():
    """
    Sets up and runs the asynchronous data pipeline.
    """
    log.info("--- Starting ICU Monitoring Pipeline MVP ---")

    # 1. Start the data stream generator (WebSocket server) in the background.
    # This task will run forever until the main script is stopped.
    generator_task = asyncio.create_task(start_generator_server())
    log.info("Data stream generator has been started.")
    
    # Give the server a moment to start up before the client tries to connect.
    await asyncio.sleep(1)

    # 2. Start the ingestion layer service in the background.
    # This connects to the generator and starts filling the raw data queue.
    start_ingestion_service()
    log.info("Ingestion service has been started.")

    # 3. Start consuming and processing data from the final, preprocessed stream.
    # The `get_preprocessed_stream` function will pull from the ingestion queue
    # and yield cleaned data points.
    log.info("Starting to consume from the preprocessed data stream...")
    
    message_count = 0
    try:
        async for processed_data in get_preprocessed_stream():
            # The final, cleaned data is now ready for use.
            # Attach MEWS risk assessment before output.
            processed_data["risk_assessment"] = calculate_mews(processed_data)
            
            # Attach anomaly detection after MEWS scoring.
            processed_data["anomaly_detection"] = detect_anomaly(processed_data)
            
            # Attach trend analysis after anomaly detection.
            processed_data["trend_analysis"] = analyze_trend(processed_data)
            
            # Generate prioritized clinical alert based on all analyses.
            processed_data["clinical_alert"] = generate_alert(processed_data)
            
            # Generate human-readable clinical explanation.
            processed_data["ai_explanation"] = generate_explanation(processed_data)
            
            # Print the enriched record with all analyses.
            print(f"[PIPELINE OUTPUT] Preprocessed Vitals: {processed_data}")
            
            message_count += 1
            # Stop after a few messages for this demonstration.
            if message_count >= 10:
                log.info("Demo finished after receiving 10 messages.")
                break
    except Exception as e:
        log.error(f"An error occurred during pipeline execution: {e}")
    finally:
        # 4. Gracefully shut down the background tasks.
        log.info("Shutting down the pipeline...")
        generator_task.cancel()
        try:
            await generator_task
        except asyncio.CancelledError:
            log.info("Data stream generator has been stopped.")
        
        # In a larger app, we would also have a handle to the ingestion task
        # to cancel it here.

if __name__ == "__main__":
    try:
        # Run the main asynchronous pipeline.
        asyncio.run(main())
    except KeyboardInterrupt:
        log.info("Pipeline stopped by user.")