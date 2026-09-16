"""Repairs platform for climate_proxy.

Learn more about repairs:
https://developers.home-assistant.io/docs/core/platform/repairs
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import voluptuous as vol

from homeassistant.components.repairs import ConfirmRepairFlow, RepairsFlow, RepairsFlowResult

from .const import DOMAIN, LOGGER

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry
    from homeassistant.core import HomeAssistant

ISSUE_DEPRECATED_API_ENDPOINT = "deprecated_api_endpoint"


async def async_create_fix_flow(
    hass: HomeAssistant,
    issue_id: str,
    data: dict[str, str | int | float | None] | None,
) -> RepairsFlow:
    """
    Create a repair flow based on the issue_id.

    Args:
        hass: The Home Assistant instance.
        issue_id: The id of the issue being fixed.
        data: The ``data`` mapping supplied when the issue was created.

    Returns:
        The repair flow that will guide the user through fixing the issue.
    """
    if issue_id == ISSUE_DEPRECATED_API_ENDPOINT:
        return DeprecatedApiEndpointRepairFlow()

    # Issues that only need the user to acknowledge them are handled by Home
    # Assistant's built-in confirmation flow, which also removes the issue.
    return ConfirmRepairFlow()


class DeprecatedApiEndpointRepairFlow(RepairsFlow):
    """Handler for the deprecated API endpoint repair."""

    async def async_step_init(
        self,
        user_input: dict[str, str] | None = None,
    ) -> RepairsFlowResult:
        """Handle the initial repair step."""
        return await self.async_step_confirm(user_input)

    async def async_step_confirm(
        self,
        user_input: dict[str, str] | None = None,
    ) -> RepairsFlowResult:
        """Migrate the config entry to the v2 API once the user confirms."""
        if user_input is None:
            return self.async_show_form(step_id="confirm", data_schema=vol.Schema({}))

        if (entry := self._async_get_entry()) is None:
            # Nothing left to migrate; the repairs manager removes the issue for us.
            LOGGER.warning("No config entry found for issue %s", self.issue_id)
            return self.async_create_entry(data={})

        self.hass.config_entries.async_update_entry(
            entry,
            data={**entry.data, "api_version": "v2"},
        )
        # Reload so the integration starts using the new API endpoint.
        await self.hass.config_entries.async_reload(entry.entry_id)

        return self.async_create_entry(data={})

    def _async_get_entry(self) -> ConfigEntry | None:
        """
        Resolve the config entry this issue was raised for.

        ``self.handler`` is the domain that owns the issue, not an entry id, so the
        entry id has to be carried in the issue's ``data`` mapping. Fall back to the
        only loaded entry when the issue did not record one.
        """
        entries = self.hass.config_entries.async_entries(DOMAIN)
        if self.data and (entry_id := self.data.get("entry_id")):
            return next((entry for entry in entries if entry.entry_id == entry_id), None)
        if len(entries) == 1:
            return entries[0]
        return None
