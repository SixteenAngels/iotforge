"""Tests for iotforge generators and commands."""

import pytest
from pathlib import Path

# Mock rich before importing iotforge
import sys
import types
for mod in ["rich", "rich.console", "rich.panel", "rich.table",
            "rich.progress", "rich.layout", "rich.live", "rich.text"]:
    if mod not in sys.modules:
        sys.modules[mod] = types.ModuleType(mod)

class _FakeProgress:
    def __init__(self, *a, **k): pass
    def __enter__(self): return self
    def __exit__(self, *a): pass
    def add_task(self, *a, **k): return 0
    def update(self, *a, **k): pass

sys.modules["rich.progress"].Progress    = _FakeProgress
sys.modules["rich.progress"].SpinnerColumn = lambda: None
sys.modules["rich.progress"].TextColumn   = lambda *a, **k: None
sys.modules["rich.console"].Console       = lambda **k: None
sys.modules["rich.panel"].Panel           = lambda *a, **k: None
sys.modules["rich.table"].Table           = object


BASE_CONFIG = {
    "board": "esp32", "frontend": "react", "backend": "django",
    "db": "postgresql", "broker": "mosquitto", "auth": True,
}

def make_config(tmp_path, **overrides):
    return {**BASE_CONFIG, "project_name": "test-proj", "output": str(tmp_path), **overrides}


# ── Project generation ────────────────────────────────────────────

def test_full_project_structure(tmp_path):
    from iotforge.generators.project import generate_project
    generate_project(make_config(tmp_path), console=None)
    root = tmp_path / "test-proj"
    assert (root / "firmware").exists()
    assert (root / "frontend").exists()
    assert (root / "backend").exists()
    assert (root / "mqtt").exists()
    assert (root / "docker-compose.yml").exists()
    assert (root / ".env.example").exists()
    assert (root / "README.md").exists()
    assert (root / "Makefile").exists()
    assert (root / ".gitignore").exists()


def test_duplicate_project_raises(tmp_path):
    from iotforge.generators.project import generate_project
    cfg = make_config(tmp_path)
    generate_project(cfg, console=None)
    with pytest.raises(FileExistsError):
        generate_project(cfg, console=None)


# ── Firmware ─────────────────────────────────────────────────────

@pytest.mark.parametrize("board", ["esp32", "esp32-c3", "esp8266", "arduino-uno", "stm32"])
def test_firmware_platformio_boards(tmp_path, board):
    from iotforge.generators.firmware import generate_firmware
    root = tmp_path / "proj"
    root.mkdir()
    generate_firmware(make_config(tmp_path, board=board), root=root)
    assert (root / "firmware" / "platformio.ini").exists()
    assert (root / "firmware" / "src" / "main.cpp").exists()
    assert (root / "firmware" / "include" / "config.h").exists()


def test_firmware_raspberry_pi(tmp_path):
    from iotforge.generators.firmware import generate_firmware
    root = tmp_path / "proj"
    root.mkdir()
    generate_firmware(make_config(tmp_path, board="raspberry-pi"), root=root)
    assert (root / "firmware" / "main.py").exists()
    assert (root / "firmware" / "config.py").exists()
    assert (root / "firmware" / "sensors.py").exists()


def test_firmware_with_sensors(tmp_path):
    from iotforge.generators.firmware import generate_firmware
    root = tmp_path / "proj"
    root.mkdir()
    generate_firmware(make_config(tmp_path), root=root, sensors=["dht22", "bmp280"])
    sensors_cpp = (root / "firmware" / "src" / "sensors.cpp").read_text()
    assert "dht22" in sensors_cpp
    assert "bmp280" in sensors_cpp


def test_config_h_has_project_name(tmp_path):
    from iotforge.generators.firmware import generate_firmware
    root = tmp_path / "proj"
    root.mkdir()
    generate_firmware(make_config(tmp_path, project_name="my-proj"), root=root)
    config_h = (root / "firmware" / "include" / "config.h").read_text()
    assert "my-proj" in config_h


# ── Backend ───────────────────────────────────────────────────────

def test_backend_django(tmp_path):
    from iotforge.generators.backend import generate_backend
    root = tmp_path / "proj"
    root.mkdir()
    generate_backend(make_config(tmp_path, backend="django"), root=root)
    assert (root / "backend" / "config" / "settings.py").exists()
    assert (root / "backend" / "devices" / "models.py").exists()
    assert (root / "backend" / "mqtt_bridge.py").exists()
    assert (root / "backend" / "Dockerfile").exists()


def test_backend_fastapi(tmp_path):
    from iotforge.generators.backend import generate_backend
    root = tmp_path / "proj"
    root.mkdir()
    generate_backend(make_config(tmp_path, backend="fastapi"), root=root)
    assert (root / "backend" / "main.py").exists()
    assert (root / "backend" / "routers" / "devices.py").exists()
    assert (root / "backend" / "mqtt_bridge.py").exists()


def test_backend_node(tmp_path):
    from iotforge.generators.backend import generate_backend
    root = tmp_path / "proj"
    root.mkdir()
    generate_backend(make_config(tmp_path, backend="node"), root=root)
    assert (root / "backend" / "package.json").exists()
    assert (root / "backend" / "src" / "index.js").exists()
    assert (root / "backend" / "src" / "routes" / "devices.js").exists()
    assert (root / "backend" / "src" / "mqtt" / "bridge.js").exists()


def test_backend_nestjs(tmp_path):
    from iotforge.generators.backend import generate_backend
    root = tmp_path / "proj"
    root.mkdir()
    generate_backend(make_config(tmp_path, backend="nestjs"), root=root)
    assert (root / "backend" / "package.json").exists()
    assert (root / "backend" / "src" / "main.ts").exists()
    assert (root / "backend" / "src" / "devices" / "devices.service.ts").exists()
    assert (root / "backend" / "src" / "auth" / "auth.controller.ts").exists()
    assert (root / "backend" / "src" / "mqtt" / "mqtt.service.ts").exists()


@pytest.mark.parametrize("db", ["postgresql", "mysql", "mongodb", "sqlite"])
def test_backend_db_configs(tmp_path, db):
    from iotforge.generators.backend import generate_backend
    root = tmp_path / "proj"
    root.mkdir()
    generate_backend(make_config(tmp_path, db=db), root=root)
    settings = (root / "backend" / "config" / "settings.py").read_text()
    assert db in settings.lower() or ("sqlite" in settings and db == "sqlite")


# ── Frontend ──────────────────────────────────────────────────────

def test_frontend_react(tmp_path):
    from iotforge.generators.frontend import generate_frontend
    root = tmp_path / "proj"
    root.mkdir()
    generate_frontend(make_config(tmp_path, frontend="react"), root=root)
    assert (root / "frontend" / "package.json").exists()
    assert (root / "frontend" / "src" / "App.jsx").exists()
    assert (root / "frontend" / "src" / "pages" / "Dashboard.jsx").exists()
    assert (root / "frontend" / "src" / "pages" / "DeviceDetail.jsx").exists()
    assert (root / "frontend" / "src" / "pages" / "Anomalies.jsx").exists()
    assert (root / "frontend" / "src" / "pages" / "Login.jsx").exists()
    assert (root / "frontend" / "src" / "hooks" / "useMqtt.js").exists()
    assert (root / "frontend" / "src" / "hooks" / "useAuth.jsx").exists()


def test_frontend_vue(tmp_path):
    from iotforge.generators.frontend import generate_frontend
    root = tmp_path / "proj"
    root.mkdir()
    generate_frontend(make_config(tmp_path, frontend="vue"), root=root)
    assert (root / "frontend" / "package.json").exists()
    assert (root / "frontend" / "src" / "App.vue").exists()
    assert (root / "frontend" / "src" / "views" / "Dashboard.vue").exists()
    assert (root / "frontend" / "src" / "views" / "DeviceDetail.vue").exists()
    assert (root / "frontend" / "src" / "views" / "Login.vue").exists()
    assert (root / "frontend" / "src" / "stores" / "auth.js").exists()


def test_frontend_none_skips(tmp_path):
    from iotforge.generators.frontend import generate_frontend
    root = tmp_path / "proj"
    root.mkdir()
    generate_frontend(make_config(tmp_path, frontend="none"), root=root)
    assert not (root / "frontend").exists()


# ── Doctor ────────────────────────────────────────────────────────

def test_doctor_python_check():
    from iotforge.commands import _check_python
    ok, detail = _check_python()
    assert ok  # we're running Python 3.10+
    assert "Python" in detail


# ── Simulate ──────────────────────────────────────────────────────

def test_fake_values_in_range():
    from iotforge.commands import _fake_value
    for _ in range(50):
        temp = _fake_value("dht22", "temperature")
        assert 18.0 <= temp <= 35.0
        hum = _fake_value("dht22", "humidity")
        assert 30.0 <= hum <= 90.0
        motion = _fake_value("pir", "motion")
        assert motion in (0, 1)


def test_advanced_feature_generators(tmp_path):
    from iotforge.generators.project import generate_project
    from iotforge.features.advanced import (
        generate_audit,
        generate_anomaly,
        generate_backups,
        generate_billing,
        generate_camera,
        generate_classifier,
        generate_device_auth,
        generate_digitaltwin,
        generate_docs,
        generate_energy,
        generate_e2e,
        generate_export,
        generate_fleet,
        generate_forecasting,
        generate_hardening,
        generate_lora,
        generate_maps,
        generate_maintenance,
        generate_marketplace,
        generate_mobile,
        generate_multitenant,
        generate_notebooks,
        generate_notifications,
        generate_observability,
        generate_provisioning,
        generate_rbac,
        generate_rootcause,
        generate_rules,
        generate_scheduler,
        generate_secrets,
        generate_seed,
        generate_shadow,
        generate_sso,
        generate_storybook,
        generate_timeseries,
        generate_webhooks,
        generate_k8s,
        patch_react_navigation,
    )

    generate_project(make_config(tmp_path), console=None)
    root = tmp_path / "test-proj"

    generate_anomaly(root, "django")
    generate_fleet(root, "django")
    generate_shadow(root, "django")
    generate_export(root, "django")
    generate_rbac(root, "django")
    generate_rules(root, "django")
    generate_scheduler(root, "django")
    generate_notifications(root, "django")
    generate_maps(root, "django")
    generate_webhooks(root, "django")
    generate_audit(root, "django")
    generate_maintenance(root, "django")
    generate_multitenant(root, "django")
    generate_device_auth(root, "django")
    generate_energy(root, "django")
    generate_backups(root, "django")
    generate_observability(root, "django")
    generate_camera(root, "django")
    generate_billing(root, "django")
    generate_sso(root, "django")
    generate_forecasting(root, "django")
    generate_provisioning(root, "django")
    generate_secrets(root, "django")
    generate_classifier(root, "django")
    generate_rootcause(root, "django")
    generate_digitaltwin(root, "django")
    generate_timeseries(root, "django")
    generate_notebooks(root, "django")
    generate_hardening(root, "django")
    generate_mobile(root)
    generate_storybook(root)
    generate_k8s(root, "django")
    generate_seed(root, "django")
    generate_marketplace(root)
    generate_e2e(root)
    generate_lora(root)
    generate_docs(root, "django")
    patch_react_navigation(root)

    assert (root / "backend" / "anomaly" / "models.py").exists()
    assert (root / "backend" / "fleet" / "models.py").exists()
    assert (root / "backend" / "shadow" / "models.py").exists()
    assert (root / "backend" / "export" / "views.py").exists()
    assert (root / "backend" / "rbac" / "permissions.py").exists()
    assert (root / "backend" / "rules" / "models.py").exists()
    assert (root / "backend" / "scheduler" / "models.py").exists()
    assert (root / "backend" / "notifications" / "models.py").exists()
    assert (root / "backend" / "maps" / "models.py").exists()
    assert (root / "backend" / "webhooks" / "models.py").exists()
    assert (root / "backend" / "audit" / "models.py").exists()
    assert (root / "backend" / "maintenance" / "models.py").exists()
    assert (root / "backend" / "multitenant" / "models.py").exists()
    assert (root / "backend" / "deviceauth" / "models.py").exists()
    assert (root / "backend" / "energy" / "models.py").exists()
    assert (root / "backend" / "backups" / "models.py").exists()
    assert (root / "backend" / "observability" / "models.py").exists()
    assert (root / "backend" / "camera" / "models.py").exists()
    assert (root / "backend" / "billing" / "models.py").exists()
    assert (root / "backend" / "sso" / "models.py").exists()
    assert (root / "backend" / "forecasting" / "models.py").exists()
    assert (root / "backend" / "provisioning" / "models.py").exists()
    assert (root / "backend" / "secretsmgr" / "models.py").exists()
    assert (root / "backend" / "classifier" / "models.py").exists()
    assert (root / "backend" / "rootcause" / "models.py").exists()
    assert (root / "backend" / "digitaltwin" / "models.py").exists()
    assert (root / "backend" / "timeseries" / "models.py").exists()
    assert (root / "backend" / "notebooks" / "models.py").exists()
    assert (root / "backend" / "hardening" / "models.py").exists()
    assert (root / "mobile" / "package.json").exists()
    assert (root / ".storybook" / "main.js").exists()
    assert (root / "deploy" / "k8s" / "deployment.yaml").exists()
    assert (root / "backend" / "seeddata" / "urls.py").exists()
    assert (root / "plugins" / "marketplace.json").exists()
    assert (root / "e2e" / "playwright.config.js").exists()
    assert (root / "firmware" / "src" / "lora.cpp").exists()
    assert (root / "docs" / "openapi.yaml").exists()
    assert (root / "frontend" / "src" / "pages" / "Fleet.jsx").exists()
    assert (root / "frontend" / "src" / "pages" / "Shadow.jsx").exists()
    assert (root / "frontend" / "src" / "pages" / "ExportPage.jsx").exists()
    assert (root / "frontend" / "src" / "pages" / "RBAC.jsx").exists()
    assert (root / "frontend" / "src" / "pages" / "Rules.jsx").exists()
    assert (root / "frontend" / "src" / "pages" / "Scheduler.jsx").exists()
    assert (root / "frontend" / "src" / "pages" / "Notifications.jsx").exists()
    assert (root / "frontend" / "src" / "pages" / "Maps.jsx").exists()
    assert (root / "frontend" / "src" / "pages" / "Webhooks.jsx").exists()
    assert (root / "frontend" / "src" / "pages" / "Audit.jsx").exists()
    assert (root / "frontend" / "src" / "pages" / "Maintenance.jsx").exists()
    assert (root / "frontend" / "src" / "pages" / "MultiTenant.jsx").exists()
    assert (root / "frontend" / "src" / "pages" / "DeviceAuth.jsx").exists()
    assert (root / "frontend" / "src" / "pages" / "Energy.jsx").exists()
    assert (root / "frontend" / "src" / "pages" / "Backups.jsx").exists()
    assert (root / "frontend" / "src" / "pages" / "Observability.jsx").exists()
    assert (root / "frontend" / "src" / "pages" / "Camera.jsx").exists()
    assert (root / "frontend" / "src" / "pages" / "Billing.jsx").exists()
    assert (root / "frontend" / "src" / "pages" / "SSO.jsx").exists()
    assert (root / "frontend" / "src" / "pages" / "Forecasting.jsx").exists()
    assert (root / "frontend" / "src" / "pages" / "Provisioning.jsx").exists()
    assert (root / "frontend" / "src" / "pages" / "Secrets.jsx").exists()
    assert (root / "frontend" / "src" / "pages" / "Classifier.jsx").exists()
    assert (root / "frontend" / "src" / "pages" / "RootCause.jsx").exists()
    assert (root / "frontend" / "src" / "pages" / "DigitalTwin.jsx").exists()
    assert (root / "frontend" / "src" / "pages" / "Timeseries.jsx").exists()
    assert (root / "frontend" / "src" / "pages" / "Notebooks.jsx").exists()
    assert (root / "frontend" / "src" / "pages" / "Hardening.jsx").exists()
    assert (root / "frontend" / "src" / "pages" / "SeedData.jsx").exists()
    assert (root / "frontend" / "src" / "pages" / "Marketplace.jsx").exists()
    app_text = (root / "frontend" / "src" / "App.jsx").read_text()
    layout_text = (root / "frontend" / "src" / "components" / "Layout.jsx").read_text()
    assert "/anomalies" in app_text
    assert "/fleet" in app_text
    assert "/shadow" in app_text
    assert "/export" in app_text
    assert "/rbac" in app_text
    assert "/rules" in app_text
    assert "/scheduler" in app_text
    assert "/notifications" in app_text
    assert "/maps" in app_text
    assert "/webhooks" in app_text
    assert "/audit" in app_text
    assert "/maintenance" in app_text
    assert "/multi-tenant" in app_text
    assert "/device-auth" in app_text
    assert "/energy" in app_text
    assert "/backups" in app_text
    assert "/observability" in app_text
    assert "/camera" in app_text
    assert "/billing" in app_text
    assert "/sso" in app_text
    assert "/forecasting" in app_text
    assert "/provisioning" in app_text
    assert "/secrets" in app_text
    assert "/classifier" in app_text
    assert "/rootcause" in app_text
    assert "/digitaltwin" in app_text
    assert "/timeseries" in app_text
    assert "/notebooks" in app_text
    assert "/hardening" in app_text
    assert "/seed" in app_text
    assert "/marketplace" in app_text
    assert "/anomalies" in layout_text
    assert "/rbac" in layout_text
    assert "/rules" in layout_text
    assert "/scheduler" in layout_text
    assert "/notifications" in layout_text
    assert "/maps" in layout_text
    assert "/webhooks" in layout_text
    assert "/audit" in layout_text
    assert "/maintenance" in layout_text
    assert "/multi-tenant" in layout_text
    assert "/device-auth" in layout_text
    assert "/energy" in layout_text
    assert "/backups" in layout_text
    assert "/observability" in layout_text
    assert "/camera" in layout_text
    assert "/billing" in layout_text
    assert "/sso" in layout_text
    assert "/forecasting" in layout_text
    assert "/provisioning" in layout_text
    assert "/secrets" in layout_text
    assert "/classifier" in layout_text
    assert "/rootcause" in layout_text
    assert "/digitaltwin" in layout_text
    assert "/timeseries" in layout_text
    assert "/notebooks" in layout_text
    assert "/hardening" in layout_text
    assert "/seed" in layout_text
    assert "/marketplace" in layout_text


def test_project_feature_detection_and_registry_update(tmp_path):
    from iotforge.features import project_mgmt

    project = tmp_path / "demo"
    (project / "backend" / "anomaly").mkdir(parents=True)
    (project / "backend" / "fleet").mkdir(parents=True)
    (project / "backend" / "rules").mkdir(parents=True)
    (project / "backend" / "scheduler").mkdir(parents=True)
    (project / "backend" / "notifications").mkdir(parents=True)
    (project / "backend" / "maps").mkdir(parents=True)
    (project / "backend" / "webhooks").mkdir(parents=True)
    (project / "backend" / "audit").mkdir(parents=True)
    (project / "backend" / "maintenance").mkdir(parents=True)
    (project / "backend" / "multitenant").mkdir(parents=True)
    (project / "backend" / "deviceauth").mkdir(parents=True)
    (project / "backend" / "energy").mkdir(parents=True)
    (project / "backend" / "backups").mkdir(parents=True)
    (project / "backend" / "observability").mkdir(parents=True)
    (project / "backend" / "camera").mkdir(parents=True)
    (project / "backend" / "billing").mkdir(parents=True)
    (project / "backend" / "sso").mkdir(parents=True)
    (project / "backend" / "forecasting").mkdir(parents=True)
    (project / "backend" / "provisioning").mkdir(parents=True)
    (project / "backend" / "secretsmgr").mkdir(parents=True)
    (project / "backend" / "classifier").mkdir(parents=True)
    (project / "backend" / "rootcause").mkdir(parents=True)
    (project / "backend" / "digitaltwin").mkdir(parents=True)
    (project / "backend" / "timeseries").mkdir(parents=True)
    (project / "backend" / "notebooks").mkdir(parents=True)
    (project / "backend" / "hardening").mkdir(parents=True)
    (project / "mobile").mkdir(parents=True)
    (project / "mobile" / "package.json").write_text("{}\n")
    (project / ".storybook").mkdir(parents=True)
    (project / ".storybook" / "main.js").write_text("export default {};\n")
    (project / "deploy" / "k8s").mkdir(parents=True)
    (project / "deploy" / "k8s" / "deployment.yaml").write_text("apiVersion: apps/v1\n")
    (project / "demo").mkdir(parents=True)
    (project / "demo" / "seed-data.json").write_text("{}\n")
    (project / "plugins").mkdir(parents=True)
    (project / "plugins" / "marketplace.json").write_text("{\"plugins\":[]}\n")
    (project / "docs").mkdir(parents=True)
    (project / "docs" / "openapi.yaml").write_text("openapi: 3.0.3\n")
    (project / "e2e").mkdir(parents=True)
    (project / "e2e" / "playwright.config.js").write_text("export default {};\n")
    (project / "firmware" / "src").mkdir(parents=True)
    (project / "firmware" / "src" / "lora.cpp").write_text("// lora\n")

    meta = project_mgmt._detect_from_files(project)
    assert "anomaly" in meta["features"]
    assert "fleet" in meta["features"]
    assert "rules" in meta["features"]
    assert "scheduler" in meta["features"]
    assert "notifications" in meta["features"]
    assert "maps" in meta["features"]
    assert "webhooks" in meta["features"]
    assert "audit" in meta["features"]
    assert "maintenance" in meta["features"]
    assert "multi-tenant" in meta["features"]
    assert "device-auth" in meta["features"]
    assert "energy" in meta["features"]
    assert "backups" in meta["features"]
    assert "observability" in meta["features"]
    assert "camera" in meta["features"]
    assert "billing" in meta["features"]
    assert "sso" in meta["features"]
    assert "forecasting" in meta["features"]
    assert "provisioning" in meta["features"]
    assert "secrets" in meta["features"]
    assert "classifier" in meta["features"]
    assert "rootcause" in meta["features"]
    assert "digitaltwin" in meta["features"]
    assert "timeseries" in meta["features"]
    assert "notebooks" in meta["features"]
    assert "hardening" in meta["features"]
    assert "mobile" in meta["features"]
    assert "storybook" in meta["features"]
    assert "k8s" in meta["features"]
    assert "seed" in meta["features"]
    assert "marketplace" in meta["features"]
    assert "docs" in meta["features"]


def test_remove_scaffold_and_doctor_fix(tmp_path):
    from iotforge.generators.project import generate_project
    from iotforge.features.advanced import generate_seed
    from iotforge.features.advanced_extras import remove_feature_scaffold
    from iotforge.features import project_mgmt
    from iotforge.commands import _write_doctor_fix_script

    generate_project(make_config(tmp_path), console=None)
    root = tmp_path / "test-proj"
    generate_seed(root, "django")
    remove_feature_scaffold(root, "seed")
    assert not (root / "frontend" / "src" / "pages" / "SeedData.jsx").exists()
    assert not (root / "demo" / "seed-data.json").exists()

    original_registry = project_mgmt.REGISTRY_PATH
    try:
        project_mgmt.REGISTRY_PATH = tmp_path / "registry" / "projects.json"
        project_mgmt.register_project(make_config(tmp_path), root)
        project_mgmt.register_feature(root, "seed")
        project_mgmt.unregister_feature(root, "seed")
        registry = project_mgmt._load_registry()
        assert "seed" not in registry[str(root.resolve())]["features"]
    finally:
        project_mgmt.REGISTRY_PATH = original_registry

    checks = [("git", lambda: (False, "missing"))]
    cwd = Path.cwd()
    try:
        import os
        os.chdir(tmp_path)
        _write_doctor_fix_script(checks)
        assert (tmp_path / "iotforge-doctor-fix.ps1").exists()
    finally:
        os.chdir(cwd)
