"""Advanced security feature generators — RBAC, authentication, SSO, secrets, hardening."""

from __future__ import annotations

from pathlib import Path

from ._patch import ensure_django_app, ensure_django_url, ensure_react_page, ensure_requirements


def generate_rbac(project_dir: Path, backend: str) -> None:
    """Generate role-based access control system."""
    if backend != "django":
        return
    app_dir = project_dir / "backend" / "rbac"
    app_dir.mkdir(parents=True, exist_ok=True)
    (app_dir / "__init__.py").write_text("", encoding="utf-8")
    (app_dir / "models.py").write_text(
        "from django.db import models\n\n"
        "class Role(models.Model):\n"
        "    name=models.CharField(max_length=100)\n"
        "    permissions=models.JSONField(default=list)\n"
        "class UserRole(models.Model):\n"
        "    user=models.ForeignKey('auth.User', on_delete=models.CASCADE)\n"
        "    role=models.ForeignKey(Role, on_delete=models.CASCADE)\n",
        encoding="utf-8"
    )
    (app_dir / "permissions.py").write_text(
        "# Role-based access control permissions\n\n"
        "PERMISSIONS = {\n"
        "    'view': ['view_device', 'view_reading', 'view_alert'],\n"
        "    'edit': ['edit_device', 'edit_reading', 'create_alert'],\n"
        "    'admin': ['delete_device', 'delete_reading', 'manage_users'],\n"
        "}\n",
        encoding="utf-8"
    )
    ensure_django_app(project_dir, "rbac")


def generate_device_auth(project_dir: Path, backend: str) -> None:
    """Generate device authentication and credential management."""
    if backend != "django":
        return
    app_dir = project_dir / "backend" / "deviceauth"
    app_dir.mkdir(parents=True, exist_ok=True)
    (app_dir / "__init__.py").write_text("", encoding="utf-8")
    (app_dir / "models.py").write_text(
        "from django.db import models\n\n"
        "class Device_Credential(models.Model):\n"
        "    device=models.OneToOneField('devices.Device', on_delete=models.CASCADE)\n"
        "    credential_type=models.CharField(max_length=50, choices=[('cert','Certificate'),('key','API Key')])\n"
        "    credential=models.TextField()\n"
        "    expires=models.DateTimeField(null=True)\n",
        encoding="utf-8"
    )
    ensure_django_app(project_dir, "deviceauth")


def generate_sso(project_dir: Path, backend: str) -> None:
    """Generate single sign-on integration."""
    if backend != "django":
        return
    app_dir = project_dir / "backend" / "sso"
    app_dir.mkdir(parents=True, exist_ok=True)
    (app_dir / "__init__.py").write_text("", encoding="utf-8")
    (app_dir / "models.py").write_text(
        "from django.db import models\n\n"
        "class SSO_Provider(models.Model):\n"
        "    name=models.CharField(max_length=100)\n"
        "    provider_type=models.CharField(max_length=50)\n"
        "    client_id=models.CharField(max_length=255)\n"
        "    enabled=models.BooleanField(default=True)\n",
        encoding="utf-8"
    )
    ensure_django_app(project_dir, "sso")


def generate_secrets(project_dir: Path, backend: str) -> None:
    """Generate secrets management system."""
    if backend != "django":
        return
    app_dir = project_dir / "backend" / "secretsmgr"
    app_dir.mkdir(parents=True, exist_ok=True)
    (app_dir / "__init__.py").write_text("", encoding="utf-8")
    (app_dir / "models.py").write_text(
        "from django.db import models\n\n"
        "class Secret(models.Model):\n"
        "    key=models.CharField(max_length=200, unique=True)\n"
        "    value_encrypted=models.TextField()\n"
        "    created_at=models.DateTimeField(auto_now_add=True)\n"
        "    rotated_at=models.DateTimeField(auto_now=True)\n",
        encoding="utf-8"
    )
    ensure_django_app(project_dir, "secretsmgr")


def generate_hardening(project_dir: Path, backend: str) -> None:
    """Generate security hardening and compliance checks."""
    if backend != "django":
        return
    app_dir = project_dir / "backend" / "hardening"
    app_dir.mkdir(parents=True, exist_ok=True)
    (app_dir / "__init__.py").write_text("", encoding="utf-8")
    (app_dir / "models.py").write_text(
        "from django.db import models\n\n"
        "class SecurityPolicy(models.Model):\n"
        "    name=models.CharField(max_length=200)\n"
        "    control=models.CharField(max_length=100)\n"
        "    status=models.CharField(max_length=50, choices=[('pass','Pass'),('fail','Fail')])\n"
        "class SecurityCheck(models.Model):\n"
        "    policy=models.ForeignKey(SecurityPolicy, on_delete=models.CASCADE)\n"
        "    check_name=models.CharField(max_length=200)\n"
        "    passed=models.BooleanField()\n",
        encoding="utf-8"
    )
    ensure_django_app(project_dir, "hardening")


__all__ = [
    "generate_rbac",
    "generate_device_auth",
    "generate_sso",
    "generate_secrets",
    "generate_hardening",
]
