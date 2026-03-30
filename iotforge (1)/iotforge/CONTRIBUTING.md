# Contributing to iotforge

Thanks for wanting to contribute! iotforge is a community project — new boards, sensors, backends, and deploy targets are all welcome.

## Setup

```bash
git clone https://github.com/ponk3020/iotforge.git
cd iotforge
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

## Running Tests

```bash
pytest tests/ -v
```

## Code Style

```bash
ruff check iotforge/
ruff format iotforge/
```

## How to Add Things

### New board
1. Add entry to `BOARDS` dict in `iotforge/constants.py`
2. Add PlatformIO ini template to `_platformio_ini()` in `iotforge/generators/firmware.py`
3. Add to `--board` choices in `iotforge/cli.py`
4. Add a test case in `tests/test_all.py`

### New sensor
1. Add entry to `SENSORS` dict in `iotforge/constants.py`
2. Add include + stub read functions to `_sensors_cpp()` and `_rpi_sensors()` in `iotforge/generators/firmware.py`
3. Add to `--sensors` docs in `iotforge/cli.py`

### New backend
1. Add entry to `BACKENDS` in `iotforge/constants.py`
2. Add `_scaffold_<backend>(be, project_name, db)` in `iotforge/generators/backend.py`
3. Wire into `generate_backend()` dispatch
4. Add to `--backend` choices in `iotforge/cli.py`
5. Add a test in `tests/test_all.py`

### New deploy target
1. Add entry to `DEPLOY_TARGETS` in `iotforge/constants.py`
2. Add `_deploy_<target>(d, backend, db)` in `iotforge/commands.py`
3. Wire into `cmd_deploy()` dispatch

## Pull Request Guidelines

- One feature or fix per PR
- Write or update tests
- Update README if you add CLI options
- Follow existing code style (ruff)

## Code of Conduct

Be kind, constructive, and welcoming.
