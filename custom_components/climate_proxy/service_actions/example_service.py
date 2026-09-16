"""Example service action handlers for climate_proxy."""

from __future__ import annotations

from typing import TYPE_CHECKING

from custom_components.climate_proxy.const import LOGGER
from homeassistant.util import dt as dt_util

if TYPE_CHECKING:
    from custom_components.climate_proxy.data import ClimateProxyConfigEntry
    from homeassistant.core import HomeAssistant, ServiceCall
    from homeassistant.util.json import JsonObjectType


async def async_handle_example_action(
    hass: HomeAssistant,
    entry: ClimateProxyConfigEntry,
    call: ServiceCall,
) -> None:
    """
    Handle the example_action service action call.

    This is a dummy service action that demonstrates how to implement custom service actions.

    Args:
        hass: Home Assistant instance
        entry: Config entry for the integration
        call: Service call data
    """
    LOGGER.info("Example action service called with data: %s", call.data)

    # Example: Access the coordinator
    # coordinator = entry.runtime_data.coordinator

    # Example: Access the API client
    # client = entry.runtime_data.client

    # Example: Do something with the service call data
    action_type = call.data.get("action_type", "default")
    target_value = call.data.get("target_value")

    LOGGER.debug(
        "Processing action type: %s with target value: %s",
        action_type,
        target_value,
    )

    # In a real implementation, you would:
    # - Validate the input
    # - Call API methods via client
    # - Update coordinator data if needed
    # - Handle errors appropriately

    # For now, this is just a dummy that logs the action
    LOGGER.info("Example action completed successfully")


async def async_handle_reload_data(
    hass: HomeAssistant,
    entry: ClimateProxyConfigEntry,
    call: ServiceCall,
) -> JsonObjectType:
    """
    Handle the reload_data service call with response data.

    This service forces a refresh of the integration data and returns
    diagnostic information about the refresh operation.

    Args:
        hass: Home Assistant instance
        entry: Config entry for the integration
        call: Service call data

    Returns:
        A JSON-serialisable summary of the refresh for this config entry.
    """
    LOGGER.debug("Reload data service called for %s", entry.entry_id)

    coordinator = entry.runtime_data.coordinator
    start_time = dt_util.now()

    # async_refresh() awaits the actual fetch (unlike the debounced
    # async_request_refresh()) and records failures on the coordinator rather than
    # raising, so the response can report them.
    await coordinator.async_refresh()

    end_time = dt_util.now()
    duration_ms = round((end_time - start_time).total_seconds() * 1000, 2)

    result: JsonObjectType = {
        "entry_id": entry.entry_id,
        "title": entry.title,
        "status": "success" if coordinator.last_update_success else "error",
        "timestamp": end_time.isoformat(),
        "duration_ms": duration_ms,
        "record_count": len(coordinator.data) if isinstance(coordinator.data, dict) else 0,
    }

    if not coordinator.last_update_success:
        exception = coordinator.last_exception
        result["error"] = str(exception) if exception else "Unknown error"
        result["error_type"] = type(exception).__name__ if exception else None
        LOGGER.warning("Data reload failed for %s: %s", entry.entry_id, result["error"])
    else:
        LOGGER.debug(
            "Data reload completed in %.2fms with %d records",
            duration_ms,
            result["record_count"],
        )

    return result
