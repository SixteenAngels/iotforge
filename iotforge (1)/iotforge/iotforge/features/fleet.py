"""Fleet management — device groups, bulk commands, batch OTA rollout."""

from pathlib import Path

DJANGO_FLEET_MODEL = '''\
from django.db import models


class DeviceGroup(models.Model):
    name        = models.CharField(max_length=200, unique=True)
    description = models.TextField(blank=True)
    devices     = models.ManyToManyField("devices.Device", related_name="groups", blank=True)
    tags        = models.JSONField(default=list, blank=True)
    created_at  = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    @property
    def device_count(self):
        return self.devices.count()

    @property
    def online_count(self):
        return self.devices.filter(is_online=True).count()


class BulkCommand(models.Model):
    PENDING   = "pending"
    RUNNING   = "running"
    DONE      = "done"
    STATUS    = [(s,s) for s in [PENDING, RUNNING, DONE]]

    group     = models.ForeignKey(DeviceGroup, on_delete=models.CASCADE, related_name="bulk_commands")
    cmd       = models.CharField(max_length=100)
    payload   = models.JSONField(default=dict)
    status    = models.CharField(max_length=20, choices=STATUS, default=PENDING)
    sent_count= models.IntegerField(default=0)
    fail_count= models.IntegerField(default=0)
    created_at= models.DateTimeField(auto_now_add=True)
    finished_at= models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"[{self.group.name}] {self.cmd} ({self.status})"
'''

DJANGO_FLEET_VIEWS = '''\
import json
import threading
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.conf import settings
import paho.mqtt.publish as publish
from .models import DeviceGroup, BulkCommand
from .serializers import DeviceGroupSerializer, BulkCommandSerializer


class DeviceGroupViewSet(viewsets.ModelViewSet):
    queryset         = DeviceGroup.objects.prefetch_related("devices")
    serializer_class = DeviceGroupSerializer

    @action(detail=True, methods=["post"])
    def bulk_command(self, request, pk=None):
        """Send a command to every device in this group."""
        group = self.get_object()
        cmd   = request.data.get("cmd")
        extra = request.data.get("payload", {})
        if not cmd:
            return Response({"error": "cmd required"}, status=400)

        record = BulkCommand.objects.create(group=group, cmd=cmd, payload=extra, status=BulkCommand.RUNNING)
        threading.Thread(target=_dispatch_bulk, args=(group, record, cmd, extra), daemon=True).start()
        return Response(BulkCommandSerializer(record).data, status=202)

    @action(detail=True, methods=["get"])
    def stats(self, request, pk=None):
        group = self.get_object()
        return Response({
            "total":   group.device_count,
            "online":  group.online_count,
            "offline": group.device_count - group.online_count,
        })

    @action(detail=True, methods=["post"])
    def add_devices(self, request, pk=None):
        group = self.get_object()
        ids   = request.data.get("device_ids", [])
        from devices.models import Device
        devices = Device.objects.filter(device_id__in=ids)
        group.devices.add(*devices)
        return Response({"added": devices.count()})


def _dispatch_bulk(group, record, cmd, extra):
    sent = fail = 0
    for device in group.devices.filter(is_online=True):
        try:
            payload = json.dumps({"cmd": cmd, "device_id": device.device_id, **extra})
            publish.single(
                topic    = f"{device.device_id}/cmd",
                payload  = payload,
                hostname = settings.MQTT_BROKER,
                port     = settings.MQTT_PORT,
                auth     = {"username": settings.MQTT_USER, "password": settings.MQTT_PASS} if settings.MQTT_USER else None,
            )
            sent += 1
        except Exception:
            fail += 1

    record.status      = BulkCommand.DONE
    record.sent_count  = sent
    record.fail_count  = fail
    record.finished_at = timezone.now()
    record.save()
'''

DJANGO_FLEET_SERIALIZERS = '''\
from rest_framework import serializers
from .models import DeviceGroup, BulkCommand
from devices.serializers import DeviceSerializer


class DeviceGroupSerializer(serializers.ModelSerializer):
    device_count = serializers.IntegerField(source="device_count", read_only=True)
    online_count = serializers.IntegerField(source="online_count", read_only=True)

    class Meta:
        model  = DeviceGroup
        fields = ["id","name","description","tags","device_count","online_count","created_at"]


class BulkCommandSerializer(serializers.ModelSerializer):
    group_name = serializers.CharField(source="group.name", read_only=True)

    class Meta:
        model  = BulkCommand
        fields = ["id","group_name","cmd","payload","status","sent_count","fail_count","created_at","finished_at"]
'''

FLEET_JSX = '''\
import { useEffect, useState } from "react";
import { Layers, Send, Users, Wifi, WifiOff, Plus, ChevronRight } from "lucide-react";
import api from "../lib/api";

export default function Fleet() {
  const [groups, setGroups] = useState([]);
  const [selected, setSelected] = useState(null);
  const [cmd, setCmd] = useState("ping");
  const [sending, setSending] = useState(false);
  const [showNew, setShowNew] = useState(false);
  const [newName, setNewName] = useState("");

  const load = async () => {
    const { data } = await api.get("/fleet/groups/");
    setGroups(data.results || data);
  };

  useEffect(() => { load(); }, []);

  const sendBulk = async (groupId) => {
    setSending(true);
    try {
      await api.post(`/fleet/groups/${groupId}/bulk_command/`, { cmd });
      alert(`Command "${cmd}" dispatched to group!`);
    } catch (e) {
      alert("Failed: " + e.message);
    } finally { setSending(false); }
  };

  const createGroup = async () => {
    if (!newName) return;
    await api.post("/fleet/groups/", { name: newName, description: "" });
    setNewName(""); setShowNew(false); load();
  };

  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold flex items-center gap-2"><Layers className="text-blue-400" /> Fleet Management</h1>
        <button onClick={() => setShowNew(s => !s)}
          className="flex items-center gap-2 px-3 py-1.5 bg-brand-500 hover:bg-brand-600 rounded-lg text-sm">
          <Plus size={14}/> New Group
        </button>
      </div>

      {showNew && (
        <div className="flex gap-3 bg-gray-900 border border-gray-800 rounded-xl p-4">
          <input placeholder="Group name (e.g. warehouse-floor-1)" value={newName}
            onChange={e => setNewName(e.target.value)}
            className="flex-1 bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm" />
          <button onClick={createGroup} className="px-4 py-2 bg-brand-500 hover:bg-brand-600 rounded-lg text-sm">Create</button>
        </div>
      )}

      {/* Bulk command bar */}
      <div className="bg-gray-900 border border-gray-800 rounded-xl p-4 flex items-center gap-3">
        <Send size={16} className="text-gray-400" />
        <span className="text-sm text-gray-400">Bulk command:</span>
        <select value={cmd} onChange={e => setCmd(e.target.value)}
          className="bg-gray-800 border border-gray-700 rounded-lg px-3 py-1.5 text-sm">
          {["ping","restart","calibrate","sleep","wakeup"].map(c => <option key={c}>{c}</option>)}
        </select>
        <span className="text-gray-600 text-sm flex-1">→ select a group below to send</span>
      </div>

      {/* Group cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {groups.length === 0 ? (
          <div className="col-span-2 text-center py-12 text-gray-500">
            <Layers size={40} className="mx-auto mb-3 opacity-30" />
            <p>No groups yet. Create one and add devices to it.</p>
          </div>
        ) : groups.map(g => (
          <div key={g.id} className="bg-gray-900 border border-gray-800 hover:border-blue-500/40 rounded-xl p-5 transition-colors">
            <div className="flex items-start justify-between mb-3">
              <div>
                <p className="font-semibold">{g.name}</p>
                <p className="text-xs text-gray-500">{g.description || "No description"}</p>
              </div>
            </div>
            <div className="flex items-center gap-4 text-sm mb-4">
              <span className="flex items-center gap-1 text-gray-400"><Users size={12}/> {g.device_count} devices</span>
              <span className="flex items-center gap-1 text-green-400"><Wifi size={12}/> {g.online_count} online</span>
              <span className="flex items-center gap-1 text-gray-500"><WifiOff size={12}/> {g.device_count - g.online_count} offline</span>
            </div>
            <button onClick={() => sendBulk(g.id)} disabled={sending}
              className="w-full py-2 bg-blue-500/20 hover:bg-blue-500/30 border border-blue-500/30 text-blue-400 rounded-lg text-sm font-medium disabled:opacity-40 flex items-center justify-center gap-2">
              <Send size={13}/> Send "{cmd}" to all online devices
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}
'''


def generate_fleet(project_dir: Path, backend: str):
    if backend == "django":
        d = project_dir / "backend" / "fleet"
        d.mkdir(exist_ok=True)
        for fn, content in [
            ("__init__.py", ""),
            ("models.py", DJANGO_FLEET_MODEL),
            ("views.py", DJANGO_FLEET_VIEWS),
            ("serializers.py", DJANGO_FLEET_SERIALIZERS),
            ("admin.py", "from django.contrib import admin\nfrom .models import DeviceGroup,BulkCommand\nadmin.site.register(DeviceGroup)\nadmin.site.register(BulkCommand)\n"),
            ("urls.py", "from django.urls import path,include\nfrom rest_framework.routers import DefaultRouter\nfrom .views import DeviceGroupViewSet\nrouter=DefaultRouter()\nrouter.register('groups',DeviceGroupViewSet)\nurlpatterns=[path('',include(router.urls))]\n"),
        ]:
            (d / fn).write_text(content)
        settings = project_dir / "backend" / "config" / "settings.py"
        if settings.exists() and '"fleet"' not in settings.read_text():
            settings.write_text(settings.read_text().replace('"devices",', '"devices",\n    "fleet",'))
        urls = project_dir / "backend" / "config" / "urls.py"
        if urls.exists() and '"fleet"' not in urls.read_text():
            urls.write_text(urls.read_text().rstrip() + '\n    path("api/fleet/", include("fleet.urls")),\n]\n')

    pages = project_dir / "frontend" / "src" / "pages"
    if pages.exists():
        (pages / "Fleet.jsx").write_text(FLEET_JSX)
