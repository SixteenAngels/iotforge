"""iotforge CLI — full command set."""

import sys
import click
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from iotforge.constants import BOARDS, FRONTENDS, BACKENDS, DATABASES, BROKERS, SENSORS, DEPLOY_TARGETS

console = Console()

LOGO = """\
[bold cyan]
  _       _      __
 (_)___  | |_  / _| ___  _ __ __ _  ___
 | / _ \\ | __|| |_ / _ \\| '__/ _` |/ _ \\
 | | (_) || |_ |  _| (_) | | | (_| |  __/
 |_|\\___/  \\__||_|  \\___/|_|  \\__, |\\___|
                               |___/
[/bold cyan][dim]  The flexible IoT project scaffolder[/dim]
"""


@click.group()
@click.version_option(version="0.1.0", prog_name="iotforge")
def cli():
    """iotforge — scaffold full IoT projects in seconds.

    \b
    Commands:
      new      Scaffold a new project
      add      Add features to an existing project
      simulate Stream fake sensor data to an MQTT broker
      deploy   Generate cloud deployment configs
      doctor   Check your system dependencies
      tui      Interactive terminal UI scaffolder
      boards   List supported boards
      stacks   Show stack options
      sensors  List supported sensors
    """
    pass


# ══════════════════════════════════════════════════════════════════
# iotforge new
# ══════════════════════════════════════════════════════════════════

@cli.command()
@click.argument("project_name")
@click.option("--board",    type=click.Choice(list(BOARDS.keys()),    case_sensitive=False), default=None)
@click.option("--frontend", type=click.Choice(FRONTENDS,              case_sensitive=False), default=None)
@click.option("--backend",  type=click.Choice(list(BACKENDS.keys()),  case_sensitive=False), default=None)
@click.option("--db",       type=click.Choice(list(DATABASES.keys()), case_sensitive=False), default=None)
@click.option("--broker",   type=click.Choice(list(BROKERS.keys()),   case_sensitive=False), default=None)
@click.option("--output", "-o", default=".", type=click.Path(), help="Output directory.")
@click.option("--yes", "-y", is_flag=True, help="Skip confirmation.")
def new(project_name, board, frontend, backend, db, broker, output, yes):
    """Scaffold a new IoT project.

    \b
    Examples:
      iotforge new smart-home --board esp32 --frontend react --backend django --db postgresql
      iotforge new sensor-net --board stm32 --backend fastapi --db mongodb
      iotforge new hub        --frontend react --backend node --db sqlite --broker hivemq
    """
    console.print(LOGO)

    if not board:
        board = _prompt("Board", list(BOARDS.keys()), "esp32")
    if not frontend:
        frontend = _prompt("Frontend", FRONTENDS, "react")
    if not backend:
        backend = _prompt("Backend", list(BACKENDS.keys()), "django")
    if not db:
        db = _prompt("Database", list(DATABASES.keys()), "postgresql")
    if not broker:
        broker = _prompt("Broker", list(BROKERS.keys()), "mosquitto")

    config = dict(project_name=project_name, board=board, frontend=frontend,
                  backend=backend, db=db, broker=broker, output=output)

    # Summary
    t = Table.grid(padding=(0, 2))
    t.add_column(style="dim")
    t.add_column(style="bold cyan")
    for k, v in [("Project", project_name), ("Board", board), ("Frontend", frontend),
                 ("Backend", backend), ("Database", db), ("Broker", broker)]:
        t.add_row(k, v)
    console.print(Panel(t, title="[bold green]iotforge — new project[/bold green]", border_style="green"))

    if not yes:
        click.confirm("Generate?", default=True, abort=True)

    try:
        from iotforge.generators.project import generate_project
        generate_project(config, console)
        # Register in local project registry
        from iotforge.features.project_mgmt import register_project
        from pathlib import Path as _Path
        register_project(config, _Path(output) / project_name)
        console.print(f"\n[bold green]✓ [cyan]{project_name}[/cyan] created![/bold green]")
        _print_next_steps(project_name, backend, frontend)
    except FileExistsError as e:
        console.print(f"[red]Error:[/red] {e}")
        sys.exit(1)


# ══════════════════════════════════════════════════════════════════
# iotforge add
# ══════════════════════════════════════════════════════════════════

@cli.group()
def add():
    """Add features to an existing project."""
    pass


@add.command("sensor")
@click.argument("sensor", type=click.Choice(list(SENSORS.keys()), case_sensitive=False))
@click.option("--project-dir", "-p", default=".", type=click.Path(), help="Project root directory.")
def add_sensor(sensor, project_dir):
    """Inject a sensor driver into firmware + backend + dashboard.

    \b
    Available sensors:
      dht22    Temperature & Humidity
      dht11    Temperature & Humidity (cheaper)
      bmp280   Pressure & Altitude
      hcsr04   Ultrasonic Distance
      pir      Motion Detection
      mq2      Gas / Smoke
      mq135    Air Quality / CO2
      zmpt101b AC Voltage
      acs712   Current Sensor
      analog   Generic ADC

    \b
    Example:
      iotforge add sensor dht22
      iotforge add sensor bmp280 --project-dir ./my-project
    """
    from iotforge.commands import cmd_add_sensor
    cmd_add_sensor(sensor, Path(project_dir))


@add.command("auth")
@click.option("--project-dir", "-p", default=".", type=click.Path())
def add_auth(project_dir):
    """Inject JWT authentication into backend and frontend.

    Supports Django (simplejwt), FastAPI (jose), and Node (jsonwebtoken).
    """
    from iotforge.commands import cmd_add_auth
    d = Path(project_dir)
    cmd_add_auth(d)
    from iotforge.features.project_mgmt import register_feature
    register_feature(d, "auth")


@add.command("ota")
@click.option("--project-dir", "-p", default=".", type=click.Path())
@click.option("--backend", type=click.Choice(["django","fastapi","node"], case_sensitive=False), default=None)
def add_ota(project_dir, backend):
    """Add Over-the-Air firmware update support.

    \b
    Generates:
      - ESP32 HTTP OTA client (pull-based)
      - Backend firmware upload endpoint + version tracking
      - React OTA management page
    """
    from iotforge.features.ota import generate_ota
    d = Path(project_dir)
    if not backend:
        backend = _detect_backend(d)
    generate_ota(d, backend)
    from iotforge.features.project_mgmt import register_feature
    register_feature(d, "ota")
    console.print("\n[green]✓ OTA scaffold added![/green]")
    console.print("[dim]  firmware/src/ota.cpp · backend/ota/ · frontend/.../OTA.jsx[/dim]\n")


@add.command("alerts")
@click.option("--project-dir", "-p", default=".", type=click.Path())
@click.option("--backend", type=click.Choice(["django","fastapi","node"], case_sensitive=False), default=None)
def add_alerts(project_dir, backend):
    """Add threshold-based alerting (webhook / email / Slack).

    \b
    Example rules: temperature > 40 → webhook, humidity < 20 → email
    """
    from iotforge.features.alerts import generate_alerts
    d = Path(project_dir)
    if not backend:
        backend = _detect_backend(d)
    generate_alerts(d, backend)
    from iotforge.features.project_mgmt import register_feature
    register_feature(d, "alerts")
    console.print("\n[green]✓ Alerts scaffold added![/green]")
    console.print("[dim]  backend/alerts/ · frontend/.../Alerts.jsx[/dim]\n")


@add.command("tls")
@click.option("--project-dir", "-p", default=".", type=click.Path())
@click.option("--domain", default="localhost", show_default=True)
def add_tls(project_dir, domain):
    """Add TLS/HTTPS — MQTT port 8883, Nginx HTTPS, ESP32 secure client.

    \b
    Example:
      iotforge add tls --domain mydevice.local
    """
    from iotforge.features.tls import generate_tls
    d = Path(project_dir)
    generate_tls(d)
    from iotforge.features.project_mgmt import register_feature
    register_feature(d, "tls")
    console.print("\n[green]✓ TLS scaffold added![/green]")
    console.print(f"[dim]  bash tls/generate_certs.sh {domain}  then docker compose up -d[/dim]\n")


@add.command("ci")
@click.option("--project-dir", "-p", default=".", type=click.Path())
@click.option("--backend", type=click.Choice(["django","fastapi","node"], case_sensitive=False), default=None)
@click.option("--db",      type=click.Choice(list(DATABASES.keys()), case_sensitive=False), default="sqlite")
@click.option("--deploy",  type=click.Choice(["railway","flyio","none"], case_sensitive=False), default="none")
def add_ci(project_dir, backend, db, deploy):
    """Add GitHub Actions CI/CD workflows.

    \b
    Generates: backend CI, frontend CI, CodeQL security scan,
    PR template, issue templates, optional deploy workflow.
    """
    from iotforge.features.ci import generate_ci
    d = Path(project_dir)
    if not backend:
        backend = _detect_backend(d)
    generate_ci(d, backend, db, deploy_target=deploy if deploy != "none" else None)
    from iotforge.features.project_mgmt import register_feature
    register_feature(d, "ci")
    console.print("\n[green]✓ CI/CD workflows added![/green]")
    console.print("[dim]  .github/workflows/ · .github/pull_request_template.md[/dim]\n")


@add.command("grafana")
@click.option("--project-dir", "-p", default=".", type=click.Path())
def add_grafana(project_dir):
    """Add Grafana + InfluxDB time-series dashboard.

    Adds InfluxDB, Telegraf (MQTT→InfluxDB), and Grafana to docker-compose.
    Pre-loads a sensor dashboard. Adds a Grafana page to React frontend.
    """
    from iotforge.features.grafana import generate_grafana
    d = Path(project_dir)
    generate_grafana(d)
    from iotforge.features.project_mgmt import register_feature
    register_feature(d, "grafana")
    console.print("\n[green]✓ Grafana stack added![/green]")
    console.print("[dim]  docker compose up -d  →  Grafana at http://localhost:3000[/dim]")
    console.print("[dim]  Default: admin / admin  |  Update INFLUXDB_TOKEN in .env[/dim]\n")


@add.command("display")
@click.option("--project-dir", "-p", default=".", type=click.Path())
@click.option("--type", "display_type",
              type=click.Choice(["ili9341","st7789","ssd1306","st7735"], case_sensitive=False),
              default=None)
def add_display(project_dir, display_type):
    """Add LVGL display scaffold (TFT or OLED).

    \b
    Displays: ili9341 (320x240) · st7789 (240x240) · st7735 (160x128) · ssd1306 OLED
    Screens:  Boot · Sensor data · Device status · Alert
    """
    from iotforge.features.display import generate_display, DISPLAYS
    if not display_type:
        display_type = _prompt("Display type", list(DISPLAYS.keys()), "ili9341")
    d_path = Path(project_dir)
    generate_display(d_path, display_type)
    from iotforge.features.project_mgmt import register_feature
    register_feature(d_path, "display")
    d = DISPLAYS[display_type]
    console.print(f"\n[green]✓ Display scaffold added![/green] ({d['name']})")
    console.print("[dim]  firmware/include/display.h · firmware/src/display.cpp · firmware/DISPLAY.md[/dim]\n")


# ══════════════════════════════════════════════════════════════════
# iotforge list / info / upgrade
# ══════════════════════════════════════════════════════════════════

@add.command("anomaly")
@click.option("--project-dir", "-p", default=".", type=click.Path())
@click.option("--backend", type=click.Choice(["django","fastapi","node"], case_sensitive=False), default=None)
def add_anomaly(project_dir, backend):
    """Add AI anomaly detection scaffolding."""
    from iotforge.features.advanced import generate_anomaly
    d = Path(project_dir)
    generate_anomaly(d, backend or _detect_backend(d))
    from iotforge.features.project_mgmt import register_feature
    register_feature(d, "anomaly")
    console.print("\n[green]✓ Anomaly detection scaffold added![/green]")
    console.print("[dim]  backend/anomaly/ · frontend/src/pages/Anomalies.jsx[/dim]\n")


@add.command("fleet")
@click.option("--project-dir", "-p", default=".", type=click.Path())
@click.option("--backend", type=click.Choice(["django","fastapi","node"], case_sensitive=False), default=None)
def add_fleet(project_dir, backend):
    """Add fleet grouping and bulk dispatch scaffolding."""
    from iotforge.features.advanced import generate_fleet, patch_react_navigation
    d = Path(project_dir)
    generate_fleet(d, backend or _detect_backend(d))
    patch_react_navigation(d)
    from iotforge.features.project_mgmt import register_feature
    register_feature(d, "fleet")
    console.print("\n[green]✓ Fleet scaffold added![/green]")
    console.print("[dim]  backend/fleet/ · frontend/src/pages/Fleet.jsx[/dim]\n")


@add.command("shadow")
@click.option("--project-dir", "-p", default=".", type=click.Path())
@click.option("--backend", type=click.Choice(["django","fastapi","node"], case_sensitive=False), default=None)
def add_shadow(project_dir, backend):
    """Add device twin / shadow scaffolding."""
    from iotforge.features.advanced import generate_shadow, patch_react_navigation
    d = Path(project_dir)
    generate_shadow(d, backend or _detect_backend(d))
    patch_react_navigation(d)
    from iotforge.features.project_mgmt import register_feature
    register_feature(d, "shadow")
    console.print("\n[green]✓ Shadow scaffold added![/green]")
    console.print("[dim]  backend/shadow/ · frontend/src/pages/Shadow.jsx[/dim]\n")


@add.command("export")
@click.option("--project-dir", "-p", default=".", type=click.Path())
@click.option("--backend", type=click.Choice(["django","fastapi","node"], case_sensitive=False), default=None)
def add_export(project_dir, backend):
    """Add CSV and JSON export endpoints plus UI."""
    from iotforge.features.advanced import generate_export, patch_react_navigation
    d = Path(project_dir)
    generate_export(d, backend or _detect_backend(d))
    patch_react_navigation(d)
    from iotforge.features.project_mgmt import register_feature
    register_feature(d, "export")
    console.print("\n[green]✓ Export scaffold added![/green]")
    console.print("[dim]  backend/export/ · frontend/src/pages/ExportPage.jsx[/dim]\n")


@add.command("rbac")
@click.option("--project-dir", "-p", default=".", type=click.Path())
@click.option("--backend", type=click.Choice(["django","fastapi","node"], case_sensitive=False), default=None)
def add_rbac(project_dir, backend):
    """Add role-based access control scaffolding."""
    from iotforge.features.advanced import generate_rbac, patch_react_navigation
    d = Path(project_dir)
    generate_rbac(d, backend or _detect_backend(d))
    patch_react_navigation(d)
    from iotforge.features.project_mgmt import register_feature
    register_feature(d, "rbac")
    console.print("\n[green]✓ RBAC scaffold added![/green]")
    console.print("[dim]  backend/rbac/ · frontend/src/pages/RBAC.jsx[/dim]\n")


@add.command("e2e")
@click.option("--project-dir", "-p", default=".", type=click.Path())
def add_e2e(project_dir):
    """Add Playwright end-to-end tests."""
    from iotforge.features.advanced import generate_e2e
    d = Path(project_dir)
    generate_e2e(d)
    from iotforge.features.project_mgmt import register_feature
    register_feature(d, "e2e")
    console.print("\n[green]✓ Playwright scaffold added![/green]")
    console.print("[dim]  e2e/playwright.config.js · e2e/tests/*.spec.js[/dim]\n")


@add.command("lora")
@click.option("--project-dir", "-p", default=".", type=click.Path())
def add_lora(project_dir):
    """Add LoRa / LoRaWAN firmware support."""
    from iotforge.features.advanced import generate_lora
    d = Path(project_dir)
    generate_lora(d)
    from iotforge.features.project_mgmt import register_feature
    register_feature(d, "lora")
    console.print("\n[green]✓ LoRa scaffold added![/green]")
    console.print("[dim]  firmware/src/lora.cpp · firmware/lorawan_decoder.js[/dim]\n")


@add.command("docs")
@click.option("--project-dir", "-p", default=".", type=click.Path())
@click.option("--backend", type=click.Choice(["django","fastapi","node"], case_sensitive=False), default=None)
def add_docs(project_dir, backend):
    """Add OpenAPI YAML, Postman collection, and Swagger/ReDoc assets."""
    from iotforge.features.advanced import generate_docs
    d = Path(project_dir)
    generate_docs(d, backend or _detect_backend(d))
    from iotforge.features.project_mgmt import register_feature
    register_feature(d, "docs")
    console.print("\n[green]✓ Docs scaffold added![/green]")
    console.print("[dim]  docs/openapi.yaml · docs/postman_collection.json[/dim]\n")


@add.command("rules")
@click.option("--project-dir", "-p", default=".", type=click.Path())
@click.option("--backend", type=click.Choice(["django","fastapi","node"], case_sensitive=False), default=None)
def add_rules(project_dir, backend):
    """Add device automation rule scaffolding."""
    from iotforge.features.advanced import generate_rules, patch_react_navigation
    d = Path(project_dir)
    generate_rules(d, backend or _detect_backend(d))
    patch_react_navigation(d)
    from iotforge.features.project_mgmt import register_feature
    register_feature(d, "rules")
    console.print("\n[green]✓ Rules scaffold added![/green]")
    console.print("[dim]  backend/rules/ · frontend/src/pages/Rules.jsx[/dim]\n")


@add.command("scheduler")
@click.option("--project-dir", "-p", default=".", type=click.Path())
@click.option("--backend", type=click.Choice(["django","fastapi","node"], case_sensitive=False), default=None)
def add_scheduler(project_dir, backend):
    """Add recurring job and dispatch scheduler scaffolding."""
    from iotforge.features.advanced import generate_scheduler, patch_react_navigation
    d = Path(project_dir)
    generate_scheduler(d, backend or _detect_backend(d))
    patch_react_navigation(d)
    from iotforge.features.project_mgmt import register_feature
    register_feature(d, "scheduler")
    console.print("\n[green]✓ Scheduler scaffold added![/green]")
    console.print("[dim]  backend/scheduler/ · frontend/src/pages/Scheduler.jsx[/dim]\n")


@add.command("notifications")
@click.option("--project-dir", "-p", default=".", type=click.Path())
@click.option("--backend", type=click.Choice(["django","fastapi","node"], case_sensitive=False), default=None)
def add_notifications(project_dir, backend):
    """Add notification channels and event feed scaffolding."""
    from iotforge.features.advanced import generate_notifications, patch_react_navigation
    d = Path(project_dir)
    generate_notifications(d, backend or _detect_backend(d))
    patch_react_navigation(d)
    from iotforge.features.project_mgmt import register_feature
    register_feature(d, "notifications")
    console.print("\n[green]✓ Notifications scaffold added![/green]")
    console.print("[dim]  backend/notifications/ · frontend/src/pages/Notifications.jsx[/dim]\n")


@add.command("maps")
@click.option("--project-dir", "-p", default=".", type=click.Path())
@click.option("--backend", type=click.Choice(["django","fastapi","node"], case_sensitive=False), default=None)
def add_maps(project_dir, backend):
    """Add device maps and geofence scaffolding."""
    from iotforge.features.advanced import generate_maps, patch_react_navigation
    d = Path(project_dir)
    generate_maps(d, backend or _detect_backend(d))
    patch_react_navigation(d)
    from iotforge.features.project_mgmt import register_feature
    register_feature(d, "maps")
    console.print("\n[green]✓ Maps scaffold added![/green]")
    console.print("[dim]  backend/maps/ · frontend/src/pages/Maps.jsx[/dim]\n")


@add.command("webhooks")
@click.option("--project-dir", "-p", default=".", type=click.Path())
@click.option("--backend", type=click.Choice(["django","fastapi","node"], case_sensitive=False), default=None)
def add_webhooks(project_dir, backend):
    """Add outbound webhook and delivery tracking scaffolding."""
    from iotforge.features.advanced import generate_webhooks, patch_react_navigation
    d = Path(project_dir)
    generate_webhooks(d, backend or _detect_backend(d))
    patch_react_navigation(d)
    from iotforge.features.project_mgmt import register_feature
    register_feature(d, "webhooks")
    console.print("\n[green]✓ Webhooks scaffold added![/green]")
    console.print("[dim]  backend/webhooks/ · frontend/src/pages/Webhooks.jsx[/dim]\n")


@add.command("audit")
@click.option("--project-dir", "-p", default=".", type=click.Path())
@click.option("--backend", type=click.Choice(["django","fastapi","node"], case_sensitive=False), default=None)
def add_audit(project_dir, backend):
    """Add audit logging scaffolding."""
    from iotforge.features.advanced import generate_audit, patch_react_navigation
    d = Path(project_dir)
    generate_audit(d, backend or _detect_backend(d))
    patch_react_navigation(d)
    from iotforge.features.project_mgmt import register_feature
    register_feature(d, "audit")
    console.print("\n[green]✓ Audit scaffold added![/green]")
    console.print("[dim]  backend/audit/ · frontend/src/pages/Audit.jsx[/dim]\n")


@add.command("maintenance")
@click.option("--project-dir", "-p", default=".", type=click.Path())
@click.option("--backend", type=click.Choice(["django","fastapi","node"], case_sensitive=False), default=None)
def add_maintenance(project_dir, backend):
    """Add maintenance plans and service log scaffolding."""
    from iotforge.features.advanced import generate_maintenance, patch_react_navigation
    d = Path(project_dir)
    generate_maintenance(d, backend or _detect_backend(d))
    patch_react_navigation(d)
    from iotforge.features.project_mgmt import register_feature
    register_feature(d, "maintenance")
    console.print("\n[green]✓ Maintenance scaffold added![/green]")
    console.print("[dim]  backend/maintenance/ · frontend/src/pages/Maintenance.jsx[/dim]\n")


@add.command("multi-tenant")
@click.option("--project-dir", "-p", default=".", type=click.Path())
@click.option("--backend", type=click.Choice(["django","fastapi","node"], case_sensitive=False), default=None)
def add_multitenant(project_dir, backend):
    """Add organization and tenant membership scaffolding."""
    from iotforge.features.advanced import generate_multitenant, patch_react_navigation
    d = Path(project_dir)
    generate_multitenant(d, backend or _detect_backend(d))
    patch_react_navigation(d)
    from iotforge.features.project_mgmt import register_feature
    register_feature(d, "multi-tenant")
    console.print("\n[green]✓ Multi-tenant scaffold added![/green]")
    console.print("[dim]  backend/multitenant/ · frontend/src/pages/MultiTenant.jsx[/dim]\n")


@add.command("device-auth")
@click.option("--project-dir", "-p", default=".", type=click.Path())
@click.option("--backend", type=click.Choice(["django","fastapi","node"], case_sensitive=False), default=None)
def add_device_auth(project_dir, backend):
    """Add per-device credential management scaffolding."""
    from iotforge.features.advanced import generate_device_auth, patch_react_navigation
    d = Path(project_dir)
    generate_device_auth(d, backend or _detect_backend(d))
    patch_react_navigation(d)
    from iotforge.features.project_mgmt import register_feature
    register_feature(d, "device-auth")
    console.print("\n[green]✓ Device auth scaffold added![/green]")
    console.print("[dim]  backend/deviceauth/ · frontend/src/pages/DeviceAuth.jsx[/dim]\n")


@add.command("energy")
@click.option("--project-dir", "-p", default=".", type=click.Path())
@click.option("--backend", type=click.Choice(["django","fastapi","node"], case_sensitive=False), default=None)
def add_energy(project_dir, backend):
    """Add energy and power analytics scaffolding."""
    from iotforge.features.advanced import generate_energy, patch_react_navigation
    d = Path(project_dir)
    generate_energy(d, backend or _detect_backend(d))
    patch_react_navigation(d)
    from iotforge.features.project_mgmt import register_feature
    register_feature(d, "energy")
    console.print("\n[green]✓ Energy scaffold added![/green]")
    console.print("[dim]  backend/energy/ · frontend/src/pages/Energy.jsx[/dim]\n")


@add.command("backups")
@click.option("--project-dir", "-p", default=".", type=click.Path())
@click.option("--backend", type=click.Choice(["django","fastapi","node"], case_sensitive=False), default=None)
def add_backups(project_dir, backend):
    """Add backup job scaffolding."""
    from iotforge.features.advanced import generate_backups, patch_react_navigation
    d = Path(project_dir)
    generate_backups(d, backend or _detect_backend(d))
    patch_react_navigation(d)
    from iotforge.features.project_mgmt import register_feature
    register_feature(d, "backups")
    console.print("\n[green]✓ Backups scaffold added![/green]")
    console.print("[dim]  backend/backups/ · frontend/src/pages/Backups.jsx[/dim]\n")


@add.command("observability")
@click.option("--project-dir", "-p", default=".", type=click.Path())
@click.option("--backend", type=click.Choice(["django","fastapi","node"], case_sensitive=False), default=None)
def add_observability(project_dir, backend):
    """Add observability and metrics scaffolding."""
    from iotforge.features.advanced import generate_observability, patch_react_navigation
    d = Path(project_dir)
    generate_observability(d, backend or _detect_backend(d))
    patch_react_navigation(d)
    from iotforge.features.project_mgmt import register_feature
    register_feature(d, "observability")
    console.print("\n[green]✓ Observability scaffold added![/green]")
    console.print("[dim]  backend/observability/ · frontend/src/pages/Observability.jsx[/dim]\n")


@add.command("camera")
@click.option("--project-dir", "-p", default=".", type=click.Path())
@click.option("--backend", type=click.Choice(["django","fastapi","node"], case_sensitive=False), default=None)
def add_camera(project_dir, backend):
    """Add camera feed and snapshot scaffolding."""
    from iotforge.features.advanced import generate_camera, patch_react_navigation
    d = Path(project_dir)
    generate_camera(d, backend or _detect_backend(d))
    patch_react_navigation(d)
    from iotforge.features.project_mgmt import register_feature
    register_feature(d, "camera")
    console.print("\n[green]✓ Camera scaffold added![/green]")
    console.print("[dim]  backend/camera/ · frontend/src/pages/Camera.jsx[/dim]\n")


@add.command("billing")
@click.option("--project-dir", "-p", default=".", type=click.Path())
@click.option("--backend", type=click.Choice(["django","fastapi","node"], case_sensitive=False), default=None)
def add_billing(project_dir, backend):
    """Add billing plan and invoice scaffolding."""
    from iotforge.features.advanced import generate_billing, patch_react_navigation
    d = Path(project_dir)
    generate_billing(d, backend or _detect_backend(d))
    patch_react_navigation(d)
    from iotforge.features.project_mgmt import register_feature
    register_feature(d, "billing")
    console.print("\n[green]✓ Billing scaffold added![/green]")
    console.print("[dim]  backend/billing/ · frontend/src/pages/Billing.jsx[/dim]\n")


@add.command("sso")
@click.option("--project-dir", "-p", default=".", type=click.Path())
@click.option("--backend", type=click.Choice(["django","fastapi","node"], case_sensitive=False), default=None)
def add_sso(project_dir, backend):
    """Add single sign-on provider scaffolding."""
    from iotforge.features.advanced import generate_sso, patch_react_navigation
    d = Path(project_dir)
    generate_sso(d, backend or _detect_backend(d))
    patch_react_navigation(d)
    from iotforge.features.project_mgmt import register_feature
    register_feature(d, "sso")
    console.print("\n[green]✓ SSO scaffold added![/green]")
    console.print("[dim]  backend/sso/ · frontend/src/pages/SSO.jsx[/dim]\n")


@add.command("forecasting")
@click.option("--project-dir", "-p", default=".", type=click.Path())
@click.option("--backend", type=click.Choice(["django","fastapi","node"], case_sensitive=False), default=None)
def add_forecasting(project_dir, backend):
    """Add forecasting model scaffolding."""
    from iotforge.features.advanced import generate_forecasting, patch_react_navigation
    d = Path(project_dir)
    generate_forecasting(d, backend or _detect_backend(d))
    patch_react_navigation(d)
    from iotforge.features.project_mgmt import register_feature
    register_feature(d, "forecasting")
    console.print("\n[green]✓ Forecasting scaffold added![/green]")
    console.print("[dim]  backend/forecasting/ · frontend/src/pages/Forecasting.jsx[/dim]\n")


@add.command("provisioning")
@click.option("--project-dir", "-p", default=".", type=click.Path())
@click.option("--backend", type=click.Choice(["django","fastapi","node"], case_sensitive=False), default=None)
def add_provisioning(project_dir, backend):
    """Add device provisioning and claim-code scaffolding."""
    from iotforge.features.advanced import generate_provisioning, patch_react_navigation
    d = Path(project_dir)
    generate_provisioning(d, backend or _detect_backend(d))
    patch_react_navigation(d)
    from iotforge.features.project_mgmt import register_feature
    register_feature(d, "provisioning")
    console.print("\n[green]✓ Provisioning scaffold added![/green]")
    console.print("[dim]  backend/provisioning/ · frontend/src/pages/Provisioning.jsx[/dim]\n")


@add.command("secrets")
@click.option("--project-dir", "-p", default=".", type=click.Path())
@click.option("--backend", type=click.Choice(["django","fastapi","node"], case_sensitive=False), default=None)
def add_secrets(project_dir, backend):
    """Add secret reference and rotation scaffolding."""
    from iotforge.features.advanced import generate_secrets, patch_react_navigation
    d = Path(project_dir)
    generate_secrets(d, backend or _detect_backend(d))
    patch_react_navigation(d)
    from iotforge.features.project_mgmt import register_feature
    register_feature(d, "secrets")
    console.print("\n[green]✓ Secrets scaffold added![/green]")
    console.print("[dim]  backend/secretsmgr/ · frontend/src/pages/Secrets.jsx[/dim]\n")


@add.command("classifier")
@click.option("--project-dir", "-p", default=".", type=click.Path())
@click.option("--backend", type=click.Choice(["django","fastapi","node"], case_sensitive=False), default=None)
def add_classifier(project_dir, backend):
    """Add event classification scaffolding."""
    from iotforge.features.advanced import generate_classifier, patch_react_navigation
    d = Path(project_dir)
    generate_classifier(d, backend or _detect_backend(d))
    patch_react_navigation(d)
    from iotforge.features.project_mgmt import register_feature
    register_feature(d, "classifier")
    console.print("\n[green]✓ Classifier scaffold added![/green]")
    console.print("[dim]  backend/classifier/ · frontend/src/pages/Classifier.jsx[/dim]\n")


@add.command("rootcause")
@click.option("--project-dir", "-p", default=".", type=click.Path())
@click.option("--backend", type=click.Choice(["django","fastapi","node"], case_sensitive=False), default=None)
def add_rootcause(project_dir, backend):
    """Add root cause analysis scaffolding."""
    from iotforge.features.advanced import generate_rootcause, patch_react_navigation
    d = Path(project_dir)
    generate_rootcause(d, backend or _detect_backend(d))
    patch_react_navigation(d)
    from iotforge.features.project_mgmt import register_feature
    register_feature(d, "rootcause")
    console.print("\n[green]✓ Root cause scaffold added![/green]")
    console.print("[dim]  backend/rootcause/ · frontend/src/pages/RootCause.jsx[/dim]\n")


@add.command("digitaltwin")
@click.option("--project-dir", "-p", default=".", type=click.Path())
@click.option("--backend", type=click.Choice(["django","fastapi","node"], case_sensitive=False), default=None)
def add_digitaltwin(project_dir, backend):
    """Add digital twin simulation scaffolding."""
    from iotforge.features.advanced import generate_digitaltwin, patch_react_navigation
    d = Path(project_dir)
    generate_digitaltwin(d, backend or _detect_backend(d))
    patch_react_navigation(d)
    from iotforge.features.project_mgmt import register_feature
    register_feature(d, "digitaltwin")
    console.print("\n[green]✓ Digital twin scaffold added![/green]")
    console.print("[dim]  backend/digitaltwin/ · frontend/src/pages/DigitalTwin.jsx[/dim]\n")


@add.command("timeseries")
@click.option("--project-dir", "-p", default=".", type=click.Path())
@click.option("--backend", type=click.Choice(["django","fastapi","node"], case_sensitive=False), default=None)
def add_timeseries(project_dir, backend):
    """Add timeseries retention and bucket scaffolding."""
    from iotforge.features.advanced import generate_timeseries, patch_react_navigation
    d = Path(project_dir)
    generate_timeseries(d, backend or _detect_backend(d))
    patch_react_navigation(d)
    from iotforge.features.project_mgmt import register_feature
    register_feature(d, "timeseries")
    console.print("\n[green]✓ Timeseries scaffold added![/green]")
    console.print("[dim]  backend/timeseries/ · frontend/src/pages/Timeseries.jsx[/dim]\n")


@add.command("notebooks")
@click.option("--project-dir", "-p", default=".", type=click.Path())
@click.option("--backend", type=click.Choice(["django","fastapi","node"], case_sensitive=False), default=None)
def add_notebooks(project_dir, backend):
    """Add notebook registry and execution scaffolding."""
    from iotforge.features.advanced import generate_notebooks, patch_react_navigation
    d = Path(project_dir)
    generate_notebooks(d, backend or _detect_backend(d))
    patch_react_navigation(d)
    from iotforge.features.project_mgmt import register_feature
    register_feature(d, "notebooks")
    console.print("\n[green]✓ Notebooks scaffold added![/green]")
    console.print("[dim]  backend/notebooks/ · frontend/src/pages/Notebooks.jsx[/dim]\n")


@add.command("hardening")
@click.option("--project-dir", "-p", default=".", type=click.Path())
@click.option("--backend", type=click.Choice(["django","fastapi","node"], case_sensitive=False), default=None)
def add_hardening(project_dir, backend):
    """Add security hardening scaffolding."""
    from iotforge.features.advanced import generate_hardening, patch_react_navigation
    d = Path(project_dir)
    generate_hardening(d, backend or _detect_backend(d))
    patch_react_navigation(d)
    from iotforge.features.project_mgmt import register_feature
    register_feature(d, "hardening")
    console.print("\n[green]✓ Hardening scaffold added![/green]")
    console.print("[dim]  backend/hardening/ · frontend/src/pages/Hardening.jsx[/dim]\n")


@add.command("mobile")
@click.option("--project-dir", "-p", default=".", type=click.Path())
def add_mobile(project_dir):
    """Add Expo mobile app scaffolding."""
    from iotforge.features.advanced import generate_mobile
    d = Path(project_dir)
    generate_mobile(d)
    from iotforge.features.project_mgmt import register_feature
    register_feature(d, "mobile")
    console.print("\n[green]✓ Mobile scaffold added![/green]")
    console.print("[dim]  mobile/App.js · mobile/package.json[/dim]\n")


@add.command("storybook")
@click.option("--project-dir", "-p", default=".", type=click.Path())
def add_storybook(project_dir):
    """Add Storybook configuration scaffolding."""
    from iotforge.features.advanced import generate_storybook
    d = Path(project_dir)
    generate_storybook(d)
    from iotforge.features.project_mgmt import register_feature
    register_feature(d, "storybook")
    console.print("\n[green]✓ Storybook scaffold added![/green]")
    console.print("[dim]  .storybook/main.js · frontend/src/stories/Dashboard.stories.jsx[/dim]\n")


@add.command("k8s")
@click.option("--project-dir", "-p", default=".", type=click.Path())
@click.option("--backend", type=click.Choice(["django","fastapi","node"], case_sensitive=False), default=None)
def add_k8s(project_dir, backend):
    """Add Kubernetes deployment scaffolding."""
    from iotforge.features.advanced import generate_k8s
    d = Path(project_dir)
    generate_k8s(d, backend or _detect_backend(d))
    from iotforge.features.project_mgmt import register_feature
    register_feature(d, "k8s")
    console.print("\n[green]✓ Kubernetes scaffold added![/green]")
    console.print("[dim]  deploy/k8s/deployment.yaml · service.yaml · ingress.yaml[/dim]\n")


@add.command("seed")
@click.option("--project-dir", "-p", default=".", type=click.Path())
@click.option("--backend", type=click.Choice(["django","fastapi","node"], case_sensitive=False), default=None)
def add_seed(project_dir, backend):
    """Add demo seed data scaffolding."""
    from iotforge.features.advanced import generate_seed, patch_react_navigation
    d = Path(project_dir)
    generate_seed(d, backend or _detect_backend(d))
    patch_react_navigation(d)
    from iotforge.features.project_mgmt import register_feature
    register_feature(d, "seed")
    console.print("\n[green]✓ Seed data scaffold added![/green]")
    console.print("[dim]  demo/seed-data.json · frontend/src/pages/SeedData.jsx[/dim]\n")


@add.command("marketplace")
@click.option("--project-dir", "-p", default=".", type=click.Path())
def add_marketplace(project_dir):
    """Add plugin marketplace scaffolding."""
    from iotforge.features.advanced import generate_marketplace
    d = Path(project_dir)
    generate_marketplace(d)
    from iotforge.features.project_mgmt import register_feature
    register_feature(d, "marketplace")
    console.print("\n[green]✓ Marketplace scaffold added![/green]")
    console.print("[dim]  plugins/marketplace.json · frontend/src/pages/Marketplace.jsx[/dim]\n")


@cli.command()
@click.argument("feature")
@click.option("--project-dir", "-p", default=".", type=click.Path())
def remove(feature, project_dir):
    """Remove a generated feature scaffold from an existing project."""
    from iotforge.features.advanced_extras import remove_feature_scaffold
    from iotforge.features.project_mgmt import unregister_feature

    d = Path(project_dir)
    remove_feature_scaffold(d, feature)
    unregister_feature(d, feature)
    console.print(f"\n[green]✓ Removed feature scaffold:[/green] [cyan]{feature}[/cyan]\n")


@cli.command("list")
def project_list():
    """List all iotforge projects on this machine."""
    from iotforge.features.project_mgmt import cmd_list
    cmd_list(console)


@cli.command()
@click.option("--project-dir", "-p", default=".", type=click.Path())
def info(project_dir):
    """Show stack info for an iotforge project."""
    from iotforge.features.project_mgmt import cmd_info
    cmd_info(Path(project_dir), console)


@cli.command()
@click.option("--project-dir", "-p", default=".", type=click.Path())
def upgrade(project_dir):
    """Update boilerplate files without touching your custom code."""
    from iotforge.features.project_mgmt import cmd_upgrade
    cmd_upgrade(Path(project_dir), console)


# ══════════════════════════════════════════════════════════════════
# iotforge simulate
# ══════════════════════════════════════════════════════════════════

@cli.command()
@click.argument("project_name")
@click.option("--broker",   default="localhost", show_default=True, help="MQTT broker host.")
@click.option("--port",     default=1883,        show_default=True, help="MQTT broker port.", type=int)
@click.option("--count",    default=1,           show_default=True, help="Number of simulated devices.", type=int)
@click.option("--interval", default=5.0,         show_default=True, help="Publish interval in seconds.", type=float)
@click.option("--sensors",  default="",          help="Comma-separated list of sensors (e.g. dht22,bmp280).")
def simulate(project_name, broker, port, count, interval, sensors):
    """Stream fake sensor data to an MQTT broker (no hardware needed).

    \b
    Examples:
      iotforge simulate my-project
      iotforge simulate my-project --count 5 --sensors dht22,bmp280
      iotforge simulate my-project --broker 192.168.1.10 --interval 2
    """
    from iotforge.commands import cmd_simulate
    sensor_list = [s.strip() for s in sensors.split(",") if s.strip()]
    cmd_simulate(project_name, broker, port, count, interval, sensor_list)


# ══════════════════════════════════════════════════════════════════
# iotforge deploy
# ══════════════════════════════════════════════════════════════════

@cli.command()
@click.option("--target", type=click.Choice(list(DEPLOY_TARGETS.keys()), case_sensitive=False),
              default=None, help="Deployment target.")
@click.option("--project-dir", "-p", default=".", type=click.Path())
@click.option("--backend", type=click.Choice(list(BACKENDS.keys()), case_sensitive=False), default="django")
@click.option("--db",      type=click.Choice(list(DATABASES.keys()), case_sensitive=False), default="postgresql")
def deploy(target, project_dir, backend, db):
    """Generate deployment configuration files.

    \b
    Targets:
      railway   Railway.app (easiest, free tier)
      flyio     Fly.io (Docker-based)
      aws       AWS IoT Core + EC2/ECS
      vps       Self-hosted VPS (nginx + systemd)

    \b
    Examples:
      iotforge deploy --target railway
      iotforge deploy --target vps --backend django --db postgresql
    """
    from iotforge.commands import cmd_deploy
    if not target:
        target = _prompt("Deploy target", list(DEPLOY_TARGETS.keys()), "railway")
    cmd_deploy(target, Path(project_dir), backend, db)


# ══════════════════════════════════════════════════════════════════
# iotforge doctor
# ══════════════════════════════════════════════════════════════════

@cli.command()
@click.option("--fix", is_flag=True, help="Write a suggested install script for missing tools.")
def doctor(fix):
    """Check system dependencies for iotforge.

    Verifies: Python, Node.js, Docker, PlatformIO, mosquitto, gh CLI, git.
    """
    from iotforge.commands import cmd_doctor
    cmd_doctor(fix=fix)


# ══════════════════════════════════════════════════════════════════
# iotforge tui
# ══════════════════════════════════════════════════════════════════

@cli.command()
def tui():
    """Launch the interactive terminal UI scaffolder.

    Requires: pip install textual
    Pick your stack visually with a live project tree preview.
    """
    from iotforge.commands import cmd_tui
    cmd_tui()


# ══════════════════════════════════════════════════════════════════
# Info commands
# ══════════════════════════════════════════════════════════════════

@cli.command()
def boards():
    """List all supported microcontroller boards."""
    t = Table(title="Supported Boards", border_style="cyan", show_lines=True)
    t.add_column("Flag", style="cyan bold")
    t.add_column("Board")
    t.add_column("Platform")
    t.add_column("WiFi", justify="center")
    t.add_column("Notes", style="dim")
    for key, b in BOARDS.items():
        t.add_row(key, b["name"], b["platform"] or "linux", "✓" if b["has_wifi"] else "—",
                  "Python" if b["lang"] == "python" else "C++ / PlatformIO")
    console.print("\n", t, "\n")


@cli.command()
def stacks():
    """Show all supported stack options."""
    t = Table(title="Stack Options", border_style="cyan", show_lines=True)
    t.add_column("Layer", style="bold")
    t.add_column("Options")
    t.add_column("Default", style="dim")
    rows = [
        ("Board",    ", ".join(BOARDS.keys()),    "esp32"),
        ("Frontend", ", ".join(FRONTENDS),         "react"),
        ("Backend",  ", ".join(BACKENDS.keys()),   "django"),
        ("Database", ", ".join(DATABASES.keys()),  "postgresql"),
        ("Broker",   ", ".join(BROKERS.keys()),    "mosquitto"),
    ]
    for r in rows:
        t.add_row(*r)
    console.print("\n", t, "\n")


@cli.command()
def sensors():
    """List all supported sensors for iotforge add sensor."""
    t = Table(title="Supported Sensors", border_style="cyan", show_lines=True)
    t.add_column("Flag", style="cyan bold")
    t.add_column("Sensor")
    t.add_column("Type")
    t.add_column("Fields", style="dim")
    t.add_column("Library", style="dim")
    for key, s in SENSORS.items():
        t.add_row(key, s["name"], s["type"], ", ".join(s["fields"]), s["lib"] or "built-in")
    console.print("\n", t, "\n")


# ══════════════════════════════════════════════════════════════════
# Helpers
# ══════════════════════════════════════════════════════════════════

def _prompt(label: str, choices: list, default: str) -> str:
    opts = "  ".join(
        f"[bold cyan]{c}[/bold cyan]" if c == default else f"[dim]{c}[/dim]"
        for c in choices
    )
    console.print(f"[bold]{label}:[/bold] {opts}")
    val = click.prompt(f"  → {label}", default=default)
    while val not in choices:
        console.print(f"[red]Pick one of: {', '.join(choices)}[/red]")
        val = click.prompt(f"  → {label}", default=default)
    return val


def _print_next_steps(project_name: str, backend: str, frontend: str):
    console.print("\n[bold]Next steps:[/bold]")
    console.print(f"  [cyan]cd {project_name}[/cyan]")
    console.print("  [cyan]cp .env.example .env[/cyan]")
    console.print("  [cyan]docker compose up -d[/cyan]")
    if backend == "django":
        console.print("  [cyan]cd backend && pip install -r requirements.txt && python manage.py migrate[/cyan]")
    elif backend == "fastapi":
        console.print("  [cyan]cd backend && pip install -r requirements.txt && uvicorn main:app --reload[/cyan]")
    elif backend == "node":
        console.print("  [cyan]cd backend && npm install && npm run dev[/cyan]")
    if frontend == "react":
        console.print("  [cyan]cd frontend && npm install && npm run dev[/cyan]")
    console.print("  [cyan]Open firmware/ in PlatformIO → flash your board[/cyan]")
    console.print(f"\n  [dim]iotforge simulate {project_name}  ← test without hardware[/dim]")
    console.print("  [dim]iotforge doctor                  ← check your system[/dim]\n")


def _detect_backend(project_dir: Path) -> str:
    if (project_dir / "backend" / "manage.py").exists():
        return "django"
    if (project_dir / "backend" / "main.py").exists():
        return "fastapi"
    if (project_dir / "backend" / "package.json").exists():
        return "node"
    return "django"  # fallback


def main():
    cli()


if __name__ == "__main__":
    main()
