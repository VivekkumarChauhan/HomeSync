# HomeSync

## 📄 Project Description

HomeSync is an advanced, software-only smart home integration system built for Home Assistant that enables seamless monitoring and control of virtual IoT devices through a custom REST API backend. The project simulates a real-world home automation environment without requiring physical hardware, demonstrating scalable architecture and modern integration patterns.

The system consists of a custom Home Assistant integration developed in Python that communicates asynchronously with a backend service built using FastAPI. It supports multiple entity types such as lights, switches, fans, temperature sensors, and energy monitors, allowing users to interact with devices directly from the Home Assistant dashboard. The integration leverages the DataUpdateCoordinator pattern to efficiently manage periodic data updates and ensure real-time synchronization between the backend and the frontend interface.

HomeSync implements API-based authentication, dynamic configuration through Config Flow and Options Flow, and robust error handling for reliable communication. The backend simulates device behavior and maintains state using structured JSON responses, enabling realistic interaction scenarios such as toggling devices, adjusting brightness, and tracking energy consumption.

The project follows clean architecture principles with modular design, asynchronous programming, and separation of concerns between the integration layer and the backend service. It also includes unit and integration testing using pytest to ensure system reliability and performance.

Overall, HomeSync serves as a practical demonstration of building scalable smart home integrations, combining backend development, API design, and platform integration into a cohesive, production-ready solution suitable for real-world applications and technical interviews.

---

## 🧠 What HomeSync Actually Does

HomeSync lets you control and monitor smart home devices in Home Assistant using a custom backend API—without needing real hardware.

### 🔄 The Simple Flow
1. You open the Home Assistant dashboard.
2. You see virtual devices like **Lights**, **Fans**, and **Sensors**.
3. You click ON/OFF or change a value (like adjusting brightness).
4. Home Assistant calls the HomeSync integration.
5. The integration sends an API request to the backend.
6. The backend API updates the device state and sends a response back.
7. Your UI updates instantly.

### ⚙️ What This Architecture Demonstrates
- **Backend Development:** REST APIs and State management.
- **Integration Systems:** Connecting and brokering communication between independent services.
- **Async Programming:** Building fast, non-blocking systems in Python.
- **Real-world Architecture:** The complete lifecycle of Client ↔ Server ↔ Dashboard.

---
## Project Structure

```
homesync/
├── backend/
│   ├── api/
│   │   ├── models/
│   │   │   └── device.py          # Pydantic v2 models
│   │   ├── routes/
│   │   │   ├── devices.py         # GET/POST /devices endpoints
│   │   │   └── energy.py          # GET /energy endpoint
│   │   └── services/
│   │       └── device_service.py  # Async service layer + simulation
│   ├── core/
│   │   ├── config.py              # Pydantic settings
│   │   ├── logging_setup.py       # Structured logging
│   │   └── security.py            # API key auth dependency
│   ├── tests/
│   │   ├── conftest.py            # Fixtures and ASGI client
│   │   └── test_devices.py        # Endpoint tests
│   ├── main.py                    # FastAPI application
│   └── requirements.txt
├── integration/
│   └── custom_components/
│       └── homesync/
│           ├── __init__.py        # Entry setup/unload
│           ├── manifest.json
│           ├── const.py
│           ├── config_flow.py     # Config + Options flow
│           ├── coordinator.py     # DataUpdateCoordinator
│           ├── api_client.py      # aiohttp client + retry logic
│           ├── light.py           # LightEntity
│           ├── switch.py          # SwitchEntity (fan)
│           ├── sensor.py          # SensorEntity (temp + energy)
│           └── strings.json
└── frontend/
    └── index.html                 # TailwindCSS landing page
```

## Quick Start

### Backend

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

API runs at `http://localhost:8000`. Use header `X-API-Key: homesync-dev-key-2024`.

### Run Tests

```bash
cd backend
pytest tests/ -v
```

### Home Assistant Integration

```bash
cp -r integration/custom_components/homesync ~/.homeassistant/custom_components/
```

Restart Home Assistant, then add the integration via **Settings → Devices & Services → Add Integration → HomeSync**.

Enter your API URL (`http://localhost:8000`) and API key.

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/devices` | List all devices |
| GET | `/devices/{id}` | Get a single device |
| POST | `/devices/{id}/toggle` | Toggle device on/off |
| GET | `/energy` | Current energy snapshot |
| GET | `/health` | Health check |

All endpoints (except `/health`) require `X-API-Key` header.

## Simulated Devices

| ID | Type | Area |
|----|------|------|
| `light_living_room` | light | Living Room |
| `light_bedroom` | light | Bedroom |
| `fan_living_room` | fan | Living Room |
| `sensor_temperature_kitchen` | temperature_sensor | Kitchen |
| `monitor_energy_main` | energy_monitor | Utility |

## Configuration

Set via `.env` in the `backend/` directory:

```
API_KEY=your-secret-key
UPDATE_INTERVAL=30
LOG_LEVEL=INFO
HOST=0.0.0.0
PORT=8000
```
