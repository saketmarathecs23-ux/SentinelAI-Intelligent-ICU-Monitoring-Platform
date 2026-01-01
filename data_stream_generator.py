"""
data_stream_generator.py

A simple WebSocket server that generates and streams synthetic vitals data.
This acts as the source of data for the ICU monitoring pipeline.
"""
import asyncio
import json
import random
import websockets

async def data_generator_handler(websocket, path=None):
    """Handles a client connection and streams data."""
    print(f"Client connected from {path}")
    try:
        while True:
            data = {
                "timestamp": asyncio.get_event_loop().time(),
                "HR": random.randint(60, 120),
                "BP_sys": random.randint(110, 140),
                "BP_dia": random.randint(70, 90),
                "SpO2": random.randint(95, 100),
                "RR": random.randint(12, 20),
                "Temp": round(random.uniform(36.5, 37.5), 2),
                "scenario": "stable"
            }
            await websocket.send(json.dumps(data))
            await asyncio.sleep(0.5) # Stream data every 500ms
    except websockets.exceptions.ConnectionClosed:
        print(f"Client disconnected from {path}")
    except Exception as e:
        print(f"An error occurred: {e}")

async def start_generator_server(host="localhost", port=8765):
    """Starts the WebSocket data generator server."""
    server = await websockets.serve(data_generator_handler, host, port)
    print(f"Data stream generator started on ws://{host}:{port}")
    return server

if __name__ == "__main__":
    async def main():
        server = await start_generator_server()
        await server.wait_closed()

    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Server stopped.")
