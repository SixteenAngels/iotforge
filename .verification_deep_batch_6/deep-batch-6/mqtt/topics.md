# MQTT Topic Schema — deep-batch-6

| Topic | Direction | QoS | Description |
|-------|-----------|-----|-------------|
| `deep-batch-6/data`   | Device → Backend | 0 | Sensor readings (JSON) |
| `deep-batch-6/cmd`    | Backend → Device | 1 | Commands: ping, restart, calibrate, sleep |
| `deep-batch-6/status` | Device → Backend | 1 | Heartbeat / online/offline |
| `deep-batch-6/ota`    | Backend → Device | 1 | OTA firmware trigger |

## Payload Examples

### `deep-batch-6/data`
```json
{
  "device_id":   "deep-batch-6-01",
  "fw_ver":      "0.1.0",
  "uptime_ms":   12345,
  "temperature": 24.5,
  "humidity":    61.2
}
```

### `deep-batch-6/cmd`
```json
{ "cmd": "ping" }
{ "cmd": "restart" }
{ "cmd": "calibrate", "sensor": "dht22" }
```

### `deep-batch-6/status`
```json
{ "device_id": "deep-batch-6-01", "status": "online", "uptime_ms": 12345 }
```
