from __future__ import annotations
import logging

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfPower, UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, DEVICE_TYPE_TEMPERATURE, DEVICE_TYPE_ENERGY
from .coordinator import HomeSyncCoordinator

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: HomeSyncCoordinator = hass.data[DOMAIN][entry.entry_id]

    sensors: list[SensorEntity] = []

    for device_id, device_data in coordinator.data["devices"].items():
        dtype = device_data.get("device_type")
        if dtype == DEVICE_TYPE_TEMPERATURE:
            sensors.append(HomeSyncTemperatureSensor(coordinator, device_id, device_data))
        elif dtype == DEVICE_TYPE_ENERGY:
            sensors.append(HomeSyncEnergyMonitor(coordinator, device_id, device_data))

    async_add_entities(sensors, update_before_add=True)


class HomeSyncTemperatureSensor(CoordinatorEntity, SensorEntity):
    _attr_has_entity_name = True
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS

    def __init__(
        self,
        coordinator: HomeSyncCoordinator,
        device_id: str,
        device_data: dict,
    ):
        super().__init__(coordinator)
        self._device_id = device_id
        self._attr_unique_id = f"homesync_{device_id}_temperature"
        self._attr_name = device_data["name"]
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, device_id)},
            name=device_data["name"],
            manufacturer="HomeSync",
            model="Temperature Sensor",
            suggested_area=device_data.get("area"),
        )

    @property
    def _device(self) -> dict | None:
        return self.coordinator.get_device(self._device_id)

    @property
    def native_value(self) -> float | None:
        device = self._device
        if not device:
            return None
        return device["state"].get("temperature_celsius")

    @property
    def available(self) -> bool:
        device = self._device
        return device is not None and device.get("available", True)


class HomeSyncEnergyMonitor(CoordinatorEntity, SensorEntity):
    _attr_has_entity_name = True
    _attr_device_class = SensorDeviceClass.POWER
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfPower.KILO_WATT

    def __init__(
        self,
        coordinator: HomeSyncCoordinator,
        device_id: str,
        device_data: dict,
    ):
        super().__init__(coordinator)
        self._device_id = device_id
        self._attr_unique_id = f"homesync_{device_id}_power"
        self._attr_name = device_data["name"]
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, device_id)},
            name=device_data["name"],
            manufacturer="HomeSync",
            model="Energy Monitor",
            suggested_area=device_data.get("area"),
        )

    @property
    def _device(self) -> dict | None:
        return self.coordinator.get_device(self._device_id)

    @property
    def native_value(self) -> float | None:
        device = self._device
        if not device:
            return None
        return device["state"].get("power_kw")

    @property
    def available(self) -> bool:
        device = self._device
        return device is not None and device.get("available", True)

    @property
    def extra_state_attributes(self) -> dict:
        energy_data = (self.coordinator.data or {}).get("energy")
        if not energy_data:
            return {}
        return {
            "total_power_kw": energy_data.get("total_power_kw"),
            "devices_on": energy_data.get("devices_on"),
            "last_updated": energy_data.get("timestamp_utc"),
        }
