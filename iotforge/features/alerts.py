"""Threshold-based alerting scaffold."""

from pathlib import Path


DJANGO_ALERT_MODEL = """\
from django.db import models


class AlertRule(models.Model):
    OPERATORS = [("gt",">"),("lt","<"),("gte",">="),("lte","<="),("eq","==")]
    ACTIONS   = [("webhook","Webhook"),("email","Email"),("slack","Slack")]

    name        = models.CharField(max_length=200)
    device      = models.ForeignKey("devices.Device", on_delete=models.CASCADE,
                                    related_name="alert_rules", null=True, blank=True,
                                    help_text="Leave blank to apply to ALL devices")
    field       = models.CharField(max_length=100, help_text="e.g. temperature, humidity")
    operator    = models.CharField(max_length=5, choices=OPERATORS)
    threshold   = models.FloatField()
    action      = models.CharField(max_length=20, choices=ACTIONS, default="webhook")
    action_target = models.CharField(max_length=500, help_text="Webhook URL / email / Slack webhook")
    cooldown_s  = models.IntegerField(default=300, help_text="Seconds between repeated alerts")
    is_active   = models.BooleanField(default=True)
    created_at  = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        device_label = self.device.device_id if self.device else "ALL"
        return f"[{device_label}] {self.field} {self.operator} {self.threshold} → {self.action}"

    def evaluate(self, value: float) -> bool:
        ops = {"gt": value > self.threshold, "lt": value < self.threshold,
               "gte": value >= self.threshold, "lte": value <= self.threshold,
               "eq": value == self.threshold}
        return ops.get(self.operator, False)


class AlertEvent(models.Model):
    rule        = models.ForeignKey(AlertRule, on_delete=models.CASCADE, related_name="events")
    device      = models.ForeignKey("devices.Device", on_delete=models.CASCADE, related_name="alert_events")
    field       = models.CharField(max_length=100)
    value       = models.FloatField()
    message     = models.TextField()
    delivered   = models.BooleanField(default=False)
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.rule.name} @ {self.created_at:%Y-%m-%d %H:%M}"
"""

DJANGO_ALERT_ENGINE = """\
\"\"\"Alert evaluation engine — called by mqtt_bridge on every reading.\"\"\"
import json
import smtplib
import threading
import requests
from datetime import timedelta
from django.utils import timezone
from django.conf import settings


def evaluate_alerts(device, payload: dict):
    \"\"\"Check all active rules against a sensor payload.\"\"\"
    from .models import AlertRule, AlertEvent

    rules = AlertRule.objects.filter(is_active=True).filter(
        models.Q(device=device) | models.Q(device__isnull=True)
    )

    for rule in rules:
        value = payload.get(rule.field)
        if value is None:
            continue
        try:
            value = float(value)
        except (TypeError, ValueError):
            continue

        if not rule.evaluate(value):
            continue

        # Cooldown check
        recent = AlertEvent.objects.filter(
            rule=rule, device=device,
            created_at__gte=timezone.now() - timedelta(seconds=rule.cooldown_s)
        ).exists()
        if recent:
            continue

        msg = (f"[ALERT] {rule.name}: {device.device_id} — "
               f"{rule.field} is {value} ({rule.operator} {rule.threshold})")

        event = AlertEvent.objects.create(
            rule=rule, device=device, field=rule.field,
            value=value, message=msg
        )

        # Fire action in background thread
        threading.Thread(target=_dispatch, args=(rule, event, msg), daemon=True).start()


def _dispatch(rule, event, msg: str):
    from .models import AlertEvent
    try:
        if rule.action == "webhook":
            requests.post(rule.action_target, json={
                "alert": rule.name, "device": event.device.device_id,
                "field": rule.field, "value": event.value,
                "message": msg, "timestamp": event.created_at.isoformat(),
            }, timeout=10)

        elif rule.action == "slack":
            requests.post(rule.action_target, json={"text": msg}, timeout=10)

        elif rule.action == "email":
            _send_email(rule.action_target, f"IoT Alert: {rule.name}", msg)

        event.delivered = True
        event.save()
    except Exception as e:
        print(f"[Alert] Dispatch failed: {e}")


def _send_email(to: str, subject: str, body: str):
    smtp_host = getattr(settings, "ALERT_SMTP_HOST", "localhost")
    smtp_port = getattr(settings, "ALERT_SMTP_PORT", 25)
    smtp_user = getattr(settings, "ALERT_SMTP_USER", "")
    smtp_pass = getattr(settings, "ALERT_SMTP_PASS", "")
    from_addr = getattr(settings, "ALERT_FROM_EMAIL", "iotforge@localhost")

    msg  = f"From: {from_addr}\\nTo: {to}\\nSubject: {subject}\\n\\n{body}"
    with smtplib.SMTP(smtp_host, smtp_port) as s:
        if smtp_user:
            s.login(smtp_user, smtp_pass)
        s.sendmail(from_addr, [to], msg)
"""

DJANGO_ALERT_VIEWS = """\
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import AlertRule, AlertEvent
from .serializers import AlertRuleSerializer, AlertEventSerializer


class AlertRuleViewSet(viewsets.ModelViewSet):
    queryset         = AlertRule.objects.all()
    serializer_class = AlertRuleSerializer

    @action(detail=False, methods=["get"])
    def active(self, request):
        qs = AlertRule.objects.filter(is_active=True)
        return Response(AlertRuleSerializer(qs, many=True).data)


class AlertEventViewSet(viewsets.ModelViewSet):
    queryset         = AlertEvent.objects.all()
    serializer_class = AlertEventSerializer
    http_method_names = ["get", "head", "options"]
"""

DJANGO_ALERT_SERIALIZERS = """\
from rest_framework import serializers
from .models import AlertRule, AlertEvent


class AlertRuleSerializer(serializers.ModelSerializer):
    class Meta:
        model  = AlertRule
        fields = "__all__"


class AlertEventSerializer(serializers.ModelSerializer):
    rule_name = serializers.CharField(source="rule.name", read_only=True)
    device_id = serializers.CharField(source="device.device_id", read_only=True)

    class Meta:
        model  = AlertEvent
        fields = ["id","rule_name","device_id","field","value","message","delivered","created_at"]
"""

ALERTS_JSX = """\
import { useEffect, useState } from "react";
import { Bell, BellOff, Plus, Trash2, AlertTriangle } from "lucide-react";
import api from "../lib/api";

const OPS   = [">","<",">=","<=","=="];
const ACTS  = ["webhook","email","slack"];

export default function Alerts() {
  const [rules,  setRules]  = useState([]);
  const [events, setEvents] = useState([]);
  const [show,   setShow]   = useState(false);
  const [form,   setForm]   = useState({
    name:"", field:"temperature", operator:">", threshold:30,
    action:"webhook", action_target:"", cooldown_s:300, is_active:true
  });

  const load = async () => {
    const [r, e] = await Promise.all([api.get("/alerts/rules/"), api.get("/alerts/events/")]);
    setRules(r.data.results || r.data);
    setEvents(e.data.results || e.data);
  };

  useEffect(() => { load(); }, []);

  const save = async () => {
    await api.post("/alerts/rules/", form);
    setShow(false);
    setForm({ name:"",field:"temperature",operator:">",threshold:30,action:"webhook",action_target:"",cooldown_s:300,is_active:true });
    load();
  };

  const del = async (id) => { await api.delete(`/alerts/rules/${id}/`); load(); };

  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Alerts</h1>
        <button onClick={() => setShow(s => !s)}
          className="flex items-center gap-2 px-3 py-1.5 bg-brand-500 hover:bg-brand-600 rounded-lg text-sm">
          <Plus size={14}/> New Rule
        </button>
      </div>

      {/* New rule form */}
      {show && (
        <div className="bg-gray-900 border border-brand-500/30 rounded-xl p-5 space-y-3">
          <h2 className="font-semibold text-brand-400">New Alert Rule</h2>
          <div className="grid grid-cols-2 gap-3">
            <input placeholder="Rule name" value={form.name}
              onChange={e=>setForm(p=>({...p,name:e.target.value}))}
              className="bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm col-span-2"/>
            <input placeholder="Field (e.g. temperature)" value={form.field}
              onChange={e=>setForm(p=>({...p,field:e.target.value}))}
              className="bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm"/>
            <div className="flex gap-2">
              <select value={form.operator} onChange={e=>setForm(p=>({...p,operator:e.target.value}))}
                className="bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm w-20">
                {OPS.map(o=><option key={o}>{o}</option>)}
              </select>
              <input type="number" value={form.threshold}
                onChange={e=>setForm(p=>({...p,threshold:parseFloat(e.target.value)}))}
                className="bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm flex-1"/>
            </div>
            <select value={form.action} onChange={e=>setForm(p=>({...p,action:e.target.value}))}
              className="bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm">
              {ACTS.map(a=><option key={a}>{a}</option>)}
            </select>
            <input placeholder="Webhook URL / email / Slack webhook" value={form.action_target}
              onChange={e=>setForm(p=>({...p,action_target:e.target.value}))}
              className="bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm"/>
            <input type="number" placeholder="Cooldown (seconds)" value={form.cooldown_s}
              onChange={e=>setForm(p=>({...p,cooldown_s:parseInt(e.target.value)}))}
              className="bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm"/>
          </div>
          <div className="flex gap-3 pt-1">
            <button onClick={save} className="px-4 py-2 bg-brand-500 hover:bg-brand-600 rounded-lg text-sm font-medium">Save</button>
            <button onClick={()=>setShow(false)} className="px-4 py-2 bg-gray-800 hover:bg-gray-700 rounded-lg text-sm">Cancel</button>
          </div>
        </div>
      )}

      {/* Rules */}
      <div className="bg-gray-900 border border-gray-800 rounded-xl p-5">
        <h2 className="font-semibold flex items-center gap-2 mb-4"><Bell size={16}/> Rules</h2>
        {rules.length === 0 ? <p className="text-gray-500 text-sm text-center py-4">No rules yet.</p> : (
          <div className="space-y-2">
            {rules.map(r => (
              <div key={r.id} className="flex items-center justify-between bg-gray-800 rounded-lg px-4 py-3">
                <div>
                  <p className="font-medium text-sm">{r.name}</p>
                  <p className="text-xs text-gray-400">{r.field} {r.operator} {r.threshold} → {r.action} · cooldown {r.cooldown_s}s</p>
                </div>
                <div className="flex items-center gap-3">
                  <span className={`text-xs px-2 py-0.5 rounded-full ${r.is_active?"bg-brand-500/20 text-brand-400":"bg-gray-700 text-gray-500"}`}>
                    {r.is_active?"Active":"Paused"}
                  </span>
                  <button onClick={()=>del(r.id)} className="text-gray-500 hover:text-red-400">
                    <Trash2 size={14}/>
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Recent events */}
      <div className="bg-gray-900 border border-gray-800 rounded-xl p-5">
        <h2 className="font-semibold flex items-center gap-2 mb-4"><AlertTriangle size={16}/> Recent Alerts</h2>
        {events.length === 0 ? <p className="text-gray-500 text-sm text-center py-4">No alerts fired yet.</p> : (
          <table className="w-full text-sm">
            <thead><tr className="text-gray-500 text-left border-b border-gray-800">
              {["Time","Device","Rule","Value","Delivered"].map(h=><th key={h} className="pb-2 pr-4">{h}</th>)}
            </tr></thead>
            <tbody>
              {events.slice(0,20).map(e=>(
                <tr key={e.id} className="border-b border-gray-800/40">
                  <td className="py-2 pr-4 text-gray-500 text-xs">{new Date(e.created_at).toLocaleString()}</td>
                  <td className="py-2 pr-4 text-cyan-400">{e.device_id}</td>
                  <td className="py-2 pr-4">{e.rule_name}</td>
                  <td className="py-2 pr-4 font-mono">{e.value}</td>
                  <td className="py-2">{e.delivered?<span className="text-green-400">✓</span>:<span className="text-red-400">✗</span>}</td>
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


def generate_alerts(project_dir: Path, backend: str):
    if backend == "django":
        d = project_dir / "backend" / "alerts"
        d.mkdir(exist_ok=True)
        (d / "__init__.py").write_text("")
        (d / "models.py").write_text(DJANGO_ALERT_MODEL)
        (d / "engine.py").write_text(DJANGO_ALERT_ENGINE)
        (d / "views.py").write_text(DJANGO_ALERT_VIEWS)
        (d / "serializers.py").write_text(DJANGO_ALERT_SERIALIZERS)
        (d / "admin.py").write_text(
            "from django.contrib import admin\nfrom .models import AlertRule, AlertEvent\n"
            "admin.site.register(AlertRule)\nadmin.site.register(AlertEvent)\n"
        )
        (d / "urls.py").write_text(
            "from django.urls import path, include\nfrom rest_framework.routers import DefaultRouter\n"
            "from .views import AlertRuleViewSet, AlertEventViewSet\n"
            "router = DefaultRouter()\n"
            "router.register('rules', AlertRuleViewSet)\n"
            "router.register('events', AlertEventViewSet)\n"
            "urlpatterns = [path('', include(router.urls))]\n"
        )
        settings = project_dir / "backend" / "config" / "settings.py"
        if settings.exists() and '"alerts"' not in settings.read_text():
            settings.write_text(settings.read_text().replace('"devices",', '"devices",\n    "alerts",'))
        urls = project_dir / "backend" / "config" / "urls.py"
        if urls.exists() and "alerts" not in urls.read_text():
            urls.write_text(urls.read_text().rstrip() + '\n    path("api/alerts/", include("alerts.urls")),\n]\n')
        # Patch env example
        env = project_dir / ".env.example"
        if env.exists() and "ALERT_SMTP" not in env.read_text():
            env.write_text(env.read_text() + "\n# ── Alerts ────────────────────────────────────────────\nALERT_SMTP_HOST=localhost\nALERT_SMTP_PORT=25\nALERT_SMTP_USER=\nALERT_SMTP_PASS=\nALERT_FROM_EMAIL=iotforge@localhost\n")

    # React page
    pages = project_dir / "frontend" / "src" / "pages"
    if pages.exists():
        (pages / "Alerts.jsx").write_text(ALERTS_JSX)
