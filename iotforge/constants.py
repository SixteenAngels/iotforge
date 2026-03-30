"""Shared constants for iotforge."""

BOARDS = {
    "esp32":        {"name": "Espressif ESP32",       "platform": "espressif32", "board_id": "esp32dev",          "framework": "arduino", "has_wifi": True,  "has_bt": True,  "lang": "cpp"},
    "esp32-s3":     {"name": "Espressif ESP32-S3",    "platform": "espressif32", "board_id": "esp32-s3-devkitc-1", "framework": "arduino", "has_wifi": True,  "has_bt": True,  "lang": "cpp"},
    "esp32-c3":     {"name": "Espressif ESP32-C3",    "platform": "espressif32", "board_id": "esp32-c3-devkitc-02", "framework": "arduino", "has_wifi": True,  "has_bt": True,  "lang": "cpp"},
    "esp8266":      {"name": "Espressif ESP8266",      "platform": "espressif8266","board_id": "esp8266dev",        "framework": "arduino", "has_wifi": True,  "has_bt": False, "lang": "cpp"},
    "arduino-uno":  {"name": "Arduino Uno",            "platform": "atmelavr",    "board_id": "uno",               "framework": "arduino", "has_wifi": False, "has_bt": False, "lang": "cpp"},
    "arduino-mega": {"name": "Arduino Mega",           "platform": "atmelavr",    "board_id": "megaatmega2560",    "framework": "arduino", "has_wifi": False, "has_bt": False, "lang": "cpp"},
    "stm32":        {"name": "STM32 Nucleo F401RE",    "platform": "ststm32",     "board_id": "nucleo_f401re",     "framework": "arduino", "has_wifi": False, "has_bt": False, "lang": "cpp"},
    "raspberry-pi": {"name": "Raspberry Pi",           "platform": None,           "board_id": None,                "framework": None,      "has_wifi": True,  "has_bt": True,  "lang": "python"},
    "rpi-pico":     {"name": "Raspberry Pi Pico",      "platform": "raspberrypi", "board_id": "pico",              "framework": "arduino", "has_wifi": False, "has_bt": False, "lang": "cpp"},
    "generic":      {"name": "Generic / Custom Board", "platform": "atmelavr",    "board_id": "uno",               "framework": "arduino", "has_wifi": False, "has_bt": False, "lang": "cpp"},
}

FRONTENDS = ["react", "vue", "none"]

BACKENDS = {
    "django":  {"name": "Django REST Framework", "lang": "python", "port": 8000},
    "fastapi": {"name": "FastAPI",               "lang": "python", "port": 8000},
    "node":    {"name": "Node.js / Express",     "lang": "node",   "port": 3001},
    "nestjs":  {"name": "NestJS",                "lang": "node",   "port": 3000},
}

DATABASES = {
    "postgresql": {"name": "PostgreSQL", "port": 5432, "driver_py": "psycopg2-binary", "driver_node": "pg",      "docker_image": "postgres:15"},
    "mysql":      {"name": "MySQL",      "port": 3306, "driver_py": "mysqlclient",     "driver_node": "mysql2",  "docker_image": "mysql:8"},
    "sqlite":     {"name": "SQLite",     "port": None, "driver_py": None,              "driver_node": "better-sqlite3", "docker_image": None},
    "mongodb":    {"name": "MongoDB",    "port": 27017,"driver_py": "motor",           "driver_node": "mongoose","docker_image": "mongo:6"},
    "influxdb":   {"name": "InfluxDB",   "port": 8086, "driver_py": "influxdb-client", "driver_node": "@influxdata/influxdb-client", "docker_image": "influxdb:2.7"},
    "custom":     {"name": "Custom",     "port": None, "driver_py": None,              "driver_node": None,      "docker_image": None},
}

BROKERS = {
    "mosquitto": {"name": "Eclipse Mosquitto", "port": 1883, "docker_image": "eclipse-mosquitto:2"},
    "hivemq":    {"name": "HiveMQ CE",         "port": 1883, "docker_image": "hivemq/hivemq-ce:latest"},
    "custom":    {"name": "Custom Broker",     "port": 1883, "docker_image": None},
}

SENSORS = {
    "dht22":    {"name": "DHT22",        "type": "Temperature & Humidity",  "lib": "DHT sensor library",        "fields": ["temperature", "humidity"]},
    "dht11":    {"name": "DHT11",        "type": "Temperature & Humidity",  "lib": "DHT sensor library",        "fields": ["temperature", "humidity"]},
    "bmp280":   {"name": "BMP280",       "type": "Pressure & Altitude",     "lib": "Adafruit BMP280 Library",   "fields": ["pressure", "altitude", "temperature"]},
    "hcsr04":   {"name": "HC-SR04",      "type": "Ultrasonic Distance",     "lib": "HCSR04",                    "fields": ["distance"]},
    "pir":      {"name": "PIR",          "type": "Motion Detection",        "lib": None,                        "fields": ["motion"]},
    "mq2":      {"name": "MQ-2",         "type": "Gas / Smoke",             "lib": None,                        "fields": ["gas_ppm"]},
    "mq135":    {"name": "MQ-135",       "type": "Air Quality / CO2",       "lib": "MQ135",                     "fields": ["air_quality"]},
    "zmpt101b": {"name": "ZMPT101B",     "type": "AC Voltage",              "lib": None,                        "fields": ["voltage"]},
    "acs712":   {"name": "ACS712",       "type": "Current Sensor",          "lib": None,                        "fields": ["current_amps"]},
    "analog":   {"name": "Generic ADC",  "type": "Analog Input",            "lib": None,                        "fields": ["raw_value", "voltage"]},
}

DEPLOY_TARGETS = {
    "railway":   {"name": "Railway",          "url": "https://railway.app"},
    "flyio":     {"name": "Fly.io",           "url": "https://fly.io"},
    "aws":       {"name": "AWS IoT Core",     "url": "https://aws.amazon.com/iot-core"},
    "vps":       {"name": "Self-hosted VPS",  "url": None},
}
