"""Advanced utilities generators — docs, e2e testing, firmware utilities."""

from __future__ import annotations

from pathlib import Path

from ._patch import ensure_django_app, ensure_requirements


def generate_docs(project_dir: Path, backend: str) -> None:
    """Generate API documentation and guides."""
    docs_dir = project_dir / "docs"
    docs_dir.mkdir(parents=True, exist_ok=True)
    (docs_dir / "openapi.yaml").write_text(
        'openapi: 3.0.3\ntitle: iotforge API\nversion: 0.1.0\n'
        'paths:\n'
        '  /api/devices/:\n'
        '    get:\n'
        '      summary: List devices\n'
        '      responses:\n'
        '        "200":\n'
        '          description: OK\n'
        '  /api/export/json/:\n'
        '    get:\n'
        '      summary: Export readings as JSON\n'
        '      responses:\n'
        '        "200":\n'
        '          description: OK\n',
        encoding="utf-8"
    )
    (docs_dir / "postman_collection.json").write_text(
        '{"info":{"name":"iotforge API"},"item":[{"name":"List Devices","request":{"method":"GET","url":"{{baseUrl}}/api/devices/"}},{"name":"Export JSON","request":{"method":"GET","url":"{{baseUrl}}/api/export/json/"}}],"variable":[{"key":"baseUrl","value":"http://localhost:8000"}]}\n',
        encoding="utf-8"
    )
    if backend == "django":
        tmpl_dir = project_dir / "backend" / "templates"
        tmpl_dir.mkdir(parents=True, exist_ok=True)
        html = '<!doctype html><html><body style="margin:0;background:#0b1220;"><redoc spec-url="/docs/openapi.yaml"></redoc><script src="https://cdn.redoc.ly/redoc/latest/bundles/redoc.standalone.js"></script></body></html>\n'
        (tmpl_dir / "swagger.html").write_text(html, encoding="utf-8")
        (tmpl_dir / "redoc.html").write_text(html, encoding="utf-8")
        ensure_requirements(project_dir, "PyYAML>=6.0")


def generate_e2e(project_dir: Path) -> None:
    """Generate end-to-end test scaffold."""
    e2e_dir = project_dir / "e2e"
    tests_dir = e2e_dir / "tests"
    tests_dir.mkdir(parents=True, exist_ok=True)
    (e2e_dir / "package.json").write_text(
        '{"name":"iotforge-e2e","private":true,"scripts":{"test":"playwright test","test:ui":"playwright test --ui"},"devDependencies":{"@playwright/test":"^1.53.0"}}\n',
        encoding="utf-8"
    )
    (e2e_dir / "playwright.config.js").write_text(
        'import { defineConfig } from "@playwright/test";\nexport default defineConfig({ testDir:"./tests", timeout:30000, use:{ baseURL: process.env.E2E_BASE_URL || "http://localhost:5173", trace:"on-first-retry" } });\n',
        encoding="utf-8"
    )
    (tests_dir / "auth.spec.js").write_text(
        'import { test, expect } from "@playwright/test";\ntest("login screen renders", async ({ page }) => { await page.goto("/"); await expect(page.locator("body")).toContainText(/sign in|dashboard/i); });\n',
        encoding="utf-8"
    )
    (tests_dir / "dashboard.spec.js").write_text(
        'import { test, expect } from "@playwright/test";\ntest("dashboard shell loads", async ({ page }) => { await page.goto("/"); await expect(page.locator("body")).toContainText(/dashboard|sign in/i); });\n',
        encoding="utf-8"
    )
    (tests_dir / "api.spec.js").write_text(
        'import { test, expect } from "@playwright/test";\ntest("backend responds", async ({ request }) => { const response = await request.get((process.env.E2E_API_URL || "http://localhost:8000") + "/health"); expect([200,404]).toContain(response.status()); });\n',
        encoding="utf-8"
    )


def generate_lora(project_dir: Path) -> None:
    """Generate LoRa / LoRaWAN support for firmware."""
    fw = project_dir / "firmware"
    src = fw / "src"
    inc = fw / "include"
    if not (src.exists() and inc.exists()):
        return
    (inc / "lora.h").write_text('#pragma once\n\nvoid setupLoRa();\nvoid loopLoRa();\n', encoding="utf-8")
    (src / "lora.cpp").write_text(
        '#include "lora.h"\n#include <Arduino.h>\n\n'
        'void setupLoRa(){ Serial.println("[LoRa] OTAA bootstrap for SX1276 / LMIC"); }\n'
        'void loopLoRa(){ /* call os_runloop_once() after LMIC wiring */ }\n',
        encoding="utf-8"
    )
    (fw / "lorawan_decoder.js").write_text(
        'function decodeUplink(input){ const bytes=input.bytes||[]; if(bytes.length<4){ return { data:{ raw:bytes } }; } const temperature=((bytes[0]<<8)|bytes[1])/100; const humidity=((bytes[2]<<8)|bytes[3])/100; return { data:{ temperature, humidity } }; }\n',
        encoding="utf-8"
    )
    (fw / "lora_encoder.py").write_text(
        'def encode_payload(temperature: float, humidity: float) -> bytes:\n'
        '    temp=int(round(temperature*100)); hum=int(round(humidity*100));\n'
        '    return bytes([(temp >> 8) & 0xFF, temp & 0xFF, (hum >> 8) & 0xFF, hum & 0xFF])\n\n'
        'if __name__ == "__main__":\n'
        '    print(encode_payload(24.12, 58.44).hex())\n',
        encoding="utf-8"
    )
    (fw / "LORA.md").write_text('# LoRa / LoRaWAN Support\n\n- OTAA firmware skeleton for SX1276 + LMIC\n- Binary payload encoder\n- ChirpStack / TTN decoder\n', encoding="utf-8")
    pio = fw / "platformio.ini"
    if pio.exists():
        text = pio.read_text(encoding="utf-8")
        if "MCCI LoRaWAN LMIC" not in text:
            pio.write_text(text.rstrip() + "\n    mcci-catena/MCCI LoRaWAN LMIC library @ ^4.1.1\n", encoding="utf-8")


__all__ = [
    "generate_docs",
    "generate_e2e",
    "generate_lora",
]
