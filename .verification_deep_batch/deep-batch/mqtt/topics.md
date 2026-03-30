# MQTT Topic Schema — deep-batch

| Topic | Direction | QoS | Description |
|-------|-----------|-----|-------------|
| `deep-batch/data`   | Device → Backend | 0 | Sensor readings (JSON) |
| `deep-batch/cmd`    | Backend → Device | 1 | Commands: ping, restart, calibrate, sleep |
| `deep-batch/status` | Device → Backend | 1 | Heartbeat / online/offline |
| `deep-batch/ota`    | Backend → Device | 1 | OTA firmware trigger |

## Payload Examples

### `deep-batch/data`
```json
{
  "device_id":   "deep-batch-01",
  "fw_ver":      "0.1.0",
  "uptime_ms":   12345,
  "temperature": 24.5,
  "humidity":    61.2
}
```

### `deep-batch/cmd`
```json
{ "cmd": "ping" }
{ "cmd": "restart" }
{ "cmd": "calibrate", "sensor": "dht22" }
```

### `deep-batch/status`
```json
{ "device_id": "deep-batch-01", "status": "online", "uptime_ms": 12345 }
```
