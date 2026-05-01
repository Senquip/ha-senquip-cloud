"""Sensor platform for Senquip."""

from __future__ import annotations

import contextlib
from typing import TYPE_CHECKING

from homeassistant.components.sensor import SensorEntity
from homeassistant.helpers.update_coordinator import (
    CoordinatorEntity,
    DataUpdateCoordinator,
)

from .const import DOMAIN

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback


# Units for known keys - expand this mapping based on the keys your devices report
KEY_INFO: dict[str, dict[str, str | None]] = {
    "ambient": {
        "unit": "°C",
        "icon": "mdi:thermometer",
        "name": "Ambient Temperature",
    },
    "pressure": {"unit": "kPa", "icon": "mdi:gauge", "name": "Pressure"},
    "pitch": {"unit": "°", "icon": "mdi:angle-acute", "name": "Pitch"},
    "roll": {"unit": "°", "icon": "mdi:rotate-3d", "name": "Roll"},
    "vibration": {"unit": "milli-g", "icon": "mdi:vibrate", "name": "Vibration"},
    "vin": {"unit": "V", "icon": "mdi:flash", "name": "Input Voltage"},
    "vsys": {"unit": "V", "icon": "mdi:flash", "name": "System Voltage"},
    "vbat": {"unit": "V", "icon": "mdi:battery", "name": "AA Battery Voltage"},
    # Add more key-unit mappings as needed
}


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up Senquip sensors from a config entry."""
    data = hass.data[DOMAIN][entry.entry_id]
    coordinator: DataUpdateCoordinator = data["coordinator"]
    device_id = entry.data.get("device_id")
    keys = entry.data.get("keys", [])
    api = data.get("api")
    entities = []
    # Fetch device data for the selected device
    device_data = None
    if api and device_id:
        with contextlib.suppress(Exception):
            device_data = await api.async_get_device_data(device_id)
    if device_data:
        for key in keys:
            # Try to get a unit, name, and icon if available, else use None/defaults
            key_info = KEY_INFO.get(key, {})
            key_name = key_info.get("name")
            name = key_name if key_name is not None else key.capitalize()
            entities.append(SenquipSensor(coordinator, device_id, name, key, key_info))
    async_add_entities(entities)


class SenquipSensor(CoordinatorEntity, SensorEntity):
    """Representation of a Senquip device sensor."""

    def __init__(
        self,
        coordinator: DataUpdateCoordinator,
        device_id: str,
        name: str,
        key: str,
        key_info: dict[str, str | None],
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator)
        self._attr_unique_id = f"senquip_{device_id}_{key}"
        self._attr_name = name
        self._device_id = device_id
        self._key = key
        self._unit = key_info.get("unit")
        self._icon = key_info.get("icon")

    @property
    def icon(self) -> str | None:
        """Return the icon for this sensor, if any."""
        return self._icon

    @property
    def native_value(self) -> float | int | str | None:
        """Return the value reported by the sensor."""
        # Try to get the latest device data from the coordinator
        device_data = None
        if (
            hasattr(self.coordinator, "data")
            and self.coordinator.data
            and isinstance(self.coordinator.data, dict)
        ):
            device_data = self.coordinator.data
        if device_data:
            return device_data.get(self._key)
        return None

    @property
    def native_unit_of_measurement(self) -> str | None:
        """Return the unit of measurement."""
        return self._unit
