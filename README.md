# ICU Vitals Simulator & Dashboard MVP

This project is a full-stack Minimum Viable Product (MVP) that simulates and displays live ICU patient vitals. It consists of a Python backend that generates and processes data, and a Next.js frontend for visualization.

## Project Architecture

The repository is structured into two main parts:

1.  **Python Data Pipeline (Root Directory)**: A series of scripts that generate, ingest, and preprocess synthetic medical data.
2.  **Next.js Frontend (`/icu-dashboard`)**: A web application to visualize the data.

---

## 1. Python Data Pipeline

The backend is a data processing pipeline that simulates a real-time stream of patient vitals.

### Modules

-   `config.py`: Static configuration for simulation parameters, vital ranges, and API settings.
-   `scenarios.py`: Defines detailed medical scenarios (e.g., "stable", "sepsis") with specific vital sign parameters.
-   `simulator.py`: The core class `VitalSimulator` that generates data based on the selected scenario.
-   `api.py`: A FastAPI server that exposes the simulator via REST and WebSocket endpoints.
-   `data_stream_generator.py`: A simple WebSocket server that acts as the source of the raw data stream.
-   `ingestion_layer.py`: A WebSocket client that connects to the generator and buffers incoming data into a queue.
-   `preprocessing.py`: Consumes data from the ingestion queue, applies cleaning filters (SMA, clamping), and prepares it for analysis.
-   `main.py`: The main entry point to run the entire data pipeline from generation to preprocessing.

### Setup and Running the Pipeline

1.  **Install Dependencies**:
    It is recommended to use a virtual environment.

    ```bash
    pip install "fastapi[all]" uvicorn websockets pandas
    ```

2.  **Run the Full Pipeline**:
    The `main.py` script orchestrates the entire process from data generation to preprocessing.

    ```bash
    python main.py
    ```
    This will start the generator, connect the ingestion layer, and begin printing preprocessed data to the console.

### Available API Endpoints

The `api.py` file contains a FastAPI application that can be run as an alternative to the `main.py` pipeline. To run it:

```bash
uvicorn api:app --host 0.0.0.0 --port 8000 --reload
```

The following endpoints will be available:

#### REST API

-   **`GET /status`**: Returns the simulator's current active scenario.
-   **`GET /scenarios`**: Lists all available medical scenarios.
-   **`GET /snapshot`**: Returns a single, current snapshot of vital signs.
-   **`POST /set_scenario`**: Switches the simulator to a new scenario.
    -   **Body**: `{"scenario": "<scenario_name>"}`

#### WebSocket API

-   **`GET /ws/stream`**: Establishes a WebSocket connection to stream live vital signs data in real-time.

---

## 2. Next.js Frontend Dashboard

For details on the frontend application, please see the specific README inside the `icu-dashboard` directory.

[**>> Go to Frontend README](./icu-dashboard/README.md)**
