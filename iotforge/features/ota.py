"""OTA (Over-the-Air) firmware update scaffold."""

from pathlib import Path


# ── Firmware (ESP32) ────────────────────────────────────────────────────────

OTA_H = """\
#pragma once
#include <Arduino.h>

void setupOTA();
void checkOTA();  // Call in loop() to poll for updates
"""

OTA_CPP = """\
#include "ota.h"
#include "config.h"
#include <HTTPClient.h>
#include <HTTPUpdate.h>
#include <WiFiClientSecure.h>

// Called via MQTT cmd "ota_check" or on a schedule
void checkOTA() {
  Serial.println("[OTA] Checking for firmware update...");

  WiFiClient client;
  HTTPClient http;

  String url = String(OTA_SERVER) + "/api/ota/firmware/latest/?device_id=" + DEVICE_ID + "&current_ver=" + FIRMWARE_VER;
  http.begin(client, url);
  int code = http.GET();

  if (code == 200) {
    String body = http.getString();
    // Parse version from response
    Serial.println("[OTA] New firmware available: " + body);
    http.end();

    // Download and flash
    String binUrl = String(OTA_SERVER) + "/api/ota/firmware/download/?device_id=" + DEVICE_ID;
    t_httpUpdate_return ret = httpUpdate.update(client, binUrl);

    switch (ret) {
      case HTTP_UPDATE_FAILED:
        Serial.printf("[OTA] Failed: (%d) %s\\n", httpUpdate.getLastError(), httpUpdate.getLastErrorString().c_str());
        break;
      case HTTP_UPDATE_NO_UPDATES:
        Serial.println("[OTA] Already up to date.");
        break;
      case HTTP_UPDATE_OK:
        Serial.println("[OTA] Update successful! Rebooting...");
        // ESP will restart automatically
        break;
    }
  } else if (code == 204) {
    Serial.println("[OTA] Firmware is up to date.");
  } else {
    Serial.printf("[OTA] Server error: %d\\n", code);
  }
  http.end();
}

void setupOTA() {
  httpUpdate.setLedPin(LED_BUILTIN, LOW);
  httpUpdate.onStart([]()    { Serial.println("[OTA] Starting update..."); });
  httpUpdate.onEnd([]()      { Serial.println("[OTA] Update done."); });
  httpUpdate.onProgress([](int cur, int total) {
    Serial.printf("[OTA] Progress: %d/%d bytes\\r", cur, total);
  });
  httpUpdate.onError([](int err) {
    Serial.printf("[OTA] Error: %d\\n", err);
  });
}
"""

OTA_CONFIG_PATCH = """\
// ── OTA ───────────────────────────────────────────────────────────
#define OTA_SERVER      "http://localhost:8000"   // Change to your backend URL
#define OTA_CHECK_EVERY_MS  3600000               // Check every 1 hour
"""

# ── Django backend ────────────────────────────────────────────────────────────

DJANGO_OTA_MODEL = """\
from django.db import models


class FirmwareRelease(models.Model):
    version      = models.CharField(max_length=20, unique=True)
    board        = models.CharField(max_length=50, default="esp32")
    binary       = models.FileField(upload_to="firmware/")
    release_notes= models.TextField(blank=True)
    is_stable    = models.BooleanField(default=False)
    created_at   = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"v{self.version} ({self.board})"


class OTAUpdate(models.Model):
    PENDING   = "pending"
    SENT      = "sent"
    FLASHING  = "flashing"
    SUCCESS   = "success"
    FAILED    = "failed"
    STATUS_CHOICES = [(s, s) for s in [PENDING, SENT, FLASHING, SUCCESS, FAILED]]

    device    = models.ForeignKey("devices.Device", on_delete=models.CASCADE, related_name="ota_updates")
    release   = models.ForeignKey(FirmwareRelease, on_delete=models.CASCADE)
    status    = models.CharField(max_length=20, choices=STATUS_CHOICES, default=PENDING)
    started_at= models.DateTimeField(auto_now_add=True)
    finished_at= models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.device.device_id} → v{self.release.version} ({self.status})"
"""

DJANGO_OTA_VIEWS = """\
import os
from django.http import FileResponse, Http404
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser
from .models import FirmwareRelease, OTAUpdate
from .serializers import FirmwareReleaseSerializer, OTAUpdateSerializer
from devices.models import Device


class FirmwareViewSet(viewsets.ModelViewSet):
    queryset          = FirmwareRelease.objects.all()
    serializer_class  = FirmwareReleaseSerializer
    parser_classes    = [MultiPartParser]

    @action(detail=False, methods=["get"])
    def latest(self, request):
        \"\"\"Check if a device needs an update.\"\"\"
        device_id   = request.query_params.get("device_id")
        current_ver = request.query_params.get("current_ver", "0.0.0")
        board       = request.query_params.get("board", "esp32")

        latest = FirmwareRelease.objects.filter(board=board, is_stable=True).first()
        if not latest:
            return Response(status=204)  # No firmware available

        if latest.version == current_ver:
            return Response(status=204)  # Already up to date

        return Response(FirmwareReleaseSerializer(latest).data)

    @action(detail=False, methods=["get"])
    def download(self, request):
        \"\"\"Serve the firmware binary for OTA download.\"\"\"
        device_id = request.query_params.get("device_id")
        board     = request.query_params.get("board", "esp32")
        release   = FirmwareRelease.objects.filter(board=board, is_stable=True).first()

        if not release or not release.binary:
            raise Http404("No firmware found")

        # Log the OTA attempt
        try:
            device = Device.objects.get(device_id=device_id)
            OTAUpdate.objects.create(device=device, release=release, status=OTAUpdate.SENT)
        except Device.DoesNotExist:
            pass

        response = FileResponse(release.binary.open("rb"), content_type="application/octet-stream")
        response["Content-Disposition"] = f'attachment; filename="firmware_v{release.version}.bin"'
        return response

    @action(detail=False, methods=["post"])
    def ack(self, request):
        \"\"\"Device reports OTA result.\"\"\"
        device_id = request.data.get("device_id")
        version   = request.data.get("version")
        success   = request.data.get("success", True)
        try:
            device  = Device.objects.get(device_id=device_id)
            release = FirmwareRelease.objects.get(version=version)
            update  = OTAUpdate.objects.filter(device=device, release=release).last()
            if update:
                update.status     = OTAUpdate.SUCCESS if success else OTAUpdate.FAILED
                update.finished_at = timezone.now()
                update.save()
            if success:
                device.fw_version = version
                device.save()
        except Exception:
            pass
        return Response({"ok": True})
"""

DJANGO_OTA_SERIALIZERS = """\
from rest_framework import serializers
from .models import FirmwareRelease, OTAUpdate


class FirmwareReleaseSerializer(serializers.ModelSerializer):
    class Meta:
        model  = FirmwareRelease
        fields = ["id", "version", "board", "release_notes", "is_stable", "created_at"]


class OTAUpdateSerializer(serializers.ModelSerializer):
    device_id = serializers.CharField(source="device.device_id", read_only=True)
    version   = serializers.CharField(source="release.version", read_only=True)

    class Meta:
        model  = OTAUpdate
        fields = ["id", "device_id", "version", "status", "started_at", "finished_at"]
"""

# ── React OTA page ────────────────────────────────────────────────────────────

OTA_JSX = """\
import { useEffect, useState } from "react";
import { Upload, Cpu, CheckCircle, XCircle, Clock } from "lucide-react";
import api from "../lib/api";

const STATUS_ICON = {
  success:  <CheckCircle size={14} className="text-green-400" />,
  failed:   <XCircle    size={14} className="text-red-400"   />,
  pending:  <Clock      size={14} className="text-yellow-400"/>,
  sent:     <Clock      size={14} className="text-blue-400"  />,
};

export default function OTA() {
  const [releases, setReleases] = useState([]);
  const [file,     setFile]     = useState(null);
  const [form,     setForm]     = useState({ version: "", board: "esp32", release_notes: "", is_stable: false });
  const [uploading,setUploading]= useState(false);
  const [msg,      setMsg]      = useState("");

  const fetchReleases = async () => {
    const { data } = await api.get("/ota/firmware/");
    setReleases(data.results || data);
  };

  useEffect(() => { fetchReleases(); }, []);

  const upload = async () => {
    if (!file || !form.version) return;
    setUploading(true); setMsg("");
    const fd = new FormData();
    fd.append("binary", file);
    Object.entries(form).forEach(([k, v]) => fd.append(k, v));
    try {
      await api.post("/ota/firmware/", fd, { headers: { "Content-Type": "multipart/form-data" } });
      setMsg("✓ Firmware uploaded successfully");
      setFile(null);
      fetchReleases();
    } catch (e) {
      setMsg("✗ Upload failed: " + (e.response?.data?.detail || e.message));
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="p-6 space-y-6">
      <h1 className="text-2xl font-bold">OTA Firmware Updates</h1>

      {/* Upload panel */}
      <div className="bg-gray-900 border border-gray-800 rounded-xl p-5 space-y-4">
        <h2 className="font-semibold flex items-center gap-2"><Upload size={16} /> Upload Firmware</h2>
        <div className="grid grid-cols-2 gap-3">
          {[["version","Version (e.g. 1.2.0)"],["board","Board"]].map(([k,ph]) => (
            <input key={k} placeholder={ph} value={form[k]}
              onChange={e => setForm(p => ({...p,[k]:e.target.value}))}
              className="bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm" />
          ))}
        </div>
        <textarea placeholder="Release notes..." value={form.release_notes}
          onChange={e => setForm(p => ({...p,release_notes:e.target.value}))}
          className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm h-20 resize-none" />
        <div className="flex items-center gap-4">
          <label className="flex items-center gap-2 text-sm cursor-pointer">
            <input type="checkbox" checked={form.is_stable}
              onChange={e => setForm(p => ({...p,is_stable:e.target.checked}))}
              className="accent-brand-500" />
            Mark as stable (devices will auto-update)
          </label>
        </div>
        <div className="flex items-center gap-3">
          <label className="flex-1 bg-gray-800 border border-dashed border-gray-600 rounded-lg px-3 py-2 text-sm cursor-pointer hover:border-brand-500 text-center">
            {file ? file.name : "Click to select .bin file"}
            <input type="file" accept=".bin" className="hidden" onChange={e => setFile(e.target.files[0])} />
          </label>
          <button onClick={upload} disabled={uploading || !file || !form.version}
            className="px-4 py-2 bg-brand-500 hover:bg-brand-600 disabled:opacity-40 rounded-lg text-sm font-medium">
            {uploading ? "Uploading…" : "Upload"}
          </button>
        </div>
        {msg && <p className={`text-sm ${msg.startsWith("✓") ? "text-green-400" : "text-red-400"}`}>{msg}</p>}
      </div>

      {/* Releases table */}
      <div className="bg-gray-900 border border-gray-800 rounded-xl p-5">
        <h2 className="font-semibold flex items-center gap-2 mb-4"><Cpu size={16}/> Firmware Releases</h2>
        {releases.length === 0 ? (
          <p className="text-gray-500 text-sm text-center py-6">No releases yet.</p>
        ) : (
          <table className="w-full text-sm">
            <thead>
              <tr className="text-gray-500 text-left border-b border-gray-800">
                {["Version","Board","Notes","Stable","Uploaded"].map(h => <th key={h} className="pb-2 pr-4">{h}</th>)}
              </tr>
            </thead>
            <tbody>
              {releases.map(r => (
                <tr key={r.id} className="border-b border-gray-800/40">
                  <td className="py-2 pr-4 font-mono text-brand-400">v{r.version}</td>
                  <td className="py-2 pr-4 text-gray-400">{r.board}</td>
                  <td className="py-2 pr-4 text-gray-500 max-w-xs truncate">{r.release_notes || "—"}</td>
                  <td className="py-2 pr-4">{r.is_stable ? <span className="text-green-400">✓ Stable</span> : <span className="text-gray-500">Draft</span>}</td>
                  <td className="py-2 text-gray-500">{new Date(r.created_at).toLocaleDateString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}
"""


def generate_ota(project_dir: Path, backend: str):
    """Add OTA scaffold to an existing iotforge project."""
    # Firmware
    fw_src = project_dir / "firmware" / "src"
    fw_inc = project_dir / "firmware" / "include"
    if fw_src.exists():
        (fw_inc / "ota.h").write_text(OTA_H)
        (fw_src / "ota.cpp").write_text(OTA_CPP)
        # Patch config.h
        cfg_h = fw_inc / "config.h"
        if cfg_h.exists() and "OTA_SERVER" not in cfg_h.read_text():
            cfg_h.write_text(cfg_h.read_text() + "\n" + OTA_CONFIG_PATCH)
        # Patch platformio.ini
        pio = project_dir / "firmware" / "platformio.ini"
        if pio.exists() and "HTTPUpdate" not in pio.read_text():
            pio.write_text(pio.read_text().rstrip() + "\n    esp8266/ESPAsyncTCP @ ^1.2\n")

    # Backend
    if backend == "django":
        ota_dir = project_dir / "backend" / "ota"
        ota_dir.mkdir(exist_ok=True)
        (ota_dir / "__init__.py").write_text("")
        (ota_dir / "models.py").write_text(DJANGO_OTA_MODEL)
        (ota_dir / "views.py").write_text(DJANGO_OTA_VIEWS)
        (ota_dir / "serializers.py").write_text(DJANGO_OTA_SERIALIZERS)
        (ota_dir / "urls.py").write_text(
            "from django.urls import path, include\n"
            "from rest_framework.routers import DefaultRouter\n"
            "from .views import FirmwareViewSet\n"
            "router = DefaultRouter()\n"
            "router.register('firmware', FirmwareViewSet)\n"
            "urlpatterns = [path('', include(router.urls))]\n"
        )
        (ota_dir / "admin.py").write_text(
            "from django.contrib import admin\n"
            "from .models import FirmwareRelease, OTAUpdate\n"
            "admin.site.register(FirmwareRelease)\n"
            "admin.site.register(OTAUpdate)\n"
        )
        # Patch settings INSTALLED_APPS
        settings = project_dir / "backend" / "config" / "settings.py"
        if settings.exists() and '"ota"' not in settings.read_text():
            settings.write_text(settings.read_text().replace(
                '"devices",', '"devices",\n    "ota",'
            ))
        # Patch urls
        urls = project_dir / "backend" / "config" / "urls.py"
        if urls.exists() and "ota" not in urls.read_text():
            urls.write_text(urls.read_text().rstrip() + '\n    path("api/ota/", include("ota.urls")),\n]\n')

    # Frontend
    ota_page = project_dir / "frontend" / "src" / "pages"
    if ota_page.exists():
        (ota_page / "OTA.jsx").write_text(OTA_JSX)
