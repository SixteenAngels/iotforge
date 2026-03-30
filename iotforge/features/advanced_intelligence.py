"""Advanced intelligence feature generators — classifier, rootcause, digitaltwin, timeseries, notebooks."""

from __future__ import annotations

from pathlib import Path

from ._patch import ensure_django_app, ensure_react_page, ensure_requirements


def generate_classifier(project_dir: Path, backend: str) -> None:
    """Generate ML-based device classification."""
    if backend != "django":
        return
    app_dir = project_dir / "backend" / "classifier"
    app_dir.mkdir(parents=True, exist_ok=True)
    (app_dir / "__init__.py").write_text("", encoding="utf-8")
    (app_dir / "models.py").write_text(
        "from django.db import models\n\n"
        "class ClassificationModel(models.Model):\n"
        "    name=models.CharField(max_length=200)\n"
        "    model_type=models.CharField(max_length=100)\n"
        "    accuracy=models.FloatField()\n"
        "    trained_at=models.DateTimeField(auto_now_add=True)\n"
        "class Prediction(models.Model):\n"
        "    device=models.ForeignKey('devices.Device', on_delete=models.CASCADE)\n"
        "    predicted_class=models.CharField(max_length=100)\n"
        "    confidence=models.FloatField()\n",
        encoding="utf-8"
    )
    ensure_django_app(project_dir, "classifier")
    ensure_react_page(project_dir, "Classification", "import { Brain, Scan } from 'lucide-react';\n\nexport default function Classification() {\n  return (\n    <div className='space-y-6'>\n      <div className='flex items-center gap-3'>\n        <Brain className='text-brand-400' size={32} />\n        <h1 className='text-3xl font-bold'>ML Classification</h1>\n      </div>\n      <div className='rounded-lg bg-gray-900 border border-gray-800 p-6'>\n        <Scan className='text-gray-500' size={48} />\n        <p className='text-gray-400 mt-2'>Classification model ready</p>\n      </div>\n    </div>\n  );\n}")


def generate_rootcause(project_dir: Path, backend: str) -> None:
    """Generate root cause analysis for failures."""
    if backend != "django":
        return
    app_dir = project_dir / "backend" / "rootcause"
    app_dir.mkdir(parents=True, exist_ok=True)
    (app_dir / "__init__.py").write_text("", encoding="utf-8")
    (app_dir / "models.py").write_text(
        "from django.db import models\n\n"
        "class FailureAnalysis(models.Model):\n"
        "    incident_id=models.CharField(max_length=100, unique=True)\n"
        "    probable_causes=models.JSONField()\n"
        "    confidence_scores=models.JSONField()\n"
        "    analyzed_at=models.DateTimeField(auto_now_add=True)\n",
        encoding="utf-8"
    )
    ensure_django_app(project_dir, "rootcause")
    ensure_react_page(project_dir, "RootCause", "import { AlertCircle, Search } from 'lucide-react';\n\nexport default function RootCause() {\n  return (\n    <div className='space-y-6'>\n      <div className='flex items-center gap-3'>\n        <AlertCircle className='text-brand-400' size={32} />\n        <h1 className='text-3xl font-bold'>Root Cause Analysis</h1>\n      </div>\n      <div className='rounded-lg bg-gray-900 border border-gray-800 p-6'>\n        <Search className='text-gray-500' size={48} />\n        <p className='text-gray-400 mt-2'>Failure analysis ready</p>\n      </div>\n    </div>\n  );\n}")


def generate_digitaltwin(project_dir: Path, backend: str) -> None:
    """Generate digital twin simulation."""
    if backend != "django":
        return
    app_dir = project_dir / "backend" / "digitaltwin"
    app_dir.mkdir(parents=True, exist_ok=True)
    (app_dir / "__init__.py").write_text("", encoding="utf-8")
    (app_dir / "models.py").write_text(
        "from django.db import models\n\n"
        "class DigitalTwin(models.Model):\n"
        "    physical_device=models.OneToOneField('devices.Device', on_delete=models.CASCADE)\n"
        "    twin_state=models.JSONField()\n"
        "    simulation_config=models.JSONField()\n"
        "    synced_at=models.DateTimeField(auto_now=True)\n",
        encoding="utf-8"
    )
    ensure_django_app(project_dir, "digitaltwin")
    ensure_react_page(project_dir, "DigitalTwin", "import { Cpu, Radio } from 'lucide-react';\n\nexport default function DigitalTwin() {\n  return (\n    <div className='space-y-6'>\n      <div className='flex items-center gap-3'>\n        <Cpu className='text-brand-400' size={32} />\n        <h1 className='text-3xl font-bold'>Digital Twin</h1>\n      </div>\n      <div className='rounded-lg bg-gray-900 border border-gray-800 p-6'>\n        <Radio className='text-gray-500' size={48} />\n        <p className='text-gray-400 mt-2'>Virtual device simulation ready</p>\n      </div>\n    </div>\n  );\n}")


def generate_timeseries(project_dir: Path, backend: str) -> None:
    """Generate time-series analytics and storage."""
    if backend != "django":
        return
    app_dir = project_dir / "backend" / "timeseries"
    app_dir.mkdir(parents=True, exist_ok=True)
    (app_dir / "__init__.py").write_text("", encoding="utf-8")
    (app_dir / "models.py").write_text(
        "from django.db import models\n\n"
        "class TimeSeriesData(models.Model):\n"
        "    device=models.ForeignKey('devices.Device', on_delete=models.CASCADE)\n"
        "    field=models.CharField(max_length=100)\n"
        "    value=models.FloatField()\n"
        "    timestamp=models.DateTimeField(db_index=True)\n"
        "    class Meta:\n"
        "        indexes=[models.Index(fields=['device', 'timestamp'])]\n",
        encoding="utf-8"
    )
    ensure_django_app(project_dir, "timeseries")
    ensure_react_page(project_dir, "TimeSeries", "import { BarChart3, Calendar } from 'lucide-react';\n\nexport default function TimeSeries() {\n  return (\n    <div className='space-y-6'>\n      <div className='flex items-center gap-3'>\n        <BarChart3 className='text-brand-400' size={32} />\n        <h1 className='text-3xl font-bold'>Time Series</h1>\n      </div>\n      <div className='rounded-lg bg-gray-900 border border-gray-800 p-6'>\n        <Calendar className='text-gray-500' size={48} />\n        <p className='text-gray-400 mt-2'>Time-series analytics ready</p>\n      </div>\n    </div>\n  );\n}")


def generate_notebooks(project_dir: Path, backend: str) -> None:
    """Generate Jupyter notebook integration for analysis."""
    if backend != "django":
        return
    app_dir = project_dir / "backend" / "notebooks"
    app_dir.mkdir(parents=True, exist_ok=True)
    (app_dir / "__init__.py").write_text("", encoding="utf-8")
    (app_dir / "models.py").write_text(
        "from django.db import models\n\n"
        "class Notebook(models.Model):\n"
        "    title=models.CharField(max_length=200)\n"
        "    kernel=models.CharField(max_length=50, default='python3')\n"
        "    url=models.URLField()\n"
        "    created_at=models.DateTimeField(auto_now_add=True)\n"
        "    updated_at=models.DateTimeField(auto_now=True)\n",
        encoding="utf-8"
    )
    ensure_django_app(project_dir, "notebooks")
    ensure_react_page(project_dir, "Notebooks", "import { FileJson, Code } from 'lucide-react';\n\nexport default function Notebooks() {\n  return (\n    <div className='space-y-6'>\n      <div className='flex items-center gap-3'>\n        <FileJson className='text-brand-400' size={32} />\n        <h1 className='text-3xl font-bold'>Notebooks</h1>\n      </div>\n      <div className='rounded-lg bg-gray-900 border border-gray-800 p-6'>\n        <Code className='text-gray-500' size={48} />\n        <p className='text-gray-400 mt-2'>Jupyter integration ready</p>\n      </div>\n    </div>\n  );\n}")


__all__ = [
    "generate_classifier",
    "generate_rootcause",
    "generate_digitaltwin",
    "generate_timeseries",
    "generate_notebooks",
]
