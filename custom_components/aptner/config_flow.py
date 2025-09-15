import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback

from .const import DOMAIN

DATA_SCHEMA = vol.Schema(
    {
        vol.Required("id"): str,
        vol.Required("password"): str,
    }
)

class AptnerConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Aptner."""

    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            return self.async_create_entry(title="Aptner", data=user_input)

        return self.async_show_form(
            step_id="user", data_schema=DATA_SCHEMA, errors=errors
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return AptnerOptionsFlowHandler(config_entry)

class AptnerOptionsFlowHandler(config_entries.OptionsFlow):
    """Handle Aptner options."""

    def __init__(self, config_entry):
        self.config_entry = config_entry

    async def async_step_init(self, user_input=None):
        return self.async_show_form(step_id="init")
