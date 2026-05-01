"""Senquip Cloud API client."""

from __future__ import annotations

import asyncio
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    import aiohttp

API_BASE = "https://api.senquip.com/cloud-api-v2/"
HTTP_RATE_LIMIT = 429
HTTP_ERROR_THRESHOLD = 400


class SenquipApiClientError(Exception):
    """Exception raised for errors in the Senquip API client."""


class SenquipApiClient:
    """Client for interacting with the Senquip Cloud API."""

    def __init__(self, api_key: str, session: aiohttp.ClientSession) -> None:
        """Initialize the API client with API key and aiohttp session."""
        self._api_key = api_key
        self._session = session

    async def _request(self, method: str, endpoint: str, **kwargs: Any) -> Any:
        """Make a request to the Senquip API and handle errors."""
        headers = kwargs.pop("headers", {})
        headers["X-API-Key"] = self._api_key
        url = API_BASE + endpoint

        async def raise_for_status(resp: aiohttp.ClientResponse) -> None:
            if resp.status == HTTP_RATE_LIMIT:
                msg = "Rate limit exceeded"
                raise SenquipApiClientError(msg)
            if resp.status >= HTTP_ERROR_THRESHOLD:
                text = await resp.text()
                msg = f"API error: {resp.status} {text}"
                raise SenquipApiClientError(msg)

        try:
            async with (
                asyncio.timeout(30),
                self._session.request(method, url, headers=headers, **kwargs) as resp,
            ):
                await raise_for_status(resp)
                return await resp.json()
        except SenquipApiClientError:
            raise
        except Exception as err:
            msg = f"Request failed: {err}"
            raise SenquipApiClientError(msg) from err

    async def async_get_devices(self) -> Any:
        """Get list of devices."""
        return await self._request("GET", "devices")

    async def async_get_device_data(self, device_id: str) -> Any:
        """Get data for a specific device."""
        return await self._request("GET", f"device/{device_id}/data")
