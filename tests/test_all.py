"""Tests for iotforge generators and commands."""

import pytest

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
        generate_anomaly,
        generate_docs,
        generate_e2e,
        generate_export,
        generate_fleet,
        generate_lora,
        generate_rbac,
        generate_shadow,
        patch_react_navigation,
    )

    generate_project(make_config(tmp_path), console=None)
    root = tmp_path / "test-proj"

    generate_anomaly(root, "django")
    generate_fleet(root, "django")
    generate_shadow(root, "django")
    generate_export(root, "django")
    generate_rbac(root, "django")
    generate_e2e(root)
    generate_lora(root)
    generate_docs(root, "django")
    patch_react_navigation(root)

    assert (root / "backend" / "anomaly" / "models.py").exists()
    assert (root / "backend" / "fleet" / "models.py").exists()
    assert (root / "backend" / "shadow" / "models.py").exists()
    assert (root / "backend" / "export" / "views.py").exists()
    assert (root / "backend" / "rbac" / "permissions.py").exists()
    assert (root / "e2e" / "playwright.config.js").exists()
    assert (root / "firmware" / "src" / "lora.cpp").exists()
    assert (root / "docs" / "openapi.yaml").exists()
    assert (root / "frontend" / "src" / "pages" / "Fleet.jsx").exists()
    assert (root / "frontend" / "src" / "pages" / "Shadow.jsx").exists()
    assert (root / "frontend" / "src" / "pages" / "ExportPage.jsx").exists()
    assert (root / "frontend" / "src" / "pages" / "RBAC.jsx").exists()
    app_text = (root / "frontend" / "src" / "App.jsx").read_text()
    layout_text = (root / "frontend" / "src" / "components" / "Layout.jsx").read_text()
    assert "/anomalies" in app_text
    assert "/fleet" in app_text
    assert "/shadow" in app_text
    assert "/export" in app_text
    assert "/rbac" in app_text
    assert "/anomalies" in layout_text
    assert "/rbac" in layout_text


def test_project_feature_detection_and_registry_update(tmp_path):
    from iotforge.features import project_mgmt

    project = tmp_path / "demo"
    (project / "backend" / "anomaly").mkdir(parents=True)
    (project / "backend" / "fleet").mkdir(parents=True)
    (project / "docs").mkdir(parents=True)
    (project / "docs" / "openapi.yaml").write_text("openapi: 3.0.3\n")
    (project / "e2e").mkdir(parents=True)
    (project / "e2e" / "playwright.config.js").write_text("export default {};\n")
    (project / "firmware" / "src").mkdir(parents=True)
    (project / "firmware" / "src" / "lora.cpp").write_text("// lora\n")

    meta = project_mgmt._detect_from_files(project)
    assert "anomaly" in meta["features"]
    assert "fleet" in meta["features"]
    assert "docs" in meta["features"]
    assert "e2e" in meta["features"]
    assert "lora" in meta["features"]

    original_registry = project_mgmt.REGISTRY_PATH
    try:
        project_mgmt.REGISTRY_PATH = tmp_path / "registry" / "projects.json"
        project_mgmt.register_project(
            {
                "project_name": "demo",
                "board": "esp32",
                "frontend": "react",
                "backend": "django",
                "db": "postgresql",
                "broker": "mosquitto",
                "features": [],
            },
            project,
        )
        project_mgmt.register_feature(project, "shadow")
        registry = project_mgmt._load_registry()
        assert "shadow" in registry[str(project.resolve())]["features"]
    finally:
        project_mgmt.REGISTRY_PATH = original_registry
