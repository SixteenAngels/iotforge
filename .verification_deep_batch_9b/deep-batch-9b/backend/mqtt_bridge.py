"""
MQTT Bridge — subscribes to device topics, saves to DB.
Run alongside Django:  python mqtt_bridge.py
"""
import os, json, django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.conf import settings
from django.utils import timezone
from devices.models import Device, SensorReading
import paho.mqtt.client as mqtt


def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print(f"[MQTT Bridge] Connected to {settings.MQTT_BROKER}")
        client.subscribe("+/data")
        client.subscribe("+/status")
    else:
        print(f"[MQTT Bridge] Connection failed rc={rc}")


def on_message(client, userdata, msg):
    try:
        payload   = json.loads(msg.payload)
        device_id = payload.get("device_id") or msg.topic.split("/")[0]
        device, _ = Device.objects.get_or_create(
            device_id=device_id,
            defaults={"name": device_id, "board": "unknown"},
        )
        device.last_seen = timezone.now()
        device.is_online = True
        if fw := payload.get("fw_ver"):
            device.fw_version = fw
        device.save()

        if msg.topic.endswith("/data"):
            SensorReading.objects.create(device=device, payload=payload)
            print(f"[{device_id}] Reading saved.")
        elif msg.topic.endswith("/status"):
            print(f"[{device_id}] Status: {payload.get('status')}")
    except Exception as e:
        print(f"[MQTT Bridge] Error: {e}")


client = mqtt.Client(client_id="deep-batch-9b-bridge")
if settings.MQTT_USER:
    client.username_pw_set(settings.MQTT_USER, settings.MQTT_PASS)
client.on_connect = on_connect
client.on_message = on_message
client.connect(settings.MQTT_BROKER, settings.MQTT_PORT, keepalive=60)
print(f"[MQTT Bridge] Connecting to {settings.MQTT_BROKER}:{settings.MQTT_PORT}...")
client.loop_forever()
