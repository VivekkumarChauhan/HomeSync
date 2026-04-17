from __future__ import annotations
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


class DeviceType(str, Enum):
    light = "light"
    fan = "fan"
    temperature_sensor = "temperature_sensor"
    energy_monitor = "energy_monitor"


class DeviceState(BaseModel):
    is_on: bool = False
    brightness: Optional[int] = Field(None, ge=0, le=255)
    fan_speed: Optional[int] = Field(None, ge=0, le=100)
    temperature_celsius: Optional[float] = None
    power_kw: Optional[float] = None


class Device(BaseModel):
    id: str
    name: str
    device_type: DeviceType
    area: str
    state: DeviceState
    available: bool = True


class DeviceToggleResponse(BaseModel):
    id: str
    name: str
    is_on: bool
    message: str


class EnergySnapshot(BaseModel):
    total_power_kw: float
    devices_on: int
    timestamp_utc: str
    breakdown: list[dict]
