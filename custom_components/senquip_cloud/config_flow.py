"""Config flow for the Senquip integration."""

from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_API_KEY
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from ..senquip_cloud.api import SenquipApiClient, SenquipApiClientError
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)


STEP_USER_DATA_SCHEMA = vol.Schema({vol.Required(CONF_API_KEY): str})
STEP_DEVICE_SCHEMA = vol.Schema({vol.Required("device_id"): str})
STEP_KEYS_SCHEMA = lambda keys: vol.Schema(
    {vol.Required("keys", default=keys): vol.All([str], vol.Length(min=1))}
)


class PlaceholderHub:
    """Placeholder class to make tests pass.

    TODO Remove this placeholder class and replace with things from your PyPI package.
    """

    def __init__(self, host: str) -> None:
        """Initialize."""
        self.host = host

    async def authenticate(self, username: str, password: str) -> bool:
        """Test if we can authenticate with the host."""
        return True


async def validate_input(hass: HomeAssistant, data: dict[str, Any]) -> dict[str, Any]:
    """Validate the user input allows us to connect.

    Data has the keys from STEP_USER_DATA_SCHEMA with values provided by the user.
    """

    session = async_get_clientsession(hass)
    api = SenquipApiClient(data[CONF_API_KEY], session)
    try:
        devices = await api.async_get_devices()
    except SenquipApiClientError as err:
        raise InvalidAuth from err
    if not devices:
        raise CannotConnect
    return {"title": "Senquip Cloud"}


class ConfigFlow(ConfigFlow, domain=DOMAIN):  # type: ignore[misc]
    """Handle a config flow for Senquip."""

    VERSION = 1

    def __init__(self):
        self._api_key = None
        self._devices = None
        self._device_id = None
        self._device_keys = None
        self._device_name = None

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the initial step (API key)."""
        errors: dict[str, str] = {}
        if user_input is not None:
            self._api_key = user_input[CONF_API_KEY]
            # Validate API key and fetch devices
            session = async_get_clientsession(self.hass)
            api = SenquipApiClient(self._api_key, session)
            try:
                devices = await api.async_get_devices()
            except SenquipApiClientError:
                errors["base"] = "invalid_auth"
            else:
                self._devices = (
                    devices.get("data", []) if isinstance(devices, dict) else []
                )
                if not self._devices:
                    errors["base"] = "cannot_connect"
                else:
                    return await self.async_step_device()
        return self.async_show_form(
            step_id="user",
            data_schema=STEP_USER_DATA_SCHEMA,
            errors=errors,
            description_placeholders={},
        )

    async def async_step_device(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Step to select a device from the user's account."""
        errors: dict[str, str] = {}
        device_options = {
            d["deviceid"]: d.get("deviceName", d["deviceid"]) for d in self._devices
        }
        schema = vol.Schema({vol.Required("device_id"): vol.In(device_options)})
        if user_input is not None:
            self._device_id = user_input["device_id"]
            # Remember the device name for this device
            self._device_name = None
            for d in self._devices:
                if d["deviceid"] == self._device_id:
                    self._device_name = d.get("deviceName", self._device_id)
                    break
            # Fetch available keys for this device
            session = async_get_clientsession(self.hass)
            api = SenquipApiClient(self._api_key, session)
            try:
                device_data = await api.async_get_device_data(self._device_id)
            except SenquipApiClientError:
                errors["base"] = "cannot_connect"
            else:
                # Only present keys from the first object in the 'data' array
                exclude = {"deviceid", "timestamp", "name", "ts", "aws_ts"}
                data_list = device_data.get("data", [])
                if (
                    data_list
                    and isinstance(data_list, list)
                    and isinstance(data_list[0], dict)
                ):
                    self._device_keys = [
                        k for k in data_list[0].keys() if k not in exclude
                    ]
                else:
                    self._device_keys = []
                if not self._device_keys:
                    errors["base"] = "no_keys"
                else:
                    return await self.async_step_keys()
        return self.async_show_form(
            step_id="device",
            data_schema=schema,
            errors=errors,
            description_placeholders={},
        )

    async def async_step_keys(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Automatically select all valid keys except ignored ones and create entry."""
        # Keys to ignore
        ignore_keys = {
            "ttl",
            "wifi_ip",
            "aws_ts",
            "light",
            "deviceid",
            "wifi_rssi",
            "timestamp",
            "name",
            "ts",
        }
        # Filter out ignored keys
        valid_keys = [
            str(k)
            for k in self._device_keys
            if isinstance(k, str) and k and k not in ignore_keys
        ]
        if not valid_keys:
            return self.async_show_form(
                step_id="keys",
                data_schema=vol.Schema({}),
                errors={"base": "no_keys"},
                description_placeholders={},
            )
        # Save config entry with all valid keys
        device_title = self._device_name or self._device_id
        return self.async_create_entry(
            title=f"{device_title}",
            data={
                CONF_API_KEY: self._api_key,
                "device_id": self._device_id,
                "device_name": self._device_name,
                "keys": valid_keys,
            },
        )


class CannotConnect(HomeAssistantError):
    """Error to indicate we cannot connect."""


class InvalidAuth(HomeAssistantError):
    """Error to indicate there is invalid auth."""
