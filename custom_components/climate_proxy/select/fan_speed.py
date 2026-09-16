"""Fan speed select for climate_proxy."""

from __future__ import annotations

from enum import StrEnum
from typing import TYPE_CHECKING

from custom_components.climate_proxy.const import DOMAIN, LOGGER
from custom_components.climate_proxy.entity import ClimateProxyEntity
from homeassistant.components.select import SelectEntity, SelectEntityDescription
from homeassistant.exceptions import ServiceValidationError

if TYPE_CHECKING:
    from custom_components.climate_proxy.coordinator import ClimateProxyDataUpdateCoordinator


class FanSpeed(StrEnum):
    """Fan speed enum."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    AUTO = "auto"


ENTITY_DESCRIPTIONS = (
    SelectEntityDescription(
        key="fan_speed",
        translation_key="fan_speed",
        options=[speed.value for speed in FanSpeed],
        has_entity_name=True,
    ),
)


class ClimateProxyFanSpeedSelect(ClimateProxyEntity, SelectEntity):
    """Fan speed select class."""

    def __init__(
        self,
        coordinator: ClimateProxyDataUpdateCoordinator,
        entity_description: SelectEntityDescription,
    ) -> None:
        """Initialize the select."""
        super().__init__(coordinator, entity_description)
        # Initialize with auto mode
        self._attr_current_option = FanSpeed.AUTO

    @property
    def current_option(self) -> str | None:
        """
        Return the current selected option.

        Demo: This is linked to the fan entity - if you change the fan speed
        slider there, this select will also update!
        """
        # Check if fan entity has set a speed
        demo_speed = self.coordinator.data.get("demo_fan_speed")
        if demo_speed and demo_speed in [speed.value for speed in FanSpeed]:
            return demo_speed
        return self._attr_current_option

    async def async_select_option(self, option: str) -> None:
        """
        Change the selected option.

        Demo: This also updates the fan entity - they're linked!
        """
        LOGGER.debug("Setting fan speed to: %s", option)

        if option not in self.options:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="invalid_option",
                translation_placeholders={"option": option},
            )

        # In production: Call API to set fan speed
        # await self.coordinator.config_entry.runtime_data.client.async_set_fan_speed(option)

        self._attr_current_option = option

        # Store in coordinator data so fan entity can read it
        self.coordinator.async_set_updated_data(
            {**self.coordinator.data, "demo_fan_speed": option},
        )
        LOGGER.debug("Fan speed changed to: %s", option)
