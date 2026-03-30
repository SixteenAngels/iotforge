"""Tests for iotforge generators and commands."""

import pytest
import tempfile
from pathlib import Path

# Mock rich before importing iotforge
import sys, types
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

@pytest.mark.parametrize("board", ["esp32", "esp8266", "arduino-uno", "stm32"])
def test_firmware_platformio_boards(tmp_path, board):
    from iotforge.generators.firmware import generate_firmware
    root = tmp_path / "proj"; root.mkdir()
    generate_firmware(make_config(tmp_path, board=board), root=root)
    assert (root / "firmware" / "platformio.ini").exists()
    assert (root / "firmware" / "src" / "main.cpp").exists()
    assert (root / "firmware" / "include" / "config.h").exists()


def test_firmware_raspberry_pi(tmp_path):
    from iotforge.generators.firmware import generate_firmware
    root = tmp_path / "proj"; root.mkdir()
    generate_firmware(make_config(tmp_path, board="raspberry-pi"), root=root)
    assert (root / "firmware" / "main.py").exists()
    assert (root / "firmware" / "config.py").exists()
    assert (root / "firmware" / "sensors.py").exists()


def test_firmware_with_sensors(tmp_path):
    from iotforge.generators.firmware import generate_firmware
    root = tmp_path / "proj"; root.mkdir()
    generate_firmware(make_config(tmp_path), root=root, sensors=["dht22", "bmp280"])
    sensors_cpp = (root / "firmware" / "src" / "sensors.cpp").read_text()
    assert "dht22" in sensors_cpp
    assert "bmp280" in sensors_cpp


def test_config_h_has_project_name(tmp_path):
    from iotforge.generators.firmware import generate_firmware
    root = tmp_path / "proj"; root.mkdir()
    generate_firmware(make_config(tmp_path, project_name="my-proj"), root=root)
    config_h = (root / "firmware" / "include" / "config.h").read_text()
    assert "my-proj" in config_h


# ── Backend ───────────────────────────────────────────────────────

def test_backend_django(tmp_path):
    from iotforge.generators.backend import generate_backend
    root = tmp_path / "proj"; root.mkdir()
    generate_backend(make_config(tmp_path, backend="django"), root=root)
    assert (root / "backend" / "config" / "settings.py").exists()
    assert (root / "backend" / "devices" / "models.py").exists()
    assert (root / "backend" / "mqtt_bridge.py").exists()
    assert (root / "backend" / "Dockerfile").exists()


def test_backend_fastapi(tmp_path):
    from iotforge.generators.backend import generate_backend
    root = tmp_path / "proj"; root.mkdir()
    generate_backend(make_config(tmp_path, backend="fastapi"), root=root)
    assert (root / "backend" / "main.py").exists()
    assert (root / "backend" / "routers" / "devices.py").exists()
    assert (root / "backend" / "mqtt_bridge.py").exists()


def test_backend_node(tmp_path):
    from iotforge.generators.backend import generate_backend
    root = tmp_path / "proj"; root.mkdir()
    generate_backend(make_config(tmp_path, backend="node"), root=root)
    assert (root / "backend" / "package.json").exists()
    assert (root / "backend" / "src" / "index.js").exists()
    assert (root / "backend" / "src" / "routes" / "devices.js").exists()
    assert (root / "backend" / "src" / "mqtt" / "bridge.js").exists()


@pytest.mark.parametrize("db", ["postgresql", "mysql", "mongodb", "sqlite"])
def test_backend_db_configs(tmp_path, db):
    from iotforge.generators.backend import generate_backend
    root = tmp_path / "proj"; root.mkdir()
    generate_backend(make_config(tmp_path, db=db), root=root)
    settings = (root / "backend" / "config" / "settings.py").read_text()
    assert db in settings.lower() or ("sqlite" in settings and db == "sqlite")


# ── Frontend ──────────────────────────────────────────────────────

def test_frontend_react(tmp_path):
    from iotforge.generators.frontend import generate_frontend
    root = tmp_path / "proj"; root.mkdir()
    generate_frontend(make_config(tmp_path, frontend="react"), root=root)
    assert (root / "frontend" / "package.json").exists()
    assert (root / "frontend" / "src" / "App.jsx").exists()
    assert (root / "frontend" / "src" / "pages" / "Dashboard.jsx").exists()
    assert (root / "frontend" / "src" / "pages" / "DeviceDetail.jsx").exists()
    assert (root / "frontend" / "src" / "pages" / "Login.jsx").exists()
    assert (root / "frontend" / "src" / "hooks" / "useMqtt.js").exists()
    assert (root / "frontend" / "src" / "hooks" / "useAuth.jsx").exists()


def test_frontend_none_skips(tmp_path):
    from iotforge.generators.frontend import generate_frontend
    root = tmp_path / "proj"; root.mkdir()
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
