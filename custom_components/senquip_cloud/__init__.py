"""Senquip Cloud integration."""

from __future__ import annotations

import logging
from datetime import timedelta
from typing import TYPE_CHECKING, Any

from homeassistant.const import Platform
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import SenquipApiClient, SenquipApiClientError
from .const import CONF_API_KEY, DEFAULT_POLL_INTERVAL, DOMAIN

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry
    from homeassistant.core import HomeAssistant

_LOGGER = logging.getLogger(__name__)

PLATFORMS = [Platform.SENSOR]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Senquip from a config entry."""
    session = async_get_clientsession(hass)
    api = SenquipApiClient(entry.data[CONF_API_KEY], session)

    device_id = entry.data.get("device_id")

    async def async_update_data() -> dict[str, Any]:
        try:
            if not device_id:
                msg = "No device_id in config entry"
                raise UpdateFailed(msg)
            device_data = await api.async_get_device_data(device_id)
            # The API returns {"data": [ ... ]}, we want the first data point
            if device_data and isinstance(device_data, dict):
                data_list = device_data.get("data", [])
                if (
                    data_list
                    and isinstance(data_list, list)
                    and isinstance(data_list[0], dict)
                ):
                    return data_list[0]
        except SenquipApiClientError as err:
            msg = f"Error communicating with API: {err}"
            raise UpdateFailed(msg) from err
        return {}

    coordinator = DataUpdateCoordinator(
        hass,
        _LOGGER,
        name="Senquip device data",
        update_method=async_update_data,
        update_interval=timedelta(seconds=DEFAULT_POLL_INTERVAL),
    )
    await coordinator.async_config_entry_first_refresh()
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = {
        "api": api,
        "coordinator": coordinator,
    }
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a Senquip config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id)
    return unload_ok
