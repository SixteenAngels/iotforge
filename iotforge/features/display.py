"""LVGL display scaffold for ESP32 — TFT and OLED support."""

from pathlib import Path

DISPLAYS = {
    "ili9341": {"name": "ILI9341 (320×240 TFT)",  "w": 320, "h": 240, "lib": "lovyan03/LovyanGFX @ ^1.1",    "driver": "LGFX_ILI9341"},
    "st7789":  {"name": "ST7789 (240×240 TFT)",   "w": 240, "h": 240, "lib": "lovyan03/LovyanGFX @ ^1.1",    "driver": "LGFX_ST7789"},
    "ssd1306": {"name": "SSD1306 (128×64 OLED)",  "w": 128, "h":  64, "lib": "ThingPulse/ESP8266 and ESP32 OLED Driver for SSD1306 Displays @ ^4.4", "driver": "SSD1306Wire"},
    "st7735":  {"name": "ST7735 (160×128 TFT)",   "w": 160, "h": 128, "lib": "lovyan03/LovyanGFX @ ^1.1",    "driver": "LGFX_ST7735"},
}


def _display_h(display: str) -> str:
    d = DISPLAYS.get(display, DISPLAYS["ili9341"])
    return f"""\
#pragma once
// Display: {d['name']}
// Resolution: {d['w']}x{d['h']}

#define DISPLAY_WIDTH  {d['w']}
#define DISPLAY_HEIGHT {d['h']}

void displaySetup();
void displayLoop();          // Call in loop() — handles LVGL tick
void showBootScreen();
void showSensorScreen(float temperature, float humidity, float extra);
void showStatusScreen(bool wifi_ok, bool mqtt_ok, const char* device_id, uint32_t uptime_s);
void showAlertScreen(const char* message);
"""


def _display_cpp_ili9341(project_name: str) -> str:
    return f"""\
// LVGL + LovyanGFX display driver for ILI9341 (320x240)
// Adjust pin definitions below to match your wiring

#include "display.h"
#include <lvgl.h>
#include <LovyanGFX.hpp>

// ── Pin config (adjust for your board) ──────────────────────────
#define TFT_MOSI  23
#define TFT_MISO  19
#define TFT_SCLK  18
#define TFT_CS    5
#define TFT_DC    2
#define TFT_RST   4
#define TFT_BL    15  // Backlight (-1 to disable)

class LGFX_ILI9341 : public lgfx::LGFX_Device {{
  lgfx::Panel_ILI9341   _panel;
  lgfx::Bus_SPI         _bus;
  lgfx::Light_PWM       _light;
public:
  LGFX_ILI9341() {{
    auto cfg       = _bus.config();
    cfg.spi_host   = VSPI_HOST;
    cfg.spi_clock  = 40000000;
    cfg.pin_mosi   = TFT_MOSI;
    cfg.pin_miso   = TFT_MISO;
    cfg.pin_sclk   = TFT_SCLK;
    cfg.pin_dc     = TFT_DC;
    _bus.config(cfg);
    _panel.setBus(&_bus);

    auto pcfg    = _panel.config();
    pcfg.pin_cs  = TFT_CS;
    pcfg.pin_rst = TFT_RST;
    _panel.config(pcfg);

    setPanel(&_panel);

    if (TFT_BL >= 0) {{
      auto lcfg     = _light.config();
      lcfg.pin_bl   = TFT_BL;
      lcfg.invert   = false;
      _light.config(lcfg);
      setLight(&_light);
    }}
  }}
}};

static LGFX_ILI9341 gfx;
static lv_disp_draw_buf_t draw_buf;
static lv_color_t buf[DISPLAY_WIDTH * 10];

// ── Active screens ───────────────────────────────────────────────
static lv_obj_t *scr_boot   = nullptr;
static lv_obj_t *scr_sensor = nullptr;
static lv_obj_t *scr_status = nullptr;
static lv_obj_t *scr_alert  = nullptr;

// Labels (updated dynamically)
static lv_obj_t *lbl_temp, *lbl_hum, *lbl_extra;
static lv_obj_t *lbl_wifi, *lbl_mqtt, *lbl_device, *lbl_uptime;
static lv_obj_t *lbl_alert_msg;

void _flush_cb(lv_disp_drv_t *drv, const lv_area_t *area, lv_color_t *color_p) {{
  uint32_t w = area->x2 - area->x1 + 1;
  uint32_t h = area->y2 - area->y1 + 1;
  gfx.startWrite();
  gfx.setAddrWindow(area->x1, area->y1, w, h);
  gfx.writePixels((lgfx::rgb565_t*)color_p, w * h);
  gfx.endWrite();
  lv_disp_flush_ready(drv);
}}

// ── Setup ─────────────────────────────────────────────────────────

void displaySetup() {{
  gfx.init();
  gfx.setRotation(1);
  gfx.fillScreen(TFT_BLACK);

  lv_init();
  lv_disp_draw_buf_init(&draw_buf, buf, nullptr, DISPLAY_WIDTH * 10);

  static lv_disp_drv_t disp_drv;
  lv_disp_drv_init(&disp_drv);
  disp_drv.hor_res   = DISPLAY_WIDTH;
  disp_drv.ver_res   = DISPLAY_HEIGHT;
  disp_drv.flush_cb  = _flush_cb;
  disp_drv.draw_buf  = &draw_buf;
  lv_disp_drv_register(&disp_drv);

  // Build all screens once
  _buildBootScreen();
  _buildSensorScreen();
  _buildStatusScreen();
  _buildAlertScreen();
}}

void displayLoop() {{
  lv_timer_handler();
  delay(5);
}}

// ── Boot screen ───────────────────────────────────────────────────

void _buildBootScreen() {{
  scr_boot = lv_obj_create(nullptr);
  lv_obj_set_style_bg_color(scr_boot, lv_color_hex(0x0a0a0f), 0);

  lv_obj_t *logo = lv_label_create(scr_boot);
  lv_label_set_text(logo, "{project_name}");
  lv_obj_set_style_text_color(logo, lv_color_hex(0x10b981), 0);
  lv_obj_set_style_text_font(logo, &lv_font_montserrat_24, 0);
  lv_obj_align(logo, LV_ALIGN_CENTER, 0, -20);

  lv_obj_t *sub = lv_label_create(scr_boot);
  lv_label_set_text(sub, "iotforge device");
  lv_obj_set_style_text_color(sub, lv_color_hex(0x6b7280), 0);
  lv_obj_align(sub, LV_ALIGN_CENTER, 0, 20);

  lv_obj_t *bar = lv_bar_create(scr_boot);
  lv_obj_set_size(bar, DISPLAY_WIDTH - 40, 8);
  lv_obj_align(bar, LV_ALIGN_BOTTOM_MID, 0, -20);
  lv_bar_set_value(bar, 0, LV_ANIM_OFF);
  lv_obj_set_style_bg_color(bar, lv_color_hex(0x10b981), LV_PART_INDICATOR);

  lv_anim_t a;
  lv_anim_init(&a);
  lv_anim_set_var(&a, bar);
  lv_anim_set_values(&a, 0, 100);
  lv_anim_set_time(&a, 2000);
  lv_anim_set_exec_cb(&a, (lv_anim_exec_xcb_t)lv_bar_set_value);
  lv_anim_start(&a);
}}

void showBootScreen() {{
  lv_scr_load_anim(scr_boot, LV_SCR_LOAD_ANIM_FADE_IN, 200, 0, false);
}}

// ── Sensor screen ─────────────────────────────────────────────────

void _buildSensorScreen() {{
  scr_sensor = lv_obj_create(nullptr);
  lv_obj_set_style_bg_color(scr_sensor, lv_color_hex(0x0a0a0f), 0);

  lv_obj_t *title = lv_label_create(scr_sensor);
  lv_label_set_text(title, "SENSOR DATA");
  lv_obj_set_style_text_color(title, lv_color_hex(0x10b981), 0);
  lv_obj_align(title, LV_ALIGN_TOP_MID, 0, 10);

  lv_obj_t *card = lv_obj_create(scr_sensor);
  lv_obj_set_size(card, DISPLAY_WIDTH - 20, DISPLAY_HEIGHT - 50);
  lv_obj_align(card, LV_ALIGN_BOTTOM_MID, 0, -5);
  lv_obj_set_style_bg_color(card, lv_color_hex(0x111827), 0);
  lv_obj_set_style_border_color(card, lv_color_hex(0x1f2937), 0);
  lv_obj_set_flex_flow(card, LV_FLEX_FLOW_COLUMN);
  lv_obj_set_flex_align(card, LV_FLEX_ALIGN_SPACE_EVENLY, LV_FLEX_ALIGN_CENTER, LV_FLEX_ALIGN_CENTER);

  lbl_temp  = _addMetricRow(card, LV_SYMBOL_HOME " TEMP",  "-- °C",  0x60a5fa);
  lbl_hum   = _addMetricRow(card, "~ HUMIDITY",            "-- %",   0x34d399);
  lbl_extra = _addMetricRow(card, "* EXTRA",               "--",     0xf59e0b);
}}

lv_obj_t* _addMetricRow(lv_obj_t* parent, const char* label, const char* init, uint32_t color) {{
  lv_obj_t *row = lv_obj_create(parent);
  lv_obj_set_width(row, lv_pct(100));
  lv_obj_set_style_bg_opa(row, 0, 0);
  lv_obj_set_style_border_opa(row, 0, 0);
  lv_obj_set_flex_flow(row, LV_FLEX_FLOW_ROW);
  lv_obj_set_flex_align(row, LV_FLEX_ALIGN_SPACE_BETWEEN, LV_FLEX_ALIGN_CENTER, LV_FLEX_ALIGN_CENTER);

  lv_obj_t *lbl = lv_label_create(row);
  lv_label_set_text(lbl, label);
  lv_obj_set_style_text_color(lbl, lv_color_hex(0x6b7280), 0);

  lv_obj_t *val = lv_label_create(row);
  lv_label_set_text(val, init);
  lv_obj_set_style_text_color(val, lv_color_hex(color), 0);
  lv_obj_set_style_text_font(val, &lv_font_montserrat_20, 0);
  return val;
}}

void showSensorScreen(float temperature, float humidity, float extra) {{
  char buf[32];
  snprintf(buf, sizeof(buf), "%.1f °C", temperature); lv_label_set_text(lbl_temp,  buf);
  snprintf(buf, sizeof(buf), "%.1f %%", humidity);    lv_label_set_text(lbl_hum,   buf);
  snprintf(buf, sizeof(buf), "%.2f",    extra);       lv_label_set_text(lbl_extra, buf);
  lv_scr_load_anim(scr_sensor, LV_SCR_LOAD_ANIM_MOVE_LEFT, 300, 0, false);
}}

// ── Status screen ─────────────────────────────────────────────────

void _buildStatusScreen() {{
  scr_status = lv_obj_create(nullptr);
  lv_obj_set_style_bg_color(scr_status, lv_color_hex(0x0a0a0f), 0);

  lv_obj_t *title = lv_label_create(scr_status);
  lv_label_set_text(title, "DEVICE STATUS");
  lv_obj_set_style_text_color(title, lv_color_hex(0x10b981), 0);
  lv_obj_align(title, LV_ALIGN_TOP_MID, 0, 10);

  lbl_wifi   = _addStatusRow(scr_status, "WiFi",   "?", 30);
  lbl_mqtt   = _addStatusRow(scr_status, "MQTT",   "?", 70);
  lbl_device = _addStatusRow(scr_status, "Device", "?", 110);
  lbl_uptime = _addStatusRow(scr_status, "Uptime", "?", 150);
}}

lv_obj_t* _addStatusRow(lv_obj_t* parent, const char* key, const char* val, int y) {{
  lv_obj_t *k = lv_label_create(parent);
  lv_label_set_text(k, key);
  lv_obj_set_style_text_color(k, lv_color_hex(0x6b7280), 0);
  lv_obj_align(k, LV_ALIGN_TOP_LEFT, 15, y);

  lv_obj_t *v = lv_label_create(parent);
  lv_label_set_text(v, val);
  lv_obj_set_style_text_color(v, lv_color_hex(0xffffff), 0);
  lv_obj_align(v, LV_ALIGN_TOP_RIGHT, -15, y);
  return v;
}}

void showStatusScreen(bool wifi_ok, bool mqtt_ok, const char* device_id, uint32_t uptime_s) {{
  lv_label_set_text(lbl_wifi,   wifi_ok ? LV_SYMBOL_OK " OK" : LV_SYMBOL_CLOSE " No");
  lv_obj_set_style_text_color(lbl_wifi, wifi_ok ? lv_color_hex(0x10b981) : lv_color_hex(0xef4444), 0);
  lv_label_set_text(lbl_mqtt,   mqtt_ok ? LV_SYMBOL_OK " OK" : LV_SYMBOL_CLOSE " No");
  lv_obj_set_style_text_color(lbl_mqtt, mqtt_ok ? lv_color_hex(0x10b981) : lv_color_hex(0xef4444), 0);
  lv_label_set_text(lbl_device, device_id);
  char upbuf[24];
  snprintf(upbuf, sizeof(upbuf), "%02luh %02lum", uptime_s/3600, (uptime_s%3600)/60);
  lv_label_set_text(lbl_uptime, upbuf);
  lv_scr_load_anim(scr_status, LV_SCR_LOAD_ANIM_MOVE_RIGHT, 300, 0, false);
}}

// ── Alert screen ──────────────────────────────────────────────────

void _buildAlertScreen() {{
  scr_alert = lv_obj_create(nullptr);
  lv_obj_set_style_bg_color(scr_alert, lv_color_hex(0x1c0a0a), 0);

  lv_obj_t *icon = lv_label_create(scr_alert);
  lv_label_set_text(icon, LV_SYMBOL_WARNING);
  lv_obj_set_style_text_color(icon, lv_color_hex(0xef4444), 0);
  lv_obj_set_style_text_font(icon, &lv_font_montserrat_48, 0);
  lv_obj_align(icon, LV_ALIGN_CENTER, 0, -30);

  lbl_alert_msg = lv_label_create(scr_alert);
  lv_label_set_text(lbl_alert_msg, "Alert!");
  lv_obj_set_style_text_color(lbl_alert_msg, lv_color_hex(0xfecaca), 0);
  lv_label_set_long_mode(lbl_alert_msg, LV_LABEL_LONG_WRAP);
  lv_obj_set_width(lbl_alert_msg, DISPLAY_WIDTH - 30);
  lv_obj_align(lbl_alert_msg, LV_ALIGN_CENTER, 0, 30);
}}

void showAlertScreen(const char* message) {{
  lv_label_set_text(lbl_alert_msg, message);
  lv_scr_load_anim(scr_alert, LV_SCR_LOAD_ANIM_FADE_IN, 200, 0, false);
}}
"""


def _oled_display_cpp(project_name: str) -> str:
    return f"""\
// SSD1306 OLED display driver (128x64) — no LVGL, uses direct drawing
#include "display.h"
#include <Wire.h>
#include <SSD1306Wire.h>

SSD1306Wire display(0x3C, SDA, SCL);  // I2C address 0x3C

void displaySetup() {{
  display.init();
  display.flipScreenVertically();
  display.clear();
  display.setFont(ArialMT_Plain_10);
  display.setTextAlignment(TEXT_ALIGN_CENTER);
  display.drawString(64, 20, "{project_name}");
  display.setFont(ArialMT_Plain_10);
  display.drawString(64, 40, "iotforge device");
  display.display();
}}

void displayLoop() {{
  // No LVGL needed for OLED — update on data change
}}

void showBootScreen() {{
  display.clear();
  display.setFont(ArialMT_Plain_16);
  display.setTextAlignment(TEXT_ALIGN_CENTER);
  display.drawString(64, 16, "{project_name}");
  display.setFont(ArialMT_Plain_10);
  display.drawString(64, 40, "Starting...");
  display.display();
}}

void showSensorScreen(float temperature, float humidity, float extra) {{
  display.clear();
  display.setFont(ArialMT_Plain_10);
  display.setTextAlignment(TEXT_ALIGN_LEFT);

  char buf[32];
  snprintf(buf, sizeof(buf), "Temp:  %.1f C", temperature);
  display.drawString(0, 0, buf);
  snprintf(buf, sizeof(buf), "Hum:   %.1f %%", humidity);
  display.drawString(0, 16, buf);
  snprintf(buf, sizeof(buf), "Extra: %.2f", extra);
  display.drawString(0, 32, buf);
  display.drawLine(0, 54, 128, 54);
  display.drawString(0, 55, "{project_name}");
  display.display();
}}

void showStatusScreen(bool wifi_ok, bool mqtt_ok, const char* device_id, uint32_t uptime_s) {{
  display.clear();
  display.setFont(ArialMT_Plain_10);
  display.setTextAlignment(TEXT_ALIGN_LEFT);
  display.drawString(0,  0, String("WiFi: ") + (wifi_ok ? "OK" : "FAIL"));
  display.drawString(0, 12, String("MQTT: ") + (mqtt_ok ? "OK" : "FAIL"));
  display.drawString(0, 24, String("ID:   ") + device_id);
  char upbuf[24];
  snprintf(upbuf, sizeof(upbuf), "Up:   %02luh %02lum", uptime_s/3600, (uptime_s%3600)/60);
  display.drawString(0, 36, upbuf);
  display.display();
}}

void showAlertScreen(const char* message) {{
  display.clear();
  display.setFont(ArialMT_Plain_10);
  display.setTextAlignment(TEXT_ALIGN_CENTER);
  display.drawString(64, 0,  "! ALERT !");
  display.setTextAlignment(TEXT_ALIGN_LEFT);
  display.drawStringMaxWidth(0, 18, 128, message);
  display.display();
}}
"""


def _main_cpp_display_patch() -> str:
    return """\

// ── Display integration — add to main.cpp ────────────────────────
// In setup():
//   displaySetup();
//   showBootScreen();
//   delay(2000);
//
// In loop():
//   displayLoop();
//   // After reading sensors:
//   showSensorScreen(temperature, humidity, pressure);
//   // Every 30s show status:
//   showStatusScreen(WiFi.isConnected(), mqttClient.connected(), DEVICE_ID, millis()/1000);
"""


def generate_display(project_dir: Path, display: str = "ili9341"):
    d = DISPLAYS.get(display, DISPLAYS["ili9341"])
    is_oled = display == "ssd1306"
    project_name = project_dir.name

    fw_inc = project_dir / "firmware" / "include"
    fw_src = project_dir / "firmware" / "src"

    if not fw_inc.exists():
        return  # No firmware in project

    (fw_inc / "display.h").write_text(_display_h(display))

    if is_oled:
        (fw_src / "display.cpp").write_text(_oled_display_cpp(project_name))
    else:
        (fw_src / "display.cpp").write_text(_display_cpp_ili9341(project_name))

    # Patch platformio.ini
    pio = project_dir / "firmware" / "platformio.ini"
    if pio.exists():
        text = pio.read_text()
        if d["lib"] not in text:
            if is_oled:
                lvgl_deps = f"    {d['lib']}\n    Wire"
            else:
                lvgl_deps = f"    {d['lib']}\n    lvgl/lvgl @ ^8.3"
            text = text.replace("lib_deps =", f"lib_deps =\n{lvgl_deps}")
            pio.write_text(text)

    # Patch hint into main.cpp
    main_cpp = fw_src / "main.cpp"
    if main_cpp.exists() and "displaySetup" not in main_cpp.read_text():
        main_cpp.write_text(main_cpp.read_text() + _main_cpp_display_patch())

    # Write display README
    (project_dir / "firmware" / "DISPLAY.md").write_text(f"""\
# Display Setup — {d['name']}

Display: **{d['name']}** ({d['w']}×{d['h']} px)

## Wiring (ILI9341 / SPI)

| ESP32 Pin | Display Pin |
|-----------|------------|
| GPIO 23   | MOSI       |
| GPIO 19   | MISO       |
| GPIO 18   | SCLK       |
| GPIO 5    | CS         |
| GPIO 2    | DC         |
| GPIO 4    | RST        |
| GPIO 15   | BL (PWM)   |
| 3.3V      | VCC        |
| GND       | GND        |

## Screens

| Screen | Function | When shown |
|--------|----------|-----------|
| Boot   | `showBootScreen()` | `setup()` — device startup |
| Sensor | `showSensorScreen(temp, hum, extra)` | After each sensor read |
| Status | `showStatusScreen(wifi, mqtt, id, uptime)` | Every 30s heartbeat |
| Alert  | `showAlertScreen("message")` | On threshold breach |

## Customising

Edit `firmware/src/display.cpp` to:
- Change fonts (`lv_font_montserrat_*`)
- Add new screens
- Add touch input (if your display has a touch controller)
- Add animations
""")
