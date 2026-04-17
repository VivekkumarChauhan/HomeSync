from __future__ import annotations
import logging
from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, DEVICE_TYPE_FAN
from .coordinator import HomeSyncCoordinator

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: HomeSyncCoordinator = hass.data[DOMAIN][entry.entry_id]

    switch_entities = [
        HomeSyncFanSwitch(coordinator, device_id, device_data)
        for device_id, device_data in coordinator.data["devices"].items()
        if device_data.get("device_type") == DEVICE_TYPE_FAN
    ]

    async_add_entities(switch_entities, update_before_add=True)


class HomeSyncFanSwitch(CoordinatorEntity, SwitchEntity):
    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: HomeSyncCoordinator,
        device_id: str,
        device_data: dict,
    ):
        super().__init__(coordinator)
        self._device_id = device_id
        self._attr_unique_id = f"homesync_{device_id}"
        self._attr_name = device_data["name"]
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, device_id)},
            name=device_data["name"],
            manufacturer="HomeSync",
            model="Smart Fan",
            suggested_area=device_data.get("area"),
        )

    @property
    def _device(self) -> dict | None:
        return self.coordinator.get_device(self._device_id)

    @property
    def is_on(self) -> bool:
        device = self._device
        return device["state"]["is_on"] if device else False

    @property
    def available(self) -> bool:
        device = self._device
        return device is not None and device.get("available", True)

    @property
    def extra_state_attributes(self) -> dict:
        device = self._device
        if not device:
            return {}
        return {"fan_speed": device["state"].get("fan_speed")}

    async def async_turn_on(self, **kwargs: Any) -> None:
        device = self._device
        if device and not device["state"]["is_on"]:
            await self.coordinator.client.toggle_device(self._device_id)
            await self.coordinator.async_request_refresh()

    async def async_turn_off(self, **kwargs: Any) -> None:
        device = self._device
        if device and device["state"]["is_on"]:
            await self.coordinator.client.toggle_device(self._device_id)
            await self.coordinator.async_request_refresh()
