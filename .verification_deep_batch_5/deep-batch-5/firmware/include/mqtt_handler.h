#pragma once
#include <PubSubClient.h>

void setupMQTT(PubSubClient& client);
void reconnectMQTT(PubSubClient& client);
void mqttCallback(char* topic, byte* payload, unsigned int length);
