# MQTT Topic Schema — deep-batch-7

| Topic | Direction | QoS | Description |
|-------|-----------|-----|-------------|
| `deep-batch-7/data`   | Device → Backend | 0 | Sensor readings (JSON) |
| `deep-batch-7/cmd`    | Backend → Device | 1 | Commands: ping, restart, calibrate, sleep |
| `deep-batch-7/status` | Device → Backend | 1 | Heartbeat / online/offline |
| `deep-batch-7/ota`    | Backend → Device | 1 | OTA firmware trigger |

## Payload Examples

### `deep-batch-7/data`
```json
{
  "device_id":   "deep-batch-7-01",
  "fw_ver":      "0.1.0",
  "uptime_ms":   12345,
  "temperature": 24.5,
  "humidity":    61.2
}
```

### `deep-batch-7/cmd`
```json
{ "cmd": "ping" }
{ "cmd": "restart" }
{ "cmd": "calibrate", "sensor": "dht22" }
```

### `deep-batch-7/status`
```json
{ "device_id": "deep-batch-7-01", "status": "online", "uptime_ms": 12345 }
```
