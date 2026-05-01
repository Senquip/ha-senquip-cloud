"""Senquip Cloud API client."""

import aiohttp
import asyncio

API_BASE = "https://api.senquip.com/cloud-api-v2/"


class SenquipApiClientError(Exception):
    """Exception raised for errors in the Senquip API client."""

    pass


class SenquipApiClient:
    """Client for interacting with the Senquip Cloud API."""

    def __init__(self, api_key: str, session: aiohttp.ClientSession) -> None:
        """Initialize the API client with API key and aiohttp session."""
        self._api_key = api_key
        self._session = session

    async def _request(self, method: str, endpoint: str, **kwargs):
        """Make a request to the Senquip API and handle errors."""
        headers = kwargs.pop("headers", {})
        headers["X-API-Key"] = self._api_key
        url = API_BASE + endpoint

        async def raise_for_status(resp):
            if resp.status == 429:
                raise SenquipApiClientError("Rate limit exceeded")
            if resp.status >= 400:
                raise SenquipApiClientError(
                    f"API error: {resp.status} {await resp.text()}"
                )

        try:
            async with (
                asyncio.timeout(30),
                self._session.request(method, url, headers=headers, **kwargs) as resp,
            ):
                await raise_for_status(resp)
                return await resp.json()
        except Exception as err:
            raise SenquipApiClientError(f"Request failed: {err}") from err

    async def async_get_devices(self):
        """Get list of devices."""
        return await self._request("GET", "devices")

    async def async_get_device_data(self, device_id: str):
        """Get data for a specific device."""
        return await self._request("GET", f"device/{device_id}/data")
