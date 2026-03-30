"""Data and measurement feature generators: anomaly, fleet, shadow, export, energy."""

from __future__ import annotations
from pathlib import Path
from ._patch import ensure_django_app, ensure_django_url, ensure_react_app_route, ensure_react_nav_item, ensure_react_page, ensure_requirements


def generate_anomaly(project_dir: Path, backend: str) -> None:
    """Generate anomaly detection with Z-score analysis."""
    if backend != "django":
        return
    app_dir = project_dir / "backend" / "anomaly"
    (app_dir / "management" / "commands").mkdir(parents=True, exist_ok=True)
    (app_dir / "__init__.py").write_text("", encoding="utf-8")
    (app_dir / "models.py").write_text(
        'from django.db import models\n\n'
        'class Anomaly(models.Model):\n'
        '    SEVERITIES=[("low","Low"),("medium","Medium"),("high","High"),("critical","Critical")]\n'
        '    device=models.ForeignKey("devices.Device", on_delete=models.CASCADE, related_name="anomalies")\n'
        '    field=models.CharField(max_length=100)\n'
        '    observed_value=models.FloatField()\n'
        '    expected_mean=models.FloatField()\n'
        '    expected_stddev=models.FloatField(default=1.0)\n'
        '    z_score=models.FloatField()\n'
        '    severity=models.CharField(max_length=20, choices=SEVERITIES, default="low")\n'
        '    payload=models.JSONField(default=dict, blank=True)\n'
        '    detected_at=models.DateTimeField(auto_now_add=True)\n'
        '    class Meta:\n'
        '        ordering=["-detected_at"]\n',
        encoding="utf-8",
    )
    (app_dir / "serializers.py").write_text(
        'from rest_framework import serializers\nfrom .models import Anomaly\n\n'
        'class AnomalySerializer(serializers.ModelViewSet):\n'
        '    device_id=serializers.CharField(source="device.device_id", read_only=True)\n'
        '    class Meta:\n'
        '        model=Anomaly\n'
        '        fields="__all__"\n',
        encoding="utf-8",
    )
    (app_dir / "views.py").write_text(
        'from rest_framework import viewsets\nfrom rest_framework.decorators import action\nfrom rest_framework.response import Response\n'
        'from .models import Anomaly\nfrom .serializers import AnomalySerializer\n\n'
        'class AnomalyViewSet(viewsets.ReadOnlyModelViewSet):\n'
        '    queryset=Anomaly.objects.select_related("device").all()\n'
        '    serializer_class=AnomalySerializer\n\n'
        '    @action(detail=False, methods=["get"])\n'
        '    def summary(self, request):\n'
        '        counts={"low":0,"medium":0,"high":0,"critical":0}\n'
        '        recent=list(self.get_queryset()[:25])\n'
        '        for item in recent:\n'
        '            counts[item.severity]+=1\n'
        '        return Response({"counts": counts, "recent": AnomalySerializer(recent[:10], many=True).data})\n',
        encoding="utf-8",
    )
    (app_dir / "urls.py").write_text(
        'from django.urls import include, path\nfrom rest_framework.routers import DefaultRouter\nfrom .views import AnomalyViewSet\n'
        'router=DefaultRouter()\nrouter.register("anomalies", AnomalyViewSet, basename="anomaly")\n'
        'urlpatterns=[path("", include(router.urls))]\n',
        encoding="utf-8",
    )
    (app_dir / "admin.py").write_text('from django.contrib import admin\nfrom .models import Anomaly\nadmin.site.register(Anomaly)\n', encoding="utf-8")
    (app_dir / "management" / "__init__.py").write_text("", encoding="utf-8")
    (app_dir / "management" / "commands" / "__init__.py").write_text("", encoding="utf-8")
    (app_dir / "management" / "commands" / "detect_anomalies.py").write_text(
        'from django.core.management.base import BaseCommand\nfrom devices.models import Device\nfrom anomaly.models import Anomaly\n\n'
        'def severity_for(score):\n'
        '    score=abs(score)\n'
        '    return "critical" if score >= 4 else "high" if score >= 3 else "medium" if score >= 2.5 else "low"\n\n'
        'class Command(BaseCommand):\n'
        '    help="Run a simple z-score scan over recent readings."\n\n'
        '    def handle(self, *args, **kwargs):\n'
        '        created=0\n'
        '        for device in Device.objects.prefetch_related("readings").all():\n'
        '            readings=list(device.readings.all()[:20])\n'
        '            if len(readings) < 5:\n'
        '                continue\n'
        '            numeric={}\n'
        '            for reading in readings:\n'
        '                for key, value in (reading.payload or {}).items():\n'
        '                    if isinstance(value, (int, float)):\n'
        '                        numeric.setdefault(key, []).append(float(value))\n'
        '            for field, values in numeric.items():\n'
        '                if len(values) < 5:\n'
        '                    continue\n'
        '                mean=sum(values[1:]) / len(values[1:])\n'
        '                variance=sum((value - mean) ** 2 for value in values[1:]) / len(values[1:])\n'
        '                stddev=max(variance ** 0.5, 0.1)\n'
        '                z_score=(values[0] - mean) / stddev\n'
        '                if abs(z_score) < 2.5:\n'
        '                    continue\n'
        '                Anomaly.objects.create(device=device, field=field, observed_value=values[0], expected_mean=mean, expected_stddev=stddev, z_score=z_score, severity=severity_for(z_score), payload=readings[0].payload or {})\n'
        '                created+=1\n'
        '        self.stdout.write(self.style.SUCCESS(f"Created {created} anomalies"))\n',
        encoding="utf-8",
    )
    ensure_django_app(project_dir, "anomaly")
    ensure_django_url(project_dir, "api/anomaly/", "anomaly.urls")
    ensure_requirements(project_dir, "numpy>=1.26")
    ensure_react_page(
        project_dir,
        "Anomalies",
        'import { useEffect, useState } from "react";\nimport { ShieldAlert } from "lucide-react";\nimport api from "../lib/api";\n'
        'const BADGES={low:"bg-emerald-500/15 text-emerald-300",medium:"bg-amber-500/15 text-amber-300",high:"bg-orange-500/15 text-orange-300",critical:"bg-red-500/15 text-red-300"};\n'
        'export default function Anomalies(){const [items,setItems]=useState([]);const [summary,setSummary]=useState({counts:{}});useEffect(()=>{Promise.all([api.get("/anomaly/anomalies/"),api.get("/anomaly/anomalies/summary/")]).then(([a,b])=>{setItems(a.data.results||a.data);setSummary(b.data);}).catch(console.error);},[]);return <div className="p-6 space-y-6"><div className="flex items-center gap-3"><ShieldAlert className="text-brand-400" /><div><h1 className="text-2xl font-bold">Anomalies</h1><p className="text-sm text-gray-400">Z-score engine with severity badges.</p></div></div><div className="grid grid-cols-2 gap-4 md:grid-cols-4">{["low","medium","high","critical"].map((level)=><div key={level} className="rounded-xl border border-gray-800 bg-gray-900 p-4"><p className="text-xs uppercase tracking-[0.2em] text-gray-500">{level}</p><p className="mt-3 text-3xl font-semibold">{summary.counts?.[level]||0}</p></div>)}</div><div className="rounded-2xl border border-gray-800 bg-gray-900 overflow-hidden"><table className="w-full text-sm"><thead><tr className="border-b border-gray-800 text-left text-gray-500"><th className="px-4 py-3">Device</th><th className="px-4 py-3">Field</th><th className="px-4 py-3">Observed</th><th className="px-4 py-3">Z-score</th><th className="px-4 py-3">Severity</th></tr></thead><tbody>{items.map((item)=><tr key={item.id} className="border-b border-gray-800/60"><td className="px-4 py-3 text-cyan-300">{item.device_id}</td><td className="px-4 py-3">{item.field}</td><td className="px-4 py-3 font-mono">{item.observed_value}</td><td className="px-4 py-3 font-mono">{Number(item.z_score).toFixed(2)}</td><td className="px-4 py-3"><span className={`rounded-full px-2.5 py-1 text-xs font-medium ${BADGES[item.severity]||BADGES.low}`}>{item.severity}</span></td></tr>)}</tbody></table></div></div>;}\n',
    )
    ensure_react_app_route(project_dir, 'import Anomalies from "./pages/Anomalies";', '        <Route path="/anomalies" element={<Anomalies />} />')
    ensure_react_nav_item(project_dir, '    { to: "/anomalies", label: "Anomalies", icon: ShieldAlert },')


def generate_fleet(project_dir: Path, backend: str) -> None:
    """Generate fleet management with device groups and bulk dispatch."""
    if backend != "django":
        return
    app_dir = project_dir / "backend" / "fleet"
    app_dir.mkdir(parents=True, exist_ok=True)
    (app_dir / "__init__.py").write_text("", encoding="utf-8")
    (app_dir / "models.py").write_text(
        'from django.db import models\n\n'
        'class DeviceGroup(models.Model):\n'
        '    name=models.CharField(max_length=120, unique=True)\n'
        '    slug=models.SlugField(unique=True)\n'
        '    description=models.TextField(blank=True)\n'
        '    devices=models.ManyToManyField("devices.Device", related_name="groups", blank=True)\n'
        '    created_at=models.DateTimeField(auto_now_add=True)\n\n'
        'class FleetDispatch(models.Model):\n'
        '    group=models.ForeignKey(DeviceGroup, on_delete=models.CASCADE, related_name="dispatches")\n'
        '    command=models.CharField(max_length=100)\n'
        '    payload=models.JSONField(default=dict, blank=True)\n'
        '    created_at=models.DateTimeField(auto_now_add=True)\n',
        encoding="utf-8",
    )
    (app_dir / "serializers.py").write_text(
        'from rest_framework import serializers\nfrom .models import DeviceGroup, FleetDispatch\n\n'
        'class DeviceGroupSerializer(serializers.ModelSerializer):\n'
        '    class Meta:\n'
        '        model=DeviceGroup\n'
        '        fields="__all__"\n\n'
        'class FleetDispatchSerializer(serializers.ModelSerializer):\n'
        '    class Meta:\n'
        '        model=FleetDispatch\n'
        '        fields="__all__"\n',
        encoding="utf-8",
    )
    (app_dir / "views.py").write_text(
        'import json\nimport paho.mqtt.publish as publish\nfrom django.conf import settings\nfrom rest_framework import status, viewsets\nfrom rest_framework.decorators import action\nfrom rest_framework.response import Response\n'
        'from .models import DeviceGroup, FleetDispatch\nfrom .serializers import DeviceGroupSerializer, FleetDispatchSerializer\n\n'
        'class DeviceGroupViewSet(viewsets.ModelViewSet):\n'
        '    queryset=DeviceGroup.objects.prefetch_related("devices").all()\n'
        '    serializer_class=DeviceGroupSerializer\n\n'
        '    @action(detail=True, methods=["post"])\n'
        '    def dispatch(self, request, pk=None):\n'
        '        group=self.get_object()\n'
        '        command=request.data.get("command")\n'
        '        if not command:\n'
        '            return Response({"error":"command is required"}, status=status.HTTP_400_BAD_REQUEST)\n'
        '        record=FleetDispatch.objects.create(group=group, command=command, payload=request.data.get("payload", {}))\n'
        '        for device in group.devices.all():\n'
        '            publish.single(topic=f"{device.device_id}/cmd", payload=json.dumps({"cmd": command, **record.payload}), hostname=settings.MQTT_BROKER, port=settings.MQTT_PORT, auth={"username": settings.MQTT_USER, "password": settings.MQTT_PASS} if settings.MQTT_USER else None)\n'
        '        return Response(FleetDispatchSerializer(record).data, status=status.HTTP_201_CREATED)\n',
        encoding="utf-8",
    )
    (app_dir / "urls.py").write_text(
        'from django.urls import include, path\nfrom rest_framework.routers import DefaultRouter\nfrom .views import DeviceGroupViewSet\n'
        'router=DefaultRouter()\nrouter.register("groups", DeviceGroupViewSet, basename="fleet-group")\nurlpatterns=[path("", include(router.urls))]\n',
        encoding="utf-8",
    )
    (app_dir / "admin.py").write_text('from django.contrib import admin\nfrom .models import DeviceGroup, FleetDispatch\nadmin.site.register(DeviceGroup)\nadmin.site.register(FleetDispatch)\n', encoding="utf-8")
    ensure_django_app(project_dir, "fleet")
    ensure_django_url(project_dir, "api/fleet/", "fleet.urls")
    ensure_react_page(
        project_dir,
        "Fleet",
        'import { useEffect, useState } from "react";\nimport { Boxes, Send } from "lucide-react";\nimport api from "../lib/api";\n'
        'export default function Fleet(){const [groups,setGroups]=useState([]);const [command,setCommand]=useState("restart");useEffect(()=>{api.get("/fleet/groups/").then(({data})=>setGroups(data.results||data)).catch(console.error);},[]);const dispatch=(id)=>api.post(`/fleet/groups/${id}/dispatch/`,{command,payload:{source:"fleet-ui"}});return <div className="p-6 space-y-6"><div className="flex items-center gap-3"><Boxes className="text-brand-400" /><div><h1 className="text-2xl font-bold">Fleet</h1><p className="text-sm text-gray-400">DeviceGroup model and bulk MQTT dispatch.</p></div></div><select value={command} onChange={(e)=>setCommand(e.target.value)} className="rounded-lg border border-gray-700 bg-gray-900 px-3 py-2">{["restart","ping","sleep","ota_check"].map((item)=><option key={item}>{item}</option>)}</select><div className="grid gap-4 md:grid-cols-2">{groups.map((group)=><div key={group.id} className="rounded-2xl border border-gray-800 bg-gray-900 p-5"><p className="text-lg font-semibold">{group.name}</p><p className="mt-1 text-sm text-gray-400">{group.description||"No description yet."}</p><button onClick={()=>dispatch(group.id)} className="mt-4 inline-flex items-center gap-2 rounded-lg bg-brand-500 px-4 py-2 text-sm font-medium hover:bg-brand-600"><Send size={14} /> Dispatch {command}</button></div>)}</div></div>;}\n',
    )


def generate_shadow(project_dir: Path, backend: str) -> None:
    """Generate device shadow with desired/reported/delta states."""
    if backend != "django":
        return
    app_dir = project_dir / "backend" / "shadow"
    app_dir.mkdir(parents=True, exist_ok=True)
    (app_dir / "__init__.py").write_text("", encoding="utf-8")
    (app_dir / "models.py").write_text(
        'from django.db import models\n\n'
        'class DeviceShadow(models.Model):\n'
        '    device=models.OneToOneField("devices.Device", on_delete=models.CASCADE, related_name="shadow")\n'
        '    desired=models.JSONField(default=dict, blank=True)\n'
        '    reported=models.JSONField(default=dict, blank=True)\n'
        '    delta=models.JSONField(default=dict, blank=True)\n'
        '    updated_at=models.DateTimeField(auto_now=True)\n',
        encoding="utf-8",
    )
    (app_dir / "serializers.py").write_text(
        'from rest_framework import serializers\nfrom .models import DeviceShadow\n\n'
        'class DeviceShadowSerializer(serializers.ModelSerializer):\n'
        '    device_id=serializers.CharField(source="device.device_id", read_only=True)\n'
        '    class Meta:\n'
        '        model=DeviceShadow\n'
        '        fields="__all__"\n',
        encoding="utf-8",
    )
    (app_dir / "views.py").write_text(
        'import json\nimport paho.mqtt.publish as publish\nfrom django.conf import settings\nfrom rest_framework import status, viewsets\nfrom rest_framework.decorators import action\nfrom rest_framework.response import Response\nfrom devices.models import Device\n'
        'from .models import DeviceShadow\nfrom .serializers import DeviceShadowSerializer\n\n'
        'class DeviceShadowViewSet(viewsets.ModelViewSet):\n'
        '    queryset=DeviceShadow.objects.select_related("device").all()\n'
        '    serializer_class=DeviceShadowSerializer\n\n'
        '    @action(detail=False, methods=["post"])\n'
        '    def sync(self, request):\n'
        '        device=Device.objects.get(device_id=request.data.get("device_id"))\n'
        '        shadow,_=DeviceShadow.objects.get_or_create(device=device)\n'
        '        shadow.desired=request.data.get("desired", {})\n'
        '        shadow.delta={key:value for key, value in shadow.desired.items() if shadow.reported.get(key) != value}\n'
        '        shadow.save()\n'
        '        publish.single(topic=f"{device.device_id}/shadow/delta", payload=json.dumps({"device_id":device.device_id,"delta":shadow.delta}), hostname=settings.MQTT_BROKER, port=settings.MQTT_PORT, auth={"username": settings.MQTT_USER, "password": settings.MQTT_PASS} if settings.MQTT_USER else None)\n'
        '        return Response(DeviceShadowSerializer(shadow).data, status=status.HTTP_200_OK)\n',
        encoding="utf-8",
    )
    (app_dir / "urls.py").write_text(
        'from django.urls import include, path\nfrom rest_framework.routers import DefaultRouter\nfrom .views import DeviceShadowViewSet\n'
        'router=DefaultRouter()\nrouter.register("shadows", DeviceShadowViewSet, basename="shadow")\nurlpatterns=[path("", include(router.urls))]\n',
        encoding="utf-8",
    )
    (app_dir / "admin.py").write_text('from django.contrib import admin\nfrom .models import DeviceShadow\nadmin.site.register(DeviceShadow)\n', encoding="utf-8")
    ensure_django_app(project_dir, "shadow")
    ensure_django_url(project_dir, "api/shadow/", "shadow.urls")
    ensure_react_page(
        project_dir,
        "Shadow",
        'import { useEffect, useState } from "react";\nimport { CloudCog } from "lucide-react";\nimport api from "../lib/api";\n'
        'export default function Shadow(){const [items,setItems]=useState([]);useEffect(()=>{api.get("/shadow/shadows/").then(({data})=>setItems(data.results||data)).catch(console.error);},[]);return <div className="p-6 space-y-6"><div className="flex items-center gap-3"><CloudCog className="text-brand-400" /><div><h1 className="text-2xl font-bold">Shadow</h1><p className="text-sm text-gray-400">Desired, reported, and delta state for device twins.</p></div></div><div className="grid gap-4 lg:grid-cols-2">{items.map((item)=><div key={item.id} className="rounded-2xl border border-gray-800 bg-gray-900 p-5"><p className="font-semibold text-cyan-300">{item.device_id}</p><pre className="mt-3 overflow-auto rounded-xl bg-gray-950 p-4 text-xs text-gray-300">{JSON.stringify({desired:item.desired,reported:item.reported,delta:item.delta},null,2)}</pre></div>)}</div></div>;}\n',
    )


def generate_export(project_dir: Path, backend: str) -> None:
    """Generate data export with CSV/JSON endpoints."""
    if backend != "django":
        return
    app_dir = project_dir / "backend" / "export"
    app_dir.mkdir(parents=True, exist_ok=True)
    (app_dir / "__init__.py").write_text("", encoding="utf-8")
    (app_dir / "views.py").write_text(
        'import csv\nimport json\nfrom django.http import HttpResponse, JsonResponse\nfrom django.views import View\nfrom devices.models import SensorReading\n\n'
        'class ReadingExportView(View):\n'
        '    def get_queryset(self, request):\n'
        '        qs=SensorReading.objects.select_related("device").all()\n'
        '        if request.GET.get("start"):\n'
        '            qs=qs.filter(recorded_at__gte=request.GET["start"])\n'
        '        if request.GET.get("end"):\n'
        '            qs=qs.filter(recorded_at__lte=request.GET["end"])\n'
        '        return qs.order_by("-recorded_at")[:1000]\n\n'
        '    def get(self, request, fmt):\n'
        '        rows=[{"device_id": item.device.device_id, "recorded_at": item.recorded_at.isoformat(), "payload": item.payload} for item in self.get_queryset(request)]\n'
        '        if fmt == "json":\n'
        '            return JsonResponse(rows, safe=False)\n'
        '        response=HttpResponse(content_type="text/csv")\n'
        '        response["Content-Disposition"]="attachment; filename=sensor-export.csv"\n'
        '        writer=csv.DictWriter(response, fieldnames=["device_id","recorded_at","payload"])\n'
        '        writer.writeheader()\n'
        '        for row in rows:\n'
        '            writer.writerow({**row, "payload": json.dumps(row["payload"])})\n'
        '        return response\n',
        encoding="utf-8",
    )
    (app_dir / "urls.py").write_text(
        'from django.urls import path\nfrom .views import ReadingExportView\n'
        'urlpatterns=[path("csv/", ReadingExportView.as_view(), {"fmt":"csv"}), path("json/", ReadingExportView.as_view(), {"fmt":"json"})]\n',
        encoding="utf-8",
    )
    ensure_django_url(project_dir, "api/export/", "export.urls")
    ensure_react_page(
        project_dir,
        "ExportPage",
        'import { useState } from "react";\nimport { Download } from "lucide-react";\n'
        'function buildUrl(format,start,end){const params=new URLSearchParams();if(start) params.set("start", start);if(end) params.set("end", end);return `/api/export/${format}/?${params.toString()}`;}\n'
        'export default function ExportPage(){const [start,setStart]=useState("");const [end,setEnd]=useState("");return <div className="p-6 space-y-6"><div className="flex items-center gap-3"><Download className="text-brand-400" /><div><h1 className="text-2xl font-bold">Export</h1><p className="text-sm text-gray-400">Download readings as CSV or JSON with a date range filter.</p></div></div><div className="grid gap-4 rounded-2xl border border-gray-800 bg-gray-900 p-5 md:grid-cols-2"><input type="datetime-local" value={start} onChange={(e)=>setStart(e.target.value)} className="rounded-lg border border-gray-700 bg-gray-950 px-3 py-2" /><input type="datetime-local" value={end} onChange={(e)=>setEnd(e.target.value)} className="rounded-lg border border-gray-700 bg-gray-950 px-3 py-2" /><a href={buildUrl("csv",start,end)} className="inline-flex items-center justify-center gap-2 rounded-lg bg-brand-500 px-4 py-3 text-sm font-medium hover:bg-brand-600"><Download size={14} /> Download CSV</a><a href={buildUrl("json",start,end)} className="inline-flex items-center justify-center gap-2 rounded-lg border border-gray-700 px-4 py-3 text-sm font-medium text-gray-200 hover:bg-gray-800"><Download size={14} /> Download JSON</a></div></div>;}\n',
    )


def generate_energy(project_dir: Path, backend: str) -> None:
    """Generate energy profiling with watt-hour tracking."""
    if backend != "django":
        return
    app_dir = project_dir / "backend" / "energy"
    app_dir.mkdir(parents=True, exist_ok=True)
    (app_dir / "__init__.py").write_text("", encoding="utf-8")
    (app_dir / "models.py").write_text(
        'from django.db import models\n\n'
        'class EnergyProfile(models.Model):\n'
        '    device=models.OneToOneField("devices.Device", on_delete=models.CASCADE, related_name="energy_profile")\n'
        '    watts=models.FloatField(default=0)\n'
        '    voltage=models.FloatField(default=0)\n'
        '    current=models.FloatField(default=0)\n'
        '    cost_per_kwh=models.FloatField(default=0.12)\n'
        '    updated_at=models.DateTimeField(auto_now=True)\n\n'
        'class EnergySnapshot(models.Model):\n'
        '    device=models.ForeignKey("devices.Device", on_delete=models.CASCADE, related_name="energy_snapshots")\n'
        '    watt_hours=models.FloatField(default=0)\n'
        '    estimated_cost=models.FloatField(default=0)\n'
        '    recorded_at=models.DateTimeField(auto_now_add=True)\n\n'
        '    class Meta:\n'
        '        ordering=["-recorded_at"]\n',
        encoding="utf-8",
    )
    (app_dir / "serializers.py").write_text(
        'from rest_framework import serializers\nfrom .models import EnergyProfile, EnergySnapshot\n\n'
        'class EnergyProfileSerializer(serializers.ModelSerializer):\n'
        '    device_id=serializers.CharField(source="device.device_id", read_only=True)\n'
        '    class Meta:\n'
        '        model=EnergyProfile\n'
        '        fields="__all__"\n\n'
        'class EnergySnapshotSerializer(serializers.ModelSerializer):\n'
        '    device_id=serializers.CharField(source="device.device_id", read_only=True)\n'
        '    class Meta:\n'
        '        model=EnergySnapshot\n'
        '        fields="__all__"\n',
        encoding="utf-8",
    )
    (app_dir / "views.py").write_text(
        'from rest_framework import viewsets\nfrom .models import EnergyProfile, EnergySnapshot\nfrom .serializers import EnergyProfileSerializer, EnergySnapshotSerializer\n\n'
        'class EnergyProfileViewSet(viewsets.ModelViewSet):\n'
        '    queryset=EnergyProfile.objects.select_related("device").all()\n'
        '    serializer_class=EnergyProfileSerializer\n\n'
        'class EnergySnapshotViewSet(viewsets.ReadOnlyModelViewSet):\n'
        '    queryset=EnergySnapshot.objects.select_related("device").all()\n'
        '    serializer_class=EnergySnapshotSerializer\n',
        encoding="utf-8",
    )
    (app_dir / "urls.py").write_text(
        'from django.urls import include, path\nfrom rest_framework.routers import DefaultRouter\nfrom .views import EnergyProfileViewSet, EnergySnapshotViewSet\n'
        'router=DefaultRouter()\nrouter.register("profiles", EnergyProfileViewSet, basename="energy-profile")\nrouter.register("snapshots", EnergySnapshotViewSet, basename="energy-snapshot")\nurlpatterns=[path("", include(router.urls))]\n',
        encoding="utf-8",
    )
    (app_dir / "admin.py").write_text('from django.contrib import admin\nfrom .models import EnergyProfile, EnergySnapshot\nadmin.site.register(EnergyProfile)\nadmin.site.register(EnergySnapshot)\n', encoding="utf-8")
    ensure_django_app(project_dir, "energy")
    ensure_django_url(project_dir, "api/energy/", "energy.urls")
    ensure_react_page(
        project_dir,
        "Energy",
        'import { useEffect, useState } from "react";\nimport { Gauge } from "lucide-react";\nimport api from "../lib/api";\n'
        'export default function Energy(){const [profiles,setProfiles]=useState([]);const [snapshots,setSnapshots]=useState([]);useEffect(()=>{Promise.all([api.get("/energy/profiles/"),api.get("/energy/snapshots/")]).then(([a,b])=>{setProfiles(a.data.results||a.data);setSnapshots(b.data.results||b.data);}).catch(console.error);},[]);return <div className="p-6 space-y-6"><div className="flex items-center gap-3"><Gauge className="text-brand-400" /><div><h1 className="text-2xl font-bold">Energy</h1><p className="text-sm text-gray-400">Power telemetry, watt-hour snapshots, and estimated device cost.</p></div></div><div className="grid gap-4 lg:grid-cols-2">{profiles.map((item)=><div key={item.id} className="rounded-2xl border border-gray-800 bg-gray-900 p-5"><p className="text-lg font-semibold">{item.device_id}</p><div className="mt-4 grid grid-cols-2 gap-3 text-sm"><div className="rounded-xl bg-gray-950 p-4">Watts: <span className="font-mono text-brand-300">{item.watts}</span></div><div className="rounded-xl bg-gray-950 p-4">Voltage: <span className="font-mono text-brand-300">{item.voltage}</span></div><div className="rounded-xl bg-gray-950 p-4">Current: <span className="font-mono text-brand-300">{item.current}</span></div><div className="rounded-xl bg-gray-950 p-4">Cost/kWh: <span className="font-mono text-brand-300">{item.cost_per_kwh}</span></div></div></div>)}</div><div className="rounded-2xl border border-gray-800 bg-gray-900 overflow-hidden"><table className="w-full text-sm"><thead><tr className="border-b border-gray-800 text-left text-gray-500"><th className="px-4 py-3">Device</th><th className="px-4 py-3">Wh</th><th className="px-4 py-3">Cost</th></tr></thead><tbody>{snapshots.map((item)=><tr key={item.id} className="border-b border-gray-800/50"><td className="px-4 py-3">{item.device_id}</td><td className="px-4 py-3 font-mono">{item.watt_hours}</td><td className="px-4 py-3 font-mono text-brand-300">{item.estimated_cost}</td></tr>)}</tbody></table></div></div>;}\n',
    )
