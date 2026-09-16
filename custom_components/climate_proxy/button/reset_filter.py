"""Reset filter button for climate_proxy."""

from __future__ import annotations

from typing import TYPE_CHECKING

from custom_components.climate_proxy.api import ClimateProxyApiClientError
from custom_components.climate_proxy.const import LOGGER
from custom_components.climate_proxy.entity import ClimateProxyEntity
from homeassistant.components.button import ButtonDeviceClass, ButtonEntity, ButtonEntityDescription
from homeassistant.const import EntityCategory
from homeassistant.exceptions import HomeAssistantError

if TYPE_CHECKING:
    from custom_components.climate_proxy.coordinator import ClimateProxyDataUpdateCoordinator

ENTITY_DESCRIPTIONS = (
    ButtonEntityDescription(
        key="reset_filter",
        translation_key="reset_filter",
        device_class=ButtonDeviceClass.RESTART,
        entity_category=EntityCategory.CONFIG,
        has_entity_name=True,
    ),
)


class ClimateProxyButton(ClimateProxyEntity, ButtonEntity):
    """Reset filter button class."""

    def __init__(
        self,
        coordinator: ClimateProxyDataUpdateCoordinator,
        entity_description: ButtonEntityDescription,
    ) -> None:
        """Initialize the button."""
        super().__init__(coordinator, entity_description)

    async def async_press(self) -> None:
        """
        Handle the button press.

        This simulates resetting the filter timer. In a real integration,
        this would send an API command to reset the device's filter counter.

        Demo: This also affects the filter_life sensor - watch it jump to 100%!
        """
        try:
            # In production: Send reset command to device
            # await self.coordinator.config_entry.runtime_data.client.async_reset_filter()

            # For demo: Store reset flag in coordinator data
            # The filter_life sensor will read this and show 100%
            self.coordinator.async_set_updated_data(
                {**self.coordinator.data, "demo_filter_reset": True},
            )

            LOGGER.info("Filter timer reset successfully")

        except ClimateProxyApiClientError as exception:
            msg = f"Failed to reset filter: {exception}"
            raise HomeAssistantError(msg) from exception
