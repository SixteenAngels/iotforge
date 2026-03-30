"""
Remaining features:
  shadow   — device twin / last known state
  export   — CSV/JSON/Parquet data export
  rbac     — role-based access control
  e2e      — Playwright end-to-end tests
  lora     — LoRa/LoRaWAN firmware + backend
  docs     — API docs + Postman collection
"""

from pathlib import Path
import json


# ══════════════════════════════════════════════════════════════════
# SHADOW — device twin
# ══════════════════════════════════════════════════════════════════

SHADOW_MODEL = '''\
from django.db import models


class DeviceShadow(models.Model):
    """Stores last known + desired state for each device."""
    device         = models.OneToOneField("devices.Device", on_delete=models.CASCADE, related_name="shadow")
    reported_state = models.JSONField(default=dict, help_text="Last state reported by device")
    desired_state  = models.JSONField(default=dict, help_text="State we want the device to have")
    delta          = models.JSONField(default=dict, help_text="reported XOR desired (auto-computed)")
    reported_at    = models.DateTimeField(null=True, blank=True)
    updated_at     = models.DateTimeField(auto_now=True)

    def compute_delta(self):
        delta = {}
        for k, v in self.desired_state.items():
            if self.reported_state.get(k) != v:
                delta[k] = {"desired": v, "reported": self.reported_state.get(k)}
        self.delta = delta

    def save(self, *args, **kwargs):
        self.compute_delta()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Shadow({self.device.device_id})"
'''

SHADOW_VIEWS = '''\
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import DeviceShadow
from .serializers import DeviceShadowSerializer
import paho.mqtt.publish as publish
import json
from django.conf import settings


class DeviceShadowViewSet(viewsets.ReadOnlyModelViewSet):
    queryset         = DeviceShadow.objects.select_related("device")
    serializer_class = DeviceShadowSerializer

    @action(detail=True, methods=["patch"])
    def desired(self, request, pk=None):
        """Update the desired state — sends delta to device via MQTT."""
        shadow = self.get_object()
        shadow.desired_state.update(request.data)
        shadow.save()

        # Push delta to device
        if shadow.delta:
            try:
                publish.single(
                    topic    = f"{shadow.device.device_id}/shadow/delta",
                    payload  = json.dumps(shadow.delta),
                    hostname = settings.MQTT_BROKER,
                    port     = settings.MQTT_PORT,
                )
            except Exception:
                pass

        return Response(DeviceShadowSerializer(shadow).data)

    @action(detail=True, methods=["get"])
    def delta(self, request, pk=None):
        shadow = self.get_object()
        return Response(shadow.delta)
'''

SHADOW_SERIALIZER = '''\
from rest_framework import serializers
from .models import DeviceShadow


class DeviceShadowSerializer(serializers.ModelSerializer):
    device_id = serializers.CharField(source="device.device_id", read_only=True)

    class Meta:
        model  = DeviceShadow
        fields = ["id","device_id","reported_state","desired_state","delta","reported_at","updated_at"]
'''

SHADOW_JSX = '''\
import { useEffect, useState } from "react"
import { Copy, RefreshCw } from "lucide-react"
import api from "../lib/api"

export default function Shadow() {
  const [shadows, setShadows] = useState([])
  const load = async () => { const { data } = await api.get("/shadow/"); setShadows(data.results || data) }
  useEffect(() => { load() }, [])

  return (
    <div className="p-6 space-y-6">
      <h1 className="text-2xl font-bold">Device Shadows</h1>
      <div className="grid gap-4">
        {shadows.map(s => (
          <div key={s.id} className="bg-gray-900 border border-gray-800 rounded-xl p-5">
            <div className="flex items-center justify-between mb-4">
              <p className="font-semibold text-cyan-400">{s.device_id}</p>
              <span className="text-xs text-gray-500">Updated {new Date(s.updated_at).toLocaleTimeString()}</span>
            </div>
            <div className="grid grid-cols-3 gap-4">
              {[["Reported", s.reported_state, "green"], ["Desired", s.desired_state, "blue"], ["Delta", s.delta, "orange"]].map(([label, state, col]) => (
                <div key={label}>
                  <p className={`text-xs text-${col}-400 font-semibold mb-2`}>{label}</p>
                  <pre className="bg-gray-800 rounded-lg p-3 text-xs text-gray-300 overflow-auto max-h-40">
                    {JSON.stringify(state, null, 2)}
                  </pre>
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
'''

SHADOW_BRIDGE_PATCH = '''\
# ── Shadow bridge — add to mqtt_bridge.py on_message() ──────────────────────
# When a device reports its state, update its shadow:

# from shadow.models import DeviceShadow
# from django.utils import timezone
#
# if msg.topic.endswith("/shadow/reported"):
#     shadow, _ = DeviceShadow.objects.get_or_create(device=device)
#     shadow.reported_state = payload
#     shadow.reported_at    = timezone.now()
#     shadow.save()
#     # If there is a delta, push it back
#     if shadow.delta:
#         client.publish(f"{device_id}/shadow/delta", json.dumps(shadow.delta))
'''


def generate_shadow(project_dir: Path, backend: str):
    if backend == "django":
        d = project_dir / "backend" / "shadow"
        d.mkdir(exist_ok=True)
        for fn, content in [
            ("__init__.py", ""),
            ("models.py", SHADOW_MODEL),
            ("views.py", SHADOW_VIEWS),
            ("serializers.py", SHADOW_SERIALIZER),
            ("admin.py", "from django.contrib import admin\nfrom .models import DeviceShadow\nadmin.site.register(DeviceShadow)\n"),
            ("urls.py", "from django.urls import path,include\nfrom rest_framework.routers import DefaultRouter\nfrom .views import DeviceShadowViewSet\nrouter=DefaultRouter()\nrouter.register('',DeviceShadowViewSet)\nurlpatterns=[path('',include(router.urls))]\n"),
            ("bridge_patch.py", SHADOW_BRIDGE_PATCH),
        ]:
            (d / fn).write_text(content)
        settings = project_dir / "backend" / "config" / "settings.py"
        if settings.exists() and '"shadow"' not in settings.read_text():
            settings.write_text(settings.read_text().replace('"devices",', '"devices",\n    "shadow",'))
        urls = project_dir / "backend" / "config" / "urls.py"
        if urls.exists() and '"shadow"' not in urls.read_text():
            urls.write_text(urls.read_text().rstrip() + '\n    path("api/shadow/", include("shadow.urls")),\n]\n')
    pages = project_dir / "frontend" / "src" / "pages"
    if pages.exists():
        (pages / "Shadow.jsx").write_text(SHADOW_JSX)


# ══════════════════════════════════════════════════════════════════
# EXPORT — CSV / JSON data export
# ══════════════════════════════════════════════════════════════════

EXPORT_VIEW = '''\
import csv
import json
from datetime import datetime
from django.http import HttpResponse, JsonResponse
from rest_framework.decorators import api_view
from rest_framework.response import Response
from devices.models import Device, SensorReading


@api_view(["GET"])
def export_readings(request):
    """
    Export sensor readings.
    Query params:
      format     csv | json  (default: json)
      device_id  filter by device
      from       ISO datetime
      to         ISO datetime
      limit      max rows (default 10000)
    """
    fmt       = request.query_params.get("format", "json")
    device_id = request.query_params.get("device_id")
    from_dt   = request.query_params.get("from")
    to_dt     = request.query_params.get("to")
    limit     = int(request.query_params.get("limit", 10000))

    qs = SensorReading.objects.select_related("device").order_by("-recorded_at")
    if device_id:
        qs = qs.filter(device__device_id=device_id)
    if from_dt:
        qs = qs.filter(recorded_at__gte=from_dt)
    if to_dt:
        qs = qs.filter(recorded_at__lte=to_dt)
    qs = qs[:limit]

    if fmt == "csv":
        response = HttpResponse(content_type="text/csv")
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        response["Content-Disposition"] = f\'attachment; filename="readings_{ts}.csv"\'
        rows = list(qs.values("device__device_id", "payload", "recorded_at"))
        if not rows:
            return response

        # Flatten payload fields
        all_keys = set()
        for r in rows:
            if isinstance(r["payload"], dict):
                all_keys.update(r["payload"].keys())
        fieldnames = ["device_id", "recorded_at"] + sorted(all_keys)

        writer = csv.DictWriter(response, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for r in rows:
            row = {"device_id": r["device__device_id"], "recorded_at": r["recorded_at"].isoformat()}
            if isinstance(r["payload"], dict):
                row.update(r["payload"])
            writer.writerow(row)
        return response

    else:
        data = [
            {"device_id": r.device.device_id, "payload": r.payload, "recorded_at": r.recorded_at.isoformat()}
            for r in qs
        ]
        response = HttpResponse(
            json.dumps({"count": len(data), "readings": data}, default=str),
            content_type="application/json",
        )
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        response["Content-Disposition"] = f\'attachment; filename="readings_{ts}.json"\'
        return response


@api_view(["GET"])
def export_devices(request):
    fmt = request.query_params.get("format", "json")
    devices = Device.objects.all()
    if fmt == "csv":
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = \'attachment; filename="devices.csv"\'
        writer = csv.DictWriter(response, fieldnames=["device_id","name","board","fw_version","is_online","last_seen","created_at"])
        writer.writeheader()
        for d in devices:
            writer.writerow({"device_id":d.device_id,"name":d.name,"board":d.board,
                             "fw_version":d.fw_version,"is_online":d.is_online,
                             "last_seen":d.last_seen,"created_at":d.created_at})
        return response
    data = [{"device_id":d.device_id,"name":d.name,"board":d.board,
             "is_online":d.is_online,"created_at":d.created_at.isoformat()} for d in devices]
    return JsonResponse({"devices": data})
'''

EXPORT_JSX = '''\
import { useState } from "react"
import { Download, FileText, Braces } from "lucide-react"
import api from "../lib/api"

export default function Export() {
  const [form, setForm] = useState({ format:"csv", device_id:"", from:"", to:"", limit:10000 })

  const download = async (type) => {
    const params = new URLSearchParams({ ...form })
    const url = `/api/export/${type}/?${params}`
    const res = await fetch(url, { headers: { Authorization: `Bearer ${localStorage.getItem("iotforge_token")}` } })
    const blob = await res.blob()
    const cd   = res.headers.get("content-disposition") || ""
    const name = cd.match(/filename="([^"]+)"/)?.[1] || `${type}.${form.format}`
    const a    = document.createElement("a")
    a.href = URL.createObjectURL(blob); a.download = name; a.click()
  }

  return (
    <div className="p-6 space-y-6">
      <h1 className="text-2xl font-bold flex items-center gap-2"><Download className="text-teal-400"/> Data Export</h1>
      <div className="bg-gray-900 border border-gray-800 rounded-xl p-5 space-y-4 max-w-lg">
        <div className="grid grid-cols-2 gap-3">
          <div>
            <label className="text-xs text-gray-400 mb-1 block">Format</label>
            <select value={form.format} onChange={e=>setForm(p=>({...p,format:e.target.value}))}
              className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm">
              <option value="csv">CSV</option>
              <option value="json">JSON</option>
            </select>
          </div>
          <div>
            <label className="text-xs text-gray-400 mb-1 block">Device ID (optional)</label>
            <input placeholder="all devices" value={form.device_id}
              onChange={e=>setForm(p=>({...p,device_id:e.target.value}))}
              className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm"/>
          </div>
          <div>
            <label className="text-xs text-gray-400 mb-1 block">From</label>
            <input type="datetime-local" value={form.from}
              onChange={e=>setForm(p=>({...p,from:e.target.value}))}
              className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm"/>
          </div>
          <div>
            <label className="text-xs text-gray-400 mb-1 block">To</label>
            <input type="datetime-local" value={form.to}
              onChange={e=>setForm(p=>({...p,to:e.target.value}))}
              className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm"/>
          </div>
          <div>
            <label className="text-xs text-gray-400 mb-1 block">Max rows</label>
            <input type="number" value={form.limit}
              onChange={e=>setForm(p=>({...p,limit:e.target.value}))}
              className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm"/>
          </div>
        </div>
        <div className="flex gap-3 pt-2">
          <button onClick={()=>download("readings")}
            className="flex-1 flex items-center justify-center gap-2 py-2 bg-teal-500/20 border border-teal-500/30 text-teal-400 hover:bg-teal-500/30 rounded-lg text-sm font-medium">
            <FileText size={14}/> Export Readings
          </button>
          <button onClick={()=>download("devices")}
            className="flex-1 flex items-center justify-center gap-2 py-2 bg-blue-500/20 border border-blue-500/30 text-blue-400 hover:bg-blue-500/30 rounded-lg text-sm font-medium">
            <Braces size={14}/> Export Devices
          </button>
        </div>
      </div>
    </div>
  )
}
'''


def generate_export(project_dir: Path, backend: str):
    if backend == "django":
        export_dir = project_dir / "backend" / "export"
        export_dir.mkdir(exist_ok=True)
        (export_dir / "__init__.py").write_text("")
        (export_dir / "views.py").write_text(EXPORT_VIEW)
        (export_dir / "urls.py").write_text(
            "from django.urls import path\nfrom .views import export_readings, export_devices\n"
            "urlpatterns = [\n    path('readings/', export_readings),\n    path('devices/', export_devices),\n]\n"
        )
        urls = project_dir / "backend" / "config" / "urls.py"
        if urls.exists() and '"export"' not in urls.read_text():
            urls.write_text(urls.read_text().rstrip() + '\n    path("api/export/", include("export.urls")),\n]\n')
    pages = project_dir / "frontend" / "src" / "pages"
    if pages.exists():
        (pages / "Export.jsx").write_text(EXPORT_JSX)


# ══════════════════════════════════════════════════════════════════
# RBAC — role-based access control
# ══════════════════════════════════════════════════════════════════

RBAC_MODEL = '''\
from django.db import models
from django.contrib.auth.models import User


class Role(models.Model):
    ADMIN    = "admin"
    OPERATOR = "operator"
    VIEWER   = "viewer"
    CHOICES  = [(r,r) for r in [ADMIN, OPERATOR, VIEWER]]

    name        = models.CharField(max_length=50, choices=CHOICES, unique=True)
    description = models.TextField(blank=True)

    # Permissions
    can_send_commands = models.BooleanField(default=False)
    can_edit_devices  = models.BooleanField(default=False)
    can_export_data   = models.BooleanField(default=False)
    can_manage_alerts = models.BooleanField(default=False)
    can_manage_users  = models.BooleanField(default=False)
    can_push_firmware = models.BooleanField(default=False)

    def __str__(self):
        return self.name

    @classmethod
    def defaults(cls):
        cls.objects.get_or_create(name=cls.ADMIN,    defaults=dict(can_send_commands=True,can_edit_devices=True,can_export_data=True,can_manage_alerts=True,can_manage_users=True,can_push_firmware=True))
        cls.objects.get_or_create(name=cls.OPERATOR, defaults=dict(can_send_commands=True,can_edit_devices=True,can_export_data=True,can_manage_alerts=True))
        cls.objects.get_or_create(name=cls.VIEWER,   defaults=dict(can_export_data=True))


class UserRole(models.Model):
    user       = models.OneToOneField(User, on_delete=models.CASCADE, related_name="role_assignment")
    role       = models.ForeignKey(Role, on_delete=models.SET_NULL, null=True)
    assigned_at= models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} → {self.role}"
'''

RBAC_PERMISSIONS = '''\
from rest_framework.permissions import BasePermission


def _get_role(user):
    try:
        return user.role_assignment.role
    except Exception:
        return None


class IsAdmin(BasePermission):
    def has_permission(self, request, view):
        r = _get_role(request.user)
        return r and r.name == "admin"


class CanSendCommands(BasePermission):
    def has_permission(self, request, view):
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return True
        r = _get_role(request.user)
        return r and r.can_send_commands


class CanEditDevices(BasePermission):
    def has_permission(self, request, view):
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return True
        r = _get_role(request.user)
        return r and r.can_edit_devices


class CanExportData(BasePermission):
    def has_permission(self, request, view):
        r = _get_role(request.user)
        return r and r.can_export_data


class CanPushFirmware(BasePermission):
    def has_permission(self, request, view):
        r = _get_role(request.user)
        return r and r.can_push_firmware
'''

RBAC_JSX = '''\
import { useEffect, useState } from "react"
import { Shield, User } from "lucide-react"
import api from "../lib/api"

const ROLE_COLOR = { admin:"text-red-400", operator:"text-yellow-400", viewer:"text-blue-400" }

export default function RBAC() {
  const [users, setUsers] = useState([])
  useEffect(() => { api.get("/rbac/users/").then(r => setUsers(r.data.results || r.data)) }, [])

  return (
    <div className="p-6 space-y-6">
      <h1 className="text-2xl font-bold flex items-center gap-2"><Shield className="text-red-400"/> Access Control</h1>
      <div className="bg-gray-900 border border-gray-800 rounded-xl p-5">
        <h2 className="font-semibold mb-4">User Roles</h2>
        <table className="w-full text-sm">
          <thead><tr className="text-gray-500 border-b border-gray-800">
            <th className="text-left pb-2">User</th><th className="text-left pb-2">Role</th><th className="text-left pb-2">Since</th>
          </tr></thead>
          <tbody>
            {users.map(u => (
              <tr key={u.id} className="border-b border-gray-800/40">
                <td className="py-2 flex items-center gap-2"><User size={14} className="text-gray-500"/>{u.username}</td>
                <td className="py-2"><span className={`font-semibold ${ROLE_COLOR[u.role] || "text-gray-400"}`}>{u.role || "no role"}</span></td>
                <td className="py-2 text-gray-500">{u.assigned_at ? new Date(u.assigned_at).toLocaleDateString() : "—"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
'''


def generate_rbac(project_dir: Path, backend: str):
    if backend == "django":
        d = project_dir / "backend" / "rbac"
        d.mkdir(exist_ok=True)
        (d / "__init__.py").write_text("")
        (d / "models.py").write_text(RBAC_MODEL)
        (d / "permissions.py").write_text(RBAC_PERMISSIONS)
        (d / "admin.py").write_text("from django.contrib import admin\nfrom .models import Role,UserRole\nadmin.site.register(Role)\nadmin.site.register(UserRole)\n")
        (d / "views.py").write_text(
            "from rest_framework import viewsets\nfrom rest_framework.response import Response\n"
            "from django.contrib.auth.models import User\nfrom .models import UserRole\n\n"
            "class UserRoleViewSet(viewsets.ReadOnlyModelViewSet):\n"
            "    from rest_framework.serializers import ModelSerializer\n"
            "    queryset = User.objects.all()\n"
            "    def list(self, request):\n"
            "        data = [{'id':u.id,'username':u.username,'role':getattr(getattr(u,'role_assignment',None),'role',None) and u.role_assignment.role.name,'assigned_at':getattr(getattr(u,'role_assignment',None),'assigned_at',None)} for u in self.queryset]\n"
            "        return Response(data)\n"
        )
        (d / "urls.py").write_text(
            "from django.urls import path,include\nfrom rest_framework.routers import DefaultRouter\n"
            "from .views import UserRoleViewSet\nrouter=DefaultRouter()\nrouter.register('users',UserRoleViewSet)\n"
            "urlpatterns=[path('',include(router.urls))]\n"
        )
        settings = project_dir / "backend" / "config" / "settings.py"
        if settings.exists() and '"rbac"' not in settings.read_text():
            settings.write_text(settings.read_text().replace('"devices",', '"devices",\n    "rbac",'))
        urls = project_dir / "backend" / "config" / "urls.py"
        if urls.exists() and '"rbac"' not in urls.read_text():
            urls.write_text(urls.read_text().rstrip() + '\n    path("api/rbac/", include("rbac.urls")),\n]\n')
    pages = project_dir / "frontend" / "src" / "pages"
    if pages.exists():
        (pages / "RBAC.jsx").write_text(RBAC_JSX)


# ══════════════════════════════════════════════════════════════════
# E2E — Playwright tests
# ══════════════════════════════════════════════════════════════════

E2E_PACKAGE = '''\
{
  "name": "e2e",
  "version": "0.1.0",
  "scripts": {
    "test":      "playwright test",
    "test:ui":   "playwright test --ui",
    "test:debug":"playwright test --debug",
    "report":    "playwright show-report"
  },
  "devDependencies": {
    "@playwright/test": "^1.43"
  }
}
'''

PLAYWRIGHT_CONFIG = '''\
const { defineConfig, devices } = require("@playwright/test");

module.exports = defineConfig({
  testDir:     "./tests",
  timeout:     30000,
  retries:     1,
  use: {
    baseURL:         process.env.BASE_URL || "http://localhost:5173",
    trace:           "on-first-retry",
    screenshot:      "only-on-failure",
    video:           "retain-on-failure",
  },
  projects: [
    { name: "chromium", use: { ...devices["Desktop Chrome"]  } },
    { name: "firefox",  use: { ...devices["Desktop Firefox"] } },
  ],
  reporter: [["html", { outputFolder: "playwright-report" }]],
  webServer: {
    command:    "npm run dev",
    url:        "http://localhost:5173",
    cwd:        "../frontend",
    reuseExistingServer: true,
  },
});
'''

E2E_AUTH_TEST = '''\
const { test, expect } = require("@playwright/test");

test.describe("Authentication", () => {
  test("shows login page when not authenticated", async ({ page }) => {
    await page.goto("/");
    await expect(page.getByRole("heading")).toBeVisible();
    await expect(page.getByPlaceholder("username")).toBeVisible();
  });

  test("logs in with valid credentials", async ({ page }) => {
    await page.goto("/");
    await page.fill("[placeholder=username]", process.env.TEST_USER || "admin");
    await page.fill("[placeholder=password]", process.env.TEST_PASS || "admin");
    await page.getByRole("button", { name: /sign in/i }).click();
    await expect(page).toHaveURL("/");
    await expect(page.getByText("Dashboard")).toBeVisible();
  });

  test("shows error for wrong credentials", async ({ page }) => {
    await page.goto("/");
    await page.fill("[placeholder=username]", "wrong");
    await page.fill("[placeholder=password]", "wrong");
    await page.getByRole("button", { name: /sign in/i }).click();
    await expect(page.getByText(/invalid/i)).toBeVisible();
  });
});
'''

E2E_DASHBOARD_TEST = r"""\
const { test, expect } = require("@playwright/test");

test.beforeEach(async ({ page }) => {
  // Login helper
  await page.goto("/");
  await page.fill("[placeholder=username]", process.env.TEST_USER || "admin");
  await page.fill("[placeholder=password]", process.env.TEST_PASS || "admin");
  await page.getByRole("button", { name: /sign in/i }).click();
  await page.waitForURL("/");
});

test.describe("Dashboard", () => {
  test("shows stat cards", async ({ page }) => {
    await expect(page.getByText(/total devices/i)).toBeVisible();
    await expect(page.getByText(/online/i)).toBeVisible();
  });

  test("shows empty state when no devices", async ({ page }) => {
    // Expects empty state message if no devices registered
    const cards = page.locator("[data-testid=device-card]");
    const count = await cards.count();
    if (count === 0) {
      await expect(page.getByText(/no devices/i)).toBeVisible();
    }
  });

  test("navigates to device detail", async ({ page }) => {
    const cards = page.locator("a[href*='/devices/']");
    const count = await cards.count();
    if (count > 0) {
      await cards.first().click();
      await expect(page).toHaveURL(/\/devices\//);
      await expect(page.getByText(/live sensor data/i)).toBeVisible();
    }
  });
});
"""

E2E_API_TEST = r"""
const { test, expect, request } = require("@playwright/test");

const API = process.env.API_URL || "http://localhost:8000/api";
let token = "";

test.beforeAll(async () => {
  const ctx = await request.newContext();
  const res = await ctx.post(`${API}/auth/token/`, {
    data: { username: process.env.TEST_USER || "admin", password: process.env.TEST_PASS || "admin" }
  });
  const body = await res.json();
  token = body.access || body.token || "";
});

test.describe("Devices API", () => {
  test("GET /api/devices/ returns 200", async ({ request }) => {
    const res = await request.get(`${API}/devices/`, {
      headers: { Authorization: `Bearer ${token}` }
    });
    expect(res.status()).toBe(200);
  });

  test("POST /api/devices/ creates device", async ({ request }) => {
    const res = await request.post(`${API}/devices/`, {
      headers: { Authorization: `Bearer ${token}`, "Content-Type": "application/json" },
      data: { device_id: `e2e-test-${Date.now()}`, name: "E2E Test Device", board: "esp32" }
    });
    expect(res.status()).toBe(201);
    const body = await res.json();
    expect(body.device_id).toContain("e2e-test");
  });
});
"""


def generate_e2e(project_dir: Path):
    e2e = project_dir / "e2e"
    e2e.mkdir(exist_ok=True)
    (e2e / "package.json").write_text(E2E_PACKAGE)
    (e2e / "playwright.config.js").write_text(PLAYWRIGHT_CONFIG)
    (e2e / ".env.example").write_text("BASE_URL=http://localhost:5173\nAPI_URL=http://localhost:8000/api\nTEST_USER=admin\nTEST_PASS=admin\n")
    tests = e2e / "tests"
    tests.mkdir(exist_ok=True)
    (tests / "auth.spec.js").write_text(E2E_AUTH_TEST)
    (tests / "dashboard.spec.js").write_text(E2E_DASHBOARD_TEST)
    (tests / "api.spec.js").write_text(E2E_API_TEST)
    (e2e / "README.md").write_text("""\
# E2E Tests (Playwright)

```bash
npm install
npx playwright install
npm test           # run all tests
npm run test:ui    # interactive UI mode
npm run test:debug # step-through debugger
```
""")


# ══════════════════════════════════════════════════════════════════
# LORA — LoRa/LoRaWAN firmware scaffold
# ══════════════════════════════════════════════════════════════════

LORA_CONFIG_H = '''\
#pragma once

// ── LoRa Hardware (SX1276/SX1278) ────────────────────────────────
#define LORA_SS    18
#define LORA_RST   14
#define LORA_DIO0  26
#define LORA_BAND  915E6   // 915 MHz (US) | 868E6 (EU) | 433E6 (AS)

// ── LoRaWAN (OTAA) — from TTN / ChirpStack console ───────────────
// Convert MSB → LSB for DevEUI and AppEUI; AppKey stays MSB
static const u1_t DEVEUI[8]  = { 0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x01 }; // LSB
static const u1_t APPEUI[8]  = { 0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00 }; // LSB
static const u1_t APPKEY[16] = { 0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,
                                  0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x01 }; // MSB
// ── Transmission ─────────────────────────────────────────────────
#define TX_INTERVAL_S  60   // Seconds between transmissions
'''

LORA_MAIN_CPP = '''\
// LoRaWAN node using LMIC library (OTAA join)
// Works with ESP32 + SX1276/SX1278 LoRa module
#include <Arduino.h>
#include <lmic.h>
#include <hal/hal.h>
#include <SPI.h>
#include <ArduinoJson.h>
#include "lora_config.h"
#include "sensors.h"

// LMIC pin mapping for common ESP32+LoRa boards
const lmic_pinmap lmic_pins = {
  .nss   = LORA_SS,
  .rxtx  = LMIC_UNUSED_PIN,
  .rst   = LORA_RST,
  .dio   = { LORA_DIO0, LMIC_UNUSED_PIN, LMIC_UNUSED_PIN },
};

// LMIC callbacks (required by library)
void os_getArtEui(u1_t* buf) { memcpy_P(buf, APPEUI, 8); }
void os_getDevEui(u1_t* buf) { memcpy_P(buf, DEVEUI, 8); }
void os_getDevKey(u1_t* buf) { memcpy_P(buf, APPKEY, 16); }

static osjob_t sendjob;
static bool    joined = false;

void do_send(osjob_t* j) {
  if (LMIC.opmode & OP_TXRXPEND) {
    Serial.println("[LoRa] TX busy, skip.");
    return;
  }
  // Build compact payload (keep small — LoRa has byte limits!)
  // Port 1: sensor data as binary (saves bytes vs JSON)
  uint8_t payload[8];
  int16_t temp = (int16_t)(readTemperature() * 100);
  uint16_t hum = (uint16_t)(readHumidity()   * 100);
  payload[0] = (temp >> 8) & 0xFF;
  payload[1] = temp & 0xFF;
  payload[2] = (hum  >> 8) & 0xFF;
  payload[3] = hum  & 0xFF;

  LMIC_setTxData2(1, payload, sizeof(payload), 0);
  Serial.println("[LoRa] Packet queued.");
}

void onEvent(ev_t ev) {
  switch(ev) {
    case EV_JOINING:   Serial.println("[LoRa] Joining..."); break;
    case EV_JOINED:
      Serial.println("[LoRa] Joined network!");
      joined = true;
      LMIC_setLinkCheckMode(0);
      os_setTimedCallback(&sendjob, os_getTime() + sec2osticks(TX_INTERVAL_S), do_send);
      break;
    case EV_TXCOMPLETE:
      Serial.println("[LoRa] TX complete.");
      if (LMIC.txrxFlags & TXRX_ACK)  Serial.println("[LoRa] ACK received.");
      if (LMIC.dataLen > 0) {
        Serial.printf("[LoRa] Downlink %d bytes on port %d\\n", LMIC.dataLen, LMIC.frame[LMIC.dataBeg-1]);
      }
      os_setTimedCallback(&sendjob, os_getTime() + sec2osticks(TX_INTERVAL_S), do_send);
      break;
    case EV_JOIN_FAILED:  Serial.println("[LoRa] Join FAILED"); break;
    case EV_REJOIN_FAILED: Serial.println("[LoRa] Rejoin FAILED"); break;
    default: break;
  }
}

void setup() {
  Serial.begin(115200);
  setupSensors();
  os_init();
  LMIC_reset();
  LMIC_startJoining();
  Serial.println("[LoRa] OTAA join started.");
}

void loop() {
  os_runloop_once();
}
'''

LORA_PLATFORMIO = '''\
[env:esp32-lora]
platform  = espressif32
board     = esp32dev
framework = arduino
lib_deps  =
    mcci-catena/MCCI LoRaWAN LMIC library @ ^4.1
    bblanchon/ArduinoJson @ ^7.0
    DHT sensor library
monitor_speed = 115200

; Set your LoRa region:
build_flags =
    -D ARDUINO_LMIC_PROJECT_CONFIG_H_SUPPRESS
    -D CFG_us915=1    ; US 915 MHz
    ; -D CFG_eu868=1  ; EU 868 MHz
    -D CFG_sx1276_radio=1
    -D LMIC_DEBUG_LEVEL=0
'''

CHIRPSTACK_DECODER = '''\
// ChirpStack / TTN payload decoder
// Paste in your application's "Codec" / "Payload Formatter" settings

function decodeUplink(input) {
  var bytes = input.bytes;
  var port  = input.fPort;

  if (port === 1 && bytes.length >= 4) {
    var temp = ((bytes[0] << 8) | bytes[1]);
    if (temp & 0x8000) temp -= 0x10000; // sign extend
    var hum  = ((bytes[2] << 8) | bytes[3]);
    return {
      data: {
        temperature: temp  / 100.0,
        humidity:    hum   / 100.0,
      },
      warnings: [],
      errors:   [],
    };
  }
  return { data: {}, errors: ["Unknown port " + port] };
}
'''

LORA_README = '''\
# LoRa/LoRaWAN Firmware

## Hardware
- ESP32 + SX1276/SX1278 LoRa module (e.g. TTGO LoRa32, Heltec WiFi LoRa 32)
- Antenna connected!

## Setup

1. Register your device on [The Things Network](https://www.thethingsnetwork.org/) or ChirpStack
2. Copy DevEUI, AppEUI, AppKey → `firmware/include/lora_config.h`
3. Set your frequency band in `platformio.ini` (`CFG_us915`, `CFG_eu868`, `CFG_as923`)
4. Flash: `pio run --target upload`

## Payload format (Port 1)

| Bytes | Field | Scale | Unit |
|-------|-------|-------|------|
| 0-1   | Temperature | ×100 signed int16 | °C |
| 2-3   | Humidity    | ×100 uint16       | %  |

## TTN/ChirpStack decoder
Paste `lora_decoder.js` in your Application → Payload Formatters.

## Backend integration
The TTN/ChirpStack webhook posts decoded data to your backend:
```
POST /api/devices/<device_id>/ingest/
```
Configure the webhook in TTN console → Integrations → Webhooks.
'''


def generate_lora(project_dir: Path):
    fw_src = project_dir / "firmware" / "src"
    fw_inc = project_dir / "firmware" / "include"

    if not fw_src.exists():
        fw_src.mkdir(parents=True, exist_ok=True)
        fw_inc.mkdir(parents=True, exist_ok=True)

    lora_dir = project_dir / "firmware" / "lora"
    lora_dir.mkdir(exist_ok=True)

    (lora_dir / "lora_config.h").write_text(LORA_CONFIG_H)
    (lora_dir / "main_lora.cpp").write_text(LORA_MAIN_CPP)
    (lora_dir / "platformio_lora.ini").write_text(LORA_PLATFORMIO)
    (lora_dir / "lora_decoder.js").write_text(CHIRPSTACK_DECODER)
    (lora_dir / "README.md").write_text(LORA_README)

    pio = project_dir / "firmware" / "platformio.ini"
    if pio.exists() and "lmic" not in pio.read_text().lower():
        pio.write_text(pio.read_text() + "\n; LoRa variant — see firmware/lora/platformio_lora.ini\n")


# ══════════════════════════════════════════════════════════════════
# DOCS — API docs + Postman collection
# ══════════════════════════════════════════════════════════════════

def generate_docs(project_dir: Path, backend: str, project_name: str):
    docs_dir = project_dir / "docs"
    docs_dir.mkdir(exist_ok=True)

    # Build Postman collection programmatically to avoid quote conflicts
    base = "{{base_url}}"
    tok  = "{{token}}"

    def auth_header():
        return [{"key": "Authorization", "value": f"Bearer {tok}"}]

    def json_header():
        return auth_header() + [{"key": "Content-Type", "value": "application/json"}]

    def raw_body(s):
        return {"mode": "raw", "raw": s, "options": {"raw": {"language": "json"}}}

    collection = {
        "info": {
            "name": f"{project_name} API",
            "_postman_id": "iotforge-collection",
            "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        },
        "variable": [
            {"key": "base_url", "value": "http://localhost:8000/api"},
            {"key": "token",    "value": ""},
        ],
        "item": [
            {"name": "Auth", "item": [
                {"name": "Get Token",     "request": {"method": "POST", "header": [], "url": f"{base}/auth/token/",         "body": raw_body('{"username":"admin","password":"admin"}')}},
                {"name": "Refresh Token", "request": {"method": "POST", "header": [], "url": f"{base}/auth/token/refresh/", "body": raw_body('{"refresh":"{{refresh_token}}"}')}},
            ]},
            {"name": "Devices", "item": [
                {"name": "List Devices",   "request": {"method": "GET",  "header": auth_header(), "url": f"{base}/devices/"}},
                {"name": "Create Device",  "request": {"method": "POST", "header": json_header(), "url": f"{base}/devices/",         "body": raw_body('{"device_id":"my-sensor-01","name":"My Sensor","board":"esp32"}')}},
                {"name": "Device Readings","request": {"method": "GET",  "header": auth_header(), "url": f"{base}/devices/1/readings/"}},
                {"name": "Send Command",   "request": {"method": "POST", "header": json_header(), "url": f"{base}/devices/1/command/","body": raw_body('{"cmd":"ping"}')}},
                {"name": "Ingest Reading", "request": {"method": "POST", "header": json_header(), "url": f"{base}/devices/1/ingest/", "body": raw_body('{"temperature":24.5,"humidity":60.1}')}},
            ]},
            {"name": "Alerts", "item": [
                {"name": "List Rules",  "request": {"method": "GET",  "header": auth_header(), "url": f"{base}/alerts/rules/"}},
                {"name": "Create Rule", "request": {"method": "POST", "header": json_header(), "url": f"{base}/alerts/rules/", "body": raw_body('{"name":"High Temp","field":"temperature","operator":">","threshold":40,"action":"webhook","action_target":"https://hook.example.com","cooldown_s":300,"is_active":true}')}},
                {"name": "List Events", "request": {"method": "GET",  "header": auth_header(), "url": f"{base}/alerts/events/"}},
            ]},
            {"name": "OTA", "item": [
                {"name": "List Firmware",    "request": {"method": "GET",  "header": auth_header(), "url": f"{base}/ota/firmware/"}},
                {"name": "Check Latest",     "request": {"method": "GET",  "header": auth_header(), "url": f"{base}/ota/firmware/latest/?device_id=my-device&current_ver=0.1.0"}},
                {"name": "Acknowledge OTA",  "request": {"method": "POST", "header": json_header(), "url": f"{base}/ota/firmware/ack/", "body": raw_body('{"device_id":"my-device","version":"0.2.0","success":true}')}},
            ]},
            {"name": "Export", "item": [
                {"name": "Readings CSV",  "request": {"method": "GET", "header": auth_header(), "url": f"{base}/export/readings/?format=csv&limit=1000"}},
                {"name": "Readings JSON", "request": {"method": "GET", "header": auth_header(), "url": f"{base}/export/readings/?format=json"}},
                {"name": "Devices CSV",   "request": {"method": "GET", "header": auth_header(), "url": f"{base}/export/devices/?format=csv"}},
            ]},
            {"name": "Anomaly", "item": [
                {"name": "List Events",   "request": {"method": "GET",   "header": auth_header(), "url": f"{base}/anomaly/events/"}},
                {"name": "Summary",       "request": {"method": "GET",   "header": auth_header(), "url": f"{base}/anomaly/events/summary/"}},
                {"name": "Resolve Event", "request": {"method": "PATCH", "header": auth_header(), "url": f"{base}/anomaly/events/1/resolve/"}},
            ]},
            {"name": "Fleet", "item": [
                {"name": "List Groups",     "request": {"method": "GET",  "header": auth_header(), "url": f"{base}/fleet/groups/"}},
                {"name": "Create Group",    "request": {"method": "POST", "header": json_header(), "url": f"{base}/fleet/groups/", "body": raw_body('{"name":"warehouse-floor-1","description":"Warehouse sensors"}')}},
                {"name": "Bulk Command",    "request": {"method": "POST", "header": json_header(), "url": f"{base}/fleet/groups/1/bulk_command/", "body": raw_body('{"cmd":"ping"}')}},
            ]},
            {"name": "Shadow", "item": [
                {"name": "List Shadows",    "request": {"method": "GET",   "header": auth_header(), "url": f"{base}/shadow/"}},
                {"name": "Update Desired",  "request": {"method": "PATCH", "header": json_header(), "url": f"{base}/shadow/1/desired/", "body": raw_body('{"led":"on","interval_ms":3000}')}},
                {"name": "Get Delta",       "request": {"method": "GET",   "header": auth_header(), "url": f"{base}/shadow/1/delta/"}},
            ]},
        ],
        "auth": {"type": "bearer", "bearer": [{"key": "token", "value": tok, "type": "string"}]},
    }

    (docs_dir / f"{project_name}.postman_collection.json").write_text(json.dumps(collection, indent=2))

    (docs_dir / "openapi_supplement.yaml").write_text(f"""\
openapi: 3.0.3
info:
  title: {project_name} IoT API
  version: 0.1.0
  description: Auto-scaffolded by iotforge.
servers:
  - url: http://localhost:8000/api
    description: Local dev
  - url: https://your-domain.com/api
    description: Production
components:
  securitySchemes:
    bearerAuth:
      type: http
      scheme: bearer
      bearerFormat: JWT
security:
  - bearerAuth: []
""")

    if backend == "django":
        reqs = project_dir / "backend" / "requirements.txt"
        if reqs.exists() and "drf-spectacular" not in reqs.read_text():
            reqs.write_text(reqs.read_text() + "drf-spectacular>=0.27\n")
        settings = project_dir / "backend" / "config" / "settings.py"
        if settings.exists() and "drf_spectacular" not in settings.read_text():
            settings.write_text(settings.read_text().replace(
                '"rest_framework",',
                '"rest_framework",\n    "drf_spectacular",'
            ) + f'\nREST_FRAMEWORK["DEFAULT_SCHEMA_CLASS"] = "drf_spectacular.openapi.AutoSchema"\nSPECTACULAR_SETTINGS = {{"TITLE": "{project_name} API", "VERSION": "0.1.0"}}\n')
        urls = project_dir / "backend" / "config" / "urls.py"
        if urls.exists() and "spectacular" not in urls.read_text():
            patch = (
                "from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView\n"
                + urls.read_text().rstrip()
                + '\n    path("api/schema/",        SpectacularAPIView.as_view(),        name="schema"),\n'
                + '    path("api/schema/swagger/", SpectacularSwaggerView.as_view(url_name="schema")),\n'
                + '    path("api/schema/redoc/",   SpectacularRedocView.as_view(url_name="schema")),\n]\n'
            )
            urls.write_text(patch)

    (docs_dir / "README.md").write_text(f"""\
# API Documentation — {project_name}

## Postman Collection
Import `{project_name}.postman_collection.json` into Postman.
Set the `base_url` variable to your backend URL and `token` after login.

## Swagger UI (Django)
- Swagger: http://localhost:8000/api/schema/swagger/
- ReDoc:   http://localhost:8000/api/schema/redoc/

## FastAPI (built-in)
- Swagger: http://localhost:8000/docs
- ReDoc:   http://localhost:8000/redoc

## MQTT Topics
See `mqtt/topics.md`.
""")