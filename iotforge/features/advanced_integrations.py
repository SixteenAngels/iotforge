"""Advanced integrations feature generators — webhooks, maps, camera, billing, forecasting, provisioning."""

from __future__ import annotations

from pathlib import Path

from ._patch import ensure_django_app, ensure_react_page, ensure_requirements


def generate_webhooks(project_dir: Path, backend: str) -> None:
    """Generate webhook system for external integrations."""
    if backend != "django":
        return
    app_dir = project_dir / "backend" / "webhooks"
    app_dir.mkdir(parents=True, exist_ok=True)
    (app_dir / "__init__.py").write_text("", encoding="utf-8")
    (app_dir / "models.py").write_text(
        "from django.db import models\n\n"
        "class Webhook(models.Model):\n"
        "    url=models.URLField()\n"
        "    event=models.CharField(max_length=100)\n"
        "    enabled=models.BooleanField(default=True)\n"
        "    secret=models.CharField(max_length=255, blank=True)\n",
        encoding="utf-8"
    )
    ensure_django_app(project_dir, "webhooks")


def generate_maps(project_dir: Path, backend: str) -> None:
    """Generate geolocation and mapping for devices."""
    if backend != "django":
        return
    app_dir = project_dir / "backend" / "maps"
    app_dir.mkdir(parents=True, exist_ok=True)
    (app_dir / "__init__.py").write_text("", encoding="utf-8")
    (app_dir / "models.py").write_text(
        "from django.db import models\nfrom django.contrib.gis.db import models as gis_models\n\n"
        "class GeoLocation(models.Model):\n"
        "    device=models.OneToOneField('devices.Device', on_delete=models.CASCADE)\n"
        "    latitude=models.FloatField()\n"
        "    longitude=models.FloatField()\n"
        "    updated_at=models.DateTimeField(auto_now=True)\n",
        encoding="utf-8"
    )
    ensure_django_app(project_dir, "maps")
    ensure_react_page(project_dir, "Maps", "import { MapPin, NavigationIcon } from 'lucide-react';\n\nexport default function Maps() {\n  return (\n    <div className='space-y-6'>\n      <div className='flex items-center gap-3'>\n        <MapPin className='text-brand-400' size={32} />\n        <h1 className='text-3xl font-bold'>Device Map</h1>\n      </div>\n      <div className='rounded-lg bg-gray-900 border border-gray-800 p-6'>\n        <p className='text-gray-400'>Maps integration ready</p>\n      </div>\n    </div>\n  );\n}")


def generate_camera(project_dir: Path, backend: str) -> None:
    """Generate camera streaming and recording."""
    if backend != "django":
        return
    app_dir = project_dir / "backend" / "camera"
    app_dir.mkdir(parents=True, exist_ok=True)
    (app_dir / "__init__.py").write_text("", encoding="utf-8")
    (app_dir / "models.py").write_text(
        "from django.db import models\n\n"
        "class CameraStream(models.Model):\n"
        "    device=models.OneToOneField('devices.Device', on_delete=models.CASCADE)\n"
        "    stream_url=models.URLField()\n"
        "    encoding=models.CharField(max_length=50, default='h264')\n"
        "    bitrate=models.IntegerField(default=2500)\n",
        encoding="utf-8"
    )
    ensure_django_app(project_dir, "camera")
    ensure_react_page(project_dir, "Camera", "import { Camera, Video } from 'lucide-react';\n\nexport default function Camera() {\n  return (\n    <div className='space-y-6'>\n      <div className='flex items-center gap-3'>\n        <Camera className='text-brand-400' size={32} />\n        <h1 className='text-3xl font-bold'>Camera Feeds</h1>\n      </div>\n      <div className='rounded-lg bg-gray-900 border border-gray-800 p-6'>\n        <Video className='text-gray-500' size={48} />\n        <p className='text-gray-400 mt-2'>Video streaming ready</p>\n      </div>\n    </div>\n  );\n}")


def generate_billing(project_dir: Path, backend: str) -> None:
    """Generate billing and usage tracking."""
    if backend != "django":
        return
    app_dir = project_dir / "backend" / "billing"
    app_dir.mkdir(parents=True, exist_ok=True)
    (app_dir / "__init__.py").write_text("", encoding="utf-8")
    (app_dir / "models.py").write_text(
        "from django.db import models\n\n"
        "class UsageMetric(models.Model):\n"
        "    organization=models.ForeignKey('auth.Group', on_delete=models.CASCADE)\n"
        "    metric_type=models.CharField(max_length=100)\n"
        "    value=models.FloatField()\n"
        "    period=models.DateField()\n"
        "class Invoice(models.Model):\n"
        "    organization=models.ForeignKey('auth.Group', on_delete=models.CASCADE)\n"
        "    amount=models.DecimalField(max_digits=10, decimal_places=2)\n"
        "    issued_at=models.DateTimeField(auto_now_add=True)\n",
        encoding="utf-8"
    )
    ensure_django_app(project_dir, "billing")
    ensure_react_page(project_dir, "Billing", "import { DollarSign, CreditCard } from 'lucide-react';\n\nexport default function Billing() {\n  return (\n    <div className='space-y-6'>\n      <div className='flex items-center gap-3'>\n        <DollarSign className='text-brand-400' size={32} />\n        <h1 className='text-3xl font-bold'>Billing & Usage</h1>\n      </div>\n      <div className='rounded-lg bg-gray-900 border border-gray-800 p-6'>\n        <CreditCard className='text-gray-500' size={48} />\n        <p className='text-gray-400 mt-2'>Billing system ready</p>\n      </div>\n    </div>\n  );\n}")


def generate_forecasting(project_dir: Path, backend: str) -> None:
    """Generate predictive forecasting for sensor data."""
    if backend != "django":
        return
    app_dir = project_dir / "backend" / "forecasting"
    app_dir.mkdir(parents=True, exist_ok=True)
    (app_dir / "__init__.py").write_text("", encoding="utf-8")
    (app_dir / "models.py").write_text(
        "from django.db import models\n\n"
        "class Forecast(models.Model):\n"
        "    device=models.ForeignKey('devices.Device', on_delete=models.CASCADE)\n"
        "    field=models.CharField(max_length=100)\n"
        "    forecast_value=models.FloatField()\n"
        "    confidence=models.FloatField()\n"
        "    forecast_time=models.DateTimeField()\n",
        encoding="utf-8"
    )
    ensure_django_app(project_dir, "forecasting")
    ensure_react_page(project_dir, "Forecasts", "import { TrendingUp, LineChart } from 'lucide-react';\n\nexport default function Forecasts() {\n  return (\n    <div className='space-y-6'>\n      <div className='flex items-center gap-3'>\n        <TrendingUp className='text-brand-400' size={32} />\n        <h1 className='text-3xl font-bold'>Forecasts</h1>\n      </div>\n      <div className='rounded-lg bg-gray-900 border border-gray-800 p-6'>\n        <LineChart className='text-gray-500' size={48} />\n        <p className='text-gray-400 mt-2'>Predictive analytics ready</p>\n      </div>\n    </div>\n  );\n}")


def generate_provisioning(project_dir: Path, backend: str) -> None:
    """Generate device provisioning and onboarding."""
    if backend != "django":
        return
    app_dir = project_dir / "backend" / "provisioning"
    app_dir.mkdir(parents=True, exist_ok=True)
    (app_dir / "__init__.py").write_text("", encoding="utf-8")
    (app_dir / "models.py").write_text(
        "from django.db import models\n\n"
        "class ProvisioningQRCode(models.Model):\n"
        "    device=models.OneToOneField('devices.Device', on_delete=models.CASCADE)\n"
        "    qr_code_data=models.TextField()\n"
        "    expires_at=models.DateTimeField()\n"
        "    provisioned=models.BooleanField(default=False)\n",
        encoding="utf-8"
    )
    ensure_django_app(project_dir, "provisioning")
    ensure_react_page(project_dir, "Provisioning", "import { Plus, Zap, CheckCircle } from 'lucide-react';\n\nexport default function Provisioning() {\n  return (\n    <div className='space-y-6'>\n      <div className='flex items-center gap-3'>\n        <Zap className='text-brand-400' size={32} />\n        <h1 className='text-3xl font-bold'>Device Provisioning</h1>\n      </div>\n      <div className='rounded-lg bg-gray-900 border border-gray-800 p-6'>\n        <Plus className='text-gray-500' size={48} />\n        <p className='text-gray-400 mt-2'>Onboarding system ready</p>\n      </div>\n    </div>\n  );\n}")


__all__ = [
    "generate_webhooks",
    "generate_maps",
    "generate_camera",
    "generate_billing",
    "generate_forecasting",
    "generate_provisioning",
]
