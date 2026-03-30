"""Project management commands — list, info, upgrade."""

from pathlib import Path
from datetime import datetime
import json

REGISTRY_PATH = Path.home() / ".iotforge" / "projects.json"


def _load_registry() -> dict:
    if REGISTRY_PATH.exists():
        try:
            return json.loads(REGISTRY_PATH.read_text())
        except Exception:
            return {}
    return {}


def _save_registry(data: dict):
    REGISTRY_PATH.parent.mkdir(parents=True, exist_ok=True)
    REGISTRY_PATH.write_text(json.dumps(data, indent=2))


def register_project(config: dict, project_path: Path):
    """Called after scaffold — register project in local registry."""
    registry = _load_registry()
    key = str(project_path.resolve())
    registry[key] = {
        "project_name": config["project_name"],
        "path":         key,
        "board":        config.get("board",    "esp32"),
        "frontend":     config.get("frontend", "react"),
        "backend":      config.get("backend",  "django"),
        "db":           config.get("db",       "sqlite"),
        "broker":       config.get("broker",   "mosquitto"),
        "iotforge_ver": "0.1.0",
        "created_at":   datetime.now().isoformat(),
        "sensors":      config.get("sensors",  []),
        "features":     config.get("features", []),
    }
    _save_registry(registry)


def register_feature(project_path: Path, feature: str):
    """Update a registered project with an added feature."""
    registry = _load_registry()
    key = str(project_path.resolve())
    meta = registry.get(key) or _detect_from_files(project_path)
    if not meta:
        return

    features = list(meta.get("features", []))
    if feature not in features:
        features.append(feature)
    meta["features"] = features
    meta["path"] = key
    meta["project_name"] = meta.get("project_name", project_path.name)
    registry[key] = meta
    _save_registry(registry)


def unregister_feature(project_path: Path, feature: str):
    """Remove a feature from a registered project's metadata."""
    registry = _load_registry()
    key = str(project_path.resolve())
    meta = registry.get(key) or _detect_from_files(project_path)
    if not meta:
        return

    meta["features"] = [item for item in meta.get("features", []) if item != feature]
    meta["path"] = key
    meta["project_name"] = meta.get("project_name", project_path.name)
    registry[key] = meta
    _save_registry(registry)


def cmd_list(console):
    from rich.table import Table
    registry = _load_registry()

    if not registry:
        console.print("\n[dim]No projects found. Run [cyan]iotforge new <name>[/cyan] to create one.[/dim]\n")
        return

    t = Table(title=f"iotforge Projects ({len(registry)})", border_style="cyan", show_lines=True)
    t.add_column("Project",  style="bold cyan")
    t.add_column("Board",    style="dim")
    t.add_column("Backend")
    t.add_column("DB",       style="dim")
    t.add_column("Frontend", style="dim")
    t.add_column("Created",  style="dim")
    t.add_column("Path",     style="dim", no_wrap=True)

    for path, p in registry.items():
        exists = "✓" if Path(path).exists() else "[red]✗ missing[/red]"
        created = p.get("created_at", "")[:10]
        t.add_row(
            p["project_name"],
            p.get("board",    "?"),
            p.get("backend",  "?"),
            p.get("db",       "?"),
            p.get("frontend", "?"),
            created,
            f"{path} {exists}",
        )
    console.print("\n", t, "\n")


def cmd_info(project_dir: Path, console):
    from rich.panel import Panel
    from rich.table import Table

    # Try registry first
    registry = _load_registry()
    key      = str(project_dir.resolve())
    meta     = registry.get(key)

    # Fall back to reading project files
    if not meta:
        meta = _detect_from_files(project_dir)

    if not meta:
        console.print(f"[yellow]No iotforge project found at {project_dir}[/yellow]")
        console.print("[dim]Run iotforge info from your project root.[/dim]")
        return

    t = Table.grid(padding=(0, 2))
    t.add_column(style="dim")
    t.add_column(style="bold cyan")

    rows = [
        ("Project",     meta.get("project_name", project_dir.name)),
        ("Board",       meta.get("board",    "?")),
        ("Frontend",    meta.get("frontend", "?")),
        ("Backend",     meta.get("backend",  "?")),
        ("Database",    meta.get("db",       "?")),
        ("Broker",      meta.get("broker",   "?")),
        ("Sensors",     ", ".join(meta.get("sensors", [])) or "none"),
        ("Features",    ", ".join(meta.get("features", [])) or "none"),
        ("iotforge",    meta.get("iotforge_ver", "?")),
        ("Created",     meta.get("created_at", "?")[:10]),
        ("Path",        str(project_dir.resolve())),
    ]
    for k, v in rows:
        t.add_row(k, v)

    console.print("\n", Panel(t, title=f"[bold green]{meta.get('project_name','Project')} — Info[/bold green]", border_style="green"), "\n")


def cmd_upgrade(project_dir: Path, console):
    """Update boilerplate files without touching custom code."""
    from rich.table import Table
    import hashlib

    registry = _load_registry()
    key      = str(project_dir.resolve())
    meta     = registry.get(key) or _detect_from_files(project_dir)

    if not meta:
        console.print("[yellow]Cannot detect project stack. Run from project root.[/yellow]")
        return

    console.print(f"\n[bold]iotforge upgrade[/bold] — checking [cyan]{meta.get('project_name', project_dir.name)}[/cyan]\n")

    # Files that are safe to upgrade (pure boilerplate, no user code)
    UPGRADEABLE = [
        ".gitignore",
        "Makefile",
        "docker-compose.yml",
        "mqtt/topics.md",
        "mqtt/mosquitto.conf",
        "backend/Dockerfile",
        ".github/workflows/backend-ci.yml",
        ".github/workflows/frontend-ci.yml",
    ]

    t = Table(border_style="gray50", show_header=True, padding=(0, 2))
    t.add_column("File")
    t.add_column("Status")

    updated = skipped = 0
    for rel in UPGRADEABLE:
        fp = project_dir / rel
        if not fp.exists():
            t.add_row(rel, "[dim]not present[/dim]")
            continue

        # Compare with freshly generated version
        new_content = _regenerate_file(rel, meta, project_dir)
        if new_content is None:
            t.add_row(rel, "[dim]skip (no template)[/dim]")
            continue

        current_hash = hashlib.md5(fp.read_bytes()).hexdigest()
        new_hash     = hashlib.md5(new_content.encode()).hexdigest()

        if current_hash == new_hash:
            t.add_row(rel, "[green]up to date[/green]")
            skipped += 1
        else:
            fp.write_text(new_content)
            t.add_row(rel, "[cyan]updated[/cyan]")
            updated += 1

    console.print(t)
    console.print(f"\n[green]{updated} files updated[/green], {skipped} already current.\n")
    if updated:
        console.print("[dim]Your custom code (models, views, components) was not touched.[/dim]\n")


def _regenerate_file(rel: str, meta: dict, project_dir: Path) -> str | None:
    """Return freshly generated content for a boilerplate file."""

    if rel == ".gitignore":
        return """\
__pycache__/
*.py[cod]
*.egg-info/
dist/ build/ .venv/ venv/
node_modules/ .next/
.env .env.*
!.env.example
*.sqlite3
staticfiles/ media/
firmware/.pio/ firmware/.pioenvs/
.docker/
.vscode/ .idea/ *.swp
.DS_Store Thumbs.db
tls/certs/*.key tls/certs/*.crt
"""
    if rel == "Makefile":
        backend = meta.get("backend", "django")
        be_start = {
            "django":  "cd backend && python manage.py migrate && daphne config.asgi:application",
            "fastapi": "cd backend && uvicorn main:app --reload",
            "node":    "cd backend && npm install && npm run dev",
        }.get(backend, "")
        name = meta.get("project_name", "project")
        return f"""\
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
\tiotforge simulate {name} --count 2

doctor:
\tiotforge doctor
"""
    return None


def _detect_from_files(project_dir: Path) -> dict | None:
    """Guess project stack from file system."""
    if not project_dir.exists():
        return None

    backend = "django"  if (project_dir / "backend" / "manage.py").exists() \
         else "fastapi" if (project_dir / "backend" / "main.py").exists() \
         else "node"    if (project_dir / "backend" / "package.json").exists() \
         else "unknown"

    has_react   = (project_dir / "frontend" / "package.json").exists()
    (project_dir / "firmware").exists()
    is_rpi      = (project_dir / "firmware" / "main.py").exists()

    board = "raspberry-pi" if is_rpi else "esp32"

    features = []
    feature_markers = {
        "ota": project_dir / "backend" / "ota",
        "alerts": project_dir / "backend" / "alerts",
        "grafana": project_dir / "frontend" / "src" / "pages" / "Grafana.jsx",
        "display": project_dir / "firmware" / "include" / "display.h",
        "anomaly": project_dir / "backend" / "anomaly",
        "fleet": project_dir / "backend" / "fleet",
        "shadow": project_dir / "backend" / "shadow",
        "export": project_dir / "backend" / "export",
        "rbac": project_dir / "backend" / "rbac",
        "rules": project_dir / "backend" / "rules",
        "scheduler": project_dir / "backend" / "scheduler",
        "notifications": project_dir / "backend" / "notifications",
        "maps": project_dir / "backend" / "maps",
        "webhooks": project_dir / "backend" / "webhooks",
        "audit": project_dir / "backend" / "audit",
        "maintenance": project_dir / "backend" / "maintenance",
        "multi-tenant": project_dir / "backend" / "multitenant",
        "device-auth": project_dir / "backend" / "deviceauth",
        "energy": project_dir / "backend" / "energy",
        "backups": project_dir / "backend" / "backups",
        "observability": project_dir / "backend" / "observability",
        "camera": project_dir / "backend" / "camera",
        "billing": project_dir / "backend" / "billing",
        "sso": project_dir / "backend" / "sso",
        "forecasting": project_dir / "backend" / "forecasting",
        "provisioning": project_dir / "backend" / "provisioning",
        "secrets": project_dir / "backend" / "secretsmgr",
        "classifier": project_dir / "backend" / "classifier",
        "rootcause": project_dir / "backend" / "rootcause",
        "digitaltwin": project_dir / "backend" / "digitaltwin",
        "timeseries": project_dir / "backend" / "timeseries",
        "notebooks": project_dir / "backend" / "notebooks",
        "hardening": project_dir / "backend" / "hardening",
        "mobile": project_dir / "mobile" / "package.json",
        "storybook": project_dir / ".storybook" / "main.js",
        "k8s": project_dir / "deploy" / "k8s" / "deployment.yaml",
        "seed": project_dir / "demo" / "seed-data.json",
        "marketplace": project_dir / "plugins" / "marketplace.json",
        "e2e": project_dir / "e2e" / "playwright.config.js",
        "lora": project_dir / "firmware" / "src" / "lora.cpp",
        "docs": project_dir / "docs" / "openapi.yaml",
    }
    for name, marker in feature_markers.items():
        if marker.exists():
            features.append(name)

    return {
        "project_name": project_dir.name,
        "board":        board,
        "frontend":     "react" if has_react else "none",
        "backend":      backend,
        "db":           "unknown",
        "broker":       "mosquitto",
        "sensors":      [],
        "features":     features,
        "iotforge_ver": "?",
        "created_at":   "?",
    }
