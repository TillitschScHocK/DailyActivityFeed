"""Sensor platform for Daily Activity Feed"""
from homeassistant.components.sensor import SensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import SENSOR_TODAY, SENSOR_YESTERDAY
from .coordinator import DailyActivityFeedConfigEntry, DailyActivityFeedCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: DailyActivityFeedConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Daily Activity Feed sensors based on a config entry."""
    async_add_entities(
        [
            DailyActivityFeedSensor(entry.runtime_data, SENSOR_TODAY, "Today"),
            DailyActivityFeedSensor(entry.runtime_data, SENSOR_YESTERDAY, "Yesterday"),
        ]
    )


class DailyActivityFeedSensor(
    CoordinatorEntity[DailyActivityFeedCoordinator], SensorEntity
):
    """Number of events of one day; the events are in the attributes."""

    _attr_icon = "mdi:format-list-bulleted"
    # The event list easily exceeds the recorder's 16 kB attribute limit
    _unrecorded_attributes = frozenset({"entries"})

    def __init__(
        self, coordinator: DailyActivityFeedCoordinator, day: str, name_suffix: str
    ) -> None:
        super().__init__(coordinator)
        self._day = day
        self._attr_name = f"Daily Activity {name_suffix}"
        self._attr_unique_id = f"{coordinator.config_entry.entry_id}_{day}"

    @property
    def native_value(self) -> int:
        return self.coordinator.data[self._day].get("count", 0)

    @property
    def extra_state_attributes(self) -> dict:
        data = self.coordinator.data[self._day]
        return {
            "entries": data.get("events", []),
            "date": data.get("date"),
            "last_updated": self.coordinator.last_changed,
        }
