import logging
from homeassistant.helpers.entity import Entity
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.core import HomeAssistant
from homeassistant.config_entries import ConfigEntry
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback):
    """Set up Aptner sensors."""

    api = hass.data[DOMAIN][entry.entry_id]

    async def async_update_data():
        try:
            fee = await api.request("GET", "/fee/detail")
            history = await api.request("GET", "/pc/monthly-access-history")
            reserves = await api.request("GET", "/pc/reserves?pg=1")
            return {
                "fee": fee,
                "history": history,
                "reserves": reserves,
            }
        except Exception as err:
            raise UpdateFailed(f"Error fetching Aptner data: {err}") from err

    coordinator = DataUpdateCoordinator(
        hass,
        _LOGGER,
        name="aptner",
        update_method=async_update_data,
    )

    await coordinator.async_refresh()

    sensors = [
        AptnerFeeSensor(coordinator, entry),
        AptnerCarHistorySensor(coordinator, entry),
        AptnerReserveSensor(coordinator, entry),
    ]

    async_add_entities(sensors, True)

class AptnerFeeSensor(Entity):
    def __init__(self, coordinator, entry):
        self.coordinator = coordinator
        self._attr_name = "Aptner Fee"
        self._attr_unique_id = f"{entry.entry_id}_fee"

    @property
    def state(self):
        fee = self.coordinator.data.get("fee", {}).get("fee")
        if fee:
            return fee.get("currentFee")
        return None

    @property
    def extra_state_attributes(self):
        fee = self.coordinator.data.get("fee", {}).get("fee")
        if not fee:
            return {}
        return {
            "year": fee.get("year"),
            "month": fee.get("month"),
            "details": {d["name"]: d["value"] for d in fee.get("details", [])},
        }

class AptnerCarHistorySensor(Entity):
    def __init__(self, coordinator, entry):
        self.coordinator = coordinator
        self._attr_name = "Aptner Car Access"
        self._attr_unique_id = f"{entry.entry_id}_car_access"

    @property
    def state(self):
        history = self.coordinator.data.get("history", {})
        if not history:
            return None
        try:
            monthly = history["monthlyParkingHistoryList"][0]
            visit = monthly["visitCarUseHistoryReportList"][0]
            return "in" if not visit["isExit"] else "out"
        except Exception:
            return None

    @property
    def extra_state_attributes(self):
        history = self.coordinator.data.get("history", {})
        cars = {}
        try:
            for monthly in history["monthlyParkingHistoryList"]:
                for visit in monthly["visitCarUseHistoryReportList"]:
                    cars[visit["carNo"]] = {
                        "status": "out" if visit["isExit"] else "in",
                        "in_time": visit.get("inDatetime"),
                        "out_time": visit.get("outDatetime"),
                    }
        except Exception:
            pass
        return {"cars": cars}

class AptnerReserveSensor(Entity):
    def __init__(self, coordinator, entry):
        self.coordinator = coordinator
        self._attr_name = "Aptner Reserved Cars"
        self._attr_unique_id = f"{entry.entry_id}_reserves"

    @property
    def state(self):
        reserves = self.coordinator.data.get("reserves", {})
        try:
            return len(reserves.get("reserveList", []))
        except Exception:
            return None

    @property
    def extra_state_attributes(self):
        reserves = self.coordinator.data.get("reserves", {})
        result = {}
        try:
            for r in reserves.get("reserveList", []):
                result[r["carNo"]] = r["visitDate"]
        except Exception:
            pass
        return result
