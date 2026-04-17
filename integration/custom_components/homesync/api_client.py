from __future__ import annotations
import asyncio
import logging
from typing import Any

import aiohttp

_LOGGER = logging.getLogger(__name__)

MAX_RETRIES = 3
RETRY_BACKOFF_BASE = 1.5


class HomeSyncApiError(Exception):
    pass


class HomeSyncAuthError(HomeSyncApiError):
    pass


class HomeSyncClient:
    def __init__(self, session: aiohttp.ClientSession, base_url: str, api_key: str):
        self._session = session
        self._base_url = base_url.rstrip("/")
        self._headers = {"X-API-Key": api_key, "Content-Type": "application/json"}

    async def _request(self, method: str, path: str, **kwargs) -> Any:
        url = f"{self._base_url}{path}"
        last_exc: Exception | None = None

        for attempt in range(1, MAX_RETRIES + 1):
            try:
                async with self._session.request(
                    method, url, headers=self._headers, timeout=aiohttp.ClientTimeout(total=10), **kwargs
                ) as resp:
                    if resp.status == 401:
                        raise HomeSyncAuthError("Invalid API key")
                    if resp.status == 404:
                        return None
                    resp.raise_for_status()
                    return await resp.json()
            except HomeSyncAuthError:
                raise
            except (aiohttp.ClientError, asyncio.TimeoutError) as exc:
                last_exc = exc
                wait_seconds = RETRY_BACKOFF_BASE ** attempt
                _LOGGER.warning(
                    "Request to %s failed (attempt %d/%d): %s. Retrying in %.1fs",
                    url, attempt, MAX_RETRIES, exc, wait_seconds,
                )
                if attempt < MAX_RETRIES:
                    await asyncio.sleep(wait_seconds)

        raise HomeSyncApiError(f"Failed after {MAX_RETRIES} attempts: {last_exc}")

    async def fetch_all_devices(self) -> list[dict]:
        result = await self._request("GET", "/devices")
        return result or []

    async def fetch_device(self, device_id: str) -> dict | None:
        return await self._request("GET", f"/devices/{device_id}")

    async def toggle_device(self, device_id: str) -> dict | None:
        return await self._request("POST", f"/devices/{device_id}/toggle")

    async def fetch_energy(self) -> dict | None:
        return await self._request("GET", "/energy")

    async def validate_connection(self) -> bool:
        try:
            result = await self._request("GET", "/health")
            return result is not None
        except HomeSyncApiError:
            return False
