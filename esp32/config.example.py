# Copy this file to config.py (same folder) and fill in your own values.
# config.py is listed in .gitignore so your credentials never end up on GitHub.

WIFI_SSID = "your-wifi-name"
WIFI_PASSWORD = "your-wifi-password"

# Unique ID of this ESP32. It must match the "ESP ID" you enter in the web app.
ESP_NAME = "esp01"

# MQTT broker (must be the same broker the web app uses)
BROKER_ADDR = "test.mosquitto.org"
BROKER_PORT = 1883
KEEP_ALIVE = 60
