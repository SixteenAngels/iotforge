"""Advanced operations feature generators — rules, scheduling, notifications, maintenance, audit, observability, backups."""

from __future__ import annotations

from pathlib import Path

from ._patch import ensure_django_app, ensure_django_url, ensure_react_page, ensure_requirements


def generate_rules(project_dir: Path, backend: str) -> None:
    """Generate rule engine for IoT device automation and triggers."""
    if backend != "django":
        return
    app_dir = project_dir / "backend" / "rules"
    (app_dir / "management" / "commands").mkdir(parents=True, exist_ok=True)
    (app_dir / "__init__.py").write_text("", encoding="utf-8")
    (app_dir / "models.py").write_text(
        "from django.db import models\n\n"
        "class Rule(models.Model):\n"
        "    name=models.CharField(max_length=200)\n"
        "    enabled=models.BooleanField(default=True)\n"
        "    trigger=models.JSONField()\n"
        "    actions=models.JSONField()\n"
        "    created_at=models.DateTimeField(auto_now_add=True)\n"
        "    updated_at=models.DateTimeField(auto_now=True)\n",
        encoding="utf-8"
    )
    (app_dir / "views.py").write_text(
        "from rest_framework import viewsets\nfrom .models import Rule\n"
        "class RuleViewSet(viewsets.ModelViewSet):\n"
        "    queryset=Rule.objects.all()\n",
        encoding="utf-8"
    )
    ensure_django_app(project_dir, "rules")


def generate_scheduler(project_dir: Path, backend: str) -> None:
    """Generate task scheduling for IoT devices and operations."""
    if backend != "django":
        return
    app_dir = project_dir / "backend" / "scheduler"
    app_dir.mkdir(parents=True, exist_ok=True)
    (app_dir / "__init__.py").write_text("", encoding="utf-8")
    (app_dir / "models.py").write_text(
        "from django.db import models\n\n"
        "class ScheduledTask(models.Model):\n"
        "    name=models.CharField(max_length=200)\n"
        "    schedule=models.CharField(max_length=100)\n"
        "    enabled=models.BooleanField(default=True)\n",
        encoding="utf-8"
    )
    ensure_django_app(project_dir, "scheduler")


def generate_notifications(project_dir: Path, backend: str) -> None:
    """Generate notification system for alerts and events."""
    if backend != "django":
        return
    app_dir = project_dir / "backend" / "notifications"
    app_dir.mkdir(parents=True, exist_ok=True)
    (app_dir / "__init__.py").write_text("", encoding="utf-8")
    (app_dir / "models.py").write_text(
        "from django.db import models\n\n"
        "class Notification(models.Model):\n"
        "    title=models.CharField(max_length=200)\n"
        "    message=models.TextField()\n"
        "    read=models.BooleanField(default=False)\n"
        "    created_at=models.DateTimeField(auto_now_add=True)\n",
        encoding="utf-8"
    )
    ensure_django_app(project_dir, "notifications")


def generate_maintenance(project_dir: Path, backend: str) -> None:
    """Generate device maintenance tracking and scheduling."""
    if backend != "django":
        return
    app_dir = project_dir / "backend" / "maintenance"
    app_dir.mkdir(parents=True, exist_ok=True)
    (app_dir / "__init__.py").write_text("", encoding="utf-8")
    (app_dir / "models.py").write_text(
        "from django.db import models\n\n"
        "class MaintenanceLog(models.Model):\n"
        "    device=models.ForeignKey('devices.Device', on_delete=models.CASCADE)\n"
        "    task=models.CharField(max_length=200)\n"
        "    completed_at=models.DateTimeField()\n",
        encoding="utf-8"
    )
    ensure_django_app(project_dir, "maintenance")


def generate_audit(project_dir: Path, backend: str) -> None:
    """Generate audit logging for compliance and security."""
    if backend != "django":
        return
    app_dir = project_dir / "backend" / "audit"
    app_dir.mkdir(parents=True, exist_ok=True)
    (app_dir / "__init__.py").write_text("", encoding="utf-8")
    (app_dir / "models.py").write_text(
        "from django.db import models\n\n"
        "class AuditLog(models.Model):\n"
        "    user=models.CharField(max_length=200)\n"
        "    action=models.CharField(max_length=200)\n"
        "    resource=models.CharField(max_length=200)\n"
        "    timestamp=models.DateTimeField(auto_now_add=True)\n",
        encoding="utf-8"
    )
    ensure_django_app(project_dir, "audit")


def generate_observability(project_dir: Path, backend: str) -> None:
    """Generate observability and monitoring for operations."""
    if backend != "django":
        return
    app_dir = project_dir / "backend" / "observability"
    app_dir.mkdir(parents=True, exist_ok=True)
    (app_dir / "__init__.py").write_text("", encoding="utf-8")
    (app_dir / "models.py").write_text(
        "from django.db import models\n\n"
        "class MetricSnapshot(models.Model):\n"
        "    metric_name=models.CharField(max_length=200)\n"
        "    value=models.FloatField()\n"
        "    timestamp=models.DateTimeField(auto_now_add=True)\n",
        encoding="utf-8"
    )
    ensure_django_app(project_dir, "observability")


def generate_backups(project_dir: Path, backend: str) -> None:
    """Generate backup and recovery system for data protection."""
    if backend != "django":
        return
    app_dir = project_dir / "backend" / "backups"
    app_dir.mkdir(parents=True, exist_ok=True)
    (app_dir / "__init__.py").write_text("", encoding="utf-8")
    (app_dir / "models.py").write_text(
        "from django.db import models\n\n"
        "class Backup(models.Model):\n"
        "    name=models.CharField(max_length=200)\n"
        "    created_at=models.DateTimeField(auto_now_add=True)\n"
        "    size_bytes=models.BigIntegerField(default=0)\n",
        encoding="utf-8"
    )
    ensure_django_app(project_dir, "backups")


__all__ = [
    "generate_rules",
    "generate_scheduler",
    "generate_notifications",
    "generate_maintenance",
    "generate_audit",
    "generate_observability",
    "generate_backups",
]
