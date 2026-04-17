from __future__ import annotations
import asyncio
import random
import math
from datetime import datetime, timezone
from typing import Optional

from api.models.device import Device, DeviceState, DeviceType, EnergySnapshot
from core.logging_setup import logger


INITIAL_DEVICES: list[dict] = [
    {
        "id": "light_living_room",
        "name": "Living Room Light",
        "device_type": DeviceType.light,
        "area": "Living Room",
        "state": DeviceState(is_on=True, brightness=200),
    },
    {
        "id": "light_bedroom",
        "name": "Bedroom Light",
        "device_type": DeviceType.light,
        "area": "Bedroom",
        "state": DeviceState(is_on=False, brightness=128),
    },
    {
        "id": "fan_living_room",
        "name": "Ceiling Fan",
        "device_type": DeviceType.fan,
        "area": "Living Room",
        "state": DeviceState(is_on=True, fan_speed=60),
    },
    {
        "id": "sensor_temperature_kitchen",
        "name": "Kitchen Thermometer",
        "device_type": DeviceType.temperature_sensor,
        "area": "Kitchen",
        "state": DeviceState(is_on=True, temperature_celsius=22.4),
    },
    {
        "id": "monitor_energy_main",
        "name": "Main Panel Monitor",
        "device_type": DeviceType.energy_monitor,
        "area": "Utility",
        "state": DeviceState(is_on=True, power_kw=1.82),
    },
]


class DeviceService:
    def __init__(self):
        self._registry: dict[str, Device] = {}
        self._load_initial_devices()
        logger.info("DeviceService initialised with %d devices", len(self._registry))

    def _load_initial_devices(self):
        for entry in INITIAL_DEVICES:
            device = Device(**entry)
            self._registry[device.id] = device

    async def list_devices(self) -> list[Device]:
        await asyncio.sleep(0.05)
        self._drift_sensor_values()
        return list(self._registry.values())

    async def get_device(self, device_id: str) -> Optional[Device]:
        await asyncio.sleep(0.02)
        return self._registry.get(device_id)

    async def toggle_device(self, device_id: str) -> Optional[Device]:
        device = self._registry.get(device_id)
        if not device:
            return None

        await asyncio.sleep(0.08)

        new_state = device.state.model_copy(update={"is_on": not device.state.is_on})

        if device.device_type == DeviceType.energy_monitor:
            new_state = new_state.model_copy(
                update={"power_kw": round(random.uniform(0.5, 3.5), 2)}
            )

        self._registry[device_id] = device.model_copy(update={"state": new_state})
        logger.info("Toggled device %s -> is_on=%s", device_id, new_state.is_on)
        return self._registry[device_id]

    async def get_energy_snapshot(self) -> EnergySnapshot:
        await asyncio.sleep(0.04)
        self._drift_sensor_values()

        active_devices = [d for d in self._registry.values() if d.state.is_on]
        breakdown = []
        total_kw = 0.0

        for device in active_devices:
            estimated = self._estimate_power(device)
            total_kw += estimated
            breakdown.append(
                {"id": device.id, "name": device.name, "power_kw": round(estimated, 3)}
            )

        return EnergySnapshot(
            total_power_kw=round(total_kw, 3),
            devices_on=len(active_devices),
            timestamp_utc=datetime.now(timezone.utc).isoformat(),
            breakdown=breakdown,
        )

    def _estimate_power(self, device: Device) -> float:
        if device.device_type == DeviceType.light:
            brightness = device.state.brightness or 128
            return (brightness / 255) * 0.06
        if device.device_type == DeviceType.fan:
            speed = device.state.fan_speed or 50
            return (speed / 100) * 0.075
        if device.device_type == DeviceType.energy_monitor:
            return device.state.power_kw or 0.0
        return 0.0

    def _drift_sensor_values(self):
        now = datetime.now().timestamp()
        for device in self._registry.values():
            if device.device_type == DeviceType.temperature_sensor and device.state.is_on:
                base = 22.0
                drift = math.sin(now / 300) * 1.5 + random.uniform(-0.1, 0.1)
                updated_state = device.state.model_copy(
                    update={"temperature_celsius": round(base + drift, 1)}
                )
                self._registry[device.id] = device.model_copy(
                    update={"state": updated_state}
                )
            if device.device_type == DeviceType.energy_monitor and device.state.is_on:
                current = device.state.power_kw or 1.5
                nudge = random.uniform(-0.05, 0.05)
                new_kw = round(max(0.1, min(5.0, current + nudge)), 3)
                updated_state = device.state.model_copy(update={"power_kw": new_kw})
                self._registry[device.id] = device.model_copy(
                    update={"state": updated_state}
                )


device_service = DeviceService()
