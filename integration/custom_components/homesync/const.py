DOMAIN = "homesync"

CONF_API_URL = "api_url"
CONF_API_KEY = "api_key"
CONF_UPDATE_INTERVAL = "update_interval"

DEFAULT_API_URL = "http://localhost:8000"
DEFAULT_UPDATE_INTERVAL = 30

ATTR_BRIGHTNESS = "brightness"
ATTR_FAN_SPEED = "fan_speed"
ATTR_TEMPERATURE = "temperature_celsius"
ATTR_POWER_KW = "power_kw"

DEVICE_TYPE_LIGHT = "light"
DEVICE_TYPE_FAN = "fan"
DEVICE_TYPE_TEMPERATURE = "temperature_sensor"
DEVICE_TYPE_ENERGY = "energy_monitor"

PLATFORMS = ["light", "switch", "sensor"]
