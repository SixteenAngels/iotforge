#pragma once

// ── WiFi ──────────────────────────────────────────────────────────
#define WIFI_SSID       "YOUR_SSID"
#define WIFI_PASSWORD   "YOUR_PASSWORD"

// ── Device ────────────────────────────────────────────────────────
#define DEVICE_ID       "deep-batch-7-01"
#define FIRMWARE_VER    "0.1.0"

// ── MQTT ──────────────────────────────────────────────────────────
#define MQTT_BROKER     "localhost"
#define MQTT_PORT       1883
#define MQTT_USER       ""
#define MQTT_PASS       ""

// ── Topics ────────────────────────────────────────────────────────
#define TOPIC_DATA      "deep-batch-7/data"
#define TOPIC_CMD       "deep-batch-7/cmd"
#define TOPIC_STATUS    "deep-batch-7/status"
#define TOPIC_OTA       "deep-batch-7/ota"

// ── Timing ────────────────────────────────────────────────────────
#define PUBLISH_INTERVAL_MS   5000
#define HEARTBEAT_INTERVAL_MS 30000
