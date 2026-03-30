"""Main project generator — orchestrates all sub-generators."""

from pathlib import Path
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.console import Console

from iotforge.generators.firmware  import generate_firmware
from iotforge.generators.backend   import generate_backend
from iotforge.generators.frontend  import generate_frontend
from iotforge.constants import BROKERS, DATABASES


def generate_project(config: dict, console: Console):
    project_name = config["project_name"]
    output = Path(config.get("output", ".")) / project_name

    if output.exists():
        raise FileExistsError(f"Directory '{output}' already exists.")
    output.mkdir(parents=True)

    # Enrich config with broker/db metadata
    broker_key = config.get("broker", "mosquitto")
    db_key     = config.get("db", "sqlite")
    config["broker_cfg"] = BROKERS.get(broker_key, BROKERS["mosquitto"])
    config["db_cfg"]     = DATABASES.get(db_key, {})

    steps = [
        ("🔧 Generating firmware...",     lambda: generate_firmware(config, output)),
        ("⚙️  Generating backend...",      lambda: generate_backend(config, output)),
        ("⚛️  Generating frontend...",     lambda: generate_frontend(config, output)),
        ("📡 Writing MQTT config...",      lambda: _generate_mqtt(config, output)),
        ("🔑 Writing env files...",        lambda: _generate_env(config, output)),
        ("📝 Writing README...",           lambda: _generate_readme(config, output)),
        ("🐳 Writing Docker configs...",   lambda: _write_extras(config, output)),
    ]

    if console:
        with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"),
                      console=console, transient=True) as progress:
            for desc, fn in steps:
                task = progress.add_task(desc, total=None)
                fn()
                progress.update(task, completed=True)
    else:
        for _, fn in steps:
            fn()


def _generate_mqtt(config: dict, root: Path):
    broker     = config.get("broker", "mosquitto")
    config.get("broker_cfg", {})
    project    = config["project_name"]
    mqtt_dir   = root / "mqtt"
    mqtt_dir.mkdir(exist_ok=True)

    # Mosquitto config
    if broker == "mosquitto":
        (mqtt_dir / "mosquitto.conf").write_text("""\
listener 1883
allow_anonymous true

# Uncomment for auth:
# password_file /mosquitto/config/passwd
# allow_anonymous false

# Uncomment for TLS:
# listener 8883
# cafile   /mosquitto/certs/ca.crt
# certfile /mosquitto/certs/server.crt
# keyfile  /mosquitto/certs/server.key

persistence true
persistence_location /var/lib/mosquitto/
log_dest stdout
log_type all
""", encoding='utf-8')
    elif broker == "hivemq":
        (mqtt_dir / "hivemq-config.xml").write_text("""\
<?xml version="1.0"?>
<hivemq>
  <listeners>
    <tcp-listener>
      <port>1883</port>
      <bind-address>0.0.0.0</bind-address>
    </tcp-listener>
    <websocket-listener>
      <port>8000</port>
      <bind-address>0.0.0.0</bind-address>
    </websocket-listener>
  </listeners>
</hivemq>
""", encoding='utf-8')

    # Topic schema docs
    (mqtt_dir / "topics.md").write_text(f"""\
# MQTT Topic Schema — {project}

| Topic | Direction | QoS | Description |
|-------|-----------|-----|-------------|
| `{project}/data`   | Device → Backend | 0 | Sensor readings (JSON) |
| `{project}/cmd`    | Backend → Device | 1 | Commands: ping, restart, calibrate, sleep |
| `{project}/status` | Device → Backend | 1 | Heartbeat / online/offline |
| `{project}/ota`    | Backend → Device | 1 | OTA firmware trigger |

## Payload Examples

### `{project}/data`
```json
{{
  "device_id":   "{project}-01",
  "fw_ver":      "0.1.0",
  "uptime_ms":   12345,
  "temperature": 24.5,
  "humidity":    61.2
}}
```

### `{project}/cmd`
```json
{{ "cmd": "ping" }}
{{ "cmd": "restart" }}
{{ "cmd": "calibrate", "sensor": "dht22" }}
```

### `{project}/status`
```json
{{ "device_id": "{project}-01", "status": "online", "uptime_ms": 12345 }}
```
""", encoding='utf-8')


def _generate_env(config: dict, root: Path):
    project  = config["project_name"]
    backend  = config.get("backend", "django")
    db       = config.get("db", "sqlite")
    db_cfg   = config.get("db_cfg", {})

    lines = [
        "# ── MQTT ─────────────────────────────────────────────",
        "MQTT_BROKER=localhost",
        "MQTT_PORT=1883",
        "MQTT_USER=",
        "MQTT_PASS=",
        "",
        "# ── Device ───────────────────────────────────────────",
        f"DEVICE_ID={project}-01",
        "",
        "# ── Backend ──────────────────────────────────────────",
    ]

    if backend == "django":
        lines += ["SECRET_KEY=change-me-use-a-long-random-string", "DEBUG=True", "ALLOWED_HOSTS=localhost,127.0.0.1"]
    elif backend == "fastapi":
        lines += ["JWT_SECRET=change-me-use-a-long-random-string"]
    elif backend == "node":
        lines += ["JWT_SECRET=change-me-use-a-long-random-string", "PORT=3001"]

    if db not in ("sqlite", "custom"):
        lines += [
            "",
            f"# ── Database ({db_cfg.get('name', db)}) ────────────────────────────────",
        ]
        if db == "mongodb":
            lines += [f"MONGODB_URL=mongodb://localhost:{db_cfg.get('port', 27017)}", f"MONGODB_DB={project}db"]
        else:
            lines += [
                f"DB_NAME={project}db",
                "DB_USER=iotuser",
                "DB_PASSWORD=iotpass",
                "DB_HOST=localhost",
                f"DB_PORT={db_cfg.get('port', 5432)}",
            ]

    (root / ".env.example").write_text("\n".join(lines) + "\n", encoding='utf-8')


def _generate_readme(config: dict, root: Path):
    project  = config["project_name"]
    board    = config.get("board", "esp32")
    frontend = config.get("frontend", "none")
    backend  = config.get("backend", "django")
    db       = config.get("db", "sqlite")
    broker   = config.get("broker", "mosquitto")

    from iotforge.constants import BOARDS, BACKENDS, DATABASES, BROKERS
    board_name   = BOARDS.get(board, {}).get("name", board)
    backend_name = BACKENDS.get(backend, {}).get("name", backend)
    db_name      = DATABASES.get(db, {}).get("name", db)
    broker_name  = BROKERS.get(broker, {}).get("name", broker)

    fe_section = ""
    if frontend == "react":
        fe_section = """\
### 3. Start the frontend

```bash
cd frontend
npm install
npm run dev
# → http://localhost:5173
```
"""

    be_cmd = {
        "django":  "python manage.py migrate && daphne config.asgi:application",
        "fastapi": "uvicorn main:app --reload",
        "node":    "npm install && npm run dev",
    }.get(backend, "")

    (root / "README.md").write_text(f"""\
# {project}

> Scaffolded with [iotforge](https://github.com/iotforge/iotforge) 🔧

## Stack

| Layer | Technology |
|-------|-----------|
| Firmware | {board_name} |
| Frontend | {"React + Vite + Tailwind" if frontend == "react" else "None"} |
| Backend  | {backend_name} |
| Database | {db_name} |
| Broker   | {broker_name} |

## Project Structure

```
{project}/
├── firmware/            # {board} firmware (PlatformIO / Python)
├── {"frontend/            # React dashboard" if frontend == "react" else ""}
├── backend/             # {backend} API + MQTT bridge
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
{be_cmd}
```

{fe_section}
### {"4" if frontend == "react" else "3"}. Flash firmware

1. Open `firmware/` in [PlatformIO](https://platformio.org/)
2. Edit `firmware/include/config.h` — set your WiFi SSID/password and MQTT broker IP
3. `pio run --target upload`

### {"5" if frontend == "react" else "4"}. Watch data flow

```bash
# Monitor MQTT messages
mosquitto_sub -h localhost -t "{project}/#" -v

# Check the API
curl http://localhost:{"8000" if backend in ("django","fastapi") else "3001"}/api/devices/
```

## MQTT Topics

See [`mqtt/topics.md`](mqtt/topics.md) for full schema.

## Simulate (no hardware needed)

```bash
iotforge simulate {project} --count 3 --sensors dht22,bmp280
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
""", encoding='utf-8')


def _write_extras(config: dict, root: Path):
    # .gitignore
    (root / ".gitignore").write_text("""\
# Python
__pycache__/
*.py[cod]
*.egg-info/
dist/
build/
.venv/
venv/

# Node
node_modules/
dist/
.next/

# Env
.env
.env.*
!.env.example

# Django
*.sqlite3
staticfiles/
media/

# PlatformIO
firmware/.pio/
firmware/.pioenvs/

# DB
*.sqlite3

# Docker
.docker/

# Editor
.vscode/
.idea/
*.swp

# OS
.DS_Store
Thumbs.db
""", encoding='utf-8')

    # Makefile for convenience
    backend = config.get("backend", "django")
    be_start = {
        "django":  "cd backend && python manage.py migrate && daphne config.asgi:application",
        "fastapi": "cd backend && uvicorn main:app --reload",
        "node":    "cd backend && npm install && npm run dev",
    }.get(backend, "")

    (root / "Makefile").write_text(f"""\
.PHONY: up down backend frontend firmware simulate doctor

up:
\tdocker compose up -d

down:
\tdocker compose down

backend:
\t{be_start}

frontend:
\tcd frontend && npm install && npm run dev

firmware:
\tcd firmware && pio run --target upload

simulate:
\tiotforge simulate {config['project_name']} --count 2

doctor:
\tiotforge doctor
""", encoding='utf-8')
