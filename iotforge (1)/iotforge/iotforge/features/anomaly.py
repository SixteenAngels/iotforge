"""AI anomaly detection on sensor streams — Z-score + rolling window."""

from pathlib import Path

DJANGO_ANOMALY_MODEL = '''\
from django.db import models


class AnomalyConfig(models.Model):
    """Per-field anomaly detection config for a device."""
    device      = models.ForeignKey("devices.Device", on_delete=models.CASCADE, related_name="anomaly_configs")
    field       = models.CharField(max_length=100)
    method      = models.CharField(max_length=20, default="zscore",
                                   choices=[("zscore","Z-Score"),("iqr","IQR"),("rolling","Rolling Avg")])
    sensitivity = models.FloatField(default=3.0, help_text="Z-score threshold (lower = more sensitive)")
    window_size = models.IntegerField(default=50, help_text="Number of readings to use for baseline")
    is_active   = models.BooleanField(default=True)

    class Meta:
        unique_together = [("device", "field")]

    def __str__(self):
        return f"{self.device.device_id}.{self.field} ({self.method})"


class AnomalyEvent(models.Model):
    device      = models.ForeignKey("devices.Device", on_delete=models.CASCADE, related_name="anomalies")
    field       = models.CharField(max_length=100)
    value       = models.FloatField()
    z_score     = models.FloatField(null=True, blank=True)
    mean        = models.FloatField(null=True, blank=True)
    std_dev     = models.FloatField(null=True, blank=True)
    severity    = models.CharField(max_length=10, default="medium",
                                   choices=[("low","Low"),("medium","Medium"),("high","High")])
    resolved    = models.BooleanField(default=False)
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"[{self.severity}] {self.device.device_id}.{self.field}={self.value} z={self.z_score:.2f}"
'''

ANOMALY_ENGINE = '''\
"""Anomaly detection engine — called on every sensor reading."""
import math
from collections import defaultdict, deque
from typing import Optional

# In-memory sliding windows per (device_id, field)
_windows: dict = defaultdict(lambda: deque(maxlen=200))


def ingest(device_id: str, field: str, value: float) -> Optional[dict]:
    """
    Add value to window. Returns anomaly info dict if anomaly detected, else None.
    """
    key = (device_id, field)
    _windows[key].append(value)
    window = list(_windows[key])

    if len(window) < 10:
        return None  # Not enough data yet

    mean   = sum(window) / len(window)
    variance = sum((x - mean)**2 for x in window) / len(window)
    std    = math.sqrt(variance) if variance > 0 else 0

    if std == 0:
        return None

    z = abs((value - mean) / std)

    if z > 3.5:
        severity = "high"
    elif z > 2.5:
        severity = "medium"
    elif z > 2.0:
        severity = "low"
    else:
        return None

    return {
        "device_id": device_id,
        "field":     field,
        "value":     value,
        "z_score":   round(z, 3),
        "mean":      round(mean, 3),
        "std_dev":   round(std, 3),
        "severity":  severity,
    }


def evaluate_reading(device, payload: dict):
    """Called from mqtt_bridge for every reading. Saves anomalies to DB."""
    from .models import AnomalyEvent
    numeric_fields = {k: v for k, v in payload.items()
                      if isinstance(v, (int, float)) and k not in ("uptime_ms","uptime_s","timestamp")}
    for field, value in numeric_fields.items():
        result = ingest(device.device_id, field, float(value))
        if result:
            AnomalyEvent.objects.create(
                device   = device,
                field    = result["field"],
                value    = result["value"],
                z_score  = result["z_score"],
                mean     = result["mean"],
                std_dev  = result["std_dev"],
                severity = result["severity"],
            )
            print(f"[ANOMALY] {device.device_id}.{field}={value} z={result['z_score']} ({result['severity']})")
'''

ANOMALY_VIEWS = '''\
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import AnomalyConfig, AnomalyEvent
from .serializers import AnomalyConfigSerializer, AnomalyEventSerializer


class AnomalyConfigViewSet(viewsets.ModelViewSet):
    queryset         = AnomalyConfig.objects.all()
    serializer_class = AnomalyConfigSerializer


class AnomalyEventViewSet(viewsets.ModelViewSet):
    queryset          = AnomalyEvent.objects.all()
    serializer_class  = AnomalyEventSerializer
    http_method_names = ["get","patch","head","options"]  # read + resolve only

    @action(detail=True, methods=["patch"])
    def resolve(self, request, pk=None):
        event = self.get_object()
        event.resolved = True
        event.save()
        return Response({"resolved": True})

    @action(detail=False, methods=["get"])
    def summary(self, request):
        from django.db.models import Count
        counts = AnomalyEvent.objects.filter(resolved=False).values("severity").annotate(n=Count("id"))
        return Response({c["severity"]: c["n"] for c in counts})
'''

ANOMALY_SERIALIZERS = '''\
from rest_framework import serializers
from .models import AnomalyConfig, AnomalyEvent


class AnomalyConfigSerializer(serializers.ModelSerializer):
    class Meta:
        model  = AnomalyConfig
        fields = "__all__"


class AnomalyEventSerializer(serializers.ModelSerializer):
    device_id = serializers.CharField(source="device.device_id", read_only=True)

    class Meta:
        model  = AnomalyEvent
        fields = ["id","device_id","field","value","z_score","mean","std_dev","severity","resolved","created_at"]
'''

ANOMALY_JSX = '''\
import { useEffect, useState } from "react";
import { Brain, CheckCircle, AlertTriangle, XCircle } from "lucide-react";
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, ReferenceLine } from "recharts";
import api from "../lib/api";

const SEV_COLOR = { high:"text-red-400", medium:"text-orange-400", low:"text-yellow-400" };
const SEV_BG    = { high:"bg-red-500/10 border-red-500/30", medium:"bg-orange-500/10 border-orange-500/30", low:"bg-yellow-500/10 border-yellow-500/30" };

export default function Anomalies() {
  const [events,  setEvents]  = useState([]);
  const [summary, setSummary] = useState({});
  const [loading, setLoading] = useState(true);

  const load = async () => {
    const [ev, sm] = await Promise.all([
      api.get("/anomaly/events/?resolved=false"),
      api.get("/anomaly/events/summary/"),
    ]);
    setEvents(ev.data.results || ev.data);
    setSummary(sm.data);
    setLoading(false);
  };

  useEffect(() => { load(); const t = setInterval(load, 10000); return () => clearInterval(t); }, []);

  const resolve = async (id) => {
    await api.patch(`/anomaly/events/${id}/resolve/`);
    setEvents(prev => prev.filter(e => e.id !== id));
  };

  return (
    <div className="p-6 space-y-6">
      <h1 className="text-2xl font-bold flex items-center gap-2">
        <Brain className="text-purple-400" /> Anomaly Detection
      </h1>

      {/* Summary cards */}
      <div className="grid grid-cols-3 gap-4">
        {[["high","High","red"],["medium","Medium","orange"],["low","Low","yellow"]].map(([sev,label,col]) => (
          <div key={sev} className={`bg-${col}-500/10 border border-${col}-500/30 rounded-xl p-4`}>
            <p className="text-sm text-gray-400">{label} severity</p>
            <p className={`text-3xl font-bold text-${col}-400 mt-1`}>{summary[sev] || 0}</p>
          </div>
        ))}
      </div>

      {/* Event list */}
      <div className="bg-gray-900 border border-gray-800 rounded-xl p-5">
        <h2 className="font-semibold mb-4 flex items-center gap-2">
          <AlertTriangle size={16} /> Active Anomalies
        </h2>
        {loading ? <p className="text-gray-500 text-sm text-center py-6">Loading…</p>
        : events.length === 0 ? (
          <div className="text-center py-10 text-gray-500">
            <CheckCircle size={40} className="mx-auto mb-3 text-green-400 opacity-60" />
            <p>No anomalies detected. All sensor streams look normal.</p>
          </div>
        ) : (
          <div className="space-y-2">
            {events.map(e => (
              <div key={e.id} className={`flex items-center justify-between border rounded-lg px-4 py-3 ${SEV_BG[e.severity]}`}>
                <div className="flex-1">
                  <div className="flex items-center gap-3">
                    <span className={`text-xs font-bold uppercase ${SEV_COLOR[e.severity]}`}>{e.severity}</span>
                    <span className="font-medium text-sm">{e.device_id}</span>
                    <span className="text-gray-400 text-sm">·</span>
                    <span className="text-gray-300 text-sm font-mono">{e.field} = {e.value}</span>
                  </div>
                  <p className="text-xs text-gray-500 mt-1">
                    Z-score: <span className="text-white font-mono">{e.z_score}</span>
                    &nbsp;· Mean: <span className="font-mono">{e.mean}</span>
                    &nbsp;· σ: <span className="font-mono">{e.std_dev}</span>
                    &nbsp;· {new Date(e.created_at).toLocaleTimeString()}
                  </p>
                </div>
                <button onClick={() => resolve(e.id)}
                  className="ml-4 p-1.5 rounded-lg text-gray-500 hover:text-green-400 hover:bg-green-500/10">
                  <CheckCircle size={18} />
                </button>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
'''


def generate_anomaly(project_dir: Path, backend: str):
    if backend == "django":
        d = project_dir / "backend" / "anomaly"
        d.mkdir(exist_ok=True)
        (d / "__init__.py").write_text("")
        (d / "models.py").write_text(DJANGO_ANOMALY_MODEL)
        (d / "engine.py").write_text(ANOMALY_ENGINE)
        (d / "views.py").write_text(ANOMALY_VIEWS)
        (d / "serializers.py").write_text(ANOMALY_SERIALIZERS)
        (d / "admin.py").write_text(
            "from django.contrib import admin\nfrom .models import AnomalyConfig, AnomalyEvent\n"
            "admin.site.register(AnomalyConfig)\nadmin.site.register(AnomalyEvent)\n"
        )
        (d / "urls.py").write_text(
            "from django.urls import path, include\nfrom rest_framework.routers import DefaultRouter\n"
            "from .views import AnomalyConfigViewSet, AnomalyEventViewSet\n"
            "router = DefaultRouter()\n"
            "router.register('configs', AnomalyConfigViewSet)\n"
            "router.register('events',  AnomalyEventViewSet)\n"
            "urlpatterns = [path('', include(router.urls))]\n"
        )
        settings = project_dir / "backend" / "config" / "settings.py"
        if settings.exists() and '"anomaly"' not in settings.read_text():
            settings.write_text(settings.read_text().replace('"devices",', '"devices",\n    "anomaly",'))
        urls = project_dir / "backend" / "config" / "urls.py"
        if urls.exists() and "anomaly" not in urls.read_text():
            urls.write_text(urls.read_text().rstrip() + '\n    path("api/anomaly/", include("anomaly.urls")),\n]\n')

    pages = project_dir / "frontend" / "src" / "pages"
    if pages.exists():
        (pages / "Anomalies.jsx").write_text(ANOMALY_JSX)
