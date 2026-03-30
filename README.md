# iotforge

> The flexible IoT project scaffolder for firmware, APIs, dashboards, MQTT, and deployment.

`iotforge` generates an end-to-end IoT starter project: firmware for your device, a backend API, a frontend dashboard, MQTT wiring, deployment files, and a growing library of add-on feature scaffolds. It is designed to help you move from "blank repo" to "working IoT stack" quickly, then layer in product features as your project grows.

## What iotforge Does

With one CLI, `iotforge` can:

- scaffold a complete IoT project with firmware, backend, frontend, MQTT config, Docker files, and docs
- support multiple hardware, backend, frontend, database, broker, and deploy combinations
- patch existing generated projects with new features using `iotforge add ...`
- simulate device telemetry over MQTT so you can test without hardware
- generate deployment configs for common hosting targets
- track generated projects locally with `iotforge list` and `iotforge info`
- remove supported feature scaffolds with `iotforge remove <feature>`
- verify local tooling with `iotforge doctor`

## Highlights

- Multi-stack project generation
- PlatformIO and Raspberry Pi firmware scaffolds
- Django, FastAPI, Node, and NestJS backend templates
- React and Vue frontend generation
- MQTT-first project structure
- Docker and local development helpers
- Large add-on catalog for ops, analytics, security, docs, and product workflows
- Catalog-driven feature patching for React routes and navigation
- Local project registry and lightweight upgrade flow

## Installation

`iotforge` requires Python 3.10+.

```bash
pip install iotforge
```

Optional extras:

```bash
pip install iotforge[simulate]
pip install iotforge[tui]
pip install iotforge[dev]
```

Package metadata in `pyproject.toml` currently includes:

- base: `click`, `rich`
- `simulate`: `paho-mqtt`
- `tui`: `textual`
- `dev`: `pytest`, `ruff`, `paho-mqtt`

## Quick Start

Create a project interactively:

```bash
iotforge new smart-home
```

Or specify the full stack up front:

```bash
iotforge new smart-home \
  --board esp32 \
  --frontend react \
  --backend django \
  --db postgresql \
  --broker mosquitto
```

Typical next steps:

```bash
cd smart-home
cp .env.example .env
docker compose up -d
cd backend && pip install -r requirements.txt
```

Then start the generated app based on your stack:

- Django: `python manage.py migrate` then `daphne config.asgi:application`
- FastAPI: `uvicorn main:app --reload`
- Node: `npm install && npm run dev`
- React frontend: `cd frontend && npm install && npm run dev`

You can also test with fake telemetry:

```bash
iotforge simulate smart-home --count 3 --sensors dht22,bmp280
```

## Supported Stacks

### Boards

- `esp32`
- `esp32-s3`
- `esp32-c3`
- `esp8266`
- `arduino-uno`
- `arduino-mega`
- `stm32`
- `raspberry-pi`
- `rpi-pico`
- `generic`

### Frontends

- `react`
- `vue`
- `none`

### Backends

- `django`
- `fastapi`
- `node`
- `nestjs`

### Databases

- `postgresql`
- `mysql`
- `sqlite`
- `mongodb`
- `influxdb`
- `custom`

### MQTT Brokers

- `mosquitto`
- `hivemq`
- `custom`

### Deploy Targets

- `railway`
- `flyio`
- `aws`
- `vps`

## Generated Project Structure

A new project is orchestrated by `iotforge/generators/project.py` and typically looks like this:

```text
my-project/
|-- firmware/              # Device-side code
|-- backend/               # API / MQTT bridge / auth / models
|-- frontend/              # Web dashboard
|-- mqtt/                  # Topic docs and broker config
|-- deploy/                # Deployment templates
|-- docker-compose.yml
|-- .env.example
|-- Makefile
`-- README.md
```

Depending on the options you choose, the generated contents change by stack:

- firmware is PlatformIO-based C++ for most MCU boards, or Python for Raspberry Pi
- backend is Django, FastAPI, Express/Node, or NestJS
- frontend is React, Vue, or omitted
- docker and deploy files are tailored to backend, database, and broker selections

## Architecture Overview

### Firmware Layer

Firmware generation lives in `iotforge/generators/firmware.py`.

Generated firmware typically includes:

- board-specific `platformio.ini` or Pi `main.py`
- `include/config.h` for device and MQTT configuration
- MQTT handler code
- sensor stubs and publish logic
- topic names and publish intervals
- board and sensor library wiring

The sensor catalog includes:

- `dht22`
- `dht11`
- `bmp280`
- `hcsr04`
- `pir`
- `mq2`
- `mq135`
- `zmpt101b`
- `acs712`
- `analog`

### Backend Layer

Backend generation lives in `iotforge/generators/backend.py`.

Current backend scaffolds include:

- Django:
  - Django REST Framework
  - SimpleJWT hooks
  - Channels and Daphne
  - MQTT bridge
  - `devices` app with device, reading, and command models
  - token endpoints and websocket wiring
- FastAPI:
  - `main.py`
  - auth and device routers
  - MQTT bridge
  - SQLAlchemy or Mongo-oriented structure
- Node:
  - Express app
  - auth and device routes
  - auth middleware
  - MQTT bridge
- NestJS:
  - base app module
  - devices module
  - auth module
  - MQTT module

### Frontend Layer

Frontend generation lives in `iotforge/generators/frontend.py`.

Current frontend scaffolds include:

- React:
  - Vite
  - Tailwind CSS
  - auth provider
  - API helper
  - MQTT hook
  - dashboard, device detail, login, and anomalies pages
- Vue:
  - Vite
  - Vue Router
  - Pinia
  - dashboard, device detail, and login views

### MQTT Layer

The generated project includes MQTT topic docs and broker-related configuration under `mqtt/`. MQTT is treated as a first-class part of the stack, not an afterthought, and is used by the firmware, simulator, and backend bridge patterns.

### Deployment Layer

`iotforge` can generate deploy files for:

- Railway
- Fly.io
- AWS IoT / backend deployment support
- VPS / Nginx / systemd

Deployment templates are generated by `iotforge.commands.cmd_deploy`.

## CLI Overview

The CLI entrypoint is `iotforge.cli:main`.

Core command groups:

- `iotforge new`
- `iotforge add ...`
- `iotforge remove <feature>`
- `iotforge simulate`
- `iotforge deploy`
- `iotforge doctor`
- `iotforge list`
- `iotforge info`
- `iotforge upgrade`
- `iotforge tui`
- `iotforge boards`
- `iotforge stacks`
- `iotforge sensors`

### Create a New Project

```bash
iotforge new <project-name> [--board] [--frontend] [--backend] [--db] [--broker] [--output] [--yes]
```

Examples:

```bash
iotforge new smart-home --board esp32 --frontend react --backend django --db postgresql
iotforge new sensor-net --board stm32 --backend fastapi --db mongodb
iotforge new hub --frontend react --backend node --db sqlite --broker hivemq
```

### Add Features to an Existing Project

`iotforge add` patches supported generated projects with extra files, backend apps, React pages, routes, nav items, docs, or deployment assets depending on the feature.

#### Core Add-ons

- `iotforge add sensor <sensor>`
- `iotforge add auth`
- `iotforge add ota`
- `iotforge add alerts`
- `iotforge add tls`
- `iotforge add ci`
- `iotforge add grafana`
- `iotforge add display`

#### Product and Platform Add-ons

- `iotforge add anomaly`
- `iotforge add fleet`
- `iotforge add shadow`
- `iotforge add export`
- `iotforge add rbac`
- `iotforge add rules`
- `iotforge add scheduler`
- `iotforge add notifications`
- `iotforge add maps`
- `iotforge add webhooks`
- `iotforge add audit`
- `iotforge add maintenance`
- `iotforge add multi-tenant`
- `iotforge add device-auth`
- `iotforge add energy`
- `iotforge add backups`
- `iotforge add observability`
- `iotforge add camera`
- `iotforge add billing`
- `iotforge add sso`
- `iotforge add forecasting`
- `iotforge add provisioning`
- `iotforge add secrets`
- `iotforge add classifier`
- `iotforge add rootcause`
- `iotforge add digitaltwin`
- `iotforge add timeseries`
- `iotforge add notebooks`
- `iotforge add hardening`

#### Tooling and Delivery Add-ons

- `iotforge add e2e`
- `iotforge add lora`
- `iotforge add docs`
- `iotforge add mobile`
- `iotforge add storybook`
- `iotforge add k8s`
- `iotforge add seed`
- `iotforge add marketplace`

### Remove a Feature Scaffold

```bash
iotforge remove <feature> --project-dir .
```

Removal support is implemented through `iotforge/features/advanced_extras.py` and the shared catalog in `iotforge/features/feature_catalog.py`. Removal can clean up generated React routes/nav items and supported scaffold paths.

### Simulate Device Telemetry

```bash
iotforge simulate my-project --broker localhost --port 1883 --count 5 --interval 2 --sensors dht22,bmp280
```

This publishes fake data to MQTT so you can exercise dashboards and backend pipelines before real hardware is connected.

### Generate Deployment Configs

```bash
iotforge deploy --target railway
iotforge deploy --target flyio
iotforge deploy --target aws
iotforge deploy --target vps
```

### Doctor and Environment Checks

```bash
iotforge doctor
iotforge doctor --fix
```

`doctor` checks for:

- Python 3.10+
- pip
- git
- Node.js
- npm
- Docker
- Docker Compose
- PlatformIO
- mosquitto CLI tools
- GitHub CLI

With `--fix`, `iotforge` writes a suggested PowerShell helper script named `iotforge-doctor-fix.ps1`.

### Project Registry and Metadata

```bash
iotforge list
iotforge info --project-dir .
iotforge upgrade --project-dir .
```

`iotforge` keeps a local project registry at:

```text
~/.iotforge/projects.json
```

This registry stores project path, stack choices, version, and tracked features. Feature registration and detection live in `iotforge/features/project_mgmt.py`.

### Interactive TUI

```bash
iotforge tui
```

If `textual` is installed, `iotforge` can launch a terminal UI that lets you choose your stack visually and preview the generated project tree before creation.

### Discovery Commands

```bash
iotforge boards
iotforge stacks
iotforge sensors
```

## Feature System

The feature system has two main layers:

- legacy focused generators such as `alerts.py`, `ota.py`, `grafana.py`, `display.py`, and `tls.py`
- larger advanced scaffold generation in `iotforge/features/advanced.py`

Newer cross-feature behavior is organized with:

- `iotforge/features/feature_catalog.py`
- `iotforge/features/advanced_extras.py`
- `iotforge/features/_patch.py`

The catalog describes shared metadata for removable and patchable features, including:

- React page names
- route paths
- navigation labels and icons
- backend app names
- backend URL include patterns
- additional generated paths

This is what allows `iotforge` to:

- patch older generated React apps more consistently
- add routes and nav items from a single feature description
- unregister and remove supported feature scaffolds

## Feature Catalog Snapshot

The current catalog-driven advanced feature surface includes:

- `anomaly`
- `fleet`
- `shadow`
- `export`
- `rbac`
- `rules`
- `scheduler`
- `notifications`
- `maps`
- `webhooks`
- `audit`
- `maintenance`
- `multi-tenant`
- `device-auth`
- `energy`
- `backups`
- `observability`
- `camera`
- `billing`
- `sso`
- `forecasting`
- `provisioning`
- `secrets`
- `classifier`
- `rootcause`
- `digitaltwin`
- `timeseries`
- `notebooks`
- `hardening`
- `mobile`
- `storybook`
- `k8s`
- `seed`
- `marketplace`

Additional add-ons outside the shared catalog still include:

- `sensor`
- `auth`
- `ota`
- `alerts`
- `tls`
- `ci`
- `grafana`
- `display`
- `e2e`
- `lora`
- `docs`

## Example Workflows

### 1. Start a Basic IoT Dashboard Project

```bash
iotforge new greenhouse --board esp32 --frontend react --backend django --db postgresql
cd greenhouse
docker compose up -d
iotforge simulate greenhouse --count 2 --sensors dht22
```

### 2. Add Product Features Incrementally

```bash
iotforge add auth
iotforge add anomaly
iotforge add fleet
iotforge add shadow
iotforge add export
iotforge add docs
```

### 3. Add Operational Tooling

```bash
iotforge add observability
iotforge add backups
iotforge add hardening
iotforge add e2e
iotforge add k8s
```

### 4. Inspect and Maintain the Project

```bash
iotforge info
iotforge doctor
iotforge upgrade
iotforge remove seed
```

## Development Notes

Useful source files for contributors:

- `iotforge/cli.py`
- `iotforge/constants.py`
- `iotforge/commands.py`
- `iotforge/generators/project.py`
- `iotforge/generators/firmware.py`
- `iotforge/generators/backend.py`
- `iotforge/generators/frontend.py`
- `iotforge/features/advanced.py`
- `iotforge/features/advanced_extras.py`
- `iotforge/features/feature_catalog.py`
- `iotforge/features/project_mgmt.py`
- `tests/test_all.py`

Typical extension points:

- add a new board or sensor in `iotforge/constants.py`
- extend firmware generation in `iotforge/generators/firmware.py`
- extend backend generation in `iotforge/generators/backend.py`
- extend frontend generation in `iotforge/generators/frontend.py`
- add or refactor add-on scaffolds under `iotforge/features/`

## Testing and Verification

The repo includes test coverage in `tests/test_all.py` for scaffold generation and feature patching.

In this workspace, Python syntax validation has been reliable via `py_compile`, but full `pytest` runs may be sensitive to Windows temp-directory permission issues depending on the local machine setup. If you hit that, `py_compile` and targeted local runs are still useful while the environment issue is being resolved.

## Brand Assets

Brand assets in the repo include:

- `assets/brand/iotforge-banner.png`
- `assets/brand/iotforge-icon.png`
- `iotforge_logo.png`
- `iotforge_icon.png`

The newer banner and icon follow the emerald plus near-black visual direction used for the project branding.

## Contributing

See `CONTRIBUTING.md` for contribution guidance.

Related repo notes:

- `LICENSE`
- `REFACTORING.md`

## License

MIT
