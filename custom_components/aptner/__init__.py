import aiohttp
import logging
from homeassistant.core import HomeAssistant
from homeassistant.config_entries import ConfigEntry

from .api import AptnerAPI
from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry):
    """Set up Aptner from a config entry."""

    login = {
        "id": entry.data["id"],
        "password": entry.data["password"],
    }
    session = aiohttp.ClientSession()
    api = AptnerAPI(session, "https://v2.aptner.com", login)

    hass.data.setdefault(DOMAIN, {})
    hass.data[DOMAIN][entry.entry_id] = api

    try:
        await api._auth()
        _LOGGER.info("Aptner login successful")
    except Exception as e:
        _LOGGER.error("Aptner login failed: %s", e)

    hass.async_create_task(
        hass.config_entries.async_forward_entry_setup(entry, "sensor")
    )

    return True
