"""Service actions package for climate_proxy.

Service actions are registered once at component level (in ``async_setup``) rather
than per config entry, so that they exist - and give useful errors - even when no
entry is loaded. This is a Silver Quality Scale requirement.

For more information:
https://developers.home-assistant.io/docs/dev_101_services
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import voluptuous as vol

from custom_components.climate_proxy.const import DOMAIN, LOGGER
from custom_components.climate_proxy.service_actions.example_service import (
    async_handle_example_action,
    async_handle_reload_data,
)
from homeassistant.core import ServiceCall, ServiceResponse, SupportsResponse, callback
from homeassistant.exceptions import ServiceValidationError
import homeassistant.helpers.config_validation as cv

if TYPE_CHECKING:
    from custom_components.climate_proxy.data import ClimateProxyConfigEntry
    from homeassistant.core import HomeAssistant

# Service action names - only used within service_actions module
SERVICE_EXAMPLE_ACTION = "example_action"
SERVICE_RELOAD_DATA = "reload_data"

ATTR_ACTION_TYPE = "action_type"
ATTR_TARGET_VALUE = "target_value"

EXAMPLE_ACTION_SCHEMA = vol.Schema(
    {
        vol.Optional(ATTR_ACTION_TYPE, default="default"): vol.In(["default", "update", "reset"]),
        vol.Optional(ATTR_TARGET_VALUE): cv.string,
    },
)

RELOAD_DATA_SCHEMA = vol.Schema({})


def _async_loaded_entries(hass: HomeAssistant) -> list[ClimateProxyConfigEntry]:
    """
    Return the loaded config entries for this integration.

    Raises:
        ServiceValidationError: If the integration has no config entry set up.
    """
    entries = hass.config_entries.async_loaded_entries(DOMAIN)
    if not entries:
        raise ServiceValidationError(
            translation_domain=DOMAIN,
            translation_key="no_config_entry",
        )
    return entries


@callback
def async_setup_services(hass: HomeAssistant) -> None:
    """Register the integration's service actions."""

    async def handle_example_action(call: ServiceCall) -> None:
        """Handle the example_action service call."""
        entry = _async_loaded_entries(hass)[0]
        await async_handle_example_action(hass, entry, call)

    async def handle_reload_data(call: ServiceCall) -> ServiceResponse:
        """Handle the reload_data service call and return its result."""
        results = [await async_handle_reload_data(hass, entry, call) for entry in _async_loaded_entries(hass)]
        return {"entries": results}

    hass.services.async_register(
        DOMAIN,
        SERVICE_EXAMPLE_ACTION,
        handle_example_action,
        schema=EXAMPLE_ACTION_SCHEMA,
    )

    hass.services.async_register(
        DOMAIN,
        SERVICE_RELOAD_DATA,
        handle_reload_data,
        schema=RELOAD_DATA_SCHEMA,
        supports_response=SupportsResponse.OPTIONAL,
    )

    LOGGER.debug("Services registered for %s", DOMAIN)
