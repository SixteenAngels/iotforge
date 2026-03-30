#include <Arduino.h>
#include <WiFi.h>
#include <PubSubClient.h>
#include <ArduinoJson.h>
#include "config.h"
#include "mqtt_handler.h"
#include "sensors.h"

WiFiClient wifiClient;
PubSubClient mqttClient(wifiClient);

static unsigned long lastPublish   = 0;
static unsigned long lastHeartbeat = 0;

void connectWiFi() {
  Serial.print("Connecting to WiFi");
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  while (WiFi.status() != WL_CONNECTED) { delay(500); Serial.print("."); }
  Serial.println("\nConnected. IP: " + WiFi.localIP().toString());
}

void setup() {
  Serial.begin(115200);
  setupSensors();
  connectWiFi();
  setupMQTT(mqttClient);
  Serial.println("Device " DEVICE_ID " ready. FW " FIRMWARE_VER);
}

void loop() {
  if (WiFi.status() != WL_CONNECTED) { connectWiFi(); }
  if (!mqttClient.connected()) reconnectMQTT(mqttClient);
  mqttClient.loop();

  unsigned long now = millis();

  // Publish sensor data
  if (now - lastPublish >= PUBLISH_INTERVAL_MS) {
    StaticJsonDocument<512> doc;
    doc["device_id"] = DEVICE_ID;
    doc["fw_ver"]    = FIRMWARE_VER;
    doc["uptime_ms"] = now;
    doc["value"] = readSensor();
    char payload[512];
    serializeJson(doc, payload);
    mqttClient.publish(TOPIC_DATA, payload, /*retain=*/false);
    lastPublish = now;
  }

  // Heartbeat
  if (now - lastHeartbeat >= HEARTBEAT_INTERVAL_MS) {
    StaticJsonDocument<128> hb;
    hb["device_id"] = DEVICE_ID;
    hb["status"]    = "online";
    hb["uptime_ms"] = now;
    char hbPayload[128];
    serializeJson(hb, hbPayload);
    mqttClient.publish(TOPIC_STATUS, hbPayload, /*retain=*/true);
    lastHeartbeat = now;
  }
}
