from __future__ import annotations
import logging
from datetime import timedelta

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api_client import HomeSyncClient, HomeSyncApiError
from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)


class HomeSyncCoordinator(DataUpdateCoordinator):
    def __init__(
        self,
        hass: HomeAssistant,
        client: HomeSyncClient,
        update_interval_seconds: int,
    ):
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=update_interval_seconds),
        )
        self.client = client
        self._device_map: dict[str, dict] = {}

    async def _async_update_data(self) -> dict:
        try:
            raw_devices = await self.client.fetch_all_devices()
            energy_snapshot = await self.client.fetch_energy()
        except HomeSyncApiError as exc:
            raise UpdateFailed(f"Error fetching HomeSync data: {exc}") from exc

        self._device_map = {d["id"]: d for d in raw_devices}

        return {
            "devices": self._device_map,
            "energy": energy_snapshot,
        }

    def get_device(self, device_id: str) -> dict | None:
        return self._device_map.get(device_id)
