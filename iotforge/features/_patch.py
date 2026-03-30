"""Helpers for patching generated projects with add-on features."""

from __future__ import annotations

from pathlib import Path


def append_once(path: Path, content: str, marker: str | None = None) -> None:
    if not path.exists():
        return
    text = path.read_text(encoding="utf-8")
    needle = marker or content
    if needle in text:
        return
    suffix = "" if text.endswith("\n") else "\n"
    path.write_text(f"{text}{suffix}{content}", encoding="utf-8")


def ensure_django_app(project_dir: Path, app_name: str) -> None:
    settings = project_dir / "backend" / "config" / "settings.py"
    if not settings.exists():
        return
    text = settings.read_text(encoding="utf-8")
    if f'"{app_name}"' in text:
        return
    anchor = '    "devices",'
    if anchor in text:
        settings.write_text(text.replace(anchor, f'{anchor}\n    "{app_name}",', 1), encoding="utf-8")


def ensure_django_url(project_dir: Path, route: str, include_target: str) -> None:
    urls = project_dir / "backend" / "config" / "urls.py"
    if not urls.exists():
        return
    text = urls.read_text(encoding="utf-8")
    line = f'    path("{route}", include("{include_target}")),\n'
    if line in text:
        return
    if "from django.urls import path, include" not in text:
        text = text.replace("from django.urls import path\n", "from django.urls import path, include\n")
    marker = "]\n"
    if marker in text:
        parts = text.rsplit(marker, 1)
        text = f"{parts[0]}{line}{marker}{parts[1]}"
        urls.write_text(text, encoding="utf-8")


def ensure_requirements(project_dir: Path, *packages: str) -> None:
    reqs = project_dir / "backend" / "requirements.txt"
    if not reqs.exists():
        return
    text = reqs.read_text(encoding="utf-8")
    additions = [pkg for pkg in packages if pkg not in text]
    if not additions:
        return
    suffix = "" if text.endswith("\n") else "\n"
    reqs.write_text(f"{text}{suffix}{'\n'.join(additions)}\n", encoding="utf-8")


def ensure_react_page(project_dir: Path, page_name: str, content: str) -> None:
    pages = project_dir / "frontend" / "src" / "pages"
    if pages.exists():
        (pages / f"{page_name}.jsx").write_text(content, encoding="utf-8")


def ensure_react_app_route(project_dir: Path, import_line: str, route_line: str) -> None:
    app = project_dir / "frontend" / "src" / "App.jsx"
    if not app.exists():
        return
    text = app.read_text(encoding="utf-8")
    if import_line not in text:
        text = text.replace('import Login from "./pages/Login";\n', f'import Login from "./pages/Login";\n{import_line}\n')
    fallback_markers = [
        '        <Route path="*"           element={<Navigate to="/" />} />',
        '        <Route path="*" element={<Navigate to="/" />} />',
    ]
    if route_line not in text:
        for marker in fallback_markers:
            if marker in text:
                text = text.replace(marker, f"{route_line}\n{marker}", 1)
                break
    app.write_text(text, encoding="utf-8")


def ensure_react_nav_item(project_dir: Path, nav_line: str) -> None:
    layout = project_dir / "frontend" / "src" / "components" / "Layout.jsx"
    if not layout.exists():
        return
    text = layout.read_text(encoding="utf-8")
    import_new = 'import { Activity, Archive, Bell, Boxes, Building2, Camera, Clock3, CloudCog, Cpu, CreditCard, Database, Download, FileText, Gauge, KeyRound, LayoutDashboard, LockKeyhole, LogOut, Map, Puzzle, Shield, TrendingUp, Webhook, Wifi, Workflow, Wrench } from "lucide-react";\n'
    for line in text.splitlines(keepends=True):
        if 'from "lucide-react";' in line and line != import_new:
            text = text.replace(line, import_new, 1)
            break
    if nav_line in text:
        layout.write_text(text, encoding="utf-8")
        return
    marker = '    { to: "/anomalies", label: "Anomalies", icon: Activity },\n'
    if marker in text:
        text = text.replace(marker, marker + nav_line + "\n", 1)
    elif "  ];" in text:
        text = text.replace("  ];", f"{nav_line}\n  ];", 1)
    layout.write_text(text, encoding="utf-8")


def remove_django_app(project_dir: Path, app_name: str) -> None:
    settings = project_dir / "backend" / "config" / "settings.py"
    if not settings.exists():
        return
    text = settings.read_text(encoding="utf-8")
    text = text.replace(f'    "{app_name}",\n', "")
    settings.write_text(text, encoding="utf-8")


def remove_django_url(project_dir: Path, route: str, include_target: str) -> None:
    urls = project_dir / "backend" / "config" / "urls.py"
    if not urls.exists():
        return
    text = urls.read_text(encoding="utf-8")
    text = text.replace(f'    path("{route}", include("{include_target}")),\n', "")
    urls.write_text(text, encoding="utf-8")


def remove_react_app_route(project_dir: Path, import_line: str, route_line: str) -> None:
    app = project_dir / "frontend" / "src" / "App.jsx"
    if not app.exists():
        return
    text = app.read_text(encoding="utf-8")
    text = text.replace(f"{import_line}\n", "")
    text = text.replace(f"{route_line}\n", "")
    app.write_text(text, encoding="utf-8")


def remove_react_nav_item(project_dir: Path, nav_line: str) -> None:
    layout = project_dir / "frontend" / "src" / "components" / "Layout.jsx"
    if not layout.exists():
        return
    text = layout.read_text(encoding="utf-8")
    text = text.replace(f"{nav_line}\n", "")
    layout.write_text(text, encoding="utf-8")
