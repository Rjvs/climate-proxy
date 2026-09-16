"""Constants for climate_proxy."""

from logging import Logger, getLogger

LOGGER: Logger = getLogger(__package__)

# Integration metadata
DOMAIN = "climate_proxy"
ATTRIBUTION = "Data provided by http://jsonplaceholder.typicode.com/"
MANUFACTURER = "Climate Device Proxy"

# Platform parallel updates - applied to all platforms
PARALLEL_UPDATES = 1

# Option keys stored on the config entry
CONF_UPDATE_INTERVAL_HOURS = "update_interval_hours"
CONF_ENABLE_DEBUGGING = "enable_debugging"

# Default configuration values
DEFAULT_UPDATE_INTERVAL_HOURS = 1
DEFAULT_ENABLE_DEBUGGING = False
