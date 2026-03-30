"""TLS/HTTPS security scaffold."""

from pathlib import Path


CERT_SCRIPT = """\
#!/usr/bin/env bash
# Generate self-signed TLS certs for Mosquitto + Nginx
# Usage: bash generate_certs.sh [domain]

DOMAIN=${1:-localhost}
DAYS=3650
DIR="$(dirname "$0")/certs"
mkdir -p "$DIR"

echo "Generating CA key and cert..."
openssl genrsa -out "$DIR/ca.key" 4096
openssl req -new -x509 -days $DAYS -key "$DIR/ca.key" -out "$DIR/ca.crt" \\
  -subj "/C=GH/ST=Greater Accra/L=Accra/O=iotforge/CN=iotforge-CA"

echo "Generating server key and CSR..."
openssl genrsa -out "$DIR/server.key" 2048
openssl req -new -key "$DIR/server.key" -out "$DIR/server.csr" \\
  -subj "/C=GH/ST=Greater Accra/L=Accra/O=iotforge/CN=$DOMAIN"

echo "Signing server cert with CA..."
openssl x509 -req -days $DAYS -in "$DIR/server.csr" \\
  -CA "$DIR/ca.crt" -CAkey "$DIR/ca.key" -CAcreateserial \\
  -out "$DIR/server.crt"

echo "Generating client cert for devices..."
openssl genrsa -out "$DIR/client.key" 2048
openssl req -new -key "$DIR/client.key" -out "$DIR/client.csr" \\
  -subj "/C=GH/O=iotforge/CN=iot-device"
openssl x509 -req -days $DAYS -in "$DIR/client.csr" \\
  -CA "$DIR/ca.crt" -CAkey "$DIR/ca.key" -CAcreateserial \\
  -out "$DIR/client.crt"

echo ""
echo "Certs written to $DIR/"
echo "  ca.crt      → Upload to ESP32 firmware (SPIFFS or hardcoded)"
echo "  server.crt  → Mosquitto + Nginx"
echo "  client.crt  → Per-device client cert"
echo ""
echo "Next: run 'docker compose up -d' — broker and backend will use TLS automatically."
"""

MOSQUITTO_TLS_CONF = """\
# Mosquitto TLS configuration
# Plain (for local dev)
listener 1883
allow_anonymous true

# TLS (for production)
listener 8883
cafile   /mosquitto/certs/ca.crt
certfile /mosquitto/certs/server.crt
keyfile  /mosquitto/certs/server.key
require_certificate false   # Set true for mutual TLS (client certs)
tls_version tlsv1.2

# WebSocket TLS (for browser MQTT)
listener 8084
protocol websockets
cafile   /mosquitto/certs/ca.crt
certfile /mosquitto/certs/server.crt
keyfile  /mosquitto/certs/server.key

persistence true
persistence_location /var/lib/mosquitto/
log_dest stdout
"""

NGINX_CONF = """\
# Nginx HTTPS reverse proxy
server {
    listen 80;
    server_name _;
    return 301 https://$host$request_uri;
}

server {
    listen 443 ssl http2;
    server_name _;

    ssl_certificate     /etc/nginx/certs/server.crt;
    ssl_certificate_key /etc/nginx/certs/server.key;
    ssl_protocols       TLSv1.2 TLSv1.3;
    ssl_ciphers         HIGH:!aNULL:!MD5;

    # Backend API
    location /api {
        proxy_pass         http://backend:8000;
        proxy_set_header   Host $host;
        proxy_set_header   X-Real-IP $remote_addr;
        proxy_set_header   X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header   X-Forwarded-Proto https;
    }

    # WebSocket
    location /ws {
        proxy_pass         http://backend:8000;
        proxy_http_version 1.1;
        proxy_set_header   Upgrade $http_upgrade;
        proxy_set_header   Connection "upgrade";
        proxy_set_header   Host $host;
    }

    # React frontend (static)
    location / {
        root   /usr/share/nginx/html;
        index  index.html;
        try_files $uri /index.html;
    }
}
"""

ESP32_TLS_CONFIG_PATCH = """\
// ── TLS ───────────────────────────────────────────────────────────
#define MQTT_TLS_ENABLED true
#define MQTT_TLS_PORT    8883

// Paste your CA cert here (from tls/certs/ca.crt)
const char* CA_CERT = R"EOF(
-----BEGIN CERTIFICATE-----
// PASTE ca.crt CONTENTS HERE
-----END CERTIFICATE-----
)EOF";
"""

ESP32_TLS_MQTT_PATCH = """\
// ── Secure MQTT client (replace WiFiClient with WiFiClientSecure) ──
// Add this to mqtt_handler.cpp when TLS is enabled:

#include <WiFiClientSecure.h>
extern const char* CA_CERT;  // defined in config.h

WiFiClientSecure secureClient;

void setupMQTT(PubSubClient& client) {
  secureClient.setCACert(CA_CERT);
  // For mutual TLS (client certs):
  // secureClient.setCertificate(CLIENT_CERT);
  // secureClient.setPrivateKey(CLIENT_KEY);
  client.setServer(MQTT_BROKER, MQTT_TLS_PORT);
  client.setCallback(mqttCallback);
}
"""

TLS_README = """\
# TLS Setup Guide

## 1. Generate certificates

```bash
bash tls/generate_certs.sh your-domain.com
# or for local dev:
bash tls/generate_certs.sh localhost
```

## 2. Start services with TLS

```bash
docker compose up -d
```

The broker now listens on:
- Port `1883` — plain MQTT (dev only)
- Port `8883` — TLS MQTT
- Port `8084` — WebSocket TLS (browser)

The backend is served via HTTPS on port `443`.

## 3. Update firmware

1. Copy `tls/certs/ca.crt` contents into `firmware/include/config.h` (the `CA_CERT` block)
2. Change `MQTT_PORT` to `8883` in `config.h`
3. Reflash the device

## 4. Update frontend

```env
# frontend/.env.local
VITE_MQTT_WS_URL=wss://your-domain.com:8084
VITE_API_URL=https://your-domain.com
```

## Production TLS (Let's Encrypt)

```bash
certbot certonly --standalone -d your-domain.com
# Then copy certs to tls/certs/ and restart services
```
"""


def generate_tls(project_dir: Path):
    tls_dir = project_dir / "tls"
    tls_dir.mkdir(exist_ok=True)
    certs_dir = tls_dir / "certs"
    certs_dir.mkdir(exist_ok=True)
    (certs_dir / ".gitkeep").write_text("# Cert files go here — never commit real certs!\n")

    (tls_dir / "generate_certs.sh").write_text(CERT_SCRIPT)
    (tls_dir / "mosquitto-tls.conf").write_text(MOSQUITTO_TLS_CONF)
    (tls_dir / "nginx.conf").write_text(NGINX_CONF)
    (tls_dir / "README.md").write_text(TLS_README)

    # Patch firmware config.h
    cfg_h = project_dir / "firmware" / "include" / "config.h"
    if cfg_h.exists() and "TLS" not in cfg_h.read_text():
        cfg_h.write_text(cfg_h.read_text() + "\n" + ESP32_TLS_CONFIG_PATCH)

    # Write TLS mqtt patch as reference
    fw_src = project_dir / "firmware" / "src"
    if fw_src.exists():
        (fw_src / "mqtt_handler_tls.cpp.example").write_text(ESP32_TLS_MQTT_PATCH)

    # Patch docker-compose to mount certs + add nginx
    dc = project_dir / "docker-compose.yml"
    if dc.exists():
        text = dc.read_text()
        if "nginx" not in text:
            nginx_svc = """\

  nginx:
    image: nginx:alpine
    ports: ["80:80", "443:443"]
    volumes:
      - ./tls/nginx.conf:/etc/nginx/conf.d/default.conf
      - ./tls/certs:/etc/nginx/certs
      - ./frontend/dist:/usr/share/nginx/html
    depends_on: [backend]
    restart: unless-stopped
"""
            dc.write_text(text.rstrip() + nginx_svc)

    # Patch .gitignore to never commit certs
    gi = project_dir / ".gitignore"
    if gi.exists() and "tls/certs" not in gi.read_text():
        gi.write_text(gi.read_text() + "\ntls/certs/*.key\ntls/certs/*.crt\ntls/certs/*.csr\ntls/certs/*.srl\n")
