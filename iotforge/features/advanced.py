"""Advanced feature generators for existing iotforge projects."""

from __future__ import annotations

from pathlib import Path

from ._patch import ensure_django_app, ensure_django_url, ensure_react_app_route, ensure_react_nav_item, ensure_react_page, ensure_requirements


def generate_anomaly(project_dir: Path, backend: str) -> None:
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
        'class AnomalySerializer(serializers.ModelSerializer):\n'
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
    ensure_react_nav_item(project_dir, '    { to: "/anomalies", label: "Anomalies", icon: Activity },')


def generate_fleet(project_dir: Path, backend: str) -> None:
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


def generate_rbac(project_dir: Path, backend: str) -> None:
    if backend != "django":
        return
    app_dir = project_dir / "backend" / "rbac"
    app_dir.mkdir(parents=True, exist_ok=True)
    (app_dir / "__init__.py").write_text("", encoding="utf-8")
    (app_dir / "models.py").write_text(
        'from django.db import models\n\n'
        'class Role(models.Model):\n'
        '    ROLE_CHOICES=[("admin","Admin"),("operator","Operator"),("viewer","Viewer")]\n'
        '    user=models.OneToOneField("auth.User", on_delete=models.CASCADE, related_name="iot_role")\n'
        '    role=models.CharField(max_length=20, choices=ROLE_CHOICES, default="viewer")\n'
        '    permissions=models.JSONField(default=dict, blank=True)\n',
        encoding="utf-8",
    )
    (app_dir / "permissions.py").write_text(
        'from rest_framework.permissions import BasePermission\n\n'
        'class IsAdminOrReadOnly(BasePermission):\n'
        '    def has_permission(self, request, view):\n'
        '        role=getattr(getattr(request.user, "iot_role", None), "role", "viewer")\n'
        '        return role == "admin" or request.method in ("GET","HEAD","OPTIONS")\n\n'
        'class IsOperatorOrBetter(BasePermission):\n'
        '    def has_permission(self, request, view):\n'
        '        role=getattr(getattr(request.user, "iot_role", None), "role", "viewer")\n'
        '        return role in {"admin","operator"}\n',
        encoding="utf-8",
    )
    (app_dir / "serializers.py").write_text(
        'from rest_framework import serializers\nfrom .models import Role\n\n'
        'class RoleSerializer(serializers.ModelSerializer):\n'
        '    username=serializers.CharField(source="user.username", read_only=True)\n'
        '    class Meta:\n'
        '        model=Role\n'
        '        fields=["id","username","role","permissions"]\n',
        encoding="utf-8",
    )
    (app_dir / "views.py").write_text(
        'from rest_framework import viewsets\nfrom .models import Role\nfrom .permissions import IsAdminOrReadOnly\nfrom .serializers import RoleSerializer\n\n'
        'class RoleViewSet(viewsets.ModelViewSet):\n'
        '    queryset=Role.objects.select_related("user").all()\n'
        '    serializer_class=RoleSerializer\n'
        '    permission_classes=[IsAdminOrReadOnly]\n',
        encoding="utf-8",
    )
    (app_dir / "urls.py").write_text(
        'from django.urls import include, path\nfrom rest_framework.routers import DefaultRouter\nfrom .views import RoleViewSet\n'
        'router=DefaultRouter()\nrouter.register("roles", RoleViewSet, basename="role")\nurlpatterns=[path("", include(router.urls))]\n',
        encoding="utf-8",
    )
    (app_dir / "admin.py").write_text('from django.contrib import admin\nfrom .models import Role\nadmin.site.register(Role)\n', encoding="utf-8")
    ensure_django_app(project_dir, "rbac")
    ensure_django_url(project_dir, "api/rbac/", "rbac.urls")
    ensure_react_page(
        project_dir,
        "RBAC",
        'import { useEffect, useState } from "react";\nimport { Shield } from "lucide-react";\nimport api from "../lib/api";\n'
        'export default function RBAC(){const [roles,setRoles]=useState([]);useEffect(()=>{api.get("/rbac/roles/").then(({data})=>setRoles(data.results||data)).catch(console.error);},[]);return <div className="p-6 space-y-6"><div className="flex items-center gap-3"><Shield className="text-brand-400" /><div><h1 className="text-2xl font-bold">RBAC</h1><p className="text-sm text-gray-400">Manage admin, operator, and viewer roles.</p></div></div><div className="rounded-2xl border border-gray-800 bg-gray-900 overflow-hidden"><table className="w-full text-sm"><thead><tr className="border-b border-gray-800 text-left text-gray-500"><th className="px-4 py-3">User</th><th className="px-4 py-3">Role</th><th className="px-4 py-3">Permissions</th></tr></thead><tbody>{roles.map((item)=><tr key={item.id} className="border-b border-gray-800/50"><td className="px-4 py-3">{item.username}</td><td className="px-4 py-3 capitalize text-brand-300">{item.role}</td><td className="px-4 py-3 text-gray-400">{JSON.stringify(item.permissions||{})}</td></tr>)}</tbody></table></div></div>;}\n',
    )


def generate_e2e(project_dir: Path) -> None:
    e2e_dir = project_dir / "e2e"
    tests_dir = e2e_dir / "tests"
    tests_dir.mkdir(parents=True, exist_ok=True)
    (e2e_dir / "package.json").write_text('{"name":"iotforge-e2e","private":true,"scripts":{"test":"playwright test","test:ui":"playwright test --ui"},"devDependencies":{"@playwright/test":"^1.53.0"}}\n', encoding="utf-8")
    (e2e_dir / "playwright.config.js").write_text('import { defineConfig } from "@playwright/test";\nexport default defineConfig({ testDir:"./tests", timeout:30000, use:{ baseURL: process.env.E2E_BASE_URL || "http://localhost:5173", trace:"on-first-retry" } });\n', encoding="utf-8")
    (tests_dir / "auth.spec.js").write_text('import { test, expect } from "@playwright/test";\ntest("login screen renders", async ({ page }) => { await page.goto("/"); await expect(page.locator("body")).toContainText(/sign in|dashboard/i); });\n', encoding="utf-8")
    (tests_dir / "dashboard.spec.js").write_text('import { test, expect } from "@playwright/test";\ntest("dashboard shell loads", async ({ page }) => { await page.goto("/"); await expect(page.locator("body")).toContainText(/dashboard|sign in/i); });\n', encoding="utf-8")
    (tests_dir / "api.spec.js").write_text('import { test, expect } from "@playwright/test";\ntest("backend responds", async ({ request }) => { const response = await request.get((process.env.E2E_API_URL || "http://localhost:8000") + "/health"); expect([200,404]).toContain(response.status()); });\n', encoding="utf-8")


def generate_lora(project_dir: Path) -> None:
    fw = project_dir / "firmware"
    src = fw / "src"
    inc = fw / "include"
    if not src.exists() or not inc.exists():
        return
    (inc / "lora.h").write_text('#pragma once\n\nvoid setupLoRa();\nvoid loopLoRa();\n', encoding="utf-8")
    (src / "lora.cpp").write_text('#include "lora.h"\n#include <Arduino.h>\n\nvoid setupLoRa(){ Serial.println("[LoRa] OTAA bootstrap for SX1276 / LMIC"); }\nvoid loopLoRa(){ /* call os_runloop_once() after LMIC wiring */ }\n', encoding="utf-8")
    (fw / "lorawan_decoder.js").write_text('function decodeUplink(input){ const bytes=input.bytes||[]; if(bytes.length<4){ return { data:{ raw:bytes } }; } const temperature=((bytes[0]<<8)|bytes[1])/100; const humidity=((bytes[2]<<8)|bytes[3])/100; return { data:{ temperature, humidity } }; }\n', encoding="utf-8")
    (fw / "lora_encoder.py").write_text('def encode_payload(temperature: float, humidity: float) -> bytes:\n    temp=int(round(temperature*100)); hum=int(round(humidity*100));\n    return bytes([(temp >> 8) & 0xFF, temp & 0xFF, (hum >> 8) & 0xFF, hum & 0xFF])\n\nif __name__ == "__main__":\n    print(encode_payload(24.12, 58.44).hex())\n', encoding="utf-8")
    (fw / "LORA.md").write_text('# LoRa / LoRaWAN Support\n\n- OTAA firmware skeleton for SX1276 + LMIC\n- Binary payload encoder\n- ChirpStack / TTN decoder\n', encoding="utf-8")
    pio = fw / "platformio.ini"
    if pio.exists():
        text = pio.read_text(encoding="utf-8")
        if "MCCI LoRaWAN LMIC" not in text:
            pio.write_text(text.rstrip() + "\n    mcci-catena/MCCI LoRaWAN LMIC library @ ^4.1.1\n", encoding="utf-8")


def generate_docs(project_dir: Path, backend: str) -> None:
    docs_dir = project_dir / "docs"
    docs_dir.mkdir(parents=True, exist_ok=True)
    (docs_dir / "openapi.yaml").write_text('openapi: 3.0.3\ninfo:\n  title: iotforge API\n  version: 0.1.0\npaths:\n  /api/devices/:\n    get:\n      summary: List devices\n      responses:\n        "200":\n          description: OK\n  /api/export/json/:\n    get:\n      summary: Export readings as JSON\n      responses:\n        "200":\n          description: OK\n', encoding="utf-8")
    (docs_dir / "postman_collection.json").write_text('{"info":{"name":"iotforge API","_postman_id":"iotforge-postman-collection","schema":"https://schema.getpostman.com/json/collection/v2.1.0/collection.json"},"item":[{"name":"List Devices","request":{"method":"GET","url":"{{baseUrl}}/api/devices/"}},{"name":"Export JSON","request":{"method":"GET","url":"{{baseUrl}}/api/export/json/"}}],"variable":[{"key":"baseUrl","value":"http://localhost:8000"}]}\n', encoding="utf-8")
    if backend == "django":
        tmpl_dir = project_dir / "backend" / "templates"
        tmpl_dir.mkdir(parents=True, exist_ok=True)
        html = '<!doctype html><html><body style="margin:0;background:#0b1220;"><redoc spec-url="/docs/openapi.yaml"></redoc><script src="https://cdn.redoc.ly/redoc/latest/bundles/redoc.standalone.js"></script></body></html>\n'
        (tmpl_dir / "swagger.html").write_text(html, encoding="utf-8")
        (tmpl_dir / "redoc.html").write_text(html, encoding="utf-8")
        ensure_requirements(project_dir, "PyYAML>=6.0")


def patch_react_navigation(project_dir: Path) -> None:
    ensure_react_app_route(project_dir, 'import Fleet from "./pages/Fleet";', '        <Route path="/fleet" element={<Fleet />} />')
    ensure_react_app_route(project_dir, 'import Shadow from "./pages/Shadow";', '        <Route path="/shadow" element={<Shadow />} />')
    ensure_react_app_route(project_dir, 'import ExportPage from "./pages/ExportPage";', '        <Route path="/export" element={<ExportPage />} />')
    ensure_react_app_route(project_dir, 'import RBAC from "./pages/RBAC";', '        <Route path="/rbac" element={<RBAC />} />')
    ensure_react_nav_item(project_dir, '    { to: "/fleet", label: "Fleet", icon: Boxes },')
    ensure_react_nav_item(project_dir, '    { to: "/shadow", label: "Shadow", icon: CloudCog },')
    ensure_react_nav_item(project_dir, '    { to: "/export", label: "Export", icon: Download },')
    ensure_react_nav_item(project_dir, '    { to: "/rbac", label: "RBAC", icon: Shield },')
