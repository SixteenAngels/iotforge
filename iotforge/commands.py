"""All iotforge subcommands: add sensor, add auth, doctor, simulate, deploy, tui."""

import sys
import json
import time
import random
import subprocess
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

console = Console()


# ══════════════════════════════════════════════════════════════════
# iotforge add sensor <sensor>
# ══════════════════════════════════════════════════════════════════

def cmd_add_sensor(sensor: str, project_dir: Path):
    from iotforge.constants import SENSORS
    if sensor not in SENSORS:
        console.print(f"[red]Unknown sensor '{sensor}'. Run [cyan]iotforge sensors[/cyan] to list all.[/red]")
        sys.exit(1)

    s = SENSORS[sensor]
    console.print(f"\n[bold green]Adding sensor:[/bold green] [cyan]{s['name']}[/cyan] ({s['type']})\n")

    # 1. Patch firmware sensors.h + sensors.cpp
    sensors_h   = project_dir / "firmware" / "include" / "sensors.h"
    sensors_cpp = project_dir / "firmware" / "src" / "sensors.cpp"

    if sensors_h.exists():
        existing = sensors_h.read_text()
        protos = "\n".join(f"float read_{sensor}_{f}();" for f in s["fields"])
        if f"read_{sensor}" not in existing:
            sensors_h.write_text(existing.rstrip() + f"\n{protos}\n")
            console.print("  [green]✓[/green] Patched firmware/include/sensors.h")

    if sensors_cpp.exists():
        existing = sensors_cpp.read_text()
        impls = "\n".join(
            f"float read_{sensor}_{f}() {{ return analogRead(A0); /* TODO: real read */ }}"
            for f in s["fields"]
        )
        if f"read_{sensor}" not in existing:
            sensors_cpp.write_text(existing.rstrip() + f"\n\n// {s['name']} ({s['type']})\n{impls}\n")
            console.print("  [green]✓[/green] Patched firmware/src/sensors.cpp")

    # 2. Patch platformio.ini lib_deps
    pio_ini = project_dir / "firmware" / "platformio.ini"
    if pio_ini.exists() and s["lib"]:
        ini_text = pio_ini.read_text()
        if s["lib"] not in ini_text:
            ini_text = ini_text.replace("lib_deps =", f"lib_deps =\n    {s['lib']}")
            pio_ini.write_text(ini_text)
            console.print(f"  [green]✓[/green] Added {s['lib']} to platformio.ini")

    # 3. Inject dashboard widget (React)
    dashboard = project_dir / "frontend" / "src" / "pages" / "Dashboard.jsx"
    if dashboard.exists():
        content = dashboard.read_text()
        widget_comment = f"// {s['name']} widget auto-added by iotforge"
        if widget_comment not in content:
            widget = f"\n{widget_comment}\n// Fields: {', '.join(s['fields'])}\n"
            dashboard.write_text(content + widget)
            console.print("  [green]✓[/green] Dashboard widget placeholder added")

    console.print(f"\n[bold]Fields exposed:[/bold] {', '.join(s['fields'])}")
    console.print(f"[bold]Firmware library:[/bold] {s['lib'] or 'None (built-in)'}")
    console.print("\n[dim]Edit firmware/src/sensors.cpp to connect real hardware.[/dim]\n")


# ══════════════════════════════════════════════════════════════════
# iotforge add auth
# ══════════════════════════════════════════════════════════════════

def cmd_add_auth(project_dir: Path):
    console.print("\n[bold green]Adding JWT auth scaffold...[/bold green]\n")
    backend_dir = project_dir / "backend"

    # Detect backend type
    if (backend_dir / "manage.py").exists():
        _add_auth_django(backend_dir)
    elif (backend_dir / "main.py").exists():
        _add_auth_fastapi(backend_dir)
    elif (backend_dir / "package.json").exists():
        _add_auth_node(backend_dir)
    else:
        console.print("[yellow]Could not detect backend type. Run from project root.[/yellow]")
        return

    # Patch frontend login page
    login = project_dir / "frontend" / "src" / "pages" / "Login.jsx"
    if login.exists():
        console.print("  [green]✓[/green] Login page already present (frontend/src/pages/Login.jsx)")

    console.print("\n[bold]Auth scaffold added![/bold]")
    console.print("[dim]JWT is pre-wired. Update SECRET_KEY in your .env file.[/dim]\n")


def _add_auth_django(be: Path):
    settings = be / "config" / "settings.py"
    if settings.exists():
        text = settings.read_text()
        if "rest_framework_simplejwt" not in text:
            text += "\n# JWT added by iotforge add auth\nfrom datetime import timedelta\nSIMPLE_JWT = {'ACCESS_TOKEN_LIFETIME': timedelta(hours=1)}\n"
            settings.write_text(text)
    console.print("  [green]✓[/green] djangorestframework-simplejwt configured in settings.py")
    console.print("  [dim]  Add 'rest_framework_simplejwt' to INSTALLED_APPS if not present[/dim]")

    reqs = be / "requirements.txt"
    if reqs.exists():
        text = reqs.read_text()
        if "simplejwt" not in text:
            reqs.write_text(text + "djangorestframework-simplejwt>=5.3\n")
    console.print("  [green]✓[/green] djangorestframework-simplejwt added to requirements.txt")


def _add_auth_fastapi(be: Path):
    auth_router = be / "routers" / "auth.py"
    auth_router.write_text('''\
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from jose import jwt
from passlib.context import CryptContext
from decouple import config
from datetime import datetime, timedelta

router   = APIRouter()
pwd_ctx  = CryptContext(schemes=["bcrypt"])
SECRET   = config("JWT_SECRET", default="change-me")
ALGO     = "HS256"

class LoginBody(BaseModel):
    username: str
    password: str

# In-memory store — swap with your DB
_users: dict = {}

@router.post("/register")
def register(body: LoginBody):
    if body.username in _users:
        raise HTTPException(409, "User exists")
    _users[body.username] = pwd_ctx.hash(body.password)
    return {"message": "registered"}

@router.post("/token")
def login(body: LoginBody):
    hashed = _users.get(body.username)
    if not hashed or not pwd_ctx.verify(body.password, hashed):
        raise HTTPException(401, "Invalid credentials")
    exp   = datetime.utcnow() + timedelta(hours=1)
    token = jwt.encode({"sub": body.username, "exp": exp}, SECRET, algorithm=ALGO)
    return {"access_token": token, "token_type": "bearer"}
''')
    console.print("  [green]✓[/green] Auth router written to routers/auth.py")


def _add_auth_node(be: Path):
    auth_path = be / "src" / "routes" / "auth.js"
    if auth_path.exists():
        console.print("  [green]✓[/green] Auth routes already present (src/routes/auth.js)")
    else:
        console.print("  [yellow]![/yellow] src/routes/auth.js not found — regenerate project with iotforge new")


# ══════════════════════════════════════════════════════════════════
# iotforge doctor
# ══════════════════════════════════════════════════════════════════

def cmd_doctor(fix: bool = False):
    console.print("\n[bold]iotforge doctor[/bold] — checking your system\n")

    checks = [
        ("Python 3.10+",    _check_python),
        ("pip",             lambda: _check_cmd("pip", "--version")),
        ("git",             lambda: _check_cmd("git", "--version")),
        ("Node.js 18+",     _check_node),
        ("npm",             lambda: _check_cmd("npm", "--version")),
        ("Docker",          lambda: _check_cmd("docker", "--version")),
        ("Docker Compose",  lambda: _check_cmd("docker", "compose", "version")),
        ("PlatformIO (pio)",lambda: _check_cmd("pio", "--version")),
        ("mosquitto_sub",   lambda: _check_cmd("mosquitto_sub", "--version")),
        ("gh (GitHub CLI)", lambda: _check_cmd("gh", "--version")),
    ]

    t = Table(border_style="gray50", show_header=False, padding=(0, 2))
    t.add_column("Status", width=4)
    t.add_column("Tool", style="bold", width=22)
    t.add_column("Details")

    all_ok = True
    for label, fn in checks:
        ok, detail = fn()
        if not ok:
            all_ok = False
        icon = "[bold green]✓[/bold green]" if ok else "[bold red]✗[/bold red]"
        t.add_row(icon, label, detail)

    console.print(t)

    if all_ok:
        console.print("\n[bold green]All checks passed! You're ready to build.[/bold green]\n")
    else:
        console.print("\n[yellow]Some tools are missing. Install them to unlock all iotforge features.[/yellow]")
        console.print("[dim]PlatformIO: pip install platformio  |  mosquitto: brew/apt install mosquitto[/dim]\n")
        if fix:
            _write_doctor_fix_script(checks)


def _check_python():
    v = sys.version_info
    ok = v >= (3, 10)
    return ok, f"Python {v.major}.{v.minor}.{v.micro}"


def _check_node():
    try:
        out = subprocess.check_output(["node", "--version"], stderr=subprocess.DEVNULL, text=True).strip()
        major = int(out.lstrip("v").split(".")[0])
        return major >= 18, out
    except Exception:
        return False, "not found — install from nodejs.org"


def _check_cmd(*args):
    try:
        out = subprocess.check_output(list(args), stderr=subprocess.STDOUT, text=True).strip().splitlines()[0]
        return True, out[:60]
    except Exception:
        return False, f"not found — install {args[0]}"


def _write_doctor_fix_script(checks):
    missing = []
    for label, fn in checks:
        ok, _detail = fn()
        if not ok:
            missing.append(label)
    if not missing:
        return

    commands = [
        "# Review these commands before running them.",
        "winget install --id Git.Git -e",
        "winget install --id OpenJS.NodeJS.LTS -e",
        "winget install --id Docker.DockerDesktop -e",
        "pip install platformio",
        "winget install --id EclipseMosquitto.Mosquitto -e",
        "winget install --id GitHub.cli -e",
    ]
    fix_path = Path.cwd() / "iotforge-doctor-fix.ps1"
    fix_path.write_text("\n".join(commands) + "\n")
    if console:
        console.print(f"[cyan]Wrote suggested fix script:[/cyan] {fix_path}")


# ══════════════════════════════════════════════════════════════════
# iotforge simulate
# ══════════════════════════════════════════════════════════════════

def cmd_simulate(project_name: str, broker: str, port: int, count: int, interval: float, sensors: list):
    """Stream fake sensor data to MQTT broker."""
    try:
        import paho.mqtt.client as mqtt
    except ImportError:
        console.print("[red]paho-mqtt not installed. Run: pip install paho-mqtt[/red]")
        sys.exit(1)

    from iotforge.constants import SENSORS as SENSOR_DEFS

    sensor_fields = {}
    for s in sensors:
        if s in SENSOR_DEFS:
            sensor_fields[s] = SENSOR_DEFS[s]["fields"]

    if not sensor_fields:
        sensor_fields = {"generic": ["temperature", "humidity", "pressure"]}

    devices = [f"{project_name}-sim-{str(i+1).zfill(2)}" for i in range(count)]

    console.print(Panel(
        f"[bold]Project:[/bold] {project_name}\n"
        f"[bold]Broker:[/bold]  {broker}:{port}\n"
        f"[bold]Devices:[/bold] {count}   [bold]Interval:[/bold] {interval}s\n"
        f"[bold]Sensors:[/bold] {', '.join(sensor_fields.keys())}",
        title="[bold cyan]iotforge simulate[/bold cyan]",
        border_style="cyan",
    ))

    client = mqtt.Client(client_id=f"{project_name}-simulator")
    try:
        client.connect(broker, port, keepalive=60)
    except Exception as e:
        console.print(f"[red]Could not connect to MQTT broker: {e}[/red]")
        sys.exit(1)

    client.loop_start()
    sent = 0

    console.print("\n[dim]Press Ctrl+C to stop[/dim]\n")

    try:
        while True:
            for device_id in devices:
                payload: dict = {"device_id": device_id, "fw_ver": "0.1.0-sim", "uptime_ms": int(time.monotonic() * 1000)}
                for s, fields in sensor_fields.items():
                    for f in fields:
                        payload[f] = _fake_value(s, f)

                topic = f"{project_name}/data"
                client.publish(topic, json.dumps(payload), qos=0)
                sent += 1
                console.print(
                    f"  [cyan]{device_id}[/cyan] → [dim]{topic}[/dim]  "
                    + "  ".join(f"[bold]{k}[/bold]={v}" for k, v in payload.items() if k not in ("device_id","fw_ver","uptime_ms"))
                )

            time.sleep(interval)
    except KeyboardInterrupt:
        client.loop_stop()
        client.disconnect()
        console.print(f"\n[green]Simulation stopped. {sent} messages sent.[/green]\n")


def _fake_value(sensor: str, field: str) -> float:
    ranges = {
        "temperature": (18.0, 35.0), "humidity": (30.0, 90.0), "pressure": (980.0, 1030.0),
        "altitude": (0.0, 500.0), "distance": (2.0, 400.0), "motion": (0, 1),
        "gas_ppm": (100.0, 500.0), "air_quality": (50.0, 300.0),
        "voltage": (210.0, 240.0), "current_amps": (0.0, 15.0),
        "raw_value": (0, 4095), "value": (0.0, 100.0),
    }
    lo, hi = ranges.get(field, (0.0, 100.0))
    if field == "motion":
        return random.randint(0, 1)
    return round(random.uniform(lo, hi), 2)


# ══════════════════════════════════════════════════════════════════
# iotforge deploy
# ══════════════════════════════════════════════════════════════════

def cmd_deploy(target: str, project_dir: Path, backend: str, db: str):
    console.print(f"\n[bold green]Generating deploy config for:[/bold green] [cyan]{target}[/cyan]\n")

    deploy_dir = project_dir / "deploy" / target
    deploy_dir.mkdir(parents=True, exist_ok=True)

    if target == "railway":
        _deploy_railway(deploy_dir, backend, db)
    elif target == "flyio":
        _deploy_flyio(deploy_dir, backend, db)
    elif target == "aws":
        _deploy_aws(deploy_dir)
    elif target == "vps":
        _deploy_vps(deploy_dir, backend)

    console.print(f"\n[green]✓ Deploy config written to [cyan]deploy/{target}/[/cyan][/green]")
    console.print(f"[dim]See deploy/{target}/README.md for instructions.[/dim]\n")


def _deploy_railway(d: Path, backend: str, db: str):
    (d / "railway.toml").write_text(f"""\
[build]
builder = "{'NIXPACKS' if backend in ('django','fastapi') else 'NIXPACKS'}"

[deploy]
startCommand = "{'daphne -b 0.0.0.0 -p $PORT config.asgi:application' if backend == 'django' else 'uvicorn main:app --host 0.0.0.0 --port $PORT' if backend == 'fastapi' else 'node src/index.js'}"
healthcheckPath = "/health"
healthcheckTimeout = 30
restartPolicyType = "ON_FAILURE"
""")
    (d / "README.md").write_text(f"""\
# Deploy to Railway

1. Install Railway CLI: `npm install -g @railway/cli`
2. `railway login`
3. `railway init`
4. Add a {db.upper()} plugin in the Railway dashboard
5. Set env vars: `MQTT_BROKER`, `SECRET_KEY`, `DB_*`
6. `railway up`

Docs: https://docs.railway.app
""")


def _deploy_flyio(d: Path, backend: str, db: str):
    (d / "fly.toml").write_text(f"""\
app = "your-app-name"
primary_region = "iad"

[build]

[http_service]
  internal_port = {'8000' if backend in ('django','fastapi') else '3001'}
  force_https   = true
  auto_stop_machines  = true
  auto_start_machines = true
  min_machines_running = 0

[[vm]]
  memory = "256mb"
  cpu_kind = "shared"
  cpus = 1
""")
    (d / "Dockerfile").write_text("# Use the Dockerfile in backend/ — copy it here for fly deploy\n")
    (d / "README.md").write_text("""\
# Deploy to Fly.io

1. Install flyctl: `curl -L https://fly.io/install.sh | sh`
2. `fly auth login`
3. `fly launch` (in the backend/ directory)
4. `fly postgres create` (if using PostgreSQL)
5. `fly secrets set MQTT_BROKER=... SECRET_KEY=...`
6. `fly deploy`

Docs: https://fly.io/docs
""")


def _deploy_aws(d: Path):
    (d / "iot-policy.json").write_text(json.dumps({
        "Version": "2012-10-17",
        "Statement": [{"Effect": "Allow", "Action": ["iot:Connect","iot:Publish","iot:Subscribe","iot:Receive"], "Resource": "*"}]
    }, indent=2))
    (d / "README.md").write_text("""\
# Deploy to AWS IoT Core

1. Create an AWS IoT Thing for each device
2. Download device certs and update firmware/include/config.h
3. Create an IoT Policy using iot-policy.json
4. Attach policy to your Thing certificates
5. Deploy backend to EC2/ECS (use the Dockerfile in backend/)
6. Point MQTT_BROKER to your AWS IoT endpoint

Docs: https://docs.aws.amazon.com/iot/latest/developerguide/what-is-aws-iot.html
""")


def _deploy_vps(d: Path, backend: str):
    service_name = "iotforge-backend"
    cmd = "daphne -b 0.0.0.0 -p 8000 config.asgi:application" if backend == "django" \
          else "uvicorn main:app --host 0.0.0.0 --port 8000" if backend == "fastapi" \
          else "node src/index.js"

    (d / f"{service_name}.service").write_text(f"""\
[Unit]
Description=iotforge backend
After=network.target

[Service]
WorkingDirectory=/opt/{service_name}/backend
EnvironmentFile=/opt/{service_name}/.env
ExecStart={cmd}
Restart=always
RestartSec=5
StandardOutput=syslog
StandardError=syslog
SyslogIdentifier={service_name}

[Install]
WantedBy=multi-user.target
""")
    (d / "nginx.conf").write_text(f"""\
server {{
    listen 80;
    server_name your-domain.com;

    location /api {{ proxy_pass http://127.0.0.1:{'8000' if backend in ('django','fastapi') else '3001'}; proxy_set_header Host $host; }}
    location /ws  {{ proxy_pass http://127.0.0.1:{'8000' if backend in ('django','fastapi') else '3001'}; proxy_http_version 1.1; proxy_set_header Upgrade $http_upgrade; proxy_set_header Connection "upgrade"; }}
    location /    {{ root /opt/{service_name}/frontend/dist; try_files $uri /index.html; }}
}}
""")
    (d / "README.md").write_text(f"""\
# Deploy to VPS (Ubuntu/Debian)

1. Copy project to VPS: `rsync -avz . user@your-server:/opt/{service_name}`
2. Install deps on server, set up .env
3. Copy systemd service: `sudo cp {service_name}.service /etc/systemd/system/`
4. `sudo systemctl enable --now {service_name}`
5. Copy nginx.conf to /etc/nginx/sites-enabled/ and reload nginx
6. Install mosquitto: `sudo apt install mosquitto mosquitto-clients`
""")


# ══════════════════════════════════════════════════════════════════
# iotforge tui  (Textual-based interactive scaffolder)
# ══════════════════════════════════════════════════════════════════

TUI_APP = '''\
"""iotforge TUI — interactive project scaffolder using Textual."""
from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal, Vertical
from textual.widgets import Header, Footer, Label, Input, Select, Button, Static, Pretty
from textual.reactive import reactive
from textual import on
from rich.text import Text

from iotforge.constants import BOARDS, FRONTENDS, BACKENDS, DATABASES, BROKERS


class ProjectTree(Static):
    """Live preview of project structure."""

    config: reactive[dict] = reactive({})

    def render(self) -> Text:
        c = self.config
        name = c.get("project_name") or "my-project"
        board    = c.get("board",    "esp32")
        frontend = c.get("frontend", "react")
        backend  = c.get("backend",  "django")
        db       = c.get("db",       "postgresql")
        broker   = c.get("broker",   "mosquitto")

        lines = [
            f"[bold cyan]{name}/[/bold cyan]",
            f"  [green]├── firmware/[/green]        [{board}]",
        ]
        if frontend == "react":
            lines.append("  [green]├── frontend/[/green]        [React + Vite + Tailwind]")
        lines += [
            f"  [green]├── backend/[/green]         [{backend}]",
            f"  [green]├── mqtt/[/green]            [{broker}]",
            "  [green]├── docker-compose.yml[/green]",
            f"  [green]├── .env.example[/green]     [{db}]",
            "  [green]└── README.md[/green]",
        ]
        return Text.from_markup("\\n".join(lines))


class IotforgeTUI(App):
    CSS = """
    Screen { background: #0a0a0f; }
    #title { text-align: center; color: #10b981; padding: 1; text-style: bold; }
    .section-label { color: #6b7280; margin-top: 1; margin-bottom: 0; }
    .panel { border: solid #1f2937; padding: 1 2; margin: 0 1; }
    #tree-panel { border: solid #10b981; padding: 1 2; height: 14; }
    #generate-btn { background: #059669; color: white; margin-top: 1; width: 100%; }
    #generate-btn:hover { background: #10b981; }
    """
    TITLE = "iotforge"
    BINDINGS = [("q", "quit", "Quit"), ("g", "generate", "Generate")]

    def compose(self) -> ComposeResult:
        yield Header()
        yield Label("[bold]iotforge[/bold] — IoT Project Scaffolder", id="title")
        yield Horizontal(
            Vertical(
                Label("Project name", classes="section-label"),
                Input(placeholder="my-iot-project", id="project_name"),
                Label("Board", classes="section-label"),
                Select([(v["name"], k) for k, v in BOARDS.items()], id="board", value="esp32"),
                Label("Frontend", classes="section-label"),
                Select([("React (full dashboard)", "react"), ("None", "none")], id="frontend", value="react"),
                Label("Backend", classes="section-label"),
                Select([(v["name"], k) for k, v in BACKENDS.items()], id="backend", value="django"),
                Label("Database", classes="section-label"),
                Select([(v["name"], k) for k, v in DATABASES.items()], id="db", value="postgresql"),
                Label("MQTT Broker", classes="section-label"),
                Select([(v["name"], k) for k, v in BROKERS.items()], id="broker", value="mosquitto"),
                Button("Generate Project", id="generate-btn", variant="success"),
                classes="panel",
            ),
            Vertical(
                Label("Project Preview", classes="section-label"),
                ProjectTree(id="tree"),
                classes="panel",
            ),
        )
        yield Footer()

    def _get_config(self) -> dict:
        return {
            "project_name": self.query_one("#project_name", Input).value or "my-iot-project",
            "board":    str(self.query_one("#board",    Select).value),
            "frontend": str(self.query_one("#frontend", Select).value),
            "backend":  str(self.query_one("#backend",  Select).value),
            "db":       str(self.query_one("#db",       Select).value),
            "broker":   str(self.query_one("#broker",   Select).value),
        }

    @on(Input.Changed)
    @on(Select.Changed)
    def update_tree(self) -> None:
        self.query_one("#tree", ProjectTree).config = self._get_config()

    @on(Button.Pressed, "#generate-btn")
    def action_generate(self) -> None:
        config = self._get_config()
        self.exit(config)


def run_tui() -> dict | None:
    app = IotforgeTUI()
    return app.run()
'''


def cmd_tui():
    """Launch the interactive TUI scaffolder."""
    try:
        import textual  # noqa
    except ImportError:
        console.print("[red]textual not installed. Run: pip install textual[/red]")
        sys.exit(1)

    # Write TUI app to temp module and import
    tui_path = Path(__file__).parent / "_tui_app.py"
    tui_path.write_text(TUI_APP)

    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("_tui_app", tui_path)
        mod  = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        config = mod.run_tui()

        if config:
            from iotforge.generators.project import generate_project
            generate_project(config, console)
            _print_success(config)
    finally:
        if tui_path.exists():
            tui_path.unlink()


def _print_success(config: dict):
    name = config["project_name"]
    console.print(f"\n[bold green]✓ Project [cyan]{name}[/cyan] created![/bold green]")
    console.print(f"  [cyan]cd {name} && cp .env.example .env && docker compose up -d[/cyan]\n")
