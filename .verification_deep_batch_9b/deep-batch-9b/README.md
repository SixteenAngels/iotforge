# deep-batch-9b

> Scaffolded with [iotforge](https://github.com/iotforge/iotforge) 🔧

## Stack

| Layer | Technology |
|-------|-----------|
| Firmware | Espressif ESP32 |
| Frontend | React + Vite + Tailwind |
| Backend  | Django REST Framework |
| Database | PostgreSQL |
| Broker   | Eclipse Mosquitto |

## Project Structure

```
deep-batch-9b/
├── firmware/            # esp32 firmware (PlatformIO / Python)
├── frontend/            # React dashboard
├── backend/             # django API + MQTT bridge
├── mqtt/                # Broker config + topic schema
├── deploy/              # Deployment configs (Railway, Fly.io, AWS, VPS)
├── docker-compose.yml
├── .env.example
└── README.md
```

## Quick Start

### 1. Configure environment

```bash
cp .env.example .env
# Edit .env with your credentials
```

### 2. Start backend + broker

```bash
docker compose up -d
cd backend
python manage.py migrate && daphne config.asgi:application
```

### 3. Start the frontend

```bash
cd frontend
npm install
npm run dev
# → http://localhost:5173
```

### 4. Flash firmware

1. Open `firmware/` in [PlatformIO](https://platformio.org/)
2. Edit `firmware/include/config.h` — set your WiFi SSID/password and MQTT broker IP
3. `pio run --target upload`

### 5. Watch data flow

```bash
# Monitor MQTT messages
mosquitto_sub -h localhost -t "deep-batch-9b/#" -v

# Check the API
curl http://localhost:8000/api/devices/
```

## MQTT Topics

See [`mqtt/topics.md`](mqtt/topics.md) for full schema.

## Simulate (no hardware needed)

```bash
iotforge simulate deep-batch-9b --count 3 --sensors dht22,bmp280
```

## Deploy

```bash
iotforge deploy --target railway   # Railway
iotforge deploy --target flyio     # Fly.io
iotforge deploy --target aws       # AWS IoT Core
iotforge deploy --target vps       # Self-hosted VPS
```

## Add sensors

```bash
iotforge add sensor dht22    # Temperature & Humidity
iotforge add sensor bmp280   # Pressure & Altitude
iotforge add sensor hcsr04   # Ultrasonic Distance
```

## Contributing

PRs welcome! See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT
