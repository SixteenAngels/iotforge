"""Backend generator — Django, FastAPI, Node/Express."""

from pathlib import Path
from iotforge.constants import DATABASES, BROKERS


# ══════════════════════════════════════════════════════════════════
# DJANGO
# ══════════════════════════════════════════════════════════════════

def _django_requirements(db: str) -> str:
    db_cfg = DATABASES.get(db, {})
    driver = db_cfg.get("driver_py", "")
    driver_line = f"\n{driver}" if driver else ""
    mongo = "\nmotor>=3.3\nbeanie>=1.23" if db == "mongodb" else ""
    influx = "\ninfluxdb-client>=1.40" if db == "influxdb" else ""
    return f"""\
Django>=4.2,<5.0
djangorestframework>=3.14
django-cors-headers>=4.3
djangorestframework-simplejwt>=5.3
daphne>=4.0
channels>=4.1
paho-mqtt>=2.0
python-decouple>=3.8{driver_line}{mongo}{influx}
"""


def _django_settings(project_name: str, db: str) -> str:
    DATABASES.get(db, {})

    if db == "sqlite":
        db_block = """\
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}"""
    elif db == "postgresql":
        db_block = """\
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": config("DB_NAME", default="iotdb"),
        "USER": config("DB_USER", default="iotuser"),
        "PASSWORD": config("DB_PASSWORD", default="iotpass"),
        "HOST": config("DB_HOST", default="localhost"),
        "PORT": config("DB_PORT", default="5432"),
    }
}"""
    elif db == "mysql":
        db_block = """\
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.mysql",
        "NAME": config("DB_NAME", default="iotdb"),
        "USER": config("DB_USER", default="iotuser"),
        "PASSWORD": config("DB_PASSWORD", default="iotpass"),
        "HOST": config("DB_HOST", default="localhost"),
        "PORT": config("DB_PORT", default="3306"),
    }
}"""
    elif db == "mongodb":
        db_block = """\
# MongoDB — using Beanie ODM (async). Not Django ORM.
# Configure in apps.py or lifespan
MONGODB_URL = config("MONGODB_URL", default="mongodb://localhost:27017")
MONGODB_DB  = config("MONGODB_DB",  default="iotdb")
DATABASES   = {}  # Not used with MongoDB"""
    elif db == "influxdb":
        db_block = """\
# InfluxDB — time-series database for sensor data
# Use alongside another database for metadata
INFLUXDB_URL      = config("INFLUXDB_URL",      default="http://localhost:8086")
INFLUXDB_TOKEN    = config("INFLUXDB_TOKEN",    default="your-influxdb-token")
INFLUXDB_ORG      = config("INFLUXDB_ORG",      default="iot-org")
INFLUXDB_BUCKET   = config("INFLUXDB_BUCKET",   default="iot-bucket")

# Primary database for metadata (use SQLite as fallback)
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}
# ↑ Consider using PostgreSQL for production metadata"""
    else:
        db_block = """\
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}
# ↑ Replace with your custom database config"""

    return f"""\
from pathlib import Path
from decouple import config

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY   = config("SECRET_KEY", default="change-me-in-production-use-a-long-random-string")
DEBUG        = config("DEBUG", default=True, cast=bool)
ALLOWED_HOSTS = config("ALLOWED_HOSTS", default="*").split(",")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "rest_framework_simplejwt",
    "corsheaders",
    "channels",
    "devices",
]

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF     = "config.urls"
ASGI_APPLICATION = "config.asgi.application"

TEMPLATES = [{{
    "BACKEND": "django.template.backends.django.DjangoTemplates",
    "DIRS": [], "APP_DIRS": True,
    "OPTIONS": {{"context_processors": [
        "django.template.context_processors.debug",
        "django.template.context_processors.request",
        "django.contrib.auth.context_processors.auth",
        "django.contrib.messages.context_processors.messages",
    ]}},
}}]

{db_block}

CHANNEL_LAYERS = {{"default": {{"BACKEND": "channels.layers.InMemoryChannelLayer"}}}}

REST_FRAMEWORK = {{
    "DEFAULT_AUTHENTICATION_CLASSES": ["rest_framework_simplejwt.authentication.JWTAuthentication"],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 50,
}}

from datetime import timedelta
SIMPLE_JWT = {{
    "ACCESS_TOKEN_LIFETIME":  timedelta(hours=1),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=7),
}}

CORS_ALLOW_ALL_ORIGINS = DEBUG
STATIC_URL = "/static/"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# MQTT
MQTT_BROKER = config("MQTT_BROKER", default="localhost")
MQTT_PORT   = config("MQTT_PORT",   default=1883, cast=int)
MQTT_USER   = config("MQTT_USER",   default="")
MQTT_PASS   = config("MQTT_PASS",   default="")
"""


def _django_models() -> str:
    return '''\
from django.db import models


class Device(models.Model):
    device_id   = models.CharField(max_length=100, unique=True)
    name        = models.CharField(max_length=200)
    board       = models.CharField(max_length=50, default="esp32")
    fw_version  = models.CharField(max_length=20, blank=True, default="")
    is_online   = models.BooleanField(default=False)
    last_seen   = models.DateTimeField(null=True, blank=True)
    meta        = models.JSONField(default=dict, blank=True)
    created_at  = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} ({self.device_id})"


class SensorReading(models.Model):
    device      = models.ForeignKey(Device, on_delete=models.CASCADE, related_name="readings")
    payload     = models.JSONField(default=dict)
    recorded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-recorded_at"]
        indexes  = [models.Index(fields=["device", "-recorded_at"])]

    def __str__(self):
        return f"{self.device.device_id} @ {self.recorded_at}"


class Command(models.Model):
    PENDING  = "pending"
    SENT     = "sent"
    ACKED    = "acked"
    FAILED   = "failed"
    STATUS_CHOICES = [(s, s) for s in [PENDING, SENT, ACKED, FAILED]]

    device     = models.ForeignKey(Device, on_delete=models.CASCADE, related_name="commands")
    cmd        = models.CharField(max_length=100)
    payload    = models.JSONField(default=dict)
    status     = models.CharField(max_length=20, choices=STATUS_CHOICES, default=PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.device.device_id} → {self.cmd} ({self.status})"
'''


def _django_views() -> str:
    return '''\
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
import paho.mqtt.publish as publish
import json
from django.conf import settings

from .models import Device, SensorReading, Command
from .serializers import DeviceSerializer, SensorReadingSerializer, CommandSerializer


class DeviceViewSet(viewsets.ModelViewSet):
    queryset = Device.objects.all()
    serializer_class = DeviceSerializer

    @action(detail=True, methods=["get"])
    def readings(self, request, pk=None):
        device = self.get_object()
        limit  = int(request.query_params.get("limit", 100))
        qs     = device.readings.all()[:limit]
        return Response(SensorReadingSerializer(qs, many=True).data)

    @action(detail=True, methods=["post"])
    def command(self, request, pk=None):
        """Send an MQTT command to the device."""
        device = self.get_object()
        cmd    = request.data.get("cmd")
        extra  = request.data.get("payload", {})
        if not cmd:
            return Response({"error": "cmd is required"}, status=400)

        record = Command.objects.create(device=device, cmd=cmd, payload=extra, status=Command.PENDING)

        try:
            payload = json.dumps({"cmd": cmd, "device_id": device.device_id, **extra})
            publish.single(
                topic=f"{device.device_id}/cmd",
                payload=payload,
                hostname=settings.MQTT_BROKER,
                port=settings.MQTT_PORT,
                auth={"username": settings.MQTT_USER, "password": settings.MQTT_PASS} if settings.MQTT_USER else None,
            )
            record.status = Command.SENT
            record.save()
        except Exception as e:
            record.status = Command.FAILED
            record.save()
            return Response({"error": str(e)}, status=500)

        return Response(CommandSerializer(record).data, status=201)

    @action(detail=True, methods=["post"])
    def ingest(self, request, pk=None):
        """HTTP ingestion endpoint (alternative to MQTT)."""
        device = self.get_object()
        device.last_seen = timezone.now()
        device.is_online = True
        device.save()
        reading = SensorReading.objects.create(device=device, payload=request.data)
        return Response(SensorReadingSerializer(reading).data, status=201)

    @action(detail=True, methods=["get"])
    def stats(self, request, pk=None):
        """Basic stats for a device."""
        device = self.get_object()
        count  = device.readings.count()
        latest = device.readings.first()
        return Response({
            "total_readings": count,
            "latest": SensorReadingSerializer(latest).data if latest else None,
            "is_online": device.is_online,
            "last_seen": device.last_seen,
        })
'''


def _django_serializers() -> str:
    return '''\
from rest_framework import serializers
from .models import Device, SensorReading, Command


class SensorReadingSerializer(serializers.ModelSerializer):
    class Meta:
        model  = SensorReading
        fields = ["id", "payload", "recorded_at"]


class CommandSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Command
        fields = ["id", "cmd", "payload", "status", "created_at"]


class DeviceSerializer(serializers.ModelSerializer):
    readings_count = serializers.IntegerField(source="readings.count", read_only=True)
    latest_reading = serializers.SerializerMethodField()

    class Meta:
        model  = Device
        fields = ["id", "device_id", "name", "board", "fw_version",
                  "is_online", "last_seen", "meta", "created_at", "readings_count", "latest_reading"]

    def get_latest_reading(self, obj):
        r = obj.readings.first()
        return SensorReadingSerializer(r).data if r else None
'''


def _django_mqtt_bridge(project_name: str) -> str:
    return f'''\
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
        print(f"[MQTT Bridge] Connected to {{settings.MQTT_BROKER}}")
        client.subscribe("+/data")
        client.subscribe("+/status")
    else:
        print(f"[MQTT Bridge] Connection failed rc={{rc}}")


def on_message(client, userdata, msg):
    try:
        payload   = json.loads(msg.payload)
        device_id = payload.get("device_id") or msg.topic.split("/")[0]
        device, _ = Device.objects.get_or_create(
            device_id=device_id,
            defaults={{"name": device_id, "board": "unknown"}},
        )
        device.last_seen = timezone.now()
        device.is_online = True
        if fw := payload.get("fw_ver"):
            device.fw_version = fw
        device.save()

        if msg.topic.endswith("/data"):
            SensorReading.objects.create(device=device, payload=payload)
            print(f"[{{device_id}}] Reading saved.")
        elif msg.topic.endswith("/status"):
            print(f"[{{device_id}}] Status: {{payload.get('status')}}")
    except Exception as e:
        print(f"[MQTT Bridge] Error: {{e}}")


client = mqtt.Client(client_id="{project_name}-bridge")
if settings.MQTT_USER:
    client.username_pw_set(settings.MQTT_USER, settings.MQTT_PASS)
client.on_connect = on_connect
client.on_message = on_message
client.connect(settings.MQTT_BROKER, settings.MQTT_PORT, keepalive=60)
print(f"[MQTT Bridge] Connecting to {{settings.MQTT_BROKER}}:{{settings.MQTT_PORT}}...")
client.loop_forever()
'''


# ══════════════════════════════════════════════════════════════════
# FASTAPI
# ══════════════════════════════════════════════════════════════════

def _fastapi_main(project_name: str, db: str) -> str:
    db_note = f"# Database: {DATABASES.get(db, {}).get('name', db)}"
    return f'''\
"""FastAPI backend — {project_name}"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import devices, auth
from mqtt_bridge import start_mqtt_bridge
import threading

{db_note}

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Start MQTT bridge in background thread
    t = threading.Thread(target=start_mqtt_bridge, daemon=True)
    t.start()
    yield

app = FastAPI(title="{project_name} API", version="0.1.0", lifespan=lifespan)

app.add_middleware(CORSMiddleware,
    allow_origins=["*"], allow_credentials=True,
    allow_methods=["*"], allow_headers=["*"])

app.include_router(auth.router,    prefix="/api/auth",    tags=["auth"])
app.include_router(devices.router, prefix="/api/devices", tags=["devices"])

@app.get("/health")
def health():
    return {{"status": "ok", "version": "0.1.0"}}
'''


def _fastapi_models(db: str) -> str:
    if db == "mongodb":
        return '''\
"""MongoDB models using Beanie ODM."""
from beanie import Document
from datetime import datetime
from typing import Optional
from pydantic import Field


class Device(Document):
    device_id:  str
    name:       str
    board:      str = "esp32"
    fw_version: str = ""
    is_online:  bool = False
    last_seen:  Optional[datetime] = None
    meta:       dict = {}
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "devices"


class SensorReading(Document):
    device_id:   str
    payload:     dict
    recorded_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "readings"
'''
    return '''\
"""SQLAlchemy models."""
from sqlalchemy import Column, String, Boolean, DateTime, JSON, ForeignKey, Integer
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime


class Device(Base):
    __tablename__ = "devices"
    id         = Column(Integer, primary_key=True, index=True)
    device_id  = Column(String(100), unique=True, index=True)
    name       = Column(String(200))
    board      = Column(String(50), default="esp32")
    fw_version = Column(String(20), default="")
    is_online  = Column(Boolean, default=False)
    last_seen  = Column(DateTime, nullable=True)
    meta       = Column(JSON, default={})
    created_at = Column(DateTime, default=datetime.utcnow)
    readings   = relationship("SensorReading", back_populates="device")


class SensorReading(Base):
    __tablename__ = "readings"
    id          = Column(Integer, primary_key=True, index=True)
    device_id   = Column(Integer, ForeignKey("devices.id"))
    payload     = Column(JSON, default={})
    recorded_at = Column(DateTime, default=datetime.utcnow)
    device      = relationship("Device", back_populates="readings")
'''


def _fastapi_requirements(db: str) -> str:
    db_cfg = DATABASES.get(db, {})
    driver = db_cfg.get("driver_py", "")
    driver_line = f"\n{driver}" if driver else ""
    mongo = "\nmotor>=3.3\nbeanie>=1.23" if db == "mongodb" else "\nsqlalchemy>=2.0\nalembic>=1.13"
    influx = "\ninfluxdb-client>=1.40" if db == "influxdb" else ""
    return f"""\
fastapi>=0.110
uvicorn[standard]>=0.27
paho-mqtt>=2.0
python-jose[cryptography]>=3.3
passlib[bcrypt]>=1.7
python-decouple>=3.8{driver_line}{mongo}{influx}
"""


# ══════════════════════════════════════════════════════════════════
# NODE / EXPRESS
# ══════════════════════════════════════════════════════════════════

def _node_package_json(project_name: str, db: str) -> str:
    db_cfg = DATABASES.get(db, {})
    driver = db_cfg.get("driver_node", "")
    driver_dep = f',\n    "{driver}": "latest"' if driver else ""
    influx_dep = ',\n    "@influxdata/influxdb-client": "^1.33"' if db == "influxdb" else ""
    return f'''\
{{
  "name": "{project_name}-backend",
  "version": "0.1.0",
  "description": "IoT backend for {project_name}",
  "main": "src/index.js",
  "scripts": {{
    "dev":   "nodemon src/index.js",
    "start": "node src/index.js",
    "test":  "jest"
  }},
  "dependencies": {{
    "express":       "^4.18",
    "cors":          "^2.8",
    "dotenv":        "^16.0",
    "mqtt":          "^5.0",
    "jsonwebtoken":  "^9.0",
    "bcryptjs":      "^2.4",
    "express-validator": "^7.0"{driver_dep}{influx_dep}
  }},
  "devDependencies": {{
    "nodemon": "^3.0",
    "jest":    "^29.0"
  }}
}}
'''


def _node_index(project_name: str, db: str) -> str:
    return f'''\
require("dotenv").config();
const express = require("express");
const cors    = require("cors");
const {{ startMqttBridge }} = require("./mqtt/bridge");
const deviceRoutes = require("./routes/devices");
const authRoutes   = require("./routes/auth");

const app  = express();
const PORT = process.env.PORT || 3001;

app.use(cors());
app.use(express.json());

app.use("/api/auth",    authRoutes);
app.use("/api/devices", deviceRoutes);
app.get("/health", (req, res) => res.json({{ status: "ok", version: "0.1.0" }}));

app.listen(PORT, () => {{
  console.log(`[{project_name}] Backend running on port ${{PORT}}`);
  startMqttBridge();
}});
'''


def _node_device_routes() -> str:
    return '''\
const express = require("express");
const router  = express.Router();
const { verifyToken } = require("../middleware/auth");

// In-memory store — replace with your DB of choice
const devices  = new Map();
const readings = new Map();

router.get("/", verifyToken, (req, res) => {
  res.json([...devices.values()]);
});

router.post("/", verifyToken, (req, res) => {
  const { device_id, name, board = "esp32" } = req.body;
  if (!device_id || !name) return res.status(400).json({ error: "device_id and name required" });
  const device = { device_id, name, board, is_online: false, last_seen: null, created_at: new Date() };
  devices.set(device_id, device);
  readings.set(device_id, []);
  res.status(201).json(device);
});

router.get("/:device_id/readings", verifyToken, (req, res) => {
  const limit = parseInt(req.query.limit) || 100;
  const r = (readings.get(req.params.device_id) || []).slice(-limit).reverse();
  res.json(r);
});

router.post("/:device_id/command", verifyToken, (req, res) => {
  const { mqttClient } = require("../mqtt/bridge");
  const { cmd, ...extra } = req.body;
  const topic   = `${req.params.device_id}/cmd`;
  const payload = JSON.stringify({ cmd, device_id: req.params.device_id, ...extra });
  mqttClient.publish(topic, payload, { qos: 1 }, (err) => {
    if (err) return res.status(500).json({ error: err.message });
    res.json({ status: "sent", cmd, topic });
  });
});

// Expose readings map for bridge to write into
module.exports = router;
module.exports.devices  = devices;
module.exports.readings = readings;
'''


def _node_mqtt_bridge(project_name: str) -> str:
    return f'''\
const mqtt = require("mqtt");
const {{ devices, readings }} = require("../routes/devices");

let mqttClient;

function startMqttBridge() {{
  const broker = process.env.MQTT_BROKER || "localhost";
  const port   = process.env.MQTT_PORT   || 1883;
  const user   = process.env.MQTT_USER;
  const pass   = process.env.MQTT_PASS;

  mqttClient = mqtt.connect(`mqtt://${{broker}}:${{port}}`, {{
    clientId: "{project_name}-node-bridge",
    ...(user && {{ username: user, password: pass }}),
  }});

  mqttClient.on("connect", () => {{
    console.log(`[MQTT Bridge] Connected to ${{broker}}:${{port}}`);
    mqttClient.subscribe("+/data");
    mqttClient.subscribe("+/status");
  }});

  mqttClient.on("message", (topic, buf) => {{
    try {{
      const payload   = JSON.parse(buf.toString());
      const device_id = payload.device_id || topic.split("/")[0];

      if (!devices.has(device_id)) {{
        devices.set(device_id, {{ device_id, name: device_id, board: "unknown", is_online: false, last_seen: null }});
        readings.set(device_id, []);
      }}

      const device     = devices.get(device_id);
      device.is_online = true;
      device.last_seen = new Date();
      if (payload.fw_ver) device.fw_version = payload.fw_ver;

      if (topic.endsWith("/data")) {{
        const r = readings.get(device_id) || [];
        r.push({{ ...payload, recorded_at: new Date() }});
        if (r.length > 1000) r.shift(); // rolling window
        readings.set(device_id, r);
        console.log(`[${{device_id}}] Reading saved`);
      }}
    }} catch (e) {{
      console.error("[MQTT Bridge] Error:", e.message);
    }}
  }});
}}

module.exports = {{ startMqttBridge, get mqttClient() {{ return mqttClient; }} }};
'''


def _node_auth_middleware() -> str:
    return '''\
const jwt = require("jsonwebtoken");

function verifyToken(req, res, next) {
  const header = req.headers.authorization || "";
  const token  = header.startsWith("Bearer ") ? header.slice(7) : null;
  if (!token) return res.status(401).json({ error: "No token" });
  try {
    req.user = jwt.verify(token, process.env.JWT_SECRET || "change-me");
    next();
  } catch {
    res.status(401).json({ error: "Invalid token" });
  }
}

module.exports = { verifyToken };
'''


def _node_auth_routes() -> str:
    return '''\
const express  = require("express");
const bcrypt   = require("bcryptjs");
const jwt      = require("jsonwebtoken");
const router   = express.Router();

// In-memory users — replace with DB
const users = new Map();

router.post("/register", async (req, res) => {
  const { username, password } = req.body;
  if (!username || !password) return res.status(400).json({ error: "username and password required" });
  if (users.has(username)) return res.status(409).json({ error: "User exists" });
  const hash = await bcrypt.hash(password, 10);
  users.set(username, { username, hash });
  res.status(201).json({ message: "User created" });
});

router.post("/login", async (req, res) => {
  const { username, password } = req.body;
  const user = users.get(username);
  if (!user || !(await bcrypt.compare(password, user.hash)))
    return res.status(401).json({ error: "Invalid credentials" });
  const token = jwt.sign({ username }, process.env.JWT_SECRET || "change-me", { expiresIn: "1h" });
  res.json({ token });
});

module.exports = router;
'''


# ══════════════════════════════════════════════════════════════════
# NESTJS
# ══════════════════════════════════════════════════════════════════

def _nestjs_package_json(project_name: str, db: str) -> str:
    db_cfg = DATABASES.get(db, {})
    driver = db_cfg.get("driver_node", "")
    driver_dep = f',\n    "{driver}": "^9.0"' if driver else ""
    influx_dep = ',\n    "@influxdata/influxdb-client": "^1.33"' if db == "influxdb" else ""
    return f'''\
{{
  "name": "{project_name}-backend",
  "version": "0.1.0",
  "description": "IoT backend with NestJS",
  "author": "",
  "private": true,
  "license": "UNLICENSED",
  "scripts": {{
    "build": "nest build",
    "format": "prettier --write \\"src/**/*.ts\\" \\"test/**/*.ts\\"",
    "start": "nest start",
    "start:dev": "nest start --watch",
    "start:debug": "nest start --debug --watch",
    "start:prod": "node dist/main",
    "lint": "eslint \\"{{src,apps,libs,test}}/**/*.{{ts,js}}\\" --fix",
    "test": "jest",
    "test:watch": "jest --watch",
    "test:cov": "jest --coverage",
    "test:debug": "node --inspect-brk -r tsconfig-paths/register -r ts-node/register node_modules/.bin/jest --runInBand",
    "test:e2e": "jest --config ./test/jest-e2e.json"
  }},
  "dependencies": {{
    "@nestjs/common": "^10.0.0",
    "@nestjs/core": "^10.0.0",
    "@nestjs/platform-express": "^10.0.0",
    "@nestjs/config": "^3.0.0",
    "@nestjs/jwt": "^10.0.0",
    "@nestjs/passport": "^10.0.0",
    "passport": "^0.6.0",
    "passport-jwt": "^4.0.0",
    "passport-local": "^1.0.0",
    "bcrypt": "^5.1.0",
    "class-validator": "^0.14.0",
    "class-transformer": "^0.5.1",
    "rxjs": "^7.8.1",
    "mqtt": "^5.0.0",
    "reflect-metadata": "^0.1.13",
    "rimraf": "^5.0.0"{driver_dep}{influx_dep}
  }},
  "devDependencies": {{
    "@nestjs/cli": "^10.0.0",
    "@nestjs/schematics": "^10.0.0",
    "@nestjs/testing": "^10.0.0",
    "@types/express": "^4.17.17",
    "@types/jest": "^29.5.2",
    "@types/node": "^20.3.1",
    "@types/passport-jwt": "^3.0.9",
    "@types/passport-local": "^1.0.35",
    "@types/supertest": "^2.0.12",
    "@typescript-eslint/eslint-plugin": "^6.0.0",
    "@typescript-eslint/parser": "^6.0.0",
    "eslint": "^8.42.0",
    "eslint-config-prettier": "^9.0.0",
    "eslint-plugin-prettier": "^5.0.0",
    "jest": "^29.5.0",
    "prettier": "^3.0.0",
    "source-map-support": "^0.5.21",
    "supertest": "^6.3.3",
    "ts-jest": "^29.1.0",
    "ts-loader": "^9.4.3",
    "ts-node": "^10.9.1",
    "tsconfig-paths": "^4.2.1",
    "typescript": "^5.1.3"
  }},
  "jest": {{
    "moduleFileExtensions": [
      "js",
      "json",
      "ts"
    ],
    "rootDir": "src",
    "testRegex": ".*\\.spec\\.ts$",
    "transform": {{
      "^.+\\.(t|j)s$": "ts-jest"
    }},
    "collectCoverageFrom": [
      "**/*.(t|j)s"
    ],
    "coverageDirectory": "../coverage",
    "testEnvironment": "node"
  }}
}}
'''


def _nestjs_main_ts(project_name: str) -> str:
    return f'''\
import {{ NestFactory }} from '@nestjs/core';
import {{ ValidationPipe }} from '@nestjs/common';
import {{ AppModule }} from './app.module';

async function bootstrap() {{
  const app = await NestFactory.create(AppModule);

  app.useGlobalPipes(new ValidationPipe({{
    whitelist: true,
    forbidNonWhitelisted: true,
    transform: true,
  }}));

  app.enableCors({{
    origin: process.env.FRONTEND_URL || 'http://localhost:5173',
    credentials: true,
  }});

  await app.listen(process.env.PORT || 3000);
  console.log(`🚀 {project_name} backend running on: ${{await app.getUrl()}}`);
}}

bootstrap();
'''


def _nestjs_app_module_ts(db: str) -> str:
    imports = ["import { Module } from '@nestjs/common';"]
    module_imports = ["ConfigModule.forRoot({ isGlobal: true })"]

    if db == "mongodb":
        imports.append("import { MongooseModule } from '@nestjs/mongoose';")
        module_imports.append("MongooseModule.forRoot(process.env.MONGODB_URI || 'mongodb://localhost:27017/iotdb')")
    elif db in ("postgresql", "mysql"):
        imports.append("import { TypeOrmModule } from '@nestjs/typeorm';")
        db_type = "postgres" if db == "postgresql" else "mysql"
        module_imports.append(f"""\
TypeOrmModule.forRoot({{
  type: '{db_type}',
  host: process.env.DB_HOST || 'localhost',
  port: parseInt(process.env.DB_PORT) || {DATABASES[db]['port']},
  username: process.env.DB_USER || 'iotuser',
  password: process.env.DB_PASSWORD || 'iotpass',
  database: process.env.DB_NAME || 'iotdb',
  entities: [__dirname + '/**/*.entity{{.ts,.js}}'],
  synchronize: true, // Set to false in production
}})""")

    imports_str = "\n".join(imports)
    module_imports_str = ",\n    ".join(module_imports)

    return f'''\
{imports_str}
import {{ ConfigModule }} from '@nestjs/config';
import {{ DevicesModule }} from './devices/devices.module';
import {{ AuthModule }} from './auth/auth.module';
import {{ MqttModule }} from './mqtt/mqtt.module';

@Module({{
  imports: [
    {module_imports_str},
    DevicesModule,
    AuthModule,
    MqttModule,
  ],
}})
export class AppModule {{}}
'''


def _nestjs_devices_module_ts() -> str:
    return '''\
import { Module } from '@nestjs/common';
import { TypeOrmModule } from '@nestjs/typeorm';
import { MongooseModule } from '@nestjs/mongoose';
import { DevicesService } from './devices.service';
import { DevicesController } from './devices.controller';
import { Device } from './device.entity';
import { DeviceSchema } from './device.schema';

@Module({
  imports: [
    TypeOrmModule.forFeature([Device]),
    MongooseModule.forFeature([{ name: 'Device', schema: DeviceSchema }]),
  ],
  controllers: [DevicesController],
  providers: [DevicesService],
  exports: [DevicesService],
})
export class DevicesModule {}
'''


def _nestjs_devices_service_ts() -> str:
    return '''\
import { Injectable } from '@nestjs/common';
import { InjectRepository } from '@nestjs/typeorm';
import { InjectModel } from '@nestjs/mongoose';
import { Repository, Model } from 'typeorm';
import { Device } from './device.entity';
import { DeviceDocument } from './device.schema';

@Injectable()
export class DevicesService {
  constructor(
    @InjectRepository(Device)
    private readonly deviceRepository: Repository<Device>,
    @InjectModel('Device')
    private readonly deviceModel: Model<DeviceDocument>,
  ) {}

  async findAll(): Promise<Device[]> {
    // Try TypeORM first, fallback to Mongoose
    try {
      return await this.deviceRepository.find();
    } catch {
      return await this.deviceModel.find().exec();
    }
  }

  async findOne(id: string): Promise<Device> {
    try {
      return await this.deviceRepository.findOne({ where: { id } });
    } catch {
      return await this.deviceModel.findById(id).exec();
    }
  }

  async create(deviceData: Partial<Device>): Promise<Device> {
    try {
      const device = this.deviceRepository.create(deviceData);
      return await this.deviceRepository.save(device);
    } catch {
      const device = new this.deviceModel(deviceData);
      return await device.save();
    }
  }
}
'''


def _nestjs_devices_controller_ts() -> str:
    return '''\
import { Controller, Get, Post, Body, Param } from '@nestjs/common';
import { DevicesService } from './devices.service';
import { Device } from './device.entity';

@Controller('devices')
export class DevicesController {
  constructor(private readonly devicesService: DevicesService) {}

  @Get()
  async findAll(): Promise<Device[]> {
    return this.devicesService.findAll();
  }

  @Get(':id')
  async findOne(@Param('id') id: string): Promise<Device> {
    return this.devicesService.findOne(id);
  }

  @Post()
  async create(@Body() deviceData: Partial<Device>): Promise<Device> {
    return this.devicesService.create(deviceData);
  }
}
'''


def _nestjs_device_entity_ts() -> str:
    return '''\
import { Entity, Column, PrimaryGeneratedColumn, CreateDateColumn, UpdateDateColumn } from 'typeorm';

@Entity()
export class Device {
  @PrimaryGeneratedColumn('uuid')
  id: string;

  @Column()
  deviceId: string;

  @Column()
  name: string;

  @Column({ default: 'esp32' })
  board: string;

  @Column({ nullable: true })
  firmwareVersion: string;

  @Column({ default: false })
  isOnline: boolean;

  @Column({ type: 'timestamp', nullable: true })
  lastSeen: Date;

  @Column({ type: 'json', nullable: true })
  metadata: Record<string, any>;

  @CreateDateColumn()
  createdAt: Date;

  @UpdateDateColumn()
  updatedAt: Date;
}
'''


def _nestjs_device_schema_ts() -> str:
    return '''\
import { Prop, Schema, SchemaFactory } from '@nestjs/mongoose';
import { Document } from 'mongoose';

export type DeviceDocument = Device & Document;

@Schema({ timestamps: true })
export class Device {
  @Prop({ required: true, unique: true })
  deviceId: string;

  @Prop({ required: true })
  name: string;

  @Prop({ default: 'esp32' })
  board: string;

  @Prop()
  firmwareVersion: string;

  @Prop({ default: false })
  isOnline: boolean;

  @Prop()
  lastSeen: Date;

  @Prop({ type: Object })
  metadata: Record<string, any>;
}

export const DeviceSchema = SchemaFactory.createForClass(Device);
'''


def _nestjs_auth_module_ts() -> str:
    return '''\
import { Module } from '@nestjs/common';
import { JwtModule } from '@nestjs/jwt';
import { PassportModule } from '@nestjs/passport';
import { AuthService } from './auth.service';
import { AuthController } from './auth.controller';
import { JwtStrategy } from './jwt.strategy';
import { LocalStrategy } from './local.strategy';

@Module({
  imports: [
    PassportModule,
    JwtModule.register({
      secret: process.env.JWT_SECRET || 'change-me-in-production',
      signOptions: { expiresIn: '1h' },
    }),
  ],
  controllers: [AuthController],
  providers: [AuthService, JwtStrategy, LocalStrategy],
  exports: [AuthService],
})
export class AuthModule {}
'''


def _nestjs_auth_service_ts() -> str:
    return '''\
import { Injectable, UnauthorizedException } from '@nestjs/common';
import { JwtService } from '@nestjs/jwt';
import * as bcrypt from 'bcrypt';

@Injectable()
export class AuthService {
  constructor(private jwtService: JwtService) {}

  // In-memory user store - replace with database in production
  private users = new Map<string, { username: string; password: string }>();

  async validateUser(username: string, password: string): Promise<any> {
    const user = this.users.get(username);
    if (user && await bcrypt.compare(password, user.password)) {
      const { password, ...result } = user;
      return result;
    }
    return null;
  }

  async login(user: any) {
    const payload = { username: user.username, sub: user.username };
    return {
      access_token: this.jwtService.sign(payload),
      user,
    };
  }

  async register(username: string, password: string) {
    if (this.users.has(username)) {
      throw new UnauthorizedException('User already exists');
    }

    const hashedPassword = await bcrypt.hash(password, 10);
    this.users.set(username, { username, password: hashedPassword });

    return { message: 'User registered successfully' };
  }
}
'''


def _nestjs_auth_controller_ts() -> str:
    return '''\
import { Controller, Request, Post, UseGuards, Body } from '@nestjs/common';
import { AuthService } from './auth.service';
import { LocalAuthGuard } from './local-auth.guard';

@Controller('auth')
export class AuthController {
  constructor(private authService: AuthService) {}

  @Post('register')
  async register(@Body() body: { username: string; password: string }) {
    return this.authService.register(body.username, body.password);
  }

  @UseGuards(LocalAuthGuard)
  @Post('login')
  async login(@Request() req) {
    return this.authService.login(req.user);
  }
}
'''


def _nestjs_jwt_strategy_ts() -> str:
    return '''\
import { ExtractJwt, Strategy } from 'passport-jwt';
import { PassportStrategy } from '@nestjs/passport';
import { Injectable } from '@nestjs/common';

@Injectable()
export class JwtStrategy extends PassportStrategy(Strategy) {
  constructor() {
    super({
      jwtFromRequest: ExtractJwt.fromAuthHeaderAsBearerToken(),
      ignoreExpiration: false,
      secretOrKey: process.env.JWT_SECRET || 'change-me-in-production',
    });
  }

  async validate(payload: any) {
    return { userId: payload.sub, username: payload.username };
  }
}
'''


def _nestjs_local_strategy_ts() -> str:
    return '''\
import { Strategy } from 'passport-local';
import { PassportStrategy } from '@nestjs/passport';
import { Injectable, UnauthorizedException } from '@nestjs/common';
import { AuthService } from './auth.service';

@Injectable()
export class LocalStrategy extends PassportStrategy(Strategy) {
  constructor(private authService: AuthService) {
    super();
  }

  async validate(username: string, password: string): Promise<any> {
    const user = await this.authService.validateUser(username, password);
    if (!user) {
      throw new UnauthorizedException();
    }
    return user;
  }
}
'''


def _nestjs_local_auth_guard_ts() -> str:
    return '''\
import { Injectable } from '@nestjs/common';
import { AuthGuard } from '@nestjs/passport';

@Injectable()
export class LocalAuthGuard extends AuthGuard('local') {}
'''


def _nestjs_mqtt_module_ts() -> str:
    return '''\
import { Module } from '@nestjs/common';
import { MqttService } from './mqtt.service';

@Module({
  providers: [MqttService],
  exports: [MqttService],
})
export class MqttModule {}
'''


def _nestjs_mqtt_service_ts() -> str:
    return '''\
import { Injectable, OnModuleInit } from '@nestjs/common';
import * as mqtt from 'mqtt';

@Injectable()
export class MqttService implements OnModuleInit {
  private client: mqtt.MqttClient;

  onModuleInit() {
    this.client = mqtt.connect(process.env.MQTT_BROKER || 'mqtt://localhost:1883', {
      clientId: `nestjs-backend-${Math.random().toString(16).substr(2, 8)}`,
    });

    this.client.on('connect', () => {
      console.log('Connected to MQTT broker');
      this.client.subscribe('iotforge/+/data');
      this.client.subscribe('iotforge/+/status');
    });

    this.client.on('message', (topic, message) => {
      console.log(`MQTT Message: ${topic} - ${message.toString()}`);
      // Process incoming sensor data here
    });

    this.client.on('error', (error) => {
      console.error('MQTT connection error:', error);
    });
  }

  publish(topic: string, message: string) {
    this.client.publish(topic, message);
  }

  onModuleDestroy() {
    this.client.end();
  }
}
'''


def _nestjs_tsconfig_json() -> str:
    return '''\
{
  "compilerOptions": {
    "module": "commonjs",
    "declaration": true,
    "removeComments": true,
    "emitDecoratorMetadata": true,
    "experimentalDecorators": true,
    "allowSyntheticDefaultImports": true,
    "target": "ES2021",
    "sourceMap": true,
    "outDir": "./dist",
    "baseUrl": "./",
    "incremental": true,
    "skipLibCheck": true,
    "strictNullChecks": false,
    "noImplicitAny": false,
    "strictBindCallApply": false,
    "forceConsistentCasingInFileNames": false,
    "noFallthroughCasesInSwitch": false
  }
}
'''


def _nestjs_nest_cli_json() -> str:
    return '''\
{
  "$schema": "https://json.schematics.nestjs.com/nest-cli.schema.json",
  "collection": "@nestjs/schematics",
  "sourceRoot": "src"
}
'''


# ══════════════════════════════════════════════════════════════════
# DOCKER
# ══════════════════════════════════════════════════════════════════

def _dockerfile(backend: str) -> str:
    if backend in ("django", "fastapi"):
        cmd = 'CMD ["daphne", "-b", "0.0.0.0", "-p", "8000", "config.asgi:application"]' if backend == "django" \
              else 'CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]'
        return f"""\
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8000
{cmd}
"""
    elif backend == "nestjs":
        return """\
FROM node:20-slim
WORKDIR /app
COPY package*.json ./
RUN npm ci --omit=dev
COPY . .
RUN npm run build
EXPOSE 3000
CMD ["npm", "run", "start:prod"]
"""
    else:
        return """\
FROM node:20-slim
WORKDIR /app
COPY package*.json ./
RUN npm ci --omit=dev
COPY . .
EXPOSE 3001
CMD ["node", "src/index.js"]
"""


def _docker_compose(config: dict) -> str:
    backend = config["backend"]
    db      = config["db"]
    broker  = config["broker"]
    config["project_name"]

    DATABASES.get(db, {})
    BROKERS.get(broker, BROKERS["mosquitto"])
    be_port    = 8000 if backend in ("django", "fastapi") else (3000 if backend == "nestjs" else 3001)

    services = {}

    # Broker
    if broker == "mosquitto":
        services["mosquitto"] = """\
    image: eclipse-mosquitto:2
    ports: ["1883:1883", "9001:9001"]
    volumes:
      - ./mqtt/mosquitto.conf:/mosquitto/config/mosquitto.conf
      - mosquitto_data:/var/lib/mosquitto
    restart: unless-stopped"""
    elif broker == "hivemq":
        services["hivemq"] = """\
    image: hivemq/hivemq-ce:latest
    ports: ["1883:1883", "8080:8080"]
    restart: unless-stopped"""

    broker_svc = list(services.keys())[0] if services else None

    # DB
    volumes = ["  mosquitto_data:"]
    db_svc  = ""
    if db == "postgresql":
        services["postgres"] = """\
    image: postgres:15
    environment:
      POSTGRES_DB:       ${DB_NAME:-iotdb}
      POSTGRES_USER:     ${DB_USER:-iotuser}
      POSTGRES_PASSWORD: ${DB_PASSWORD:-iotpass}
    volumes: [postgres_data:/var/lib/postgresql/data]
    restart: unless-stopped"""
        volumes.append("  postgres_data:")
        db_svc = "postgres"
    elif db == "mysql":
        services["mysql"] = """\
    image: mysql:8
    environment:
      MYSQL_DATABASE:      ${DB_NAME:-iotdb}
      MYSQL_USER:          ${DB_USER:-iotuser}
      MYSQL_PASSWORD:      ${DB_PASSWORD:-iotpass}
      MYSQL_ROOT_PASSWORD: ${DB_ROOT_PASSWORD:-rootpass}
    volumes: [mysql_data:/var/lib/mysql]
    restart: unless-stopped"""
        volumes.append("  mysql_data:")
        db_svc = "mysql"
    elif db == "mongodb":
        services["mongodb"] = """\
    image: mongo:6
    environment:
      MONGO_INITDB_DATABASE: ${MONGODB_DB:-iotdb}
    volumes: [mongo_data:/data/db]
    restart: unless-stopped"""
        volumes.append("  mongo_data:")
        db_svc = "mongodb"

    # Backend
    depends = ([broker_svc] if broker_svc else []) + ([db_svc] if db_svc else [])
    migrate = ""
    if backend == "django":
        migrate = "python manage.py migrate && "
        cmd = f"sh -c \"{migrate}daphne -b 0.0.0.0 -p 8000 config.asgi:application\""
    elif backend == "fastapi":
        cmd = "uvicorn main:app --host 0.0.0.0 --port 8000"
    else:
        cmd = "node src/index.js"

    backend_svc = f"""\
    build: ./backend
    ports: ["{be_port}:{be_port}"]
    env_file: [.env]
    depends_on: [{", ".join(depends)}]
    command: {cmd}
    restart: unless-stopped"""

    services_str = ""
    for name, body in services.items():
        services_str += f"\n  {name}:\n{body}\n"
    services_str += f"\n  backend:\n{backend_svc}\n"

    volumes_str = "\n".join(volumes)

    return f"""\
version: "3.9"

services:{services_str}
volumes:
{volumes_str}
"""


# ══════════════════════════════════════════════════════════════════
# PUBLIC
# ══════════════════════════════════════════════════════════════════

def generate_backend(config: dict, root: Path):
    backend = config["backend"]
    db      = config["db"]
    project_name = config["project_name"]

    be = root / "backend"
    be.mkdir(parents=True, exist_ok=True)

    if backend == "django":
        _scaffold_django(be, project_name, db)
    elif backend == "fastapi":
        _scaffold_fastapi(be, project_name, db)
    elif backend == "node":
        _scaffold_node(be, project_name, db)
    elif backend == "nestjs":
        _scaffold_nestjs(be, project_name, db)

    (be / "Dockerfile").write_text(_dockerfile(backend), encoding='utf-8')
    (root / "docker-compose.yml").write_text(_docker_compose(config), encoding='utf-8')


def _scaffold_django(be: Path, project_name: str, db: str):
    cfg = be / "config"
    cfg.mkdir(exist_ok=True)
    (cfg / "__init__.py").write_text("", encoding='utf-8')
    (cfg / "settings.py").write_text(_django_settings(project_name, db), encoding='utf-8')
    (cfg / "urls.py").write_text(
        'from django.contrib import admin\nfrom django.urls import path, include\n'
        'from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView\n\n'
        'urlpatterns = [\n'
        '    path("admin/", admin.site.urls),\n'
        '    path("api/auth/token/",         TokenObtainPairView.as_view()),\n'
        '    path("api/auth/token/refresh/", TokenRefreshView.as_view()),\n'
        '    path("api/", include("devices.urls")),\n'
        ']\n',
        encoding='utf-8'
    )
    (cfg / "asgi.py").write_text(
        'import os\nfrom django.core.asgi import get_asgi_application\n'
        'from channels.routing import ProtocolTypeRouter, URLRouter\n'
        'from channels.auth import AuthMiddlewareStack\nfrom devices import routing\n\n'
        'os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")\n\n'
        'application = ProtocolTypeRouter({\n'
        '    "http": get_asgi_application(),\n'
        '    "websocket": AuthMiddlewareStack(URLRouter(routing.websocket_urlpatterns)),\n'
        '})\n',
        encoding='utf-8'
    )

    dev = be / "devices"
    dev.mkdir(exist_ok=True)
    (dev / "__init__.py").write_text("", encoding='utf-8')
    (dev / "models.py").write_text(_django_models(), encoding='utf-8')
    (dev / "views.py").write_text(_django_views(), encoding='utf-8')
    (dev / "serializers.py").write_text(_django_serializers(), encoding='utf-8')
    (dev / "admin.py").write_text(
        'from django.contrib import admin\nfrom .models import Device, SensorReading, Command\n'
        '[admin.site.register(m) for m in [Device, SensorReading, Command]]\n',
        encoding='utf-8'
    )
    (dev / "urls.py").write_text(
        'from django.urls import path, include\nfrom rest_framework.routers import DefaultRouter\n'
        'from .views import DeviceViewSet\nrouter = DefaultRouter()\n'
        'router.register("devices", DeviceViewSet)\n'
        'urlpatterns = [path("", include(router.urls))]\n',
        encoding='utf-8'
    )
    (dev / "consumers.py").write_text(
        'import json\nfrom channels.generic.websocket import AsyncWebsocketConsumer\n\n'
        'class DeviceConsumer(AsyncWebsocketConsumer):\n'
        '    async def connect(self):\n'
        '        self.device_id = self.scope["url_route"]["kwargs"]["device_id"]\n'
        '        await self.channel_layer.group_add(f"device_{self.device_id}", self.channel_name)\n'
        '        await self.accept()\n'
        '    async def disconnect(self, code):\n'
        '        await self.channel_layer.group_discard(f"device_{self.device_id}", self.channel_name)\n'
        '    async def device_update(self, event):\n'
        '        await self.send(text_data=json.dumps(event["data"]))\n',
        encoding='utf-8'
    )
    (dev / "routing.py").write_text(
        'from django.urls import re_path\nfrom . import consumers\n\n'
        'websocket_urlpatterns = [\n'
        '    re_path(r"ws/devices/(?P<device_id>[^/]+)/$", consumers.DeviceConsumer.as_asgi()),\n'
        ']\n',
        encoding='utf-8'
    )
    (be / "manage.py").write_text(
        '#!/usr/bin/env python\nimport os, sys\n'
        'os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")\n'
        'from django.core.management import execute_from_command_line\n'
        'execute_from_command_line(sys.argv)\n',
        encoding='utf-8'
    )
    (be / "mqtt_bridge.py").write_text(_django_mqtt_bridge(project_name), encoding='utf-8')
    (be / "requirements.txt").write_text(_django_requirements(db), encoding='utf-8')


def _scaffold_fastapi(be: Path, project_name: str, db: str):
    (be / "main.py").write_text(_fastapi_main(project_name, db), encoding='utf-8')
    (be / "models.py").write_text(_fastapi_models(db), encoding='utf-8')
    (be / "requirements.txt").write_text(_fastapi_requirements(db), encoding='utf-8')

    routers = be / "routers"
    routers.mkdir(exist_ok=True)
    (routers / "__init__.py").write_text("", encoding='utf-8')
    (routers / "devices.py").write_text(
        'from fastapi import APIRouter\nrouter = APIRouter()\n\n'
        '@router.get("/")\ndef list_devices():\n    return []\n',
        encoding='utf-8'
    )
    (routers / "auth.py").write_text(
        'from fastapi import APIRouter\nrouter = APIRouter()\n\n'
        '@router.post("/token")\ndef login(body: dict):\n    return {"access_token": "TODO", "token_type": "bearer"}\n',
        encoding='utf-8'
    )
    (be / "mqtt_bridge.py").write_text(
        '"""MQTT bridge for FastAPI."""\n'
        'import paho.mqtt.client as mqtt\nfrom decouple import config\n\n'
        'def start_mqtt_bridge():\n'
        '    client = mqtt.Client()\n'
        '    client.connect(config("MQTT_BROKER", "localhost"), config("MQTT_PORT", 1883, cast=int))\n'
        '    client.subscribe("+/data")\n'
        '    client.subscribe("+/status")\n'
        '    print("[MQTT Bridge] Started")\n'
        '    client.loop_forever()\n',
        encoding='utf-8'
    )


def _scaffold_node(be: Path, project_name: str, db: str):
    (be / "package.json").write_text(_node_package_json(project_name, db), encoding='utf-8')

    src = be / "src"
    src.mkdir(exist_ok=True)
    (src / "index.js").write_text(_node_index(project_name, db), encoding='utf-8')

    routes = src / "routes"
    routes.mkdir(exist_ok=True)
    (routes / "devices.js").write_text(_node_device_routes(), encoding='utf-8')
    (routes / "auth.js").write_text(_node_auth_routes(), encoding='utf-8')

    middleware = src / "middleware"
    middleware.mkdir(exist_ok=True)
    (middleware / "auth.js").write_text(_node_auth_middleware(), encoding='utf-8')

    mqtt_dir = src / "mqtt"
    mqtt_dir.mkdir(exist_ok=True)
    (mqtt_dir / "bridge.js").write_text(_node_mqtt_bridge(project_name), encoding='utf-8')

    (be / ".env.example").write_text(
        'PORT=3001\nJWT_SECRET=change-me\n'
        'MQTT_BROKER=localhost\nMQTT_PORT=1883\nMQTT_USER=\nMQTT_PASS=\n',
        encoding='utf-8'
    )


def _scaffold_nestjs(be: Path, project_name: str, db: str):
    (be / "package.json").write_text(_nestjs_package_json(project_name, db), encoding='utf-8')
    (be / "tsconfig.json").write_text(_nestjs_tsconfig_json(), encoding='utf-8')
    (be / "nest-cli.json").write_text(_nestjs_nest_cli_json(), encoding='utf-8')

    src = be / "src"
    src.mkdir(exist_ok=True)
    (src / "main.ts").write_text(_nestjs_main_ts(project_name), encoding='utf-8')
    (src / "app.module.ts").write_text(_nestjs_app_module_ts(db), encoding='utf-8')

    # Devices module
    devices = src / "devices"
    devices.mkdir(exist_ok=True)
    (devices / "devices.module.ts").write_text(_nestjs_devices_module_ts(), encoding='utf-8')
    (devices / "devices.service.ts").write_text(_nestjs_devices_service_ts(), encoding='utf-8')
    (devices / "devices.controller.ts").write_text(_nestjs_devices_controller_ts(), encoding='utf-8')
    (devices / "device.entity.ts").write_text(_nestjs_device_entity_ts(), encoding='utf-8')
    (devices / "device.schema.ts").write_text(_nestjs_device_schema_ts(), encoding='utf-8')

    # Auth module
    auth = src / "auth"
    auth.mkdir(exist_ok=True)
    (auth / "auth.module.ts").write_text(_nestjs_auth_module_ts(), encoding='utf-8')
    (auth / "auth.service.ts").write_text(_nestjs_auth_service_ts(), encoding='utf-8')
    (auth / "auth.controller.ts").write_text(_nestjs_auth_controller_ts(), encoding='utf-8')
    (auth / "jwt.strategy.ts").write_text(_nestjs_jwt_strategy_ts(), encoding='utf-8')
    (auth / "local.strategy.ts").write_text(_nestjs_local_strategy_ts(), encoding='utf-8')
    (auth / "local-auth.guard.ts").write_text(_nestjs_local_auth_guard_ts(), encoding='utf-8')

    # MQTT module
    mqtt_dir = src / "mqtt"
    mqtt_dir.mkdir(exist_ok=True)
    (mqtt_dir / "mqtt.module.ts").write_text(_nestjs_mqtt_module_ts(), encoding='utf-8')
    (mqtt_dir / "mqtt.service.ts").write_text(_nestjs_mqtt_service_ts(), encoding='utf-8')

    (be / ".env.example").write_text(
        'PORT=3000\nJWT_SECRET=change-me-in-production\n'
        'FRONTEND_URL=http://localhost:5173\n'
        'MQTT_BROKER=localhost\nMQTT_PORT=1883\nMQTT_USER=\nMQTT_PASS=\n'
        'DB_HOST=localhost\nDB_PORT=5432\nDB_NAME=iotdb\nDB_USER=iotuser\nDB_PASSWORD=iotpass\n'
        'MONGODB_URI=mongodb://localhost:27017/iotdb\n',
        encoding='utf-8'
    )
