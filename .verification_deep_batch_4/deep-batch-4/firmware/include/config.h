#pragma once

// ── WiFi ──────────────────────────────────────────────────────────
#define WIFI_SSID       "YOUR_SSID"
#define WIFI_PASSWORD   "YOUR_PASSWORD"

// ── Device ────────────────────────────────────────────────────────
#define DEVICE_ID       "deep-batch-4-01"
#define FIRMWARE_VER    "0.1.0"

// ── MQTT ──────────────────────────────────────────────────────────
#define MQTT_BROKER     "localhost"
#define MQTT_PORT       1883
#define MQTT_USER       ""
#define MQTT_PASS       ""

// ── Topics ────────────────────────────────────────────────────────
#define TOPIC_DATA      "deep-batch-4/data"
#define TOPIC_CMD       "deep-batch-4/cmd"
#define TOPIC_STATUS    "deep-batch-4/status"
#define TOPIC_OTA       "deep-batch-4/ota"

// ── Timing ────────────────────────────────────────────────────────
#define PUBLISH_INTERVAL_MS   5000
#define HEARTBEAT_INTERVAL_MS 30000
