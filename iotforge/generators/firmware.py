"""Firmware scaffold generator for all supported boards."""

from pathlib import Path
from iotforge.constants import BOARDS


# ── PlatformIO ───────────────────────────────────────────────────────────────

def _platformio_ini(board_key: str, sensor_libs: list[str]) -> str:
    b = BOARDS[board_key]
    extra = "\n    ".join(["knolleary/PubSubClient @ ^2.8", "bblanchon/ArduinoJson @ ^7.0"] + sensor_libs)
    speed = 115200 if board_key not in ("arduino-uno", "arduino-mega") else 9600
    return f"""\
[env:{b['board_id']}]
platform  = {b['platform']}
board     = {b['board_id']}
framework = {b['framework']}
monitor_speed = {speed}
lib_deps =
    {extra}
build_flags =
    -D DEVICE_ID="\\"$PIOENV\\""
"""


def _config_h(project_name: str, board_key: str, broker_host: str = "localhost", broker_port: int = 1883) -> str:
    b = BOARDS[board_key]
    wifi_section = ""
    if b["has_wifi"]:
        wifi_section = """\
// ── WiFi ──────────────────────────────────────────────────────────
#define WIFI_SSID       "YOUR_SSID"
#define WIFI_PASSWORD   "YOUR_PASSWORD"

"""
    return f"""\
#pragma once

{wifi_section}// ── Device ────────────────────────────────────────────────────────
#define DEVICE_ID       "{project_name}-01"
#define FIRMWARE_VER    "0.1.0"

// ── MQTT ──────────────────────────────────────────────────────────
#define MQTT_BROKER     "{broker_host}"
#define MQTT_PORT       {broker_port}
#define MQTT_USER       ""
#define MQTT_PASS       ""

// ── Topics ────────────────────────────────────────────────────────
#define TOPIC_DATA      "{project_name}/data"
#define TOPIC_CMD       "{project_name}/cmd"
#define TOPIC_STATUS    "{project_name}/status"
#define TOPIC_OTA       "{project_name}/ota"

// ── Timing ────────────────────────────────────────────────────────
#define PUBLISH_INTERVAL_MS   5000
#define HEARTBEAT_INTERVAL_MS 30000
"""


def _main_cpp(board_key: str, sensors: list[str]) -> str:
    b = BOARDS[board_key]
    includes = ['#include <Arduino.h>', '#include <ArduinoJson.h>',
                '#include "config.h"', '#include "mqtt_handler.h"', '#include "sensors.h"']
    wifi_setup = ""
    wifi_loop_check = ""
    mqtt_client_init = 'PubSubClient mqttClient(wifiClient);'

    if b["has_wifi"]:
        includes.insert(1, '#include <WiFi.h>' if board_key in ("esp32", "esp32-s3", "esp32-c3") else '#include <ESP8266WiFi.h>')
        includes.insert(2, '#include <PubSubClient.h>')
        wifi_setup = """\
void connectWiFi() {
  Serial.print("Connecting to WiFi");
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  while (WiFi.status() != WL_CONNECTED) { delay(500); Serial.print("."); }
  Serial.println("\\nConnected. IP: " + WiFi.localIP().toString());
}
"""
        wifi_loop_check = """\
  if (WiFi.status() != WL_CONNECTED) { connectWiFi(); }
  if (!mqttClient.connected()) reconnectMQTT(mqttClient);
  mqttClient.loop();
"""
    else:
        includes.insert(1, '#include <PubSubClient.h>')
        # For non-wifi boards we use a serial stub
        mqtt_client_init = "// Note: Add a WiFi shield or use serial bridge for MQTT on this board"
        wifi_loop_check = "  // TODO: add connectivity layer for this board\n"

    sensor_fields = []
    for s in sensors:
        from iotforge.constants import SENSORS
        if s in SENSORS:
            for field in SENSORS[s]["fields"]:
                sensor_fields.append(f'    doc["{field}"] = read_{s}_{field}();')

    if not sensor_fields:
        sensor_fields = ['    doc["value"] = readSensor();']

    fields_str = "\n".join(sensor_fields)
    includes_str = "\n".join(includes)

    return f"""\
{includes_str}

WiFiClient wifiClient;
{mqtt_client_init}

static unsigned long lastPublish   = 0;
static unsigned long lastHeartbeat = 0;

{wifi_setup}
void setup() {{
  Serial.begin(115200);
  setupSensors();
{"  connectWiFi();" if b["has_wifi"] else "  // add connectivity setup here"}
  setupMQTT(mqttClient);
  Serial.println("Device " DEVICE_ID " ready. FW " FIRMWARE_VER);
}}

void loop() {{
{wifi_loop_check}
  unsigned long now = millis();

  // Publish sensor data
  if (now - lastPublish >= PUBLISH_INTERVAL_MS) {{
    StaticJsonDocument<512> doc;
    doc["device_id"] = DEVICE_ID;
    doc["fw_ver"]    = FIRMWARE_VER;
    doc["uptime_ms"] = now;
{fields_str}
    char payload[512];
    serializeJson(doc, payload);
    mqttClient.publish(TOPIC_DATA, payload, /*retain=*/false);
    lastPublish = now;
  }}

  // Heartbeat
  if (now - lastHeartbeat >= HEARTBEAT_INTERVAL_MS) {{
    StaticJsonDocument<128> hb;
    hb["device_id"] = DEVICE_ID;
    hb["status"]    = "online";
    hb["uptime_ms"] = now;
    char hbPayload[128];
    serializeJson(hb, hbPayload);
    mqttClient.publish(TOPIC_STATUS, hbPayload, /*retain=*/true);
    lastHeartbeat = now;
  }}
}}
"""


def _mqtt_handler_h() -> str:
    return """\
#pragma once
#include <PubSubClient.h>

void setupMQTT(PubSubClient& client);
void reconnectMQTT(PubSubClient& client);
void mqttCallback(char* topic, byte* payload, unsigned int length);
"""


def _mqtt_handler_cpp() -> str:
    return """\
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
      client.publish(TOPIC_STATUS, "{\\"status\\":\\"online\\"}", true);
    } else {
      Serial.printf("failed (rc=%d). Retry in 3s\\n", client.state());
      delay(3000);
      attempts++;
    }
  }
}
"""


def _sensors_h(sensors: list[str]) -> str:
    from iotforge.constants import SENSORS
    protos = ["void setupSensors();"]
    for s in sensors:
        if s in SENSORS:
            for field in SENSORS[s]["fields"]:
                protos.append(f"float read_{s}_{field}();")
        else:
            protos.append("float readSensor();")
    if not sensors:
        protos.append("float readSensor();")
    return "#pragma once\n\n" + "\n".join(protos) + "\n"


def _sensors_cpp(sensors: list[str]) -> str:
    from iotforge.constants import SENSORS
    lines = ['#include "sensors.h"', '#include <Arduino.h>']
    sensor_includes = {
        "dht22": '#include <DHT.h>\nDHT dht(4, DHT22); // pin 4',
        "dht11": '#include <DHT.h>\nDHT dht(4, DHT11); // pin 4',
        "bmp280": '#include <Adafruit_BMP280.h>\nAdafruit_BMP280 bmp;',
        "hcsr04": '#define TRIG_PIN 5\n#define ECHO_PIN 18',
    }
    for s in sensors:
        if s in sensor_includes:
            lines.append(sensor_includes[s])

    lines.append("\nvoid setupSensors() {")
    if "dht22" in sensors or "dht11" in sensors:
        lines.append("  dht.begin();")
    if "bmp280" in sensors:
        lines.append("  if (!bmp.begin(0x76)) Serial.println(\"BMP280 not found!\");")
    if not sensors:
        lines.append("  // Initialize your sensors here")
    lines.append("}\n")

    for s in sensors:
        if s in SENSORS:
            for field in SENSORS[s]["fields"]:
                if s in ("dht22", "dht11") and field == "temperature":
                    lines.append(f"float read_{s}_{field}() {{ return dht.readTemperature(); }}")
                elif s in ("dht22", "dht11") and field == "humidity":
                    lines.append(f"float read_{s}_{field}() {{ return dht.readHumidity(); }}")
                elif s == "bmp280" and field == "pressure":
                    lines.append(f"float read_{s}_{field}() {{ return bmp.readPressure() / 100.0F; }}")
                elif s == "bmp280" and field == "altitude":
                    lines.append(f"float read_{s}_{field}() {{ return bmp.readAltitude(1013.25); }}")
                elif s == "bmp280" and field == "temperature":
                    lines.append(f"float read_{s}_{field}() {{ return bmp.readTemperature(); }}")
                elif s == "hcsr04" and field == "distance":
                    lines.append(f"float read_{s}_{field}() {{\n  digitalWrite(TRIG_PIN, LOW); delayMicroseconds(2);\n  digitalWrite(TRIG_PIN, HIGH); delayMicroseconds(10);\n  digitalWrite(TRIG_PIN, LOW);\n  long dur = pulseIn(ECHO_PIN, HIGH);\n  return dur * 0.034 / 2.0;\n}}")
                elif s == "pir" and field == "motion":
                    lines.append(f"float read_{s}_{field}() {{ return digitalRead(2); }} // pin 2")
                else:
                    lines.append(f"float read_{s}_{field}() {{ return analogRead(A0) * (3.3 / 4095.0); }}")

    if not sensors:
        lines.append("float readSensor() { return analogRead(A0) * (3.3 / 4095.0); }")

    return "\n".join(lines) + "\n"


def _rpi_main(project_name: str, sensors: list[str]) -> str:
    from iotforge.constants import SENSORS
    fields = []
    for s in sensors:
        if s in SENSORS:
            for f in SENSORS[s]["fields"]:
                fields.append(f'        "{f}": read_{s}_{f}(),')
    if not fields:
        fields = ['        "value": read_sensor(),']
    fields_str = "\n".join(fields)

    return f"""\
#!/usr/bin/env python3
\"\"\"Raspberry Pi MQTT publisher — {project_name}\"\"\"

import json, time, os, signal, sys
import paho.mqtt.client as mqtt
from config import Config
from sensors import setup_sensors, {", ".join(f"read_{s}_{f}" for s in sensors for f in (SENSORS[s]["fields"] if s in SENSORS else [])) or "read_sensor"}

running = True

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print(f"[MQTT] Connected to {{Config.MQTT_BROKER}}")
        client.subscribe(Config.TOPIC_CMD)
        client.subscribe(Config.TOPIC_OTA)
        client.publish(Config.TOPIC_STATUS, json.dumps({{"device_id": Config.DEVICE_ID, "status": "online"}}), retain=True)
    else:
        print(f"[MQTT] Connection failed rc={{rc}}")

def on_message(client, userdata, msg):
    payload = json.loads(msg.payload)
    cmd = payload.get("cmd", "")
    if cmd == "ping":
        print("[CMD] Pong!")
    elif cmd == "restart":
        print("[CMD] Restarting...")
        os.execv(sys.executable, [sys.executable] + sys.argv)

def shutdown(sig, frame):
    global running
    print("\\nShutting down...")
    running = False

def main():
    signal.signal(signal.SIGINT, shutdown)
    signal.signal(signal.SIGTERM, shutdown)

    setup_sensors()

    client = mqtt.Client(client_id=Config.DEVICE_ID)
    if Config.MQTT_USER:
        client.username_pw_set(Config.MQTT_USER, Config.MQTT_PASS)
    client.on_connect = on_connect
    client.on_message = on_message
    client.will_set(Config.TOPIC_STATUS, json.dumps({{"device_id": Config.DEVICE_ID, "status": "offline"}}), retain=True)
    client.connect(Config.MQTT_BROKER, Config.MQTT_PORT, keepalive=60)
    client.loop_start()

    while running:
        payload = {{
            "device_id": Config.DEVICE_ID,
            "fw_ver": Config.FW_VER,
            "uptime_s": time.monotonic(),
{fields_str}
        }}
        client.publish(Config.TOPIC_DATA, json.dumps(payload))
        print(f"[DATA] {{payload}}")
        time.sleep(Config.PUBLISH_INTERVAL_S)

    client.loop_stop()
    client.disconnect()

if __name__ == "__main__":
    main()
"""


def _rpi_config(project_name: str) -> str:
    return f"""\
import os

class Config:
    DEVICE_ID         = os.getenv("DEVICE_ID",        "{project_name}-pi-01")
    FW_VER            = os.getenv("FW_VER",           "0.1.0")
    MQTT_BROKER       = os.getenv("MQTT_BROKER",      "localhost")
    MQTT_PORT         = int(os.getenv("MQTT_PORT",    "1883"))
    MQTT_USER         = os.getenv("MQTT_USER",        "")
    MQTT_PASS         = os.getenv("MQTT_PASS",        "")
    TOPIC_DATA        = os.getenv("TOPIC_DATA",       "{project_name}/data")
    TOPIC_CMD         = os.getenv("TOPIC_CMD",        "{project_name}/cmd")
    TOPIC_STATUS      = os.getenv("TOPIC_STATUS",     "{project_name}/status")
    TOPIC_OTA         = os.getenv("TOPIC_OTA",        "{project_name}/ota")
    PUBLISH_INTERVAL_S = float(os.getenv("PUBLISH_INTERVAL_S", "5"))
"""


def _rpi_sensors(sensors: list[str]) -> str:
    from iotforge.constants import SENSORS
    lines = ["\"\"\"Sensor read functions — replace stubs with real hardware reads.\"\"\"", "import random, time"]
    lines.append("\ndef setup_sensors():")
    lines.append("    \"\"\"Initialize GPIO, I2C, SPI, etc.\"\"\"")
    lines.append("    pass  # TODO: add your sensor init here\n")
    for s in sensors:
        if s in SENSORS:
            for field in SENSORS[s]["fields"]:
                lines.append(f"def read_{s}_{field}() -> float:")
                lines.append(f"    # TODO: replace with real {s} {field} read")
                lines.append("    return round(random.uniform(0, 100), 2)\n")
    if not sensors:
        lines.append("def read_sensor() -> float:")
        lines.append("    return round(random.uniform(0, 100), 2)")
    return "\n".join(lines) + "\n"


# ── Public ──────────────────────────────────────────────────────────────────

def generate_firmware(config: dict, root: Path, sensors: list[str] = None):
    sensors = sensors or []
    board_key = config["board"]
    project_name = config["project_name"]
    broker_cfg = config.get("broker_cfg", {})

    fw = root / "firmware"
    fw.mkdir(parents=True, exist_ok=True)

    b = BOARDS.get(board_key, BOARDS["generic"])

    if b["lang"] == "python":
        # Raspberry Pi
        (fw / "main.py").write_text(_rpi_main(project_name, sensors), encoding='utf-8')
        (fw / "config.py").write_text(_rpi_config(project_name), encoding='utf-8')
        (fw / "sensors.py").write_text(_rpi_sensors(sensors), encoding='utf-8')
        (fw / "requirements.txt").write_text("paho-mqtt>=2.0\nRPi.GPIO>=0.7\n", encoding='utf-8')
        (fw / "README.md").write_text(
            f"# {project_name} — Raspberry Pi Firmware\n\n"
            "```bash\npip install -r requirements.txt\npython main.py\n```\n",
            encoding='utf-8'
        )
    else:
        # PlatformIO (ESP32, ESP8266, Arduino, STM32)
        from iotforge.constants import SENSORS as SENSOR_DEFS
        sensor_libs = [SENSOR_DEFS[s]["lib"] for s in sensors if s in SENSOR_DEFS and SENSOR_DEFS[s]["lib"]]

        (fw / "platformio.ini").write_text(_platformio_ini(board_key, sensor_libs), encoding='utf-8')

        src = fw / "src"
        src.mkdir(exist_ok=True)
        inc = fw / "include"
        inc.mkdir(exist_ok=True)

        (src / "main.cpp").write_text(_main_cpp(board_key, sensors), encoding='utf-8')
        (src / "mqtt_handler.cpp").write_text(_mqtt_handler_cpp(), encoding='utf-8')
        (src / "sensors.cpp").write_text(_sensors_cpp(sensors), encoding='utf-8')
        (inc / "config.h").write_text(_config_h(
            project_name, board_key,
            broker_host=broker_cfg.get("host", "localhost"),
            broker_port=broker_cfg.get("port", 1883),
        ), encoding='utf-8')
        (inc / "mqtt_handler.h").write_text(_mqtt_handler_h(), encoding='utf-8')
        (inc / "sensors.h").write_text(_sensors_h(sensors), encoding='utf-8')
