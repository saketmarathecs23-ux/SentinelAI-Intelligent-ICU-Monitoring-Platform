"""
api.py

Exposes the vital signs simulator via a FastAPI application.

This module creates REST and WebSocket endpoints to interact with the VitalSimulator.
It allows clients to retrieve data snapshots, stream data in real-time, and
dynamically change the active medical scenario.

This file is intended to be run by a web server like Uvicorn.
"""

import asyncio
import uvicorn
from fastapi import FastAPI, WebSocket, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from starlette.websockets import WebSocketDisconnect

# Local imports
from config import API_HOST, API_PORT, DEFAULT_SCENARIO, SAMPLE_RATE_HZ
from scenarios import SCENARIOS
from simulator import VitalSimulator
from risk_engine import calculate_mews
from anomaly_engine import detect_anomaly
from trend_engine import analyze_trend
from alert_engine import generate_alert

# --- Application Setup ---

app = FastAPI(
    title="ICU Vital Signs Simulator API",
    description="An API for generating and streaming synthetic, medically plausible vital signs data.",
    version="1.0.0",
)

# Enable CORS for frontend integration (allow all origins for this MVP)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

# Create a single, reusable instance of the simulator
simulator = VitalSimulator(scenario=DEFAULT_SCENARIO, sample_rate=SAMPLE_RATE_HZ)


# --- Pydantic Models for Request Bodies ---

class SetScenarioRequest(BaseModel):
    """Request model for setting a new scenario."""
    scenario: str


# --- REST Endpoints ---

@app.get("/status", summary="Get Simulator Status")
async def get_status():
    """Returns the current status of the simulator, including the active scenario."""
    return {
        "scenario": simulator.scenario_name,
        "sample_rate_hz": simulator.sample_rate,
        "is_streaming": False, # Placeholder for future state tracking
    }

@app.get("/scenarios", summary="List Available Scenarios")
async def list_scenarios():
    """Returns a list of all available medical scenario names."""
    return list(SCENARIOS.keys())

@app.get("/snapshot", summary="Get a Single Vitals Snapshot")
async def get_snapshot():
    """Generates and returns a single snapshot of the current vital signs with full AI analysis."""
    snapshot = simulator.generate_snapshot()
    
    # Add risk assessment
    risk = calculate_mews(snapshot)
    snapshot["risk_assessment"] = risk
    
    # Add anomaly detection
    anomaly = detect_anomaly(snapshot)
    snapshot["anomaly_detection"] = anomaly
    
    # Add trend analysis
    trend = analyze_trend(snapshot)
    snapshot["trend_analysis"] = trend
    
    # Generate alert (uses all analysis results)
    alert = generate_alert(snapshot)
    snapshot["clinical_alert"] = alert
    snapshot["alert_level"] = alert["alert_level"]
    
    return snapshot

@app.get("/stream", summary="Get a Timed Stream of Vitals")
async def get_stream(duration: int = Query(10, ge=1, le=60)):
    """ 
    Generates a list of vital sign snapshots over a specified duration.
    
    Args:
        duration (int): The duration in seconds to stream data for (min: 1, max: 60).
    """
    # In a real-world high-frequency scenario, this would be inefficient.
    # For this MVP, it's a simple way to provide a sample list.
    num_samples = int(duration * simulator.sample_rate)
    return [simulator.generate_snapshot() for _ in range(num_samples)]

@app.post("/set_scenario", summary="Set a New Scenario")
async def set_scenario(request: SetScenarioRequest):
    """Switches the simulator to a new medical scenario."""
    try:
        simulator.set_scenario(request.scenario)
        return {"message": f"Simulator scenario changed to '{request.scenario}'"}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# --- WebSocket Endpoint ---

@app.websocket("/ws/stream")
async def websocket_stream(websocket: WebSocket):
    """ 
    Establishes a WebSocket connection to stream vital signs data in real-time.
    Data is pushed to the client at the configured sample rate.
    """
    await websocket.accept()
    print("WebSocket client connected.")
    try:
        # Use the continuous stream generator from the simulator
        for snapshot in simulator.continuous_stream():
            await websocket.send_json(snapshot)
            # The delay is handled within the simulator's generator
            # We add a small async sleep to prevent blocking the event loop completely
            await asyncio.sleep(1 / simulator.sample_rate)
    except WebSocketDisconnect:
        print("WebSocket client disconnected.")
    except Exception as e:
        print(f"An error occurred in the WebSocket stream: {e}")
    finally:
        # No explicit close needed as the context manager handles it
        print("WebSocket connection closed.")


# --- Main execution for standalone testing ---

if __name__ == "__main__":
    print(f"--- Starting Vital Signs Simulator API on {API_HOST}:{API_PORT} ---")
    uvicorn.run("api:app", host=API_HOST, port=API_PORT, reload=True)
