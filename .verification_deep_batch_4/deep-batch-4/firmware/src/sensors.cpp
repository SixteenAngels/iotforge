#include "sensors.h"
#include <Arduino.h>

void setupSensors() {
  // Initialize your sensors here
}

float readSensor() { return analogRead(A0) * (3.3 / 4095.0); }
