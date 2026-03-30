#include "mqtt_handler.h"
#include "config.h"
#include <ArduinoJson.h>

void mqttCallback(char* topic, byte* payload, unsigned int length) {
  StaticJsonDocument<256> doc;
  DeserializationError err = deserializeJson(doc, payload, length);
  if (err) return;

  const char* cmd = doc["cmd"] | "";

  if (strcmp(cmd, "ping") == 0) {
    Serial.println("[MQTT] Pong!");
  } else if (strcmp(cmd, "restart") == 0) {
    Serial.println("[MQTT] Restarting...");
    delay(500);
    ESP.restart();
  }
  // Add your command handlers here
}

void setupMQTT(PubSubClient& client) {
  client.setServer(MQTT_BROKER, MQTT_PORT);
  client.setCallback(mqttCallback);
  client.setBufferSize(512);
}

void reconnectMQTT(PubSubClient& client) {
  int attempts = 0;
  while (!client.connected() && attempts < 5) {
    Serial.print("[MQTT] Connecting...");
    String clientId = String(DEVICE_ID) + "-" + String(random(0xffff), HEX);
    bool ok = (strlen(MQTT_USER) > 0)
      ? client.connect(clientId.c_str(), MQTT_USER, MQTT_PASS)
      : client.connect(clientId.c_str());
    if (ok) {
      Serial.println("connected.");
      client.subscribe(TOPIC_CMD);
      client.subscribe(TOPIC_OTA);
      // Announce online
      client.publish(TOPIC_STATUS, "{\"status\":\"online\"}", true);
    } else {
      Serial.printf("failed (rc=%d). Retry in 3s\n", client.state());
      delay(3000);
      attempts++;
    }
  }
}
