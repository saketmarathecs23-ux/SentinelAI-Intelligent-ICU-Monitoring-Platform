"""
ingestion_layer.py

Connects to the vital signs data stream generator via WebSocket, ingests the
data, and makes it available for downstream processing through a buffered queue.

This module acts as a robust, asynchronous client that handles data ingestion,
error handling, and automatic reconnections. It is designed to be the first
stage in a data processing pipeline.

Key Components:
- WebSocket Client: Connects to a server (e.g., ws://localhost:8765).
- Asyncio Queue: Acts as a thread-safe, asynchronous buffer. This decouples
  the data ingestion from its consumption, preventing backpressure issues if
  downstream processing is slow.
- Reconnection Logic: If the connection is lost, it automatically tries to
  reconnect after a short delay.
- Async Generator: Provides a clean, modern interface for other modules to
  consume the data stream.
"""

import asyncio
import json
import logging
import websockets

# --- Configuration ---

# The URI of the WebSocket server that is generating the vitals data.
WEBSOCKET_URI = "ws://localhost:8765"

# Delay in seconds before attempting to reconnect after a disconnection.
RECONNECT_DELAY_S = 5

# --- Logging Setup ---

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - [%(name)s] - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
log = logging.getLogger(__name__)

# --- Global Data Queue ---

# An asyncio.Queue is used as a buffer. The WebSocket client pushes messages
# into this queue, and downstream consumers pull from it. This is crucial for
# decoupling the network I/O from the processing logic.
_data_queue = asyncio.Queue()

async def _websocket_listener():
    """
    The core task that connects to the WebSocket and listens for messages.
    
    This function runs in an infinite loop to ensure it always tries to
    maintain a connection. If the connection is lost, it logs the error
    and attempts to reconnect after the specified delay.
    """
    while True:
        try:
            # The `async with` block ensures the connection is properly closed
            # even if errors occur.
            async with websockets.connect(WEBSOCKET_URI) as websocket:
                log.info(f"Successfully connected to WebSocket server at {WEBSOCKET_URI}")
                
                # The `async for` loop efficiently waits for and iterates over
                # incoming messages as they arrive.
                async for message in websocket:
                    try:
                        # Assuming the message is a JSON string
                        data = json.loads(message)
                        await _data_queue.put(data)
                        log.debug(f"Received and queued message: {data}")
                    except json.JSONDecodeError:
                        log.warning(f"Received non-JSON message: {message}")

        except (websockets.exceptions.ConnectionClosedError, ConnectionRefusedError) as e:
            log.error(f"Connection lost to {WEBSOCKET_URI}: {e}. Attempting to reconnect in {RECONNECT_DELAY_S}s...")
            await asyncio.sleep(RECONNECT_DELAY_S)
        except Exception as e:
            log.critical(f"An unexpected error occurred: {e}. Reconnecting in {RECONNECT_DELAY_S}s...")
            await asyncio.sleep(RECONNECT_DELAY_S)

async def get_data_stream():
    """
    An async generator that provides a stream of vitals data.

    This is the public interface for downstream consumers. It abstracts away the
    queue, providing a simple `async for` loop to get data.

    Yields:
        dict: A JSON message (as a Python dictionary) from the data stream.
    """
    while True:
        # `queue.get()` will wait here until a message is available in the queue.
        data = await _data_queue.get()
        yield data
        # `queue.task_done()` can be used here if queue management is needed.

def start_ingestion_service():
    """
    Starts the background task that listens to the WebSocket.
    
    This should be called once when the application starts.
    It creates a non-blocking background task for the listener.
    """
    log.info("Starting the WebSocket ingestion service in the background.")
    asyncio.create_task(_websocket_listener())

# --- Main execution for demonstration and testing ---

async def _demo():
    """
    A simple demonstration of how to use the ingestion layer.
    
    It starts the ingestion service and then consumes a few messages from the
    stream, printing them to the console.
    """
    print("--- Ingestion Layer Demonstration ---")
    print(f"Attempting to connect to WebSocket at {WEBSOCKET_URI}...")
    
    # Start the background listener task
    start_ingestion_service()
    
    print("\n--- Consuming data from the stream --- (waiting for messages)")
    message_count = 0
    try:
        # Use `asyncio.timeout` to run the consumer for a limited time
        async with asyncio.timeout(30): # Run for 30 seconds
            async for data_point in get_data_stream():
                print(f"Consumed data: {data_point}")
                message_count += 1
                if message_count >= 5:
                    print("\nConsumed 5 messages, stopping demo.")
                    break
    except TimeoutError:
        print("\nDemo finished after 30 seconds.")
    finally:
        if message_count == 0:
            print("\nCould not consume any messages. Is the data generator running?")

if __name__ == "__main__":
    # To run this demo, you need a WebSocket server running on localhost:8765
    # that sends JSON messages.
    try:
        asyncio.run(_demo())
    except KeyboardInterrupt:
        print("\nDemonstration stopped by user.")
