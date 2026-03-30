"""Advanced admin feature generators — multitenant support and platform administration."""

from __future__ import annotations

from pathlib import Path

from ._patch import ensure_django_app, ensure_react_page, ensure_requirements


def generate_multitenant(project_dir: Path, backend: str) -> None:
    """Generate multi-tenant support for SaaS deployments."""
    if backend != "django":
        return
    app_dir = project_dir / "backend" / "multitenant"
    app_dir.mkdir(parents=True, exist_ok=True)
    (app_dir / "__init__.py").write_text("", encoding="utf-8")
    (app_dir / "models.py").write_text(
        "from django.db import models\n\n"
        "class Tenant(models.Model):\n"
        "    name=models.CharField(max_length=200)\n"
        "    slug=models.SlugField(unique=True)\n"
        "    subscription_tier=models.CharField(max_length=50, choices=[('free','Free'),('pro','Pro'),('enterprise','Enterprise')])\n"
        "    created_at=models.DateTimeField(auto_now_add=True)\n"
        "    is_active=models.BooleanField(default=True)\n",
        encoding="utf-8"
    )
    ensure_django_app(project_dir, "multitenant")
    ensure_react_page(project_dir, "Tenants", "import { Building2, Users } from 'lucide-react';\n\nexport default function Tenants() {\n  return (\n    <div className='space-y-6'>\n      <div className='flex items-center gap-3'>\n        <Building2 className='text-brand-400' size={32} />\n        <h1 className='text-3xl font-bold'>Tenant Management</h1>\n      </div>\n      <div className='rounded-lg bg-gray-900 border border-gray-800 p-6'>\n        <Users className='text-gray-500' size={48} />\n        <p className='text-gray-400 mt-2'>Multi-tenant SaaS ready</p>\n      </div>\n    </div>\n  );\n}")


def generate_admin_dashboard(project_dir: Path, backend: str) -> None:
    """Generate admin dashboard and platform management tools."""
    if backend != "django":
        return
    app_dir = project_dir / "backend" / "admin_dashboard"
    app_dir.mkdir(parents=True, exist_ok=True)
    (app_dir / "__init__.py").write_text("", encoding="utf-8")
    (app_dir / "models.py").write_text(
        "from django.db import models\n\n"
        "class AdminLog(models.Model):\n"
        "    admin_user=models.ForeignKey('auth.User', on_delete=models.CASCADE)\n"
        "    action=models.CharField(max_length=200)\n"
        "    target=models.CharField(max_length=200)\n"
        "    timestamp=models.DateTimeField(auto_now_add=True)\n"
        "class SystemHealth(models.Model):\n"
        "    metric_name=models.CharField(max_length=100)\n"
        "    value=models.JSONField()\n"
        "    checked_at=models.DateTimeField(auto_now=True)\n",
        encoding="utf-8"
    )
    ensure_django_app(project_dir, "admin_dashboard")
    ensure_react_page(project_dir, "AdminPanel", "import { Settings, BarChart3, AlertTriangle } from 'lucide-react';\n\nexport default function AdminPanel() {\n  return (\n    <div className='space-y-6'>\n      <div className='flex items-center gap-3'>\n        <Settings className='text-brand-400' size={32} />\n        <h1 className='text-3xl font-bold'>Admin Panel</h1>\n      </div>\n      <div className='grid gap-4 md:grid-cols-3'>\n        <div className='rounded-lg bg-gray-900 border border-gray-800 p-6'>\n          <BarChart3 className='text-brand-400' size={32} />\n          <p className='mt-2 font-semibold'>System Stats</p>\n        </div>\n        <div className='rounded-lg bg-gray-900 border border-gray-800 p-6'>\n          <AlertTriangle className='text-yellow-500' size={32} />\n          <p className='mt-2 font-semibold'>Health Status</p>\n        </div>\n        <div className='rounded-lg bg-gray-900 border border-gray-800 p-6'>\n          <Settings className='text-gray-500' size={32} />\n          <p className='mt-2 font-semibold'>Configuration</p>\n        </div>\n      </div>\n    </div>\n  );\n}")


__all__ = [
    "generate_multitenant",
    "generate_admin_dashboard",
]
