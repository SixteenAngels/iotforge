"""Grafana + InfluxDB + Telegraf time-series stack scaffold."""

from pathlib import Path
import json


TELEGRAF_CONF = """\
# Telegraf config — MQTT → InfluxDB bridge
[agent]
  interval         = "5s"
  round_interval   = true
  metric_batch_size = 1000
  flush_interval   = "10s"

# ── Input: MQTT ──────────────────────────────────────────────────
[[inputs.mqtt_consumer]]
  servers         = ["tcp://mosquitto:1883"]
  topics          = ["+/data"]
  data_format     = "json"
  json_time_key   = "timestamp"
  json_time_format = "unix_ms"
  tag_keys        = ["device_id", "fw_ver"]

# ── Output: InfluxDB v2 ──────────────────────────────────────────
[[outputs.influxdb_v2]]
  urls         = ["http://influxdb:8086"]
  token        = "${INFLUXDB_TOKEN}"
  organization = "${INFLUXDB_ORG}"
  bucket       = "${INFLUXDB_BUCKET}"
"""

GRAFANA_DASHBOARD = {
    "title": "IoT Sensor Dashboard",
    "uid":   "iotforge-main",
    "tags":  ["iotforge", "iot", "sensors"],
    "timezone": "browser",
    "refresh": "5s",
    "panels": [
        {
            "id": 1, "type": "stat", "title": "Online Devices",
            "gridPos": {"h": 4, "w": 4, "x": 0, "y": 0},
            "targets": [{"expr": 'count(count by (device_id) (sensor_data))', "legendFormat": "Online"}],
        },
        {
            "id": 2, "type": "timeseries", "title": "Temperature (all devices)",
            "gridPos": {"h": 8, "w": 12, "x": 0, "y": 4},
            "targets": [{
                "query": 'from(bucket: v.defaultBucket) |> range(start: v.timeRangeStart) |> filter(fn: (r) => r._measurement == "mqtt_consumer" and r._field == "temperature")',
                "legendFormat": "{{device_id}}",
            }],
        },
        {
            "id": 3, "type": "timeseries", "title": "Humidity (all devices)",
            "gridPos": {"h": 8, "w": 12, "x": 12, "y": 4},
            "targets": [{
                "query": 'from(bucket: v.defaultBucket) |> range(start: v.timeRangeStart) |> filter(fn: (r) => r._measurement == "mqtt_consumer" and r._field == "humidity")',
                "legendFormat": "{{device_id}}",
            }],
        },
        {
            "id": 4, "type": "table", "title": "Latest Readings",
            "gridPos": {"h": 8, "w": 24, "x": 0, "y": 12},
            "targets": [{
                "query": 'from(bucket: v.defaultBucket) |> range(start: -5m) |> last()',
                "legendFormat": "",
            }],
        },
    ],
    "schemaVersion": 38,
    "version": 1,
}

GRAFANA_DATASOURCE = {
    "apiVersion": 1,
    "datasources": [{
        "name":      "InfluxDB",
        "type":      "influxdb",
        "access":    "proxy",
        "url":       "http://influxdb:8086",
        "jsonData": {
            "version":      "Flux",
            "organization": "${INFLUXDB_ORG}",
            "defaultBucket":"${INFLUXDB_BUCKET}",
        },
        "secureJsonData": {
            "token": "${INFLUXDB_TOKEN}",
        },
        "isDefault": True,
    }],
}

GRAFANA_DASHBOARDS_YAML = """\
apiVersion: 1
providers:
  - name: iotforge
    folder: IoT
    type: file
    options:
      path: /var/lib/grafana/dashboards
"""

DOCKER_COMPOSE_PATCH = """\

  # ── Time-series stack ────────────────────────────────────────────
  influxdb:
    image: influxdb:2.7
    ports: ["8086:8086"]
    environment:
      DOCKER_INFLUXDB_INIT_MODE:        setup
      DOCKER_INFLUXDB_INIT_USERNAME:    admin
      DOCKER_INFLUXDB_INIT_PASSWORD:    ${INFLUXDB_PASSWORD:-iotforge123}
      DOCKER_INFLUXDB_INIT_ORG:         ${INFLUXDB_ORG:-iotforge}
      DOCKER_INFLUXDB_INIT_BUCKET:      ${INFLUXDB_BUCKET:-iot}
      DOCKER_INFLUXDB_INIT_ADMIN_TOKEN: ${INFLUXDB_TOKEN:-change-me-token}
    volumes:
      - influxdb_data:/var/lib/influxdb2
    restart: unless-stopped

  telegraf:
    image: telegraf:1.30
    volumes:
      - ./grafana/telegraf.conf:/etc/telegraf/telegraf.conf:ro
    environment:
      INFLUXDB_TOKEN:  ${INFLUXDB_TOKEN:-change-me-token}
      INFLUXDB_ORG:    ${INFLUXDB_ORG:-iotforge}
      INFLUXDB_BUCKET: ${INFLUXDB_BUCKET:-iot}
    depends_on: [influxdb, mosquitto]
    restart: unless-stopped

  grafana:
    image: grafana/grafana:10.4.0
    ports: ["3000:3000"]
    environment:
      GF_SECURITY_ADMIN_PASSWORD: ${GRAFANA_PASSWORD:-admin}
      GF_USERS_ALLOW_SIGN_UP:     false
    volumes:
      - grafana_data:/var/lib/grafana
      - ./grafana/provisioning:/etc/grafana/provisioning
      - ./grafana/dashboards:/var/lib/grafana/dashboards
    depends_on: [influxdb]
    restart: unless-stopped
"""

GRAFANA_REACT_PAGE = """\
import { ExternalLink, BarChart3 } from "lucide-react";

export default function GrafanaPage() {
  const GRAFANA_URL = import.meta.env.VITE_GRAFANA_URL || "http://localhost:3000";
  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold flex items-center gap-2">
          <BarChart3 className="text-orange-400" /> Grafana Analytics
        </h1>
        <a href={GRAFANA_URL} target="_blank" rel="noopener noreferrer"
          className="flex items-center gap-2 px-3 py-1.5 bg-orange-500/20 text-orange-400 hover:bg-orange-500/30 rounded-lg text-sm">
          <ExternalLink size={14}/> Open Grafana
        </a>
      </div>

      <div className="bg-gray-900 border border-gray-800 rounded-xl p-5 space-y-3">
        <h2 className="font-semibold">Time-series Stack</h2>
        <div className="grid grid-cols-3 gap-4">
          {[
            { name:"InfluxDB",  port:8086, desc:"Time-series database",      color:"blue"  },
            { name:"Telegraf",  port:null, desc:"MQTT → InfluxDB bridge",     color:"green" },
            { name:"Grafana",   port:3000, desc:"Dashboards & visualization", color:"orange"},
          ].map(s => (
            <div key={s.name} className="bg-gray-800 rounded-lg p-4">
              <p className={`font-bold text-${s.color}-400`}>{s.name}</p>
              <p className="text-gray-400 text-sm mt-1">{s.desc}</p>
              {s.port && (
                <a href={`http://localhost:${s.port}`} target="_blank" rel="noopener noreferrer"
                  className="text-xs text-gray-500 hover:text-gray-300 mt-2 inline-block">
                  localhost:{s.port} ↗
                </a>
              )}
            </div>
          ))}
        </div>
      </div>

      <div className="bg-gray-900 border border-gray-800 rounded-xl overflow-hidden">
        <iframe
          src={`${GRAFANA_URL}/d/iotforge-main?kiosk=tv&theme=dark`}
          className="w-full"
          style={{ height: "600px", border: "none" }}
          title="Grafana Dashboard"
        />
      </div>
    </div>
  );
}
"""


def generate_grafana(project_dir: Path):
    g = project_dir / "grafana"
    g.mkdir(exist_ok=True)

    # Telegraf
    (g / "telegraf.conf").write_text(TELEGRAF_CONF)

    # Grafana provisioning
    prov = g / "provisioning"
    (prov / "datasources").mkdir(parents=True, exist_ok=True)
    (prov / "dashboards").mkdir(exist_ok=True)
    (prov / "datasources" / "influxdb.yaml").write_text(
        "# Auto-provisioned by iotforge\n" + _yaml_dump(GRAFANA_DATASOURCE)
    )
    (prov / "dashboards" / "dashboards.yaml").write_text(GRAFANA_DASHBOARDS_YAML)

    # Dashboard JSON
    dash_dir = g / "dashboards"
    dash_dir.mkdir(exist_ok=True)
    (dash_dir / "iotforge.json").write_text(json.dumps(GRAFANA_DASHBOARD, indent=2))

    # Docker compose patch
    dc = project_dir / "docker-compose.yml"
    if dc.exists():
        text = dc.read_text()
        if "influxdb" not in text:
            # Insert before the volumes: section
            if "volumes:" in text:
                text = text.replace("volumes:", DOCKER_COMPOSE_PATCH + "volumes:", 1)
                # Add new volumes
                text = text.rstrip() + "\n  influxdb_data:\n  grafana_data:\n"
            else:
                text += DOCKER_COMPOSE_PATCH
            dc.write_text(text)

    # .env.example additions
    env = project_dir / ".env.example"
    if env.exists() and "INFLUXDB" not in env.read_text():
        env.write_text(env.read_text() + """\

# ── Grafana / InfluxDB ─────────────────────────────────────────
INFLUXDB_TOKEN=change-me-token
INFLUXDB_ORG=iotforge
INFLUXDB_BUCKET=iot
INFLUXDB_PASSWORD=iotforge123
GRAFANA_PASSWORD=admin
""")

    # React page
    pages = project_dir / "frontend" / "src" / "pages"
    if pages.exists():
        (pages / "Grafana.jsx").write_text(GRAFANA_REACT_PAGE)

    # .env.local for frontend
    env_local = project_dir / "frontend" / ".env.local"
    if env_local.exists() and "GRAFANA" not in env_local.read_text():
        env_local.write_text(env_local.read_text() + "VITE_GRAFANA_URL=http://localhost:3000\n")


def _yaml_dump(d: dict, indent: int = 0) -> str:
    """Minimal YAML serialiser (no PyYAML dependency)."""
    lines = []
    pad = "  " * indent
    for k, v in d.items():
        if isinstance(v, dict):
            lines.append(f"{pad}{k}:")
            lines.append(_yaml_dump(v, indent + 1))
        elif isinstance(v, list):
            lines.append(f"{pad}{k}:")
            for item in v:
                if isinstance(item, dict):
                    first = True
                    for ik, iv in item.items():
                        prefix = f"{pad}  - " if first else f"{pad}    "
                        first = False
                        if isinstance(iv, dict):
                            lines.append(f"{prefix}{ik}:")
                            lines.append(_yaml_dump(iv, indent + 3))
                        else:
                            lines.append(f"{prefix}{ik}: {iv}")
                else:
                    lines.append(f"{pad}  - {item}")
        elif isinstance(v, bool):
            lines.append(f"{pad}{k}: {'true' if v else 'false'}")
        else:
            lines.append(f"{pad}{k}: {v}")
    return "\n".join(lines)
